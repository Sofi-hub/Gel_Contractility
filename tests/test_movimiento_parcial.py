"""
tests/test_movimiento_parcial.py  -  aviso "una parte de la zona casi no se movio"
(medicion 14, data/_mediciones_fases/m14_burbuja/). Solo aviso: no cambia ningun numero.

Uso:  python tests/test_movimiento_parcial.py
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts"))

import contraction_report as cr  # noqa: E402
from src.pipeline import COLUMNAS_TERCIOS, corrimiento_por_tercio  # noqa: E402

fallas = []


def chequear(cond, texto):
    print(("  OK  " if cond else "  FALLA ") + texto)
    if not cond:
        fallas.append(texto)


# --- 1. el corrimiento de cada tercio ---
ref_t, ref_b = np.linspace(100, 110, 60), np.linspace(200, 190, 60)
yt, yb = ref_t.copy(), ref_b.copy()
yt[20:40] += 2; yb[20:40] += 2
v = list(corrimiento_por_tercio(yt, yb, ref_t, ref_b).values())
chequear(np.allclose(v, [0, 2, 0]), f"solo el tercio del medio corrido 2 px: {v}")
yt[:18] = np.nan
v = list(corrimiento_por_tercio(yt, yb, ref_t, ref_b).values())
chequear(np.isnan(v[0]) and v[1] == 2, "tercio con 2 columnas medidas: NaN, no se inventa")

# --- 2. serie sintetica: 6 contracciones; en la cuarta solo se mueve el medio ---
rng = np.random.default_rng(1)
t = np.arange(1800) / 30.0
inst = np.array([5, 14, 23, 32, 41, 50], float)
pulso = [3 * np.exp(-0.5 * ((t - x) / 0.1) ** 2) for x in inst]


def serie(signo=1, quieto=3):
    T = np.zeros((len(t), 3))
    for j, p in enumerate(pulso):
        for c in range(3):
            T[:, c] += p * (0.0 if j == quieto and c != 1 else 1.0)
    T = signo * T + rng.normal(0, 0.05, T.shape)
    d = pd.DataFrame({"time_s": t, "center_px": 300 + signo * sum(pulso) + rng.normal(0, 0.05, len(t)),
                      "thickness_px": 200 + rng.normal(0, 0.05, len(t))})
    for c, nom in enumerate(COLUMNAS_TERCIOS):
        d[nom] = T[:, c]
    return d


def analizar(d):
    return cr.analizar(d, "center_px", None, None, None, 1.5, separar=False)


def consola(a):
    s = io.StringIO()
    with contextlib.redirect_stdout(s):
        cr.imprimir("x", a)
    return s.getvalue()


for signo in (1, -1):
    a = analizar(serie(signo))
    chequear(a["n_eventos"] == 6 and a["_movimiento_parcial"].tolist() == [False] * 3 + [True] + [False] * 2,
             f"signo {signo:+d}: 6 eventos y solo el cuarto marcado")
chequear("una parte de la zona casi no se movio (32.0" in consola(a), "el aviso sale en consola, con el instante")
d = serie(quieto=None)
a = analizar(d)
chequear(a["eventos_movimiento_parcial"] == 0 and "casi no se movio" not in consola(a),
         "todo parejo: sin aviso")

# --- 3. no cambia numeros, y una serie vieja (sin las columnas) se analiza igual ---
b = analizar(d.drop(columns=list(COLUMNAS_TERCIOS)))
chequear(b["tercios_evaluados"] is False and b["eventos_movimiento_parcial"] is None,
         "serie sin las columnas: no evaluado (no dice 0)")
chequear(np.array_equal(a["_r"], b["_r"], equal_nan=True) and np.array_equal(a["tiempos_s"], b["tiempos_s"])
         and a["k_usado"] == b["k_usado"], "con y sin las columnas: misma senal, instantes y umbral")

# --- 4. tercio sin medida en el pico ---
i = int(np.argmin(np.abs(t - 14)))
d.loc[i - 3:i + 3, COLUMNAS_TERCIOS[0]] = np.nan
a = analizar(d)
chequear(np.isnan(a["_reparto_tercios"][1]) and a["eventos_tercios_sin_medir"] == 1
         and not a["_movimiento_parcial"][1], "tercio sin medida en el pico: 'sin medir', no marcado")

print("\nTODO OK" if not fallas else f"\n{len(fallas)} FALLA(S)")
sys.exit(1 if fallas else 0)
