"""Ventana de la deriva con eventos LENTOS y DÉBILES (E5 de docs/revision-general-2026-11.md).
Paso 4 de la revisión (2026-11-26); reescrito con el paso 7 (2026-12-11, escalera de
ventanas, data/_mediciones_fases/deriva_e5/).

    python tests/test_deriva.py

Serie sintética de 60 s a 30 fps, ruido 0.05 px, 5 contracciones en meseta de 1.2 s
(como 491 o los eventos largos de Zelie), cada 10 s:

1. FIJO: eventos fuertes (15 x ruido): la regla mide su duración, elige ventana de 4 s
   (>= 3 x 1.33 s) y cuenta los 5.
2. E5: eventos débiles (8 x ruido): ninguno llega a 10 x ruido y la duración no se mide.
   Antes la ventana quedaba en 2 s sin aviso y el conteo salía 0, NO REPORTABLE. Ahora la
   escalera (2, 3, 4, 6 s) elige la primera ventana con conteo estable: 5, confiable.
3. La misma serie con --win-s 4 a mano: 5 eventos, conteo confiable.
4. Solo ruido: la escalera no encuentra ventana estable -> 2 s, origen "minimo" (aviso),
   y ningún conteo confiable.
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
check(f"E5: 8 x ruido: {v['n_eventos_claros']} eventos claros, ventana {r['win_s_usado']} s "
      f"por {r['ventana_origen']}: {r['n_eventos']} eventos, confiable {r['conteo_reportable']}",
      v["n_eventos_claros"] == 0 and r["ventana_origen"] == "escalera" and r["win_s_usado"] > 2.0
      and r["n_eventos"] == 5 and r["conteo_reportable"])
r = analizar(debil, win_s=4.0)
check(f"la misma con --win-s 4: {r['n_eventos']} eventos, confiable {r['conteo_reportable']}",
      r["n_eventos"] == 5 and r["conteo_reportable"])

solo = serie(0)
r = analizar(solo)
check(f"solo ruido: ventana {r['win_s_usado']} s por {r['ventana_origen']}, {r['n_eventos']} eventos, "
      f"confiable {r['conteo_reportable']}",
      r["ventana_origen"] == "minimo" and r["win_s_usado"] == 2.0
      and not (r["conteo_reportable"] and r["n_eventos"] > 0))

print("\nTODO OK" if ok else "\nHAY FALLAS")
sys.exit(0 if ok else 1)
