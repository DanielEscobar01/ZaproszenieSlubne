#!/usr/bin/env python3
"""Genera las texturas metálicas de la portada (placa, ranura, bandeja y pulsador).

No usa ninguna imagen externa: cada pieza se calcula con un mapa de relieve (cepillado, rayones,
biseles, remaches) y se ilumina con luz difusa y especular, más sombras de contacto reales.
Es una herramienta de autoría: el sitio solo carga los .webp resultantes.

Uso:  python3 tools/generar-texturas.py [peltre|plata]
Requiere numpy y Pillow.  Resultado: assets/metal/*.webp
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "assets" / "metal"
OUT.mkdir(parents=True, exist_ok=True)

TONES = {
    "peltre": {"plate": (0.43, 0.375, 0.325), "piece": (0.66, 0.595, 0.515), "paper": (0.93, 0.885, 0.79)},
    "plata": {"plate": (0.46, 0.47, 0.485), "piece": (0.74, 0.75, 0.765), "paper": (0.92, 0.92, 0.92)},
}
tone = TONES[sys.argv[1] if len(sys.argv) > 1 else "peltre"]

LIGHT = np.array([-0.52, -0.72, 0.56])
LIGHT /= np.linalg.norm(LIGHT)
HALF = LIGHT + np.array([0, 0, 1.0])
HALF /= np.linalg.norm(HALF)


def blur(a, sx, sy=None):
    sy = sx if sy is None else sy
    h, w = a.shape
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.rfftfreq(w)[None, :]
    kernel = np.exp(-2 * np.pi ** 2 * ((sx * fx) ** 2 + (sy * fy) ** 2))
    return np.fft.irfft2(np.fft.rfft2(a) * kernel, s=a.shape).astype(np.float32)


def fbm(h, w, base, octaves, seed, persistence=0.5):
    rng = np.random.default_rng(seed)
    total = np.zeros((h, w), np.float32)
    amp, norm = 1.0, 0.0
    for octave in range(octaves):
        gh, gw = max(2, int(h / base * 2 ** octave)), max(2, int(w / base * 2 ** octave))
        grid = rng.random((gh, gw)).astype(np.float32)
        total += np.asarray(Image.fromarray(grid).resize((w, h), Image.BICUBIC)) * amp
        norm += amp
        amp *= persistence
    return total / norm - 0.5


def brushed(h, w, seed, long=46, short=0.65):
    rng = np.random.default_rng(seed)
    a = blur(rng.standard_normal((h, w)).astype(np.float32), long, short)
    b = blur(rng.standard_normal((h, w)).astype(np.float32), long * 0.35, short * 1.4)
    out = a / a.std() * 0.7 + b / b.std() * 0.45
    return out.astype(np.float32)


def scratches(h, w, count, seed, tilt=22, wrap=False):
    rng = np.random.default_rng(seed)
    layer = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(layer)
    offsets = [(ox * w, oy * h) for ox in (-1, 0, 1) for oy in (-1, 0, 1)] if wrap else [(0, 0)]
    for _ in range(count):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        angle = np.radians(rng.normal(0, tilt) if rng.random() < 0.8 else rng.uniform(0, 180))
        length = rng.uniform(30, w * 0.45)
        dx, dy = np.cos(angle) * length, np.sin(angle) * length
        shade_value = int(rng.uniform(25, 140))
        for ox, oy in offsets:
            draw.line([(x + ox, y + oy), (x + dx + ox, y + dy + oy)], fill=shade_value, width=1)
    return blur(np.asarray(layer, np.float32) / 255, 0.55)


def spots(h, w, count, seed):
    rng = np.random.default_rng(seed)
    layer = np.zeros((h, w), np.float32)
    for _ in range(count):
        layer[int(rng.uniform(0, h)), int(rng.uniform(0, w))] = rng.uniform(0.4, 1.4)
    return blur(layer, 1.6) * 14


def shade(height, albedo, spec=0.25, shin=22.0, bump=1.0, ao_strength=0.35, micro=None, periodic=False):
    if periodic:
        gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / 2
        gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / 2
    else:
        gy, gx = np.gradient(height)
    n = np.dstack([-gx * bump, -gy * bump, np.ones_like(height)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    diffuse = np.clip(n @ LIGHT, 0, 1)
    highlight = np.clip(n @ HALF, 0, 1) ** shin
    if micro is not None:
        highlight = highlight * (0.55 + 0.9 * micro)
    ao = 1 - ao_strength * np.clip(blur(height, 7) - height, 0, 3) / 3
    lit = albedo * (0.5 + 0.62 * diffuse[..., None]) * ao[..., None]
    return lit + highlight[..., None] * spec


def to_image(rgb, alpha=None):
    rgb = np.clip(rgb, 0, 1) ** (1 / 1.04)
    data = (rgb * 255 + 0.5).astype(np.uint8)
    if alpha is None:
        return Image.fromarray(data, "RGB")
    return Image.fromarray(np.dstack([data, (np.clip(alpha, 0, 1) * 255 + 0.5).astype(np.uint8)]), "RGBA")


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def sd_round_box(X, Y, cx, cy, hw, hh, r):
    qx = np.abs(X - cx) - (hw - r)
    qy = np.abs(Y - cy) - (hh - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def sd_circle(X, Y, cx, cy, r):
    return np.hypot(X - cx, Y - cy) - r


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def finish_object(color, mask, shadow_dx, shadow_dy, shadow_sigma, shadow_alpha):
    """Compone el objeto con su sombra proyectada sobre la placa y devuelve RGBA."""
    shift = np.roll(np.roll(mask, shadow_dy, axis=0), shadow_dx, axis=1)
    shadow = np.clip(blur(shift, shadow_sigma), 0, 1) * shadow_alpha
    alpha = mask + (1 - mask) * shadow
    safe = np.where(alpha[..., None] > 1e-4, alpha[..., None], 1)
    rgb = color * mask[..., None] / safe
    return to_image(rgb, alpha)


def rivet(height, X, Y, cx, cy, radius, lift):
    r = np.hypot(X - cx, Y - cy)
    dome = np.sqrt(np.clip(1 - (r / radius) ** 2, 0, 1)) * lift
    ring = -1.6 * np.exp(-(((r - radius - 3.5) / 2.4) ** 2))
    return height + np.where(r < radius, dome, 0) + ring


# ---------------------------------------------------------------- placa
def make_plate(w=900, h=1600):
    low = fbm(h, w, 380, 4, 11)
    mid = fbm(h, w, 70, 4, 12)
    long_stain = blur(fbm(h, w, 120, 3, 13), 30, 4)
    br = brushed(h, w, 14)
    sc = scratches(h, w, 260, 15)
    sp = spots(h, w, 90, 16)
    height = br * 0.2 + sc * -1.4 + mid * 0.8
    albedo = np.array(tone["plate"], np.float32)[None, None, :] * (
        1 + 0.62 * low[..., None] + 0.3 * mid[..., None] + 0.045 * br[..., None] + 0.3 * long_stain[..., None]
    )
    albedo += sc[..., None] * 0.2
    albedo -= sp[..., None] * 0.05
    rgb = shade(height, albedo, spec=0.2, shin=14, bump=0.7, micro=np.clip(0.5 + 0.22 * br, 0, 1))
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    grad = 1.12 - 0.3 * (x / w * 0.35 + y / h * 0.9)
    radial = np.hypot((x - w / 2) / (w / 2), (y - h * 0.46) / (h / 2))
    vignette = 1 - 0.34 * np.clip(radial, 0, 1.4) ** 2.1
    rgb = rgb * (grad * vignette)[..., None]
    rgb += np.random.default_rng(17).normal(0, 0.012, rgb.shape).astype(np.float32)
    to_image(rgb).save(OUT / "placa.webp", quality=82, method=6)


# ---------------------------------------------------------------- ranura
def make_slot(w=1000, h=250):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    body = sd_round_box(x, y, 500, 118, 395, 58, 22)
    left, right = sd_circle(x, y, 112, 118, 58), sd_circle(x, y, 888, 118, 58)
    d = smin(smin(body, left, 38), right, 38)
    inside = -d
    mask = np.clip(0.5 - d, 0, 1)
    height = smoothstep(0, 9, inside) * 3.4
    height -= 1.2 * np.exp(-(((inside - 22) / 2.6) ** 2))
    height += 0.6 * np.exp(-(((inside - 28) / 2.2) ** 2))
    slot_d = sd_round_box(x, y, 500, 118, 330, 27, 27)
    rim = np.exp(-((np.clip(slot_d, 0, None) / 7) ** 2)) * 2.4
    height += np.where(slot_d > 0, rim, 0)
    height -= np.where(slot_d <= 0, 14, 0)
    for cx in (112, 888):
        height = rivet(height, x, y, cx, 118, 22, 7)
    br = brushed(h, w, 21, long=60, short=0.6)
    height += br * 0.3 + scratches(h, w, 40, 22) * -1.0
    albedo = np.array(tone["piece"], np.float32)[None, None, :] * 0.6 * (1 + 0.12 * fbm(h, w, 90, 3, 23)[..., None])
    rgb = shade(height, albedo, spec=0.3, shin=24, bump=0.9, micro=np.clip(0.5 + 0.3 * br, 0, 1))
    hole = slot_d <= 0.4
    depth_shade = 0.015 + 0.03 * np.clip((y - 90) / 55, 0, 1)
    rgb = np.where(hole[..., None], depth_shade[..., None], rgb)
    img = finish_object(rgb, mask, 3, 9, 9, 0.7)
    img.save(OUT / "ranura.webp", quality=88, method=6)


# ---------------------------------------------------------------- bandeja (fondo)
def make_tray(w=1000, h=330):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)

    def plane(p0, p1):
        v = np.array([p1[0] - p0[0], p1[1] - p0[1]], np.float32)
        nrm = np.array([v[1], -v[0]]) / np.hypot(*v)
        return (x - p0[0]) * nrm[0] + (y - p0[1]) * nrm[1]

    d_left = plane((60, 300), (118, 22))
    d_right = plane((882, 22), (940, 300))
    d_top = 22 - y
    d_bottom = y - 318
    d = np.maximum.reduce([d_left, d_right, d_top, d_bottom])
    d = -smin(-d, -d, 1) if False else d
    mask = np.clip(0.5 - d, 0, 1)
    inside = -d
    rim_w = 46
    slope = np.clip(rim_w - inside, 0, None) * 0.22
    height = slope + smoothstep(0, 8, inside) * 3
    floor_dip = smoothstep(rim_w - 6, rim_w + 6, inside)
    height += 0.6 * np.exp(-(((inside - 10) / 2.2) ** 2))
    bowl = 1.8 * (1 - np.clip(np.hypot((x - 500) / 380, (y - 170) / 160), 0, 1) ** 2)
    height += floor_dip * bowl
    for cx, cy in ((150, 120), (850, 120)):
        height = rivet(height, x, y, cx, cy, 15, 6)
    br = brushed(h, w, 31, long=70, short=0.6)
    height += br * 0.12 + scratches(h, w, 35, 32) * -0.9
    albedo = np.array(tone["piece"], np.float32)[None, None, :] * (0.74 + 0.08 * fbm(h, w, 80, 3, 33)[..., None])
    rgb = shade(height, albedo, spec=0.5, shin=20, bump=1.0, ao_strength=0.5, micro=np.clip(0.5 + 0.3 * br, 0, 1))
    floor_light = 0.82 + 0.5 * np.clip((y - 60) / 240, 0, 1) ** 1.3
    rgb = rgb * np.where(floor_dip[..., None] > 0.5, floor_light[..., None], 1.0) * (1 - 0.1 * floor_dip[..., None])
    top_line = np.exp(-(((inside - 3) / 1.6) ** 2)) * 0.1
    rgb = rgb + top_line[..., None]
    img = finish_object(rgb, mask, 2, 10, 10, 0.75)
    img.save(OUT / "bandeja.webp", quality=86, method=6)


# ---------------------------------------------------------------- borde frontal de la bandeja
def make_lip(w=1000, h=150):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = sd_round_box(x, y, 500, 62, 480, 40, 22)
    mask = np.clip(0.5 - d, 0, 1)
    inside = -d
    profile = np.sqrt(np.clip(1 - ((y - 62) / 40.0) ** 2, 0, 1))
    height = profile * 12 * smoothstep(0, 9, inside) + smoothstep(0, 12, inside) * 2
    height = rivet(height, x, y, 500, 62, 22, 8)
    br = brushed(h, w, 41, long=80, short=0.6)
    height += br * 0.12 + scratches(h, w, 18, 42) * -0.9
    albedo = np.array(tone["piece"], np.float32)[None, None, :] * 1.02
    rgb = shade(height, albedo, spec=0.55, shin=18, bump=1.0, micro=np.clip(0.5 + 0.4 * br, 0, 1))
    img = finish_object(rgb, mask, 0, 12, 10, 0.85)
    img.save(OUT / "borde.webp", quality=88, method=6)


# ---------------------------------------------------------------- pulsador
def make_button(name="pulsador", albedo_rgb=None, spec=0.55, shin=30, s=360):
    y, x = np.mgrid[0:s, 0:s].astype(np.float32)
    c = s / 2
    r = np.hypot(x - c, y - c)
    R = s * 0.40
    mask = np.clip(R + 0.5 - r, 0, 1)
    inside = R - r
    height = smoothstep(0, 18, inside) * 14
    height -= 3.2 * np.exp(-(((inside - 24) / 3.2) ** 2))
    height += np.clip(inside - 24, 0, None) * 0.02
    rng = np.random.default_rng(51)
    theta = np.arctan2(y - c, x - c)
    rings = blur(rng.standard_normal((s, s)).astype(np.float32), 0.7, 0.7)
    radial_noise = np.sin(r * 2.1 + rng.uniform(0, 6) + 3 * fbm(s, s, 22, 3, 52)) * 0.35
    height += (rings * 0.25 + radial_noise) * (inside > 28)
    base = np.array(albedo_rgb or tone["piece"], np.float32)
    rgb = shade(height, base[None, None, :], spec=spec, shin=shin, bump=0.8)
    cone = 0.5 + 0.5 * np.cos(2 * (theta - 0.9))
    rgb += (cone[..., None] * 0.1 * (inside > 28)[..., None]) * base
    img = finish_object(rgb, mask, 3, 14, 11, 0.85)
    img.save(OUT / f"{name}.webp", quality=88, method=6)


def periodic_noise(h, w, sigma, seed):
    rng = np.random.default_rng(seed)
    a = blur(rng.standard_normal((h, w)).astype(np.float32), sigma)
    return a / (a.std() + 1e-9)


# ---------------------------------------------------------------- fondo repetible
def make_tile(s=900):
    low = periodic_noise(s, s, 120, 61)
    mid = periodic_noise(s, s, 28, 62)
    fine = periodic_noise(s, s, 6, 63)
    rng = np.random.default_rng(64)
    br = blur(rng.standard_normal((s, s)).astype(np.float32), 46, 0.65)
    br = br / br.std()
    sc = scratches(s, s, 150, 65, wrap=True)
    height = br * 0.2 + sc * -1.4 + mid * 0.5 + fine * 0.15
    albedo = np.array([c * 0.8 for c in tone["plate"]], np.float32)[None, None, :] * (
        1 + 0.2 * low[..., None] + 0.08 * mid[..., None] + 0.03 * br[..., None]
    )
    albedo += sc[..., None] * 0.15
    rgb = shade(height, albedo, spec=0.16, shin=14, bump=0.7, micro=np.clip(0.5 + 0.22 * br, 0, 1), periodic=True)
    rgb += np.random.default_rng(66).normal(0, 0.01, rgb.shape).astype(np.float32)
    to_image(rgb).save(OUT / "fondo.webp", quality=80, method=6)


# ---------------------------------------------------------------- papel
def make_paper(s=512):
    rng = np.random.default_rng(71)
    low = periodic_noise(s, s, 60, 72)
    mid = periodic_noise(s, s, 9, 73)
    fine = periodic_noise(s, s, 1.1, 74)
    fibers = Image.new("L", (s, s), 0)
    draw = ImageDraw.Draw(fibers)
    for _ in range(900):
        x, y = rng.uniform(0, s), rng.uniform(0, s)
        angle = rng.uniform(0, np.pi)
        length = rng.uniform(4, 16)
        value = int(rng.uniform(20, 70))
        for ox in (-s, 0, s):
            for oy in (-s, 0, s):
                draw.line([(x + ox, y + oy), (x + ox + np.cos(angle) * length, y + oy + np.sin(angle) * length)], fill=value, width=1)
    fib = blur(np.asarray(fibers, np.float32) / 255, 0.5)
    height = mid * 0.1 + fine * 0.16 + fib * 0.8
    base = np.array(tone["paper"], np.float32)[None, None, :] * (1 + 0.02 * low[..., None] + 0.01 * mid[..., None] + 0.012 * fine[..., None])
    rgb = shade(height, base, spec=0.0, bump=0.25, ao_strength=0.0, periodic=True)
    rgb = rgb * 1.1 - fib[..., None] * 0.045
    to_image(rgb).save(OUT / "papel.webp", quality=84, method=6)


# ---------------------------------------------------------------- placa rectangular (botones y barra)
def make_plaque(name, w, h, hw, hh, r, face=0.72, shadow=(0, 10, 9, 0.7)):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = sd_round_box(x, y, w / 2, h / 2 - 4, hw, hh, r)
    mask = np.clip(0.5 - d, 0, 1)
    inside = -d
    height = smoothstep(0, 10, inside) * 5 + 0.8 * np.exp(-(((inside - 16) / 2.2) ** 2))
    br = brushed(h, w, 81, long=70, short=0.6)
    height += br * 0.2 + scratches(h, w, 14, 82) * -0.8
    albedo = np.array(tone["piece"], np.float32)[None, None, :] * face
    rgb = shade(height, albedo, spec=0.42, shin=22, bump=0.95, micro=np.clip(0.5 + 0.3 * br, 0, 1))
    finish_object(rgb, mask, shadow[0], shadow[1], shadow[2], shadow[3]).save(OUT / f"{name}.webp", quality=88, method=6)


# ---------------------------------------------------------------- esfera del contador
def make_dial(s=360):
    y, x = np.mgrid[0:s, 0:s].astype(np.float32)
    c = s / 2
    r = np.hypot(x - c, y - c)
    R = s * 0.43
    mask = np.clip(R + 0.5 - r, 0, 1)
    inside = R - r
    bezel = 30
    face = smoothstep(bezel - 4, bezel + 8, inside)
    height = smoothstep(0, 10, inside) * 9
    height -= face * 7.5
    height += 0.9 * np.exp(-(((inside - 13) / 2.2) ** 2))
    rng = np.random.default_rng(91)
    height += blur(rng.standard_normal((s, s)).astype(np.float32), 1.0, 1.0) * 0.16 * face
    base = np.array(tone["piece"], np.float32)
    albedo = base[None, None, :] * (1 - 0.62 * face[..., None])
    rgb = shade(height, albedo, spec=0.55, shin=24, bump=0.9, ao_strength=0.6)
    rgb *= (1 - 0.25 * face[..., None] * np.clip((y - c) / R, -1, 1)[..., None] * -1)
    finish_object(rgb, mask, 2, 12, 10, 0.8).save(OUT / "esfera.webp", quality=88, method=6)


def make_bezel(s=360):
    y, x = np.mgrid[0:s, 0:s].astype(np.float32)
    c = s / 2
    r = np.hypot(x - c, y - c)
    outer, inner = s * 0.40, s * 0.30
    d = np.maximum(r - outer, inner - r)
    mask = np.clip(0.5 - d, 0, 1)
    t = np.clip((r - inner) / (outer - inner), 0, 1)
    height = np.clip(np.sin(t * np.pi), 0, None) ** 0.8 * 13 + smoothstep(0.0, 0.08, t) * smoothstep(0.0, 0.08, 1 - t) * 1.5
    height -= 1.1 * np.exp(-(((t - 0.22) / 0.03) ** 2)) + 1.1 * np.exp(-(((t - 0.78) / 0.03) ** 2))
    rng = np.random.default_rng(101)
    theta = np.arctan2(y - c, x - c)
    height += blur(rng.standard_normal((s, s)).astype(np.float32), 0.8, 0.8) * 0.12
    base = np.array((0.80, 0.81, 0.83), np.float32)
    rgb = shade(height, base[None, None, :], spec=0.95, shin=30, bump=1.0, ao_strength=0.3)
    rgb *= 0.92 + 0.18 * np.cos(theta - 0.8)[..., None]
    finish_object(rgb, mask, 2, 11, 9, 0.8).save(OUT / "bisel.webp", quality=90, method=6)


def make_pedestal(w=1000, h=700):
    """Soporte cromado de un reloj de solapas: barra superior, columna central con ranura negra y base abombada."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    rgb = np.zeros((h, w, 3), np.float32)
    alpha = np.zeros((h, w), np.float32)

    def chrome_u(u):  # reflejo horizontal de un cilindro vertical, u en [-1, 1]
        stops_u = [-1, -.9, -.72, -.55, -.38, -.18, -.04, .0, .07, .2, .42, .62, .8, .92, 1]
        stops_v = [.18, .4, .97, .62, .9, .55, .24, .05, .3, .86, .98, .58, .85, .32, .16]
        return np.interp(u, stops_u, stops_v)

    def chrome_v(v):  # reflejo vertical de un cilindro horizontal, v en [-1, 1] (arriba a abajo)
        stops_u = [-1, -.8, -.5, -.25, -.05, .1, .3, .55, .8, 1]
        stops_v = [.2, .96, .98, .55, .2, .35, .72, .95, .6, .18]
        return np.interp(v, stops_u, stops_v)

    def put(mask, lum, tint=(1.0, 1.0, 1.03)):
        nonlocal rgb, alpha
        rgb = np.where(mask[..., None] > 0.5, np.clip(lum[..., None] * np.array(tint, np.float32), 0, 1), rgb)
        alpha = np.maximum(alpha, mask)

    noise = brushed(h, w, 7, long=40, short=0.6) * 0.012
    # base: cúpula
    cx, cy, rx, ry = 500, 640, 230, 95
    dome = (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1) & (y <= cy + 40)
    dome_f = dome.astype(np.float32)
    nxd = np.clip((x - cx) / rx, -1, 1)
    nyd = np.clip((y - cy) / ry, -1, 1)
    dl = 0.55 * chrome_u(nxd * .9) + 0.45 * chrome_v(np.clip(nyd * 1.6 - .2, -1, 1))
    dl += 0.35 * np.exp(-(((x - cx + 90) / 70) ** 2 + ((y - cy + 38) / 22) ** 2))
    put(dome_f, dl + noise)
    # barra superior
    bar = ((x >= 70) & (x <= 930) & (y >= 28) & (y <= 70)).astype(np.float32)
    bv = np.clip((y - 49) / 21, -1, 1)
    put(bar, 0.4 + 0.6 * chrome_v(bv) + noise)
    # columna central
    col = ((x >= 458) & (x <= 542) & (y >= 28) & (y <= 650)).astype(np.float32)
    cu = np.clip((x - 500) / 42, -1, 1)
    cl = chrome_u(cu) * (1.04 - 0.14 * np.clip((y - 28) / 620, 0, 1))
    put(col, cl + noise)
    # collar superior de la columna
    collar = ((x >= 440) & (x <= 560) & (y >= 62) & (y <= 98)).astype(np.float32)
    put(collar, 0.35 + 0.65 * chrome_v(np.clip((y - 80) / 18, -1, 1)) + noise)
    # sombra de contacto
    sh = np.clip(blur(np.roll(alpha, 14, axis=0), 12), 0, 1) * 0.55
    out_alpha = alpha + (1 - alpha) * sh
    safe = np.where(out_alpha[..., None] > 1e-4, out_alpha[..., None], 1)
    final = rgb * alpha[..., None] / safe
    to_image(final, out_alpha).save(OUT / "pedestal.webp", quality=90, method=6)


