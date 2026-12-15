"""Medicion 2 (pendientes, 2026-12-15): gel quieto aproximado. Inventa contracciones?

Se corta la serie center_px REAL en tramos donde el gel no se contrae (segun lo ya medido) y se corre la
deteccion ENTERA sobre cada tramo como si fuera un video:
  - 341 de 14 a 32 s: actividad al 8 % del basal despues del tren de 5 Hz (trenes_respuesta/).
  - 491 antes, entre y despues de los dos trenes de 36 Hz (inicios 12.48 y 33.46 s; respuesta ~1.5 s).
Dos lecturas por tramo:
  (a) automatica: lo que informaria el programa (conteo, reportable o no, k);
  (b) con el k y el ruido del video completo: cuantos candidatos pasan el umbral que se uso de verdad.
No toca src/ ni scripts/.
Uso: python data/_mediciones_fases/m02_gel_quieto/correr.py
"""
import sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]
for p in (RAIZ, RAIZ / "scripts", RAIZ / "tests"): sys.path.insert(0, str(p))
import referencia as ref, contraction_report as cr
from src.output_paths import buscar_serie
warnings.filterwarnings("ignore")

TRAMOS = {
    "Video_341": [(14.0, 32.0)],
    "Video_491_EXP5_CTRL1_36HZ": [(0.5, 12.3), (15.5, 33.3), (36.5, None)],
}

filas = []
for nombre, tramos in TRAMOS.items():
    df = pd.read_excel(buscar_serie(ref.PROCESADOS / nombre), sheet_name=0)
    t = df["time_s"].to_numpy(float)
    full = cr.analizar(df, "center_px", None, None, None, 1.5, separar=False)
    k_full, m_full, signo = full["k_usado"], full["ruido_canal_px"], full["signo"]
    fps = full["fps"]
    for a, b in tramos:
        b = t[-1] - 0.5 if b is None else b
        sel = (t >= a) & (t <= b)
        seg = df[sel].reset_index(drop=True)
        r = cr.analizar(seg, "center_px", None, None, None, 1.5, separar=False)
        # (b) umbral del video completo, sobre la serie del tramo sin deriva (misma ventana que el video)
        v = signo * seg["center_px"].to_numpy(float)
        res = cr.detrend_median(v, fps, full["win_s_usado"])
        picos_b = cr.detectar(res, k_full * m_full, fps)
        picos_inv = cr.detectar(-res, k_full * m_full, fps)
        maxi = np.nanmax(res) / m_full
        filas.append({"video": nombre, "desde_s": a, "hasta_s": round(b, 2), "dur_s": round(b - a, 1),
                      "auto_eventos": r["n_eventos"], "auto_reportable": r["conteo_reportable"],
                      "auto_k": round(r["k_usado"], 2), "auto_ruido_px": round(r["ruido_canal_px"], 4),
                      "auto_motivo": r["meseta_motivo"], "auto_signo": r["signo"],
                      "k_video": round(k_full, 2), "umbral_video_px": round(k_full * m_full, 3),
                      "pasan_umbral_video": len(picos_b), "invertida_pasan": len(picos_inv),
                      "max_sobre_ruido_video": round(maxi, 1)})
        print(filas[-1], flush=True)
pd.DataFrame(filas).to_csv(AQUI / "tabla.csv", index=False)
print("FIN")
