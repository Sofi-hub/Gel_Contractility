"""Pasa el principio de un video por el Motor de en_vivo.py y lo compara con el resultado oficial.

    python data/_mediciones_fases/en_vivo/correr.py <carpeta de processed_data> <video> [segundos]
Solo mide: no escribe nada en processed_data."""
import sys, glob, time
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))
import cv2, numpy as np, pandas as pd
import en_vivo as V
from src import io_utils
carpeta, video = sys.argv[1:3]
seg = float(sys.argv[3]) if len(sys.argv) > 3 else 30
cv2.setNumThreads(2)
ref = pd.read_excel(glob.glob(str(RAIZ / "data/processed_data" / carpeta / "serie_temporal_*.xlsx"))[0],
                    sheet_name="diagnostics")
V.VENTANA_S = 1e9
m, av, c, tt, lim, res, out = V.Motor(), {}, [], [], [], [], []
orig = V.process_frame
def espia(*a):
    r = orig(*a); lim.append(r["n_bordes_en_limite"] / (2 * len(a[1]))); out.append(r["outlier_frac"]); res.append(np.nanmax([r["residual_top_px"], r["residual_bottom_px"], 0])); return r
V.process_frame = espia
desp = []
mf = V.movimiento_fondo
def espia2(a, b):
    r = mf(a, b); desp.append(r); return r
V.movimiento_fondo = espia2
for i, f in io_utils.frame_generator(str(RAIZ / "data/raw_videos" / video)):
    t = float(ref.time_s.iloc[i])
    if t > seg: break
    e = m.procesar(f, t)
    for a in e.avisos: av[a[:45]] = av.get(a[:45], 0) + 1
if m.fase != "midiendo":
    print(f"{carpeta}: {m.fase} {av}"); raise SystemExit
t, c = np.array(m.serie).T
r = ref.set_index("time_s").center_px.reindex(t).to_numpy(); g = np.nanmedian(ref.thickness_px)
a = 100 * (c - np.nanmedian(c)) / m.grosor; b = 100 * (r - np.nanmedian(r)) / g
k = np.isfinite(a) & np.isfinite(b); amp = lambda v: np.percentile(v[k], 99.5) - np.percentile(v[k], .5)
d = np.array(desp) if desp else np.zeros((1, 2))
print(f"{carpeta}: zona {m.estado(t[-1]).zona} corr {np.corrcoef(a[k], b[k])[0,1]:.3f} amplitud vivo/oficial "
      f"{amp(a)/amp(b):.2f} | descarte p95 {np.percentile(out,95):.2f} residuo p95 {np.percentile(res,95):.2f} | busca +-{m.config.half_window} | "
      f"fondo explicado max con >=1 px {max([e for q, e in d if q >= 1], default=0):.2f}, con >=0.5 px "
      f"{max([e for q, e in d if q >= .5], default=0):.2f} | avisos {av}")
