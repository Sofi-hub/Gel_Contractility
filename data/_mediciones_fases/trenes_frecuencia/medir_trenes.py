"""
Medicion (2026-10-30): donde empiezan los trenes de 1 s en los videos de frecuencia
304 ("1_2HZ"), 341 ("5_10HZ") y 491 ("36HZ"). SOLO MIDE: lee los Excel vigentes, no
toca el pipeline ni ningun resultado.

Senal: center_px sin deriva (mediana movil de 2 s, src/estadistica.detrend_median),
eje time_s (PTS). Ruido: MAD del basal 0-10 s.

304 y 341 -- ventana deslizante de 1 s (paso 1 fotograma) desde 10 s:
  fuerza a la frecuencia f = amplitud de la componente a f (proyeccion seno/coseno,
  "lock-in", equivale al plegado de forzada.py con un periodo 1/f dentro de la
  ventana), en px. Control: la misma medida en 40 ventanas de 1 s del basal
  (inicios repartidos en 0-9 s). p = (1 + controles >= real) / 41.
  Candidato de cada tren: la ventana de fuerza maxima; el segundo tren se busca
  sin solaparse con el primero.
491 -- 36 Hz no se resuelve a 30 fps: amplitud media (con signo -1, el del video)
  en ventanas de 1 s contra las mismas 40 ventanas del basal.

Actividad: MAD de la senal sin deriva en ventanas de 1 s; tramos quietos = donde
cae por debajo del 50 % de la mediana del basal (duracion >= 1 s).

Correr: python data/_mediciones_fases/trenes_frecuencia/medir_trenes.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))
from src.estadistica import detrend_median, mad  # noqa: E402

AQUI = Path(__file__).resolve().parent
PD = RAIZ / "data" / "processed_data"
VIDEOS = {
    "304": (PD / "Video_304" / "serie_temporal_Video_304_EXP3_FAPS1_1_2HZ.xlsx", [1.0, 2.0]),
    "341": (PD / "Video_341" / "serie_temporal_Video_341_EXP3_FAPS6_5_10HZ.xlsx", [5.0, 10.0]),
    "491": (PD / "Video_491_EXP5_CTRL1_36HZ" / "serie_temporal_Video_491_EXP5_CTRL1_36HZ.xlsx", [36.0]),
}
BASAL = 10.0
VENT = 1.0
N_CTRL = 40


def leer(f):
    d = pd.read_excel(f, sheet_name="diagnostics")
    t = d["time_s"].to_numpy(float)
    c = d["center_px"].to_numpy(float)
    fps = 1.0 / float(np.median(np.diff(t)))
    return t, detrend_median(c, fps, 2.0), fps


def ventana(t, t0):
    return (t >= t0) & (t < t0 + VENT)


def lockin(t, r, m, f):
    tt, rr = t[m], r[m]
    ok = np.isfinite(rr)
    if ok.sum() < 10:
        return np.nan
    tt, rr = tt[ok], rr[ok] - np.mean(rr[ok])
    a = 2 * np.mean(rr * np.cos(2 * np.pi * f * tt))
    b = 2 * np.mean(rr * np.sin(2 * np.pi * f * tt))
    return float(np.hypot(a, b))


def media_signo(t, r, m, sg=-1.0):
    v = sg * r[m]
    return float(np.nanmean(v)) if np.isfinite(v).sum() >= 10 else np.nan


def actividad(t, r, m):
    return mad(r[m])


def barrer(t, r, medida, desde):
    i0 = np.flatnonzero((t >= desde) & (t <= t[-1] - VENT))
    return t[i0], np.array([medida(t, r, ventana(t, t[i])) for i in i0])


def controles(t, r, medida):
    return np.array([medida(t, r, ventana(t, s)) for s in np.linspace(0, BASAL - VENT, N_CTRL)])


def pval(x, ctrl):
    return (1 + np.sum(ctrl >= x)) / (N_CTRL + 1)


def tramos_quietos(ts, act, umbral, min_s=2.0):
    """Union de las ventanas de 1 s quietas (cada una cubre [inicio, inicio + 1 s]);
    se quedan los tramos de al menos `min_s`."""
    out = []
    for s in ts[act < umbral]:
        if out and s <= out[-1][1]:
            out[-1][1] = s + VENT
        else:
            out.append([s, s + VENT])
    return [(a, b) for a, b in out if b - a >= min_s]


def relacion(tramos, ini, fin):
    """El tramo quieto mas cercano al tren y donde queda."""
    if not tramos:
        return "ninguno"
    txt = []
    a, b = min(tramos, key=lambda q: max(q[0] - fin, ini - q[1], 0))
    for a, b in [(a, b)]:
        if b <= ini:
            pos = f"{ini - b:.1f} s antes"
        elif a >= fin:
            pos = f"{a - fin:.1f} s despues"
        else:
            pos = "se solapa"
        txt.append(f"{a:.1f}-{b:.1f} s ({pos})")
    return "; ".join(txt)


filas, quietos_txt = [], []
for nombre, (f, freqs) in VIDEOS.items():
    t, r, fps = leer(f)
    ruido = mad(r[t < BASAL])
    ts_a, act = barrer(t, r, actividad, 0.0)
    act_basal = float(np.nanmedian(act[ts_a <= BASAL - VENT]))
    quietos = tramos_quietos(ts_a, act, 0.5 * act_basal)
    quietos = [q for q in quietos if q[0] >= BASAL - VENT]  # solo despues del basal
    quietos_txt.append((nombre, act_basal, quietos))

    curvas = []
    if nombre == "491":
        med = lambda tt, rr, m: media_signo(tt, rr, m)
        ts, fz = barrer(t, r, med, BASAL)
        ctrl = controles(t, r, med)
        curvas.append(("media (signo -1)", ts, fz, ctrl))
        usados = []
        for k in range(2):
            fz2 = fz.copy()
            for u in usados:
                fz2[np.abs(ts - u) < VENT + 1.0] = -np.inf
            i = int(np.nanargmax(fz2))
            usados.append(ts[i])
            filas.append(dict(video=nombre, tren=k + 1, frecuencia="36 Hz (media)",
                              inicio_s=round(ts[i], 2), p=round(pval(fz[i], ctrl), 3),
                              amplitud_px=round(fz[i], 3), x_ruido=round(fz[i] / ruido, 1),
                              ctrl_max_px=round(np.nanmax(ctrl), 3),
                              tramo_quieto=relacion(quietos, ts[i], ts[i] + VENT)))
    else:
        tomados = []
        for k, fr in enumerate(freqs):
            med = (lambda fr_: (lambda tt, rr, m: lockin(tt, rr, m, fr_)))(fr)
            ts, fz = barrer(t, r, med, BASAL)
            ctrl = controles(t, r, med)
            curvas.append((f"{fr:g} Hz", ts, fz, ctrl))
            fz2 = fz.copy()
            for u in tomados:
                fz2[np.abs(ts - u) < VENT] = -np.inf
            i = int(np.nanargmax(fz2))
            tomados.append(ts[i])
            filas.append(dict(video=nombre, tren=k + 1, frecuencia=f"{fr:g} Hz",
                              inicio_s=round(ts[i], 2), p=round(pval(fz[i], ctrl), 3),
                              amplitud_px=round(fz[i], 3), x_ruido=round(fz[i] / ruido, 1),
                              ctrl_max_px=round(np.nanmax(ctrl), 3),
                              tramo_quieto=relacion(quietos, ts[i], ts[i] + VENT)))

    # figura
    fig, ax = plt.subplots(3, 1, figsize=(12, 9), sharex=True)
    ax[0].plot(t, r, lw=0.6, color="k")
    ax[0].set_ylabel("center_px sin deriva")
    ax[0].axvspan(0, BASAL, color="0.9", label="basal")
    colores = ["tab:blue", "tab:orange"]
    for j, fl in enumerate(x for x in filas if x["video"] == nombre):
        ax[0].axvspan(fl["inicio_s"], fl["inicio_s"] + VENT, color=colores[j], alpha=0.35,
                      label=f"tren {fl['tren']} {fl['frecuencia']} (p={fl['p']})")
    for a, b in quietos:
        ax[0].axvspan(a, b, color="tab:green", alpha=0.15)
    ax[0].legend(fontsize=8, loc="upper right")
    ax[0].set_title(f"Video_{nombre}: trenes candidatos (sombreado) y tramos quietos (verde)")
    for j, (lab, ts, fz, ctrl) in enumerate(curvas):
        ax[1].plot(ts, fz, lw=0.8, color=colores[j], label=lab)
        ax[1].axhline(np.nanmax(ctrl), color=colores[j], ls="--", lw=0.7)
    ax[1].set_ylabel("fuerza en 1 s (px)\n-- = max de 40 controles basales")
    ax[1].legend(fontsize=8)
    ax[2].plot(ts_a, act, lw=0.8, color="tab:green")
    ax[2].axhline(0.5 * act_basal, color="tab:green", ls="--", lw=0.7, label="50 % del basal")
    ax[2].axhline(act_basal, color="0.5", ls=":", lw=0.7, label="basal")
    ax[2].set_ylabel("actividad (MAD 1 s, px)")
    ax[2].set_xlabel("tiempo (s, PTS; ventana graficada en su inicio)")
    ax[2].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(AQUI / f"trenes_{nombre}.png", dpi=110)
    plt.close(fig)
    print(f"Video_{nombre}: fps {fps:.2f}, ruido basal {ruido:.4f} px, actividad basal {act_basal:.4f} px")

tabla = pd.DataFrame(filas)
tabla.to_csv(AQUI / "tabla_trenes.csv", index=False)
pd.set_option("display.width", 250, "display.max_colwidth", 120)
print(tabla.to_string(index=False))
for nombre, ab, q in quietos_txt:
    print(f"Video_{nombre} tramos quietos (<50 % de {ab:.4f} px):",
          ", ".join(f"{a:.1f}-{b:.1f} s ({b - a:.1f} s)" for a, b in q) or "ninguno")
