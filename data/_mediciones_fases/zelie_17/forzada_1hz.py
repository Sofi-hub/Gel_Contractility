"""MEDICION (no cambia el programa): ¿sirve la RESPUESTA FORZADA que ya existe
(src/forzada.py) para los videos de Zelie que laten ~1 vez por segundo sin parar?

Serie = corrimiento por textura con la franja fijada a mano (como en
textura_franja_fija.py, variante como_esta). Sobre esa serie:
  1. Frecuencia dominante (pico del espectro de la serie sin deriva, 0.3-5 Hz), desde
     DESDE s. NO se sabe si Zelie estimulo a 1 Hz: se mide la frecuencia, no se supone.
  2. src.forzada.respuesta_forzada con periodo nominal 1 s, tal cual (+-2 %).
  3. Lo mismo con el periodo medido en 1 (por si el latido no esta a +-2 % de 1 s).
  4. Medida simple aparte: amplitud por ciclo = maximo - mediana de cada ciclo del
     periodo medido (mediana e IQR de los ciclos).
Controles: 001 (sin contraccion visible) y 005, 014 (contracciones cada ~11 s, no a 1 Hz).

    python data/_mediciones_fases/zelie_17/forzada_1hz.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
AQUI = Path(__file__).parent
sys.path.insert(0, str(RAIZ))
from src import forzada, io_utils, textura  # noqa: E402
from src.estadistica import detrend_median  # noqa: E402

sys.path.insert(0, str(AQUI))
FILAS = {r.video: tuple(int(x) for x in r.filas_franja.split("-"))
         for r in pd.read_csv(AQUI / "centroide.csv").itertuples()}
# desde cuando late cada uno (a ojo, centroide/montaje_*.png); controles: todo el video
DESDE = {"004": 14, "006": 13, "009": 0, "013": 12, "015": 14, "001": 0, "005": 0, "014": 0}
CACHE = AQUI / "forzada_1hz_series.npz"
cache = dict(np.load(CACHE)) if CACHE.exists() else {}


def franja_fija(a, b):
    import cv2

    def f(ref, x0, x1):
        p = ref[:, x0:x1].mean(axis=1).astype(np.float64)
        p = cv2.GaussianBlur(p.reshape(-1, 1), (1, 0), sigmaX=0, sigmaY=max(2.0, len(p) / 200)).ravel()
        m = int(round(textura.MARGEN * (b - a)))
        return max(0, a - m), min(len(p), b + m), float(b - a), p
    return f


def frecuencia_dominante(t, r):
    dt = float(np.median(np.diff(t)))
    tu = np.arange(t[0], t[-1], dt)
    x = np.interp(tu, t, r)
    x = (x - x.mean()) * np.hanning(len(x))
    n = 16 * len(x)
    P = np.abs(np.fft.rfft(x, n)) ** 2
    f = np.fft.rfftfreq(n, dt)
    m = (f >= 0.3) & (f <= 5)
    return float(f[m][np.argmax(P[m])]), float(P[m].max() / np.median(P[m]))


filas = []
for num, desde in DESDE.items():
    stem = f"Video_{num}"
    if stem + "_t" not in cache:
        video = next((RAIZ / "data/raw_videos").glob(f"Zelie*/Zelie/{stem}.mp4"))
        textura.franja = franja_fija(*FILAS[stem])
        m = textura.medir(video, 0)
        t = io_utils.read_pts_seconds(video)[:len(m["dy"])]
        cache[stem + "_t"], cache[stem + "_dy"] = t, m["dy"][:len(t)]
        np.savez(CACHE, **cache)
    t, dy = cache[stem + "_t"], cache[stem + "_dy"]
    grosor = float(FILAS[stem][1] - FILAS[stem][0])
    fps = 1 / float(np.median(np.diff(t)))
    r = detrend_median(dy, fps, 2.0)
    s = t >= desde
    f0, pico = frecuencia_dominante(t[s], r[s])
    ruido = 1.4826 * float(np.median(np.abs(np.diff(dy) - np.median(np.diff(dy))))) / np.sqrt(2)
    # forzada tal cual (usa t >= 8 s por dentro); se le pasa el tramo desde `desde`, con t desde 0
    tt, cc = t[s] - t[s][0], dy[s]
    a = forzada.respuesta_forzada(tt, cc, grosor, 1.0, buscar=True)
    b = forzada.respuesta_forzada(tt, cc, grosor, 1.0 / f0, buscar=True)
    # medida simple: por ciclo del periodo medido, maximo - mediana, en el sentido de la forzada
    sg = 1.0 if b["forzada_sentido"] == "abajo" else -1.0
    T = 1.0 / f0
    ciclo = np.floor((t[s] - t[s][0]) / T).astype(int)
    amp = np.array([np.max(sg * r[s][ciclo == c]) - np.median(sg * r[s][ciclo == c])
                    for c in np.unique(ciclo)[:-1] if (ciclo == c).sum() >= 10])
    q1, q2, q3 = np.percentile(amp, [25, 50, 75])
    filas.append({
        "video": num, "desde_s": desde, "ruido_px": round(ruido, 3),
        "frec_dominante_Hz": round(f0, 3), "pico_espectro_sobre_mediana": round(pico),
        "forz1Hz_p": round(a["forzada_p"], 3), "forz1Hz_T_s": round(a["forzada_periodo_s"], 3),
        "forz1Hz_amp_px": round(a["forzada_amplitud_px"], 2),
        "forz1Hz_responden": f'{a["forzada_n_responden"]}/{a["forzada_n_pulsos"]}',
        "forzTmed_p": round(b["forzada_p"], 3), "forzTmed_T_s": round(b["forzada_periodo_s"], 3),
        "forzTmed_amp_px": round(b["forzada_amplitud_px"], 2),
        "forzTmed_responden": f'{b["forzada_n_responden"]}/{b["forzada_n_pulsos"]}',
        "ciclos": len(amp), "amp_ciclo_px": round(q2, 2), "amp_ciclo_iqr": f"{q1:.2f}-{q3:.2f}",
        "amp_ciclo_sobre_ruido": round(q2 / ruido, 1),
    })
    print(filas[-1], flush=True)
tabla = pd.DataFrame(filas)
tabla.to_csv(AQUI / "forzada_1hz.csv", index=False)
pd.set_option("display.width", 250)
print(tabla.T.to_string())
