#!/usr/bin/env node
// Cifra el contenido privado de la fiesta para que solo lo lean los enlaces que llevan la clave.
//
// Uso:  node tools/szyfruj-przyjecie.mjs <fiesta.json> <clave.txt>
//
// - fiesta.json: datos privados (textos ES/PL y fragmentos HTML). Debe guardarse FUERA del repositorio.
// - clave.txt:   clave AES-256 en base64url. Si no existe, se crea. Debe guardarse FUERA del repositorio.
// - Resultado:   assets/przyjecie-szyfrowane.js (solo texto cifrado; este archivo sí se sube a GitHub).

import { createCipheriv, randomBytes } from "node:crypto";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const [dataPath, keyPath] = process.argv.slice(2);
if (!dataPath || !keyPath) {
  console.error("Uso: node tools/szyfruj-przyjecie.mjs <fiesta.json> <clave.txt>");
  process.exit(1);
}

let key;
if (existsSync(keyPath)) {
  key = Buffer.from(readFileSync(keyPath, "utf8").trim(), "base64url");
  if (key.length !== 32) throw new Error("La clave debe tener 32 bytes (43 caracteres en base64url).");
} else {
  key = randomBytes(32);
  writeFileSync(keyPath, `${key.toString("base64url")}\n`, { mode: 0o600 });
  console.log(`Clave nueva creada en ${keyPath}`);
}

const payload = JSON.stringify(JSON.parse(readFileSync(dataPath, "utf8")));
const iv = randomBytes(12);
const cipher = createCipheriv("aes-256-gcm", key, iv);
const encrypted = Buffer.concat([cipher.update(payload, "utf8"), cipher.final(), cipher.getAuthTag()]);

const out = resolve(dirname(fileURLToPath(import.meta.url)), "..", "assets", "przyjecie-szyfrowane.js");
const body = { v: 1, iv: iv.toString("base64url"), data: encrypted.toString("base64url") };
writeFileSync(out, `window.PARTY_ENC=${JSON.stringify(body)};\n`);
console.log(`Contenido cifrado en ${out}`);
