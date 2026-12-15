#!/usr/bin/env python3
"""Audita una composición de motions: encuentra los tramos SIN ningún overlay.

Regla de Dante: **0 espacios vacíos**. Todo momento (salvo el cold open) debe
tener algo en pantalla. Correr SIEMPRE antes del render final.

Uso:
    python3 auditar_huecos.py <Composicion.tsx> [--dur 62.6] [--cold 10.5]

Lee del propio .tsx:
  · `inS={n} outS={n}`            → componentes con ventana (Headline, Stamp, Polaroid…)
  · `{ t: n, dur: n,` …           → INSERTS / PANELS
  · `const DUR = n` y `COLD_END`  → si no los pasas por argumento

Salida: los huecos, marcando ⚠️ los > 0.6s (los < 0.6s son transiciones normales:
el cruce entre un elemento que sale y el siguiente que entra).
"""
from __future__ import annotations
import re
import sys
from pathlib import Path

GAP_OK = 0.6  # por debajo de esto es transición, no hueco


def parse(path: Path) -> tuple[list[tuple[float, float, str]], float, float]:
    src = path.read_text()
    rangos: list[tuple[float, float, str]] = []

    # 1) componentes con ventana: inS={..} outS={..}  (captura el nombre del componente)
    for m in re.finditer(r"<(\w+)[^>]*?inS=\{([\d.]+)\}[^>]*?outS=\{([\d.]+)\}", src, re.S):
        name, a, b = m.group(1), float(m.group(2)), float(m.group(3))
        rangos.append((a, b, name))

    # 2) items de arrays: { t: 12.08, dur: 0.66, src: "modelo", ...
    for m in re.finditer(r"\{\s*t:\s*([\d.]+),\s*dur:\s*([\d.]+),[^}]*?src:\s*\"([^\"]+)\"", src):
        a, d, s = float(m.group(1)), float(m.group(2)), m.group(3)
        rangos.append((a, a + d, s))

    # 3) overlays INLINE que el regex no puede ver (AbsoluteFill con IIFE, etc.):
    #    decláralos en el .tsx con @audit dentro de CUALQUIER comentario:
    #      // @audit 34.61-38.6 WarnFrame     ·     {/* @audit 34.61-38.6 WarnFrame */}
    for m in re.finditer(r"@audit\s+([\d.]+)-([\d.]+)\s*(\S*)", src):
        rangos.append((float(m.group(1)), float(m.group(2)), m.group(3) or "inline"))

    dur = 0.0
    m = re.search(r"const DUR\s*=\s*([\d.]+)", src)
    if m:
        dur = float(m.group(1))
    cold = 0.0
    m = re.search(r"const COLD_END\s*=\s*([\d.]+)", src)
    if m:
        cold = float(m.group(1))
    return rangos, dur, cold


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    path = Path(args[0])
    if not path.exists():
        print(f"no existe: {path}")
        return 2

    rangos, dur, cold = parse(path)

    def opt(flag: str, default: float) -> float:
        for a in sys.argv[1:]:
            if a.startswith(flag + "="):
                return float(a.split("=", 1)[1])
        for i, a in enumerate(sys.argv[1:]):
            if a == flag and i + 2 <= len(sys.argv[1:]):
                return float(sys.argv[1:][i + 1])
        return default

    dur = opt("--dur", dur)
    cold = opt("--cold", cold)
    if dur <= 0:
        print("No pude deducir la duración: pásala con --dur <segundos>")
        return 2

    if not rangos:
        print("⚠️  No encontré ningún overlay. ¿Es el archivo correcto?")
        return 1

    rangos.sort()
    print(f"{path.name}: {len(rangos)} overlays · duración {dur}s · cold open {cold}s\n")

    huecos: list[tuple[float, float]] = []
    cursor = 0.0
    for a, b, _ in rangos:
        if a > cursor + 0.05:
            huecos.append((cursor, a))
        cursor = max(cursor, b)
    if cursor < dur - 0.05:
        huecos.append((cursor, dur))

    malos = 0
    print("=== TRAMOS SIN OVERLAY ===")
    for a, b in huecos:
        d = b - a
        # el hueco que arranca en 0 ES el cold open (va limpio a propósito)
        if a < 0.05:
            tag = f"cold open (intencional: va limpio · COLD_END={cold}s)"
        elif d > GAP_OK:
            tag = "⚠️  HUECO REAL → rellénalo"
            malos += 1
        else:
            tag = "transición ok"
        print(f"  {a:6.2f}-{b:6.2f}  ({d:4.2f}s)  {tag}")

    print()
    if malos:
        print(f"❌ {malos} hueco(s) real(es). Regla de Dante: 0 espacios vacíos.")
        print("   Rellena con: panel de b-roll · captura con scroll · stamps sincronizados")
        print("   a la palabra · o extiende el elemento anterior/adelanta el siguiente.")
        return 1
    print("✅ 0 huecos reales. Listo para el render final.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
