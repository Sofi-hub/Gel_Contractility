"""Medicion 6 (pendientes, 2026-12-15): iluminacion simulada sobre fotogramas reales.

Pregunta: un cambio de luz (gradual, parejo o no parejo) o un parpadeo cada 5 fotogramas (como el de 476),
sin movimiento del gel, ?mueve center_px? Mientras no llegue el video de control real.

Igual que la medicion 3 (m03_exactitud_subpixel/): fotogramas REALES en reposo (> 1.5 s de cualquier
contraccion detectada) de los 11 videos por bordes, medidos con src.pipeline.process_frame con la MISMA
configuracion que uso el video (ROI, rotacion, half_window, CLAHE). Se cambia SOLO la luz del fotograma
crudo (gris 0-255, recortado) y se mide center(cambiado) - center(original).

  A. Por fotograma (15 fotogramas por video): ganancia 0.8/0.9/1.1/1.2, suma -20/+20 niveles de gris,
     gradiente vertical +-10 % y +-20 % (de arriba a abajo), gradiente horizontal 20 %, y recompresion
     JPEG calidad 50 (aproxima el artefacto de compresion).
  B. Secuencia: el tramo quieto continuo mas largo (hasta 300 fotogramas = 10 s): parpadeo +5 % y +10 %
     cada 5 fotogramas, y rampa de luz 1.0 -> 1.3 a lo largo del tramo. Se compara con el umbral que de
     verdad uso el video (k x ruido).
No toca src/ ni scripts/: solo los llama.
Uso: python data/_mediciones_fases/m06_iluminacion/correr.py
"""
import sys
import warnings
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
for p in (RAIZ, RAIZ / "scripts", RAIZ / "tests"):
    sys.path.insert(0, str(p))
import referencia as ref                                  # noqa: E402
import contraction_report as cr                           # noqa: E402
from src import io_utils, preprocessing                   # noqa: E402
from src.pipeline import PipelineConfig, process_frame    # noqa: E402
from src.output_paths import buscar_serie                 # noqa: E402

warnings.filterwarnings("ignore")
N_FOT = 15
LEJOS_S = 1.5
N_SEQ = 300


def _clip(x):
    return np.clip(np.rint(x), 0, 255).astype(np.uint8)


def gradiente(img, a, eje):
    h, w = img.shape
    if eje == "v":
        g = 1 + a * (np.arange(h) - h / 2) / (h / 2)
        return _clip(img * g[:, None])
    g = 1 + a * (np.arange(w) - w / 2) / (w / 2)
    return _clip(img * g[None, :])


def jpeg(img, q):
    ok, b = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, q])
    return cv2.imdecode(b, cv2.IMREAD_GRAYSCALE)


CAMBIOS = {
    "ganancia 0.8": lambda f: _clip(f * 0.8),
    "ganancia 0.9": lambda f: _clip(f * 0.9),
    "ganancia 1.1": lambda f: _clip(f * 1.1),
    "ganancia 1.2": lambda f: _clip(f * 1.2),
    "suma -20": lambda f: _clip(f.astype(float) - 20),
    "suma +20": lambda f: _clip(f.astype(float) + 20),
    "gradiente vertical +10 %": lambda f: gradiente(f, 0.10, "v"),
    "gradiente vertical -10 %": lambda f: gradiente(f, -0.10, "v"),
    "gradiente vertical +20 %": lambda f: gradiente(f, 0.20, "v"),
    "gradiente vertical -20 %": lambda f: gradiente(f, -0.20, "v"),
    "gradiente horizontal 20 %": lambda f: gradiente(f, 0.20, "h"),
    "JPEG calidad 50": lambda f: jpeg(f, 50),
}


def gris(f, rot):
    if f.ndim == 3:
        f = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    return io_utils.rotar(f, rot)


