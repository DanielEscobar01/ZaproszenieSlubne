#!/usr/bin/env python3
"""Genera las texturas metálicas de la portada (placa, ranura, bandeja y pulsador).

No usa ninguna imagen externa: cada pieza se calcula con un mapa de relieve (cepillado, rayones,
biseles, remaches) y se ilumina con luz difusa y especular, más sombras de contacto reales.
Es una herramienta de autoría: el sitio solo carga los .webp resultantes.

Uso:  python3 tools/generuj-tekstury.py [peltre|plata]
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
    to_image(rgb).save(OUT / "plyta.webp", quality=82, method=6)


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
    img.save(OUT / "szczelina.webp", quality=88, method=6)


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
    img.save(OUT / "tacka.webp", quality=86, method=6)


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
    img.save(OUT / "krawedz.webp", quality=88, method=6)


# ---------------------------------------------------------------- pulsador
def make_button(name="przycisk-wypukly", albedo_rgb=None, spec=0.55, shin=30, s=360):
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
    to_image(rgb).save(OUT / "tlo.webp", quality=80, method=6)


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
    to_image(rgb).save(OUT / "papier.webp", quality=84, method=6)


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
    finish_object(rgb, mask, 2, 12, 10, 0.8).save(OUT / "tarcza.webp", quality=88, method=6)


def _env(e, az):
    """Entorno de estudio para cromo. e = sin(elevación) en [-1, 1]; az = acimut en radianes (0 = detrás del observador)."""
    sky = 0.52 + 0.48 * smoothstep(0.0, 0.85, e)
    ground = 0.20 + 0.24 * smoothstep(-1.0, -0.1, e)
    base = np.where(e > 0, sky, ground)
    base = base * (1 - 0.80 * np.exp(-(((e - 0.03) / 0.10) ** 2)))  # banda oscura del horizonte
    for a0, w, amp in ((-0.70, 0.22, 0.62), (0.62, 0.15, 0.46), (2.55, 0.30, 0.58), (-2.40, 0.22, 0.42)):
        d = np.angle(np.exp(1j * (az - a0)))
        base = base + amp * np.exp(-((d / w) ** 2)) * smoothstep(-0.35, 0.15, e)  # cajas de luz verticales
    return base


def _chrome(lum, warm=0.0):
    lum = np.clip(lum, 0, 1.15)
    warm = np.asarray(warm, np.float32)
    if warm.ndim == 0:
        warm = np.full(lum.shape, float(warm), np.float32)
    cool_t = np.array((0.965, 0.975, 1.0), np.float32)
    warm_t = np.array((1.0, 0.95, 0.86), np.float32)
    tint = cool_t[None, None, :] * (1 - warm[..., None]) + warm_t[None, None, :] * warm[..., None]
    return np.clip(lum[..., None] * tint, 0, 1)


def make_clock(W=1200, H=700, S=2):
    """Soporte cromado de un reloj de solapas con cuatro tarjetas, calculado con mapeo de entorno
    (reflejos de estudio): barra superior, cabezal con tornillos, columna con ranura negra y base abombada."""
    w, h = W * S, H * S
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    X, Y = x / S, y / S
    rgb = np.zeros((h, w, 3), np.float32)
    alpha = np.zeros((h, w), np.float32)
    rng = np.random.default_rng(7)
    grain = blur(rng.standard_normal((h, w)).astype(np.float32), 0.8 * S, 0.8 * S) * 0.010
    stripes = brushed(h, w, 9, long=60 * S, short=0.7) * 0.012

    def paint(cov, col):
        nonlocal rgb, alpha
        rgb = rgb * (1 - cov[..., None]) + col * cov[..., None]
        alpha = alpha + (1 - alpha) * cov

    def edge(d):  # d < 0 dentro; cobertura suave
        return np.clip(0.5 - d * S, 0, 1)

    # ---- base abombada (elipsoide recortado) ----
    cx, cy, rx, ry = 600.0, 636.0, 252.0, 116.0
    u = (X - cx) / rx
    v = (Y - cy) / ry
    rr = np.sqrt(u * u + v * v)
    dome_d = np.maximum((rr - 1.0) * ry * 0.9, Y - cy)
    nz = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
    nx, ny, nzz = u / rx, np.minimum(v, 0) / ry, nz / rx
    ln = np.sqrt(nx ** 2 + ny ** 2 + nzz ** 2) + 1e-6
    nx, ny, nzz = nx / ln, ny / ln, nzz / ln
    rx_, ry_, rz_ = 2 * nzz * nx, 2 * nzz * ny, 2 * nzz ** 2 - 1
    e = -ry_
    az = np.arctan2(rx_, rz_)
    lum = _env(e, az)
    lum = lum * (0.88 + 0.12 * smoothstep(1.0, 0.0, rr)) + 0.22 * np.exp(-((((X - cx) + 105) / 70) ** 2 + (((Y - cy) + 62) / 20) ** 2))
    base_col = _chrome(lum, warm=0.35 * smoothstep(-0.1, -0.7, e)) + (grain + stripes)[..., None]
    base_col = base_col * (1 - 0.35 * np.exp(-(((X - cx) / 80) ** 2)) * smoothstep(cy - 150, cy - 60, Y))[..., None]  # oclusión bajo la columna
    paint(edge(dome_d), base_col)

    # ---- columna (su borde inferior es curvo: entra en la cúpula) ----
    half = 40.0
    pu = np.clip((X - 600.0) / half, -1, 1)
    th = np.arcsin(pu)
    paz = 2 * th
    t = np.clip((Y - 30.0) / 520.0, 0, 1)
    pe = 0.34 - 0.40 * t
    pl = _env(pe, paz) * (1.10 - 0.12 * t)
    groove = np.exp(-(((pu - 0.20) / 0.034) ** 2))
    pl = pl * (1 - 0.93 * groove) + 0.35 * np.exp(-(((pu - 0.27) / 0.028) ** 2))
    pole_col = _chrome(pl) + (grain + stripes)[..., None]
    neck_y = cy - ry + 27.0 + 9.0 * np.sqrt(np.clip(1 - pu ** 2, 0, 1))
    pole_d = np.maximum(np.abs(X - 600.0) - half, np.maximum(30.0 - Y, Y - neck_y))
    paint(edge(pole_d), pole_col)
    ring = np.exp(-(((Y - neck_y - 2.0) / 2.6) ** 2)) * (np.abs(X - 600.0) < half + 4.0) * (Y > neck_y - 1.0)
    paint(np.clip(ring * 0.55, 0, 1), np.full((h, w, 3), 0.07, np.float32))  # contacto oscuro donde la columna toca la base

    # ---- barra superior ----
    bu = np.clip((Y - 44.0) / 16.0, -1, 1)
    bnz = np.sqrt(np.clip(1 - bu * bu, 0, 1))
    b_e = -2 * bnz * bu
    b_az = np.arctan2(0.0 * bu, 2 * bnz ** 2 - 1)
    bl = _env(b_e, b_az + 0.9 * np.sin((X - 600) / 380.0))
    bl = bl * (0.96 + 0.06 * np.cos((X - 600) / 520.0))
    bar_col = _chrome(bl) + (grain + stripes)[..., None]
    bax = np.abs(X - 600.0)
    bar_d = np.where(bax > 530, np.hypot(bax - 530, np.abs(Y - 44.0)) - 16.0, np.abs(Y - 44.0) - 16.0)
    paint(edge(bar_d), bar_col)

    # ---- cabezal con tornillos ----
    cu_ = np.clip((Y - 76.0) / 21.0, -1, 1)
    cnz = np.sqrt(np.clip(1 - cu_ * cu_, 0, 1))
    c_l = _env(-2 * cnz * cu_, np.arctan2(0.0 * cu_, 2 * cnz ** 2 - 1) + 0.6 * np.sin((X - 600) / 70.0))
    collar_col = _chrome(c_l * 0.98) + (grain + stripes)[..., None]
    cax = np.abs(X - 600.0)
    collar_d = np.where(cax > 44, np.hypot(cax - 44, np.abs(Y - 76.0)) - 21.0, np.abs(Y - 76.0) - 21.0)
    paint(edge(collar_d), collar_col)
    for sx in (572.0, 600.0, 628.0):
        sr = np.hypot(X - sx, Y - 76.0)
        sc = np.clip(0.9 - (sr - 6.2) * S, 0, 1)
        shade_ = 0.55 + 0.45 * np.clip(1 - np.hypot(X - sx + 2, Y - 76.0 + 2) / 7.5, 0, 1)
        slot = np.exp(-((((X - sx) * 0.7071 + (Y - 76.0) * 0.7071) / 0.9) ** 2)) * (sr < 5.2)
        col = _chrome(shade_ * (1 - 0.85 * slot))
        paint(sc, col)

    # ---- sombra de contacto y ambiente ----
    sh = np.clip(blur(np.roll(alpha, 16 * S, axis=0), 13 * S), 0, 1) * 0.55
    sh2 = np.clip(blur(np.roll(alpha, 4 * S, axis=0), 5 * S), 0, 1) * 0.35
    out_alpha = alpha + (1 - alpha) * np.maximum(sh, sh2)
    safe = np.where(out_alpha[..., None] > 1e-4, out_alpha[..., None], 1)
    final = rgb * alpha[..., None] / safe
    img = to_image(final, out_alpha)
    img = img.resize((W, H), Image.LANCZOS)
    img.save(OUT / "zegar.webp", quality=90, method=6)


SUPPLEMENTAL = "/System/Library/Fonts/Supplemental/"
SEAL_FONTS = {  # (archivo, índice dentro de la colección); la fecha del sello necesita trazos robustos
    "bodoni": (SUPPLEMENTAL + "Bodoni 72.ttc", 2),
    "dejavu": ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 0),
}


def _font(name, size):
    from PIL import ImageFont
    for key in (name, "bodoni", "dejavu"):
        path, index = SEAL_FONTS[key]
        if Path(path).exists():
            return ImageFont.truetype(path, size, index=index)
    return ImageFont.load_default()


def _stamp_text(s, face, text, size, stroke, track, cx, cy, arc_radius=None, S=4):
    """Máscara 0..1 de un texto. Recto: centrado por su tinta en (cx, cy). En arco: se curva por la parte
    inferior de una circunferencia de radio arc_radius centrada en (cx, cy), con las cabezas hacia el centro."""
    font = _font(face, int(size * S))
    sw = int(round(stroke * S))
    widths = [font.getlength(ch) for ch in text]
    total = sum(widths) + track * S * (len(text) - 1)
    canvas = Image.new("L", (s * S, s * S), 0)
    if arc_radius is None:
        draw = ImageDraw.Draw(canvas)
        x = cx * S - total / 2
        for ch, w in zip(text, widths):
            draw.text((x, cy * S), ch, font=font, fill=255, anchor="ls", stroke_width=sw, stroke_fill=255)
            x += w + track * S
        ink = np.asarray(canvas, np.float32)
        ys, xs = np.nonzero(ink > 127)
        # centra por la tinta real (no por la caja tipográfica): desplazamiento entero en el lienzo ampliado
        dx = int(round(cx * S - (xs.min() + xs.max()) / 2))
        dy = int(round(cy * S - (ys.min() + ys.max()) / 2))
        canvas = Image.fromarray(np.roll(np.roll(ink, dy, axis=0), dx, axis=1).astype(np.uint8))
    else:
        R = arc_radius * S
        pos = -total / 2
        for ch, w in zip(text, widths):
            pad = int(size * S * 0.4)
            tw, th = int(2 * pad + w), int(size * S * 2.4)
            tile = Image.new("L", (tw, th), 0)
            ImageDraw.Draw(tile).text((pad, th / 2), ch, font=font, fill=255, anchor="ls", stroke_width=sw, stroke_fill=255)
            phi = (pos + w / 2) / R
            tile = tile.rotate(float(np.degrees(phi)), resample=Image.BICUBIC, center=(tw / 2, th / 2))
            px, py = cx * S + R * np.sin(phi), cy * S + R * np.cos(phi)
            canvas.paste(tile, (int(round(px - tw / 2)), int(round(py - th / 2))), tile)
            pos += w + track * S
    return np.asarray(canvas.resize((s, s), Image.LANCZOS), np.float32) / 255


def make_seal(s=360, day=("bodoni", 104, 1.0), date=("bodoni", 35, 0.6), lift=14, base_r=91.0, out="pieczec-data.webp"):
    """Sello de cera con la fecha estampada en lámina plateada (como los sellos de botella de whisky).
    El «20» va algo por encima del centro del disco (lift, en px de 360) para compensar el peso de la fecha, que sigue el aro por abajo."""
    y, x = np.mgrid[0:s, 0:s].astype(np.float32)
    cx, cy = s / 2, s / 2 - 6
    r = np.hypot(x - cx, y - cy)
    theta = np.arctan2(y - cy, x - cx)
    rng = np.random.default_rng(111)
    wobble = sum(rng.uniform(0.008, 0.026) * np.cos(k * theta + rng.uniform(0, 6.28)) for k in range(2, 9))
    R = s * 0.43 * (1 + wobble)
    mask = np.clip(R + 0.5 - r, 0, 1)
    inside = R - r
    height = smoothstep(0, 30, inside) * 10 + 1.0 * blur(rng.standard_normal((s, s)).astype(np.float32), 5, 5)
    ring = np.exp(-(((r - s * 0.338) / 6) ** 2)) * 5
    inner = smoothstep(s * 0.322, s * 0.292, r) * -3.5
    height += ring + inner

    day_face, day_size, day_stroke = day
    date_face, date_size, date_stroke = date
    day_mask = _stamp_text(s, day_face, "20", day_size, day_stroke, 2, cx, cy - lift)
    cap = date_size * 0.69
    date_mask = _stamp_text(s, date_face, "05 \u00b7 2028", date_size, date_stroke, 3.2, cx, cy, arc_radius=base_r)
    depth = np.clip(1 - (base_r - r) / cap, 0, 1)  # 0 en la cabeza de la letra, 1 en la base (el brillo sigue la curva)
    digits = np.maximum(day_mask, date_mask)
    glyph = np.clip(digits * 1.2, 0, 1)
    reach = float(r[digits > 0.3].max())
    height += blur(digits, 1.0) * 4.6

    disc = smoothstep(s * 0.31, s * 0.27, r)
    wax = shade(height, np.array((0.46, 0.09, 0.14), np.float32)[None, None, :] * (1 - 0.2 * disc[..., None]), spec=0.55, shin=18, bump=1.0, ao_strength=0.5)
    halo = np.clip(blur(digits, 2.2) * 1.5 - digits, 0, 1)  # sombra de contacto: separa la lámina de la cera
    wax = wax * (1 - 0.6 * halo[..., None])

    def profile(t):  # t = 0 en la parte alta de la cifra y 1 en su base: cielo claro, banda suave de horizonte, reflejo inferior
        return 1.0 - 0.16 * smoothstep(0.08, 0.5, t) - 0.18 * np.exp(-(((t - 0.58) / 0.08) ** 2)) + 0.14 * smoothstep(0.62, 0.82, t) - 0.12 * smoothstep(0.88, 1.0, t)

    day_top = cy - lift - day_size * 0.35
    t_day = np.clip((y - day_top) / (day_size * 0.70), 0, 1)
    prof = np.where(date_mask > day_mask, profile(1 - depth), profile(t_day))
    brush = brushed(s, s, 13, long=22, short=0.6) * 0.02
    gy, gx = np.gradient(blur(height, 0.7))
    n = np.dstack([-gx * 1.1, -gy * 1.1, np.ones_like(height)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    diffuse = np.clip(n @ LIGHT, 0, 1)
    spec = np.clip(n @ HALF, 0, 1) ** 40
    foil_lum = np.clip(prof * (0.86 + 0.26 * diffuse) + 0.4 * spec + brush, 0, 1.05)
    foil = np.clip(foil_lum[..., None] * np.array((0.97, 0.975, 1.0), np.float32)[None, None, :], 0, 1)

    rgb = wax * (1 - glyph[..., None]) + foil * glyph[..., None]
    finish_object(rgb, mask, 2, 12, 10, 0.8).save(OUT / out, quality=92, method=6)
    ys, xs = np.nonzero(day_mask > 0.3)
    return reach, ((xs.min() + xs.max()) / 2 - cx, (ys.min() + ys.max()) / 2 - cy)


if __name__ == "__main__":
    make_plate()
    make_slot()
    make_tray()
    make_lip()
    make_button()
    make_button("przycisk-czarny", albedo_rgb=(0.2, 0.2, 0.21), spec=0.75, shin=38)
    make_tile()
    make_paper()
    make_plaque("przycisk", 600, 190, 285, 70, 26, face=0.72, shadow=(0, 9, 7, 0.65))
    make_plaque("listwa", 1000, 190, 480, 70, 32, face=0.6, shadow=(0, 11, 9, 0.75))
    make_dial()
    make_clock()
    make_seal()
    for f in sorted(OUT.glob("*.webp")):
        print(f.name, f.stat().st_size // 1024, "KB")
