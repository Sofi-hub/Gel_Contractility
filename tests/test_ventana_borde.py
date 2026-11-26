"""Decisión automática de la ventana del borde, +-15 -> +-30 (main.py, B1). Paso 4 de
docs/revision-general-2026-11.md (2026-11-26). Documenta el comportamiento ACTUAL.

    python tests/test_ventana_borde.py

Tres videos sintéticos chicos, por main.py de verdad (como la ventana):
1. Gel quieto con un pulso de 3 px: se queda en +-15.
2. Gel que se corre 22 px en la mitad del video (el borde sale de +-15): pasa a +-30
   y mide el corrimiento.
3. E4 ACTUAL: gel quieto (borde siempre dentro de +-15) con 3 fotogramas "tapados" en
   el 60 % de las columnas (burbuja): esos fotogramas salen dudosos y, como son > 1 %,
   pasa a +-30 igual, y se queda con +-30 SIN comparar. Esperado que cambie con el
   paso 6 de la revisión (E4).
"""
from __future__ import annotations
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ok = True
FPS, N = 30, 90


def check(nombre, cond):
    global ok
    print(f"  {'OK   ' if cond else 'FALLA'} {nombre}")
    ok &= bool(cond)


def gel(desp, k, h=240, w=360):
    y = np.arange(h)[:, None] - desp
    franja = 1 / (1 + np.exp(-(y - 80) / 1.5)) - 1 / (1 + np.exp(-(y - 160) / 1.5))
    rng = np.random.default_rng(k)
    img = 40 + 150 * franja + np.zeros((h, w))
    return np.clip(img + rng.normal(0, 1.5, img.shape), 0, 255).astype(np.uint8)


def grabar(ruta, desps, tapados=()):
    vw = cv2.VideoWriter(str(ruta), cv2.VideoWriter_fourcc(*"FFV1"), FPS, (360, 240), False)
    for k, d in enumerate(desps):
        f = gel(d, k)
        if k in tapados:            # "burbuja": el gel desaparece en el 60 % central
            f[:, 72:288] = np.clip(40 + np.random.default_rng(k).normal(0, 1.5, (240, 216)),
                                   0, 255).astype(np.uint8)
        vw.write(f)
    vw.release()


def correr(ruta, out):
    p = subprocess.run([sys.executable, "main.py", "--video", str(ruta), "--output-dir", str(out),
                        "--base-tiempo", "pts", "--procesos", "1"],
                       cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode:
        print(p.stdout[-1500:], p.stderr[-1500:])
        return None, None, p.stdout
    serie = next(Path(out).glob("serie_temporal_*.xlsx"))
    hojas = pd.read_excel(serie, sheet_name=None)
    res = dict(zip(hojas["resumen"]["Métrica"], hojas["resumen"]["Valor"]))
    return res, hojas["diagnostics"], p.stdout


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    t = np.arange(N) / FPS

    # 1. quieto con un pulso de 3 px
    v1 = tmp / "quieto.avi"
    grabar(v1, 3.0 * np.exp(-((t - 1.5) / 0.1) ** 2))
    res, df, txt = correr(v1, tmp / "o1")
    if res is not None:
        check(f"quieto: queda en +-{res['half_window']} ({res['half_window eleccion']})",
              int(res["half_window"]) == 15 and "alcanzo" in str(res["half_window eleccion"]))
        amp = np.nanmax(df["center_px"]) - np.nanmin(df["center_px"])
        check(f"quieto: mide el pulso ({amp:.2f} px, puesto 3)", abs(amp - 3) < 0.3)
    else:
        check("quieto: main.py corre", False)

    # 2. se corre 22 px en la mitad
    v2 = tmp / "corrido.avi"
    grabar(v2, np.where(t < 1.5, 0.0, 22.0))
    res, df, txt = correr(v2, tmp / "o2")
    if res is not None:
        check(f"corrido 22 px: pasa a +-{res['half_window']} ({res['half_window eleccion']})",
              int(res["half_window"]) == 30 and "fallo" in str(res["half_window eleccion"])
              and "+-30" in txt)
        c = df["center_px"].to_numpy(float)
        salto = np.nanmedian(c[t >= 1.5]) - np.nanmedian(c[t < 1.5])
        check(f"corrido 22 px: con +-30 mide el salto ({salto:.2f} px) y todos los fotogramas OK "
              f"({int((df['frame_quality'] == 'OK').sum())} de {N})",
              abs(salto - 22) < 0.3 and (df["frame_quality"] == "OK").all())
    else:
        check("corrido: main.py corre", False)

    # 3. E4 ACTUAL: quieto con 3 fotogramas tapados (3.3 % > 1 %)
    v3 = tmp / "burbuja.avi"
    grabar(v3, np.zeros(N), tapados=(20, 50, 70))
    res, df, txt = correr(v3, tmp / "o3")
    if res is not None:
        elec = str(res["half_window eleccion"])
        check(f"E4 ACTUAL: borde siempre dentro de +-15; con +-15 los 3 tapados (3.3 % > 1 %) "
              f"salen sin borde o dudosos: {elec}", "3.3% sin borde o dudosos" in elec)
        check(f"E4 ACTUAL: pasa a +-{res['half_window']} igual y se queda sin comparar "
              f"({res['half_window eleccion']}). Esperado que cambie con el paso 6 (E4).",
              int(res["half_window"]) == 30)
    else:
        check("burbuja: main.py corre", False)

print("\nTODO OK" if ok else "\nHAY FALLAS")
sys.exit(0 if ok else 1)
