"""Ventana de la deriva con eventos LENTOS y DÉBILES (E5 de docs/revision-general-2026-11.md).
Paso 4 de la revisión (2026-11-26). Documenta el comportamiento ACTUAL.

    python tests/test_deriva.py

ESPERADO QUE CAMBIE CON EL PASO 7 de la revisión (ventana de la deriva). Los checks
marcados "FIJO" no pueden cambiar; los "ACTUAL" se reescriben si el paso 7 se aprueba.

Serie sintética de 60 s a 30 fps, ruido 0.05 px, 5 contracciones en meseta de 1.2 s
(como 491 o los eventos largos de Zelie), cada 10 s:

1. FIJO: eventos fuertes (15 x ruido): la regla mide su duración, elige ventana de 4 s
   (>= 3 x 1.33 s) y cuenta los 5.
2. ACTUAL (E5): eventos débiles (8 x ruido): ninguno llega a 10 x ruido, la duración no
   se mide, la ventana queda en 2 s SIN AVISO (ventana_corta = False), la mediana de 2 s
   "baja con el evento" y el conteo sale 0, NO REPORTABLE. La revisión esperaba solo una
   amplitud recortada: se pierde el conteo entero.
3. ACTUAL: la misma serie con --win-s 4 a mano: 5 eventos, conteo confiable.
"""
from __future__ import annotations
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts"))
import contraction_report as cr  # noqa: E402

ok = True
FPS, RUIDO, DUR = 30.0, 0.05, 1.2
t = np.arange(int(60 * FPS)) / FPS


def check(nombre, cond):
    global ok
    print(f"  {'OK   ' if cond else 'FALLA'} {nombre}")
    ok &= bool(cond)


def serie(veces_ruido):
    a = veces_ruido * RUIDO
    v = np.zeros_like(t)
    for c in np.arange(8, 58, 10.0):
        v += a / (1 + np.exp(-(t - (c - DUR / 2)) / 0.05)) / (1 + np.exp((t - (c + DUR / 2)) / 0.05))
    v += np.random.default_rng(3).normal(0, RUIDO, len(t))
    return pd.DataFrame({"time_s": t, "center_px": 120 + v, "thickness_px": np.full(len(t), 80.0)})


def analizar(df, win_s=None):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return cr.analizar(df, "center_px", None, win_s, None, 1.5)


fuerte = serie(15)
v = cr.ventana_deriva(fuerte["center_px"].to_numpy(), FPS)
r = analizar(fuerte)
check(f"FIJO: 15 x ruido: duración medida {v['duracion_max_s']:.2f} s, ventana {r['win_s_usado']} s, "
      f"{r['n_eventos']} eventos, confiable {r['conteo_reportable']}",
      r["win_s_usado"] >= 3 * DUR and r["n_eventos"] == 5 and r["conteo_reportable"])

debil = serie(8)
v = cr.ventana_deriva(debil["center_px"].to_numpy(), FPS)
r = analizar(debil)
check(f"ACTUAL (E5): 8 x ruido: {v['n_eventos_claros']} eventos claros, ventana {r['win_s_usado']} s, "
      f"aviso de ventana corta {r['ventana_corta']}",
      v["n_eventos_claros"] == 0 and r["win_s_usado"] == 2.0 and not r["ventana_corta"])
check(f"ACTUAL (E5): con la ventana de 2 s salen {r['n_eventos']} eventos, confiable "
      f"{r['conteo_reportable']} (hay 5). Esperado que cambie con el paso 7.",
      r["n_eventos"] == 0 and not r["conteo_reportable"])
r = analizar(debil, win_s=4.0)
check(f"ACTUAL: la misma con --win-s 4: {r['n_eventos']} eventos, confiable {r['conteo_reportable']}",
      r["n_eventos"] == 5 and r["conteo_reportable"])

print("\nTODO OK" if ok else "\nHAY FALLAS")
sys.exit(0 if ok else 1)