def main():
    filas, seq, info = [], [], []
    for nombre, (rel, _args, frec) in ref.VIDEOS.items():
        video = ref.CRUDOS / rel
        res = pd.read_excel(buscar_serie(ref.PROCESADOS / nombre), sheet_name="resumen")
        R = dict(zip(res.iloc[:, 0], res.iloc[:, 1]))
        rot = int(R["rotacion (grados)"])
        cfg = PipelineConfig(half_window=int(R["half_window"]), rotacion=rot)
        _, mp = io_utils.read_pts_and_max_projection(str(video), stride=5)
        mp = io_utils.rotar(mp, rot)
        roi = preprocessing.auto_detect_roi(
            mp, thickness_tolerance=cfg.roi_thickness_tolerance, min_gradient_for_roi=cfg.roi_min_gradient,
            max_thickness_slope=cfg.roi_max_slope, x_start=cfg.roi_x_start, x_end=cfg.roi_x_end,
            n_columns=cfg.n_columns, min_column_spacing_px=cfg.roi_min_column_spacing_px,
            min_columns=cfg.roi_min_columns, max_variacion_pct=cfg.roi_max_variacion_pct)
        n_cols = int(roi.get("roi_quality", {}).get("n_columnas_usadas") or cfg.n_columns)
        xs = np.linspace(roi["x_start"], roi["x_end"] - 1, n_cols).astype(int)

        def centro(f):
            return process_frame(f, xs, roi["top_guess"], roi["bottom_guess"], cfg)["center_px"]

        df = pd.read_excel(buscar_serie(ref.PROCESADOS / nombre), sheet_name=0)
        t = df["time_s"].to_numpy(float)
        a = cr.analizar(df, "center_px", None, None, None, 1.5, frecuencia_estimulo=frec)
        ruido, k = float(a["ruido_canal_px"]), float(a["k_usado"])
        tp = t[np.asarray(a["_picos"], int)]
        quieto = np.isfinite(df["center_px"].to_numpy(float)) & (t > 1) & (t < t[-1] - 1)
        for x in tp:
            quieto &= np.abs(t - x) > LEJOS_S
        frames = df["frame"].to_numpy(int)

        # A. por fotograma
        cand = frames[quieto]
        idxs = cand[np.linspace(0, len(cand) - 1, N_FOT).astype(int)]
        cap = cv2.VideoCapture(str(video))
        for i in idxs:
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(i))
            ok, f = cap.read()
            if not ok:
                continue
            f = gris(f, rot)
            c0 = centro(f)
            for nom, fn in CAMBIOS.items():
                filas.append({"video": nombre, "fotograma": int(i), "cambio": nom,
                              "delta_px": centro(fn(f)) - c0, "ruido_px": ruido, "umbral_px": k * ruido})

        # B. secuencia: tramo quieto continuo mas largo
        best, cur, start = (0, 0), 0, 0
        for j, q in enumerate(quieto):
            if q:
                if cur == 0:
                    start = j
                cur += 1
                if cur > best[1]:
                    best = (start, cur)
            else:
                cur = 0
        j0, n = best[0], min(best[1], N_SEQ)
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(frames[j0]))
        orig, mods = [], {"parpadeo +5 % cada 5": [], "parpadeo +10 % cada 5": [], "rampa 1.0 -> 1.3": []}
        for m in range(n):
            ok, f = cap.read()
            if not ok:
                break
            f = gris(f, rot)
            orig.append(centro(f))
            mods["parpadeo +5 % cada 5"].append(centro(_clip(f * (1.05 if m % 5 == 0 else 1.0))))
            mods["parpadeo +10 % cada 5"].append(centro(_clip(f * (1.10 if m % 5 == 0 else 1.0))))
            mods["rampa 1.0 -> 1.3"].append(centro(_clip(f * (1.0 + 0.3 * m / max(n - 1, 1)))))
        cap.release()
        orig = np.array(orig)
        for nom, v in mods.items():
            d = np.array(v) - orig
            seq.append({"video": nombre, "cambio": nom, "fotogramas": len(d),
                        "max_abs_delta_px": float(np.nanmax(np.abs(d))),
                        "mediana_abs_delta_px": float(np.nanmedian(np.abs(d))),
                        "max_sobre_ruido": float(np.nanmax(np.abs(d)) / ruido),
                        "max_sobre_umbral": float(np.nanmax(np.abs(d)) / (k * ruido))})
        info.append({"video": nombre, "ruido_px": ruido, "k": k, "umbral_px": k * ruido,
                     "reportable": a["conteo_reportable"], "fotogramas_A": len(idxs), "tramo_B": len(orig)})
        print(info[-1], flush=True)
        pd.DataFrame(filas).to_csv(AQUI / "por_fotograma.csv", index=False)
        pd.DataFrame(seq).to_csv(AQUI / "secuencia.csv", index=False)
        pd.DataFrame(info).to_csv(AQUI / "videos.csv", index=False)
    print("FIN")


if __name__ == "__main__":
    main()
