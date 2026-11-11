"""Diagnostico independiente del pipeline (NO entra al codigo): ¿se mueve la
franja en los videos de Zelie? El gel de Zelie es MAS OSCURO que el fondo, asi
que por fotograma se toma el perfil vertical promedio de las columnas 700-1200
(zona plana del gel) y el CENTROIDE de la "oscuridad" (fondo - perfil, >0) en una
ventana fija alrededor de la franja (ubicada en el fotograma 0). Es una medida por
intensidad, como motion_check: dice si hay movimiento, no lo mide con precision.

Ruido = MAD de la diferencia entre fotogramas / sqrt(2) (px). Candidatos =
excursiones de la serie sin deriva (mediana movil 3 s) > 6 x ruido, hacia cada
lado (el lado contrario es el control). Guarda centroide.csv y centroide_<v>.png.

    python data/_mediciones_fases/zelie_17/centroide.py
"""
import sys
from pathlib import Path

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.ndimage import median_filter
from scipy.signal import find_peaks

RAIZ = Path(__file__).resolve().parents[3]
AQUI = Path(__file__).parent
X0, X1 = 700, 1200
videos = sorted((RAIZ / "data/raw_videos").glob("Zelie*/Zelie/*.mp4"))


def perfil(f):
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)[:, X0:X1].astype(float)
    return g.mean(axis=1)


filas = []
(AQUI / "centroide").mkdir(exist_ok=True)
for v in videos:
    cap = cv2.VideoCapture(str(v))
    ok, f = cap.read()
    p0 = perfil(f)
    fondo = np.median(p0[50:-50])  # la mayor parte de la imagen es fondo
    osc = np.where(p0[50:-50] < fondo - 8)[0] + 50
    # el tramo oscuro contiguo mas largo = la franja
    cortes = np.split(osc, np.where(np.diff(osc) > 3)[0] + 1)
    franja = max(cortes, key=len)
    a, b = int(franja[0]) - 40, int(franja[-1]) + 40
    grosor = int(franja[-1] - franja[0])
    ys = np.arange(a, b)
    cs, ts = [], []
    while ok:
        pr = perfil(f)[a:b]
        w = np.clip(fondo - pr, 0, None)
        cs.append(float((w * ys).sum() / max(w.sum(), 1e-9)))
        ts.append(cap.get(cv2.CAP_PROP_POS_MSEC) / 1000)
        ok, f = cap.read()
    cap.release()
    c, t = np.array(cs), np.array(ts)
    dt = np.median(np.diff(t))
    ruido = float(np.median(np.abs(np.diff(c) - np.median(np.diff(c)))) * 1.4826 / np.sqrt(2))
    det = c - median_filter(c, size=max(3, int(round(3 / dt)) | 1), mode="nearest")
    k = 6 * max(ruido, 1e-6)
    up, _ = find_peaks(det, height=k, prominence=k)
    dn, _ = find_peaks(-det, height=k, prominence=k)
    amp_up = float(np.median(det[up])) if len(up) else np.nan
    amp_dn = float(-np.median(det[dn])) if len(dn) else np.nan
    filas.append({"video": v.stem, "filas_franja": f"{franja[0]}-{franja[-1]}", "grosor_px": grosor,
                  "contraste_gris": round(fondo - np.median(p0[franja]), 1),
                  "ruido_px": round(ruido, 3), "ruido_pct_grosor": round(100 * ruido / grosor, 3),
                  "recorrido_px": round(float(np.ptp(det)), 2),
                  "picos_abajo": len(up), "picos_arriba": len(dn),
                  "amp_abajo_px": round(amp_up, 2), "amp_arriba_px": round(amp_dn, 2)})
    print(filas[-1], flush=True)
    fig, ax = plt.subplots(figsize=(12, 3))
    ax.plot(t, det, lw=0.7)
    ax.plot(t[up], det[up], "rv"); ax.plot(t[dn], det[dn], "g^")
    ax.axhline(k, ls=":", c="r"); ax.axhline(-k, ls=":", c="g")
    ax.set_title(f"Zelie {v.stem}: centroide de la franja oscura, sin deriva (6 x ruido punteado)")
    ax.set_xlabel("t (s)"); ax.set_ylabel("px")
    fig.tight_layout()
    ruta = AQUI / "centroide" / f"centroide_{v.stem}.png"
    fig.savefig(str(ruta), dpi=80)
    plt.close(fig)
pd.DataFrame(filas).to_csv(AQUI / "centroide.csv", index=False)
print(pd.DataFrame(filas).to_string())
