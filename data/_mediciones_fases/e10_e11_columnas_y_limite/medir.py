"""E10 (columnas repetidas en zona manual < 40 px) y E11 (bordes pegados al limite recortado
por el borde de la imagen). Solo mide: no cambia src/. Uso, desde la raiz del proyecto:
    python data/_mediciones_fases/e10_e11_columnas_y_limite/medir.py e10|e11
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))
from src import edge_detection, io_utils, preprocessing          # noqa: E402
from src.pipeline import PipelineConfig, process_frame            # noqa: E402

CRUDOS = RAIZ / "data" / "raw_videos"


def preparar(v, **roi_kw):
    _, mp = io_utils.read_pts_and_max_projection(str(v), stride=5)
    rot = io_utils.elegir_rotacion(mp)[0]
    if rot:
        mp = np.rot90(mp, -rot // 90).copy()
    c = PipelineConfig()
    r = preprocessing.auto_detect_roi(
        mp, thickness_tolerance=c.roi_thickness_tolerance, min_gradient_for_roi=c.roi_min_gradient,
        max_thickness_slope=c.roi_max_slope, n_columns=c.n_columns,
        min_column_spacing_px=c.roi_min_column_spacing_px, min_columns=c.roi_min_columns,
        max_variacion_pct=c.roi_max_variacion_pct, **roi_kw)
    return c, r, rot


def e10(args):
    nombre, x0, ancho = args
    v = next(CRUDOS.rglob(nombre + "*.mp4"))
    c, r, rot = preparar(v, x_start=x0, x_end=x0 + ancho)
    n = int(r.get("roi_quality", {}).get("n_columnas_usadas") or c.n_columns)
    rep = np.linspace(r["x_start"], r["x_end"] - 1, n).astype(int)
    uni = np.unique(rep)
    out = {"rep": [], "uni": []}
    for i, f in io_utils.frame_generator(str(v), end_frame=700, rotacion=rot):
        for k, x in (("rep", rep), ("uni", uni)):
            out[k].append(process_frame(f, x, r["top_guess"], r["bottom_guess"], c)["center_px"])
    a, b = (np.asarray(out[k], float) for k in ("rep", "uni"))
    s = lambda y: 1.4826 * np.nanmedian(np.abs(np.diff(y) - np.nanmedian(np.diff(y)))) / np.sqrt(2)
    p = lambda y: np.nanmax(np.abs(y - np.nanmedian(y)))
    return (f"{nombre} ancho {ancho}: {len(rep)} columnas, {len(uni)} distintas | ruido {s(a):.4f} -> {s(b):.4f} px"
            f" | mayor desvio {p(a):.3f} -> {p(b):.3f} px | diferencia max {np.nanmax(np.abs(a - b)):.3f} px"
            f" | sin medida {np.isnan(a).sum()} -> {np.isnan(b).sum()}")


def e11(nombre):
    v = next(CRUDOS.rglob(nombre + "*.mp4"))
    c, r, rot = preparar(v)
    x = np.linspace(r["x_start"], r["x_end"] - 1, 60).astype(int)
    t0, b0 = (np.asarray(r[k])[x].astype(int) for k in ("top_guess", "bottom_guess"))
    res = {(hw, m): 0 for hw in (15, 30) for m in ("hoy", "corregido")}
    n = 0
    for i, f in io_utils.frame_generator(str(v), end_frame=200, rotacion=rot):
        n += 1
        g = preprocessing.preprocess_frame(f, use_clahe=c.use_clahe)
        h = g.shape[0]
        for hw in (15, 30):
            _, yt, yb, _ = edge_detection.extract_edges_for_frame(g, x, r["top_guess"], r["bottom_guess"],
                                                                  half_window=hw, min_gradient=c.min_gradient)
            for m in ("hoy", "corregido"):
                cnt = 0
                for y, q in ((yt, t0), (yb, b0)):
                    lo, hi = q - hw, q + hw
                    if m == "corregido":
                        lo, hi = np.maximum(lo, 0), np.minimum(hi, h)
                    with np.errstate(invalid="ignore"):
                        cnt += int((np.isfinite(y) & ((y - lo <= 2) | (hi - y <= 2))).sum())
                res[hw, m] += cnt > 0
    return f"{nombre}: guia {t0.min()}-{b0.max()} de {h} | % fotogramas con bordes en el limite: " + ", ".join(
        f"+-{hw} {m} {100 * k / n:.0f}" for (hw, m), k in res.items())


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex:
        if sys.argv[1] == "e10":
            casos = [("Video_268", 1100, 30), ("Video_268", 1100, 20), ("Video_583", 940, 30)]
            for l in ex.map(e10, casos):
                print(l, flush=True)
        else:
            for l in ex.map(e11, ["Video_268", "Video_001", "Video_008", "Video_012", "Video_017"]):
                print(l, flush=True)
