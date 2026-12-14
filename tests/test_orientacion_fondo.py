"""Orientación con FONDO CLARO (el caso que falla en Zelie). Paso 4 de
docs/revision-general-2026-11.md (2026-11-26). Regla de giro desde el paso 5
(2026-12-13, alternativa (a)): src/io_utils.elegir_rotacion gira solo si el cociente es
< 0.4; en la duda (0.4-2) no gira y avisa.

    python tests/test_orientacion_fondo.py

Los checks "FIJO" (gel claro sobre fondo oscuro, el caso validado) no cambiaron con el
paso 5; los "PASO 5" son los que antes giraban por error.

1. FIJO: gel claro horizontal sobre fondo oscuro, con o sin viñeta: no se gira.
2. PASO 5: gel oscuro horizontal sobre fondo claro, sin viñeta: no se gira.
3. PASO 5: el mismo con una viñeta a lo largo de x (iluminación que cae hacia los
   costados, como en Zelie): el cociente cae a ~0.94; antes giraba 90 (mal), ahora
   no gira y avisa "dudosa".
4. PASO 5: Zelie Video_010 real (si está el video): no gira y avisa "dudosa".
"""
from __future__ import annotations
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from src import io_utils  # noqa: E402

ok = True


def check(nombre, cond):
    global ok
    print(f"  {'OK   ' if cond else 'FALLA'} {nombre}")
    ok &= bool(cond)


h, w = 240, 360
y = np.arange(h)[:, None]
x = np.arange(w)[None, :]
franja = 1 / (1 + np.exp(-(y - 80) / 1.5)) - 1 / (1 + np.exp(-(y - 160) / 1.5))
vineta = 0.55 + 0.45 * np.sin(np.pi * x / w)

for nombre, img, rot_esp, tipo in [
        ("gel claro sobre fondo oscuro", 40 + 150 * franja + 0 * x, 0, "FIJO"),
        ("gel claro sobre fondo oscuro, con viñeta", (40 + 150 * franja) * vineta, 0, "FIJO"),
        ("gel oscuro sobre fondo claro", 200 - 80 * franja + 0 * x, 0, "PASO 5"),
        ("gel oscuro sobre fondo claro, con viñeta", (200 - 80 * franja) * vineta, 0, "PASO 5")]:
    rot, c, dudosa = io_utils.elegir_rotacion(np.clip(img, 0, 255).astype(np.uint8))
    check(f"{tipo}: {nombre}: cociente {min(c, 999):.2f}, gira {rot}"
          f"{', dudosa' if dudosa else ''}", rot == rot_esp
          and (dudosa if "viñeta" in nombre and tipo == "PASO 5" else True))

video = RAIZ / "data/raw_videos/Zelie-20261111T184700Z-1-001/Zelie/Video_010.mp4"
if video.exists():
    _, mp = io_utils.read_pts_and_max_projection(str(video), stride=5)
    rot, c, dudosa = io_utils.elegir_rotacion(mp)
    check(f"PASO 5: Zelie Video_010 (gel horizontal, fondo claro): cociente {c:.2f}, gira {rot}, "
          f"dudosa {dudosa} (antes giraba 90)", rot == 0 and dudosa)
else:
    print("  (sin el video de Zelie 010: se omite el caso real)")

print("\nTODO OK" if ok else "\nHAY FALLAS")
sys.exit(0 if ok else 1)