def make_seal(s=360):
    y, x = np.mgrid[0:s, 0:s].astype(np.float32)
    c = s / 2
    r = np.hypot(x - c, y - c)
    theta = np.arctan2(y - c, x - c)
    rng = np.random.default_rng(111)
    wobble = sum(rng.uniform(0.01, 0.035) * np.cos(k * theta + rng.uniform(0, 6.28)) for k in range(2, 9))
    R = s * 0.40 * (1 + wobble)
    mask = np.clip(R + 0.5 - r, 0, 1)
    inside = R - r
    height = smoothstep(0, 30, inside) * 10 + 1.0 * blur(rng.standard_normal((s, s)).astype(np.float32), 5, 5)
    ring = np.exp(-(((r - s * 0.285) / 6) ** 2)) * 5
    inner = smoothstep(s * 0.27, s * 0.24, r) * -3.5
    height += ring + inner
    base = np.array((0.46, 0.09, 0.14), np.float32)
    rgb = shade(height, base[None, None, :], spec=0.55, shin=18, bump=1.0, ao_strength=0.5)
    finish_object(rgb, mask, 2, 12, 10, 0.8).save(OUT / "sello.webp", quality=90, method=6)


if __name__ == "__main__":
    make_plate()
    make_slot()
    make_tray()
    make_lip()
    make_button()
    make_button("pulsador-negro", albedo_rgb=(0.2, 0.2, 0.21), spec=0.75, shin=38)
    make_tile()
    make_paper()
    make_plaque("boton", 600, 190, 285, 70, 26, face=0.72, shadow=(0, 9, 7, 0.65))
    make_plaque("barra", 1000, 190, 480, 70, 32, face=0.6, shadow=(0, 11, 9, 0.75))
    make_dial()
    make_pedestal()
    make_seal()
    for f in sorted(OUT.glob("*.webp")):
        print(f.name, f.stat().st_size // 1024, "KB")
