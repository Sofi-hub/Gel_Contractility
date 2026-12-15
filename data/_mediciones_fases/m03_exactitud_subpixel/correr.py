"""Medicion 3 (pendientes, 2026-12-15): exactitud por debajo de 1 px en los 11 videos.

Igual que la Fase 3 (fase3_magnitud/, solo 063 y 466), variante "rigido": se toman fotogramas REALES de
cada video, en reposo (> 1.5 s de cualquier contraccion detectada), se corren una distancia conocida s
hacia abajo (traslacion de toda la imagen, interpolacion bicubica) y se mide center_px con
src.pipeline.process_frame, con la MISMA configuracion que uso el video (ROI, rotacion, half_window,
CLAHE). Medido = center(s) - center(0). Los desplazamientos enteros (1, 2, 3 px) se hacen ademas sin
interpolar (corrimiento de filas), como control.
No toca src/ ni scripts/: solo los llama.
Uso: python data/_mediciones_fases/m03_exactitud_subpixel/correr.py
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
DESPL = [0.1, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5, 2.0, 3.0]
N_FOT = 15
LEJOS_S = 1.5


def correr(img, s, entero=False):
    if entero:
        k = int(round(s))
        out = np.empty_like(img)
        out[k:] = img[:-k]
        out[:k] = img[:1]
        return out
    M = np.float32([[1, 0, 0], [0, 1, s]])
    return cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_CUBIC,
                          borderMode=cv2.BORDER_REPLICATE)


def leer_fotogramas(video, idxs, rot):
    cap = cv2.VideoCapture(str(video))
    out = {}
    for i in idxs:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i))
        ok, f = cap.read()
        if ok:
            if f.ndim == 3:
                f = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
            out[int(i)] = io_utils.rotar(f, rot)
    cap.release()
    return out


def main():
    filas, info = [], []
    for nombre, (rel, _args, _frec) in ref.VIDEOS.items():
        video = ref.CRUDOS / rel
        res = pd.read_excel(buscar_serie(ref.PROCESADOS / nombre), sheet_name="resumen")
        R = dict(zip(res.iloc[:, 0], res.iloc[:, 1]))
        rot = int(R["rotacion (grados)"])
        hw = int(R["half_window"])
        cfg = PipelineConfig(half_window=hw, rotacion=rot)
        _, mp = io_utils.read_pts_and_max_projection(str(video), stride=5)
        mp = io_utils.rotar(mp, rot)
        roi = preprocessing.auto_detect_roi(
            mp, thickness_tolerance=cfg.roi_thickness_tolerance, min_gradient_for_roi=cfg.roi_min_gradient,
            max_thickness_slope=cfg.roi_max_slope, x_start=cfg.roi_x_start, x_end=cfg.roi_x_end,
            n_columns=cfg.n_columns, min_column_spacing_px=cfg.roi_min_column_spacing_px,
            min_columns=cfg.roi_min_columns, max_variacion_pct=cfg.roi_max_variacion_pct)
        mismo_roi = (int(roi["x_start"]) == int(R["ROI x_start"]) and int(roi["x_end"]) == int(R["ROI x_end"]))
        n_cols = int(roi.get("roi_quality", {}).get("n_columnas_usadas") or cfg.n_columns)
        xs = np.linspace(roi["x_start"], roi["x_end"] - 1, n_cols).astype(int)

        df = pd.read_excel(buscar_serie(ref.PROCESADOS / nombre), sheet_name=0)
        t = df["time_s"].to_numpy(float)
        a = cr.analizar(df, "center_px", None, None, None, 1.5, separar=False)
        tp = t[np.asarray(a["_picos"], int)]
        quieto = np.isfinite(df["center_px"].to_numpy(float)) & (t > 1) & (t < t[-1] - 1)
        for x in tp:
            quieto &= np.abs(t - x) > LEJOS_S
        cand = df["frame"].to_numpy(int)[quieto]
        idxs = cand[np.linspace(0, len(cand) - 1, N_FOT).astype(int)]
        fots = leer_fotogramas(video, idxs, rot)

        amp = np.nan
        cont = ref.PROCESADOS / nombre / f"contracciones_{nombre}.xlsx"
        if cont.exists():
            x = pd.ExcelFile(cont)
            hoja = [h for h in x.sheet_names if h.startswith("eventos")]
            if hoja:
                ev = pd.read_excel(x, hoja[0])
                if "amplitud_px" in ev and len(ev):
                    amp = float(np.nanmedian(ev["amplitud_px"]))
        info.append({"video": nombre, "rotacion": rot, "half_window": hw, "roi_igual_al_vigente": mismo_roi,
                     "x_start": int(roi["x_start"]), "x_end": int(roi["x_end"]), "n_columnas": n_cols,
                     "fotogramas": len(fots), "ruido_px": a["ruido_canal_px"], "reportable": a["conteo_reportable"],
                     "amplitud_mediana_informada_px": amp})
        print(info[-1], flush=True)

        for i, f in fots.items():
            c0 = process_frame(f, xs, roi["top_guess"], roi["bottom_guess"], cfg)["center_px"]
            for s in DESPL:
                c = process_frame(correr(f, s), xs, roi["top_guess"], roi["bottom_guess"], cfg)["center_px"]
                filas.append({"video": nombre, "fotograma": i, "s": s, "metodo": "bicubica", "medido": c - c0})
            for s in (1, 2, 3):
                c = process_frame(correr(f, s, True), xs, roi["top_guess"], roi["bottom_guess"], cfg)["center_px"]
                filas.append({"video": nombre, "fotograma": i, "s": float(s), "metodo": "entero", "medido": c - c0})
        pd.DataFrame(info).to_csv(AQUI / "videos.csv", index=False)
        pd.DataFrame(filas).to_csv(AQUI / "mediciones.csv", index=False)
    print("FIN")


if __name__ == "__main__":
    main()
