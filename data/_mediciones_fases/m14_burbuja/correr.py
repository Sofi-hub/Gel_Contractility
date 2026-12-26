"""Medicion 14: burbuja simulada que corre el borde en parte de las columnas. Ver LEEME.md.
Uso: python correr.py medir [video ...]   (de a un video; guarda partes/)
     python correr.py tercios [video ...] (parte C, para la propuesta)
     python correr.py resumir"""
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
import referencia as ref                                             # noqa: E402
import contraction_report as cr                                      # noqa: E402
from src import edge_detection, io_utils, preprocessing              # noqa: E402
from src.pipeline import PipelineConfig, _fit, process_frame         # noqa: E402
from src.output_paths import buscar_serie                            # noqa: E402
warnings.filterwarnings("ignore")
N_FOT = 8
ANCHOS, CORR, LUGARES = (.10, .25, .50), (1, 2, 3), ("medio", "extremo")
BORDES = ("uno", "dos_mismo_lado", "dos_hacia_afuera")
# secuencia: (ancho, corrimiento, bordes); 3 apariciones de 10 fotogramas (0.33 s)
SEC = [(.25, 2, "uno"), (.25, 3, "uno"), (.50, 3, "uno"), (.25, 3, "dos_mismo_lado"), (.50, 3, "dos_mismo_lado")]
N_AP, DUR = 3, 10


def deformar(img, x0, x1, ancho, lugar, dtop, dbot, top, bot):
    """Corre el borde dtop/dbot px (+ = abajo) en una franja de columnas. El corrimiento es pleno
    en la franja, con 10 % de rampa a cada lado, y se apaga entre 25 y 45 px del borde."""
    h, w = img.shape
    L = ancho * (x1 - x0)
    c = (x0 + x1) / 2 if lugar == "medio" else x0 + L / 2
    x = np.arange(w)
    px = np.clip((L / 2 - np.abs(x - c)) / (.1 * L) + .5, 0, 1)
    a, b = max(0, int(x0 - .2 * L)), min(w, int(x1 + .2 * L))
    y = np.arange(h, dtype=np.float32)[:, None]
    dy = np.zeros((h, b - a), np.float32)
    for d, g in ((dtop, top), (dbot, bot)):
        if d:
            dy += d * px[None, a:b] * np.clip((45 - np.abs(y - g[None, a:b])) / 20, 0, 1)
    mx = np.broadcast_to(np.arange(a, b, dtype=np.float32)[None], dy.shape)
    out = img.copy()
    out[:, a:b] = cv2.remap(img, mx.copy(), (y - dy).astype(np.float32), cv2.INTER_CUBIC,
                            borderMode=cv2.BORDER_REPLICATE)
    return out, px


def despl(bordes, d, sg):
    """(dtop, dbot) en px. 'uno' y 'dos_mismo_lado' van hacia el lado de la contraccion (peor caso):
    hacia abajo sobresale del borde inferior; hacia arriba, del superior."""
    if bordes == "uno":
        return (0, d) if sg > 0 else (-d, 0)
    return (sg * d, sg * d) if bordes == "dos_mismo_lado" else (-d, d)


def preparar(n):
    video = ref.CRUDOS / ref.VIDEOS[n][0]
    h = pd.read_excel(buscar_serie(ref.PROCESADOS / n), sheet_name=None)
    df = h["diagnostics"]
    R = dict(zip(h["resumen"].iloc[:, 0], h["resumen"].iloc[:, 1]))
    rot = int(R["rotacion (grados)"])
    cfg = PipelineConfig(half_window=int(R["half_window"]), rotacion=rot)
    _, mp = io_utils.read_pts_and_max_projection(str(video), stride=5)
    mp = io_utils.rotar(mp, rot)
    roi = preprocessing.auto_detect_roi(
        mp, thickness_tolerance=cfg.roi_thickness_tolerance, min_gradient_for_roi=cfg.roi_min_gradient,
        max_thickness_slope=cfg.roi_max_slope, x_start=cfg.roi_x_start, x_end=cfg.roi_x_end,
        n_columns=cfg.n_columns, min_column_spacing_px=cfg.roi_min_column_spacing_px,
        min_columns=cfg.roi_min_columns, max_variacion_pct=cfg.roi_max_variacion_pct)
    assert (roi["x_start"], roi["x_end"]) == (int(R["ROI x_start"]), int(R["ROI x_end"]))
    nc = int(roi.get("roi_quality", {}).get("n_columnas_usadas") or cfg.n_columns)
    xs = np.linspace(roi["x_start"], roi["x_end"] - 1, nc).astype(int)
    a = cr.analizar(df, "center_px", None, None, None, 1.5, separar=False)
    return video, df, rot, cfg, roi, xs, a


def medir(n):
    video, df, rot, cfg, roi, xs, a = preparar(n)
    t = df.time_s.to_numpy(float)
    sg = int(a["signo"])
    ruido, k = float(a["ruido_canal_px"]), float(a["k_usado"])
    tp = t[np.asarray(a["_picos"], int)]
    q = np.isfinite(df.center_px.to_numpy(float)) & (t > 1) & (t < t[-1] - 1)
    for x in tp:
        q &= np.abs(t - x) > 1.5
    # no se usan fotogramas cuya serie original se aparte del reposo mas de 3 x ruido
    cand = np.flatnonzero(q & (np.abs(np.asarray(a["_r"], float)) < 3 * ruido))
    x0, x1 = roi["x_start"], roi["x_end"]
    # el borde REAL de la zona (la guia va por el mapa de maximos): sirve igual, la ventana es +-25 px
    top, bot = np.asarray(roi["top_guess"], float), np.asarray(roi["bottom_guess"], float)

    def bordes(f):
        g = preprocessing.preprocess_frame(f, use_clahe=cfg.use_clahe)
        x, yt, yb, _ = edge_detection.extract_edges_for_frame(
            g, xs, roi["top_guess"], roi["bottom_guess"], half_window=cfg.half_window,
            min_gradient=cfg.min_gradient)
        ft, fb = _fit(x, yt, cfg), _fit(x, yb, cfg)
        return x, yt, yb, ft, fb

    def centro(ft, fb):
        return np.nan if ft is None or fb is None else (np.median(ft.y_fitted) + np.median(fb.y_fitted)) / 2

    def sin_ransac(x, yt, yb):
        s = 0
        for y in (yt, yb):
            ok = np.isfinite(y)
            if ok.sum() < 10:
                return np.nan
            u = (x - x.mean()) / 100
            s += np.median(np.polyval(np.polyfit(u[ok], y[ok], 2), u)) / 2
        return s
    cap = cv2.VideoCapture(str(video))

    def leer(i=None):
        if i is not None:
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(i))
        ok, f = cap.read()
        return io_utils.rotar(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), rot) if ok else None
    fil = []
    for i in cand[np.linspace(0, .97 * (len(cand) - 1), N_FOT).astype(int)]:
        f = leer(i)
        x, yt0, yb0, ft, fb = bordes(f)
        c0 = centro(ft, fb)
        ref_c = process_frame(f, xs, roi["top_guess"], roi["bottom_guess"], cfg)["center_px"]
        assert (np.isnan(c0) and np.isnan(ref_c)) or abs(c0 - ref_c) < 2e-4
        n0 = sin_ransac(x, yt0, yb0)
        for w in ANCHOS:
            for lu in LUGARES:
                for d in CORR:
                    for b in BORDES:
                        dt, db = despl(b, d, sg)
                        g, px = deformar(f, x0, x1, w, lu, dt, db, top, bot)
                        _, yt, yb, gt, gb = bordes(g)
                        en = px[x.astype(int)] >= 1          # columnas con el corrimiento pleno
                        desc, corr = [], []
                        for dd, y, y0, ff in ((dt, yt, yt0, gt), (db, yb, yb0, gb)):
                            if dd and ff is not None:
                                desc.append((~ff.inlier_mask)[en].mean())
                                corr.append(np.nanmedian((y - y0)[en]) / dd)
                        fil.append({"video": n, "fotograma": int(i), "ancho": w, "lugar": lu, "corr_px": d,
                                    "bordes": b, "delta_px": centro(gt, gb) - c0,
                                    "delta_sin_ransac_px": sin_ransac(x, yt, yb) - n0,
                                    "descartadas_burbuja": np.mean(desc) if desc else np.nan,
                                    "corrimiento_logrado": np.mean(corr) if corr else np.nan,
                                    "ruido_px": ruido, "umbral_px": k * ruido})
    # B. secuencia: 3 apariciones en tramos quietos, repartidas
    ini = [i for i in cand if i + DUR < len(t) and q[i:i + DUR].all()]
    ini = [ini[int(round(z * (len(ini) - 1)))] for z in (.15, .5, .85)]
    deltas = {s: np.zeros(len(t)) for s in SEC}
    for i0 in ini:
        for m in range(DUR):
            f = leer(i0 if m == 0 else None)
            c0 = centro(*bordes(f)[3:])
            for s in SEC:
                g, _ = deformar(f, x0, x1, s[0], "medio", *despl(s[2], s[1], sg), top, bot)
                deltas[s][i0 + m] = centro(*bordes(g)[3:]) - c0
    cap.release()
    sec = []
    for s, dl in deltas.items():
        d2 = df.copy()
        d2["center_px"] = d2["center_px"] + dl
        b = cr.analizar(d2, "center_px", None, None, None, 1.5, separar=False)
        tb = t[np.asarray(b["_picos"], int)]
        falsas = sum(bool(np.any((tb >= t[i0] - .1) & (tb <= t[min(i0 + DUR, len(t) - 1)] + .1))) for i0 in ini)
        perd = sum(not np.any(np.abs(tb - x) <= .2) for x in tp)
        w = np.concatenate([dl[i0:i0 + DUR] for i0 in ini])
        sec.append({"video": n, "ancho": s[0], "corr_px": s[1], "bordes": s[2], "delta_mediano_px": np.nanmedian(w),
                    "delta_max_abs_px": np.nanmax(np.abs(w)), "delta_mediano_sobre_umbral": np.nanmedian(w) * sg / (k * ruido),
                    "reportable_antes": bool(a["conteo_reportable"]), "conteo_antes": len(tp),
                    "reportable_despues": bool(b["conteo_reportable"]), "conteo_despues": len(tb),
                    "signo_igual": int(b["signo"]) == sg, "k_antes": k, "k_despues": float(b["k_usado"]),
                    "burbujas_contadas": falsas, "reales_perdidas": perd})
    P = AQUI / "partes"
    P.mkdir(exist_ok=True)
    pd.DataFrame(fil).round(4).to_csv(P / f"fotogramas_{n}.csv", index=False)
    pd.DataFrame(sec).round(4).to_csv(P / f"secuencia_{n}.csv", index=False)
    print(n, "listo", flush=True)


def tercios(n):
    """C. Para la propuesta (LEEME): corrimiento del centro en cada tercio de la zona, medido con los bordes
    crudos (sin curva), en cada contraccion informada y en las burbujas de la secuencia (peor caso)."""
    video, df, rot, cfg, roi, xs, a = preparar(n)
    t, cs = df.time_s.to_numpy(float), df.center_px.to_numpy(float)
    sg, r = int(a["signo"]), np.asarray(a["_r"], float)
    pk = np.asarray(a["_picos"], int)
    x0, x1 = roi["x_start"], roi["x_end"]
    top, bot = np.asarray(roi["top_guess"], float), np.asarray(roi["bottom_guess"], float)
    def col(f):
        g = preprocessing.preprocess_frame(f, use_clahe=cfg.use_clahe)
        _, yt, yb, _ = edge_detection.extract_edges_for_frame(
            g, xs, roi["top_guess"], roi["bottom_guess"], half_window=cfg.half_window, min_gradient=cfg.min_gradient)
        return (yt + yb) / 2
    T = np.array_split(np.arange(len(xs)), 3)
    out = []

    def fila(tipo, inst, d):
        v = [sg * float(np.nanmedian(d[k])) for k in T]
        out.append({"video": n, "tipo": tipo, "t_s": inst, "izq": v[0], "medio": v[1], "der": v[2],
                    "min_sobre_max": min(v) / max(v) if max(v) > 0 else np.nan})
    plan, falta = [], set()
    for i in pk:
        antes = t[i] - 1 >= t[0] - .3
        w = np.flatnonzero((t >= t[i] - 1) & (t <= t[i] - .3) if antes else (t >= t[i] + .3) & (t <= t[i] + 1))
        w = w[np.linspace(0, len(w) - 1, 7).astype(int)].tolist()
        plan.append((i, w))
        falta |= set(w) | {i - 1, i, i + 1}
    q = np.flatnonzero((np.abs(r) < 2 * a["ruido_canal_px"]) & (t > 2) & (t < t[-1] - 2) &
                       np.all([np.abs(t - x) > 1.5 for x in t[pk]], axis=0))
    burb = set(q[[len(q) // 5, len(q) // 2, 4 * len(q) // 5]].tolist())
    cap, B = cv2.VideoCapture(str(video)), {}             # en orden: saltar no siempre cae en el fotograma pedido
    for j in range(max(falta | burb) + 1):
        ok, f = cap.read()
        if j not in falta and j not in burb:
            continue
        f = io_utils.rotar(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), rot)
        B[j] = col(f)
        if j in pk or j in burb:
            c0 = process_frame(f, xs, roi["top_guess"], roi["bottom_guess"], cfg)["center_px"]
            assert abs(c0 - cs[j]) < .01, (n, j, c0, cs[j])
        if j in burb:
            for s in SEC:
                fila(f"burbuja {s[0]:.0%} {s[1]} px {s[2]}", t[j],
                     col(deformar(f, x0, x1, s[0], "medio", *despl(s[2], s[1], sg), top, bot)[0]) - B[j])
    for i, w in plan:
        fila("contraccion", t[i], np.nanmean([B[j] for j in (i - 1, i, i + 1)], axis=0)
             - np.nanmedian([B[j] for j in w], axis=0))
    pd.DataFrame(out).round(4).to_csv(AQUI / "partes" / f"tercios_{n}.csv", index=False)
    print(n, "tercios listo", flush=True)


def resumir():
    P = AQUI / "partes"
    A = pd.concat([pd.read_csv(f) for f in sorted(P.glob("fotogramas_*.csv"))])
    S = pd.concat([pd.read_csv(f) for f in sorted(P.glob("secuencia_*.csv"))])
    A["abs"] = A.delta_px.abs()
    A["abs_sin"] = A.delta_sin_ransac_px.abs()
    A["x_ruido"], A["x_umbral"] = A["abs"] / A.ruido_px, A["abs"] / A.umbral_px

    def tabla(g):
        return A.groupby(g).agg(n=("abs", "size"), logrado=("corrimiento_logrado", "median"),
                                descartadas=("descartadas_burbuja", "median"), mediana_px=("abs", "median"),
                                p95_px=("abs", lambda v: v.quantile(.95)), max_px=("abs", "max"),
                                sin_ransac_px=("abs_sin", "median"), mediana_x_ruido=("x_ruido", "median"),
                                max_x_ruido=("x_ruido", "max"), max_x_umbral=("x_umbral", "max"),
                                pasa_umbral=("x_umbral", lambda v: (v >= 1).mean())).round(3).reset_index()
    pd.set_option("display.width", 230, "display.max_columns", 40, "display.max_rows", 300)
    for nom, g in (("resumen_config", ["bordes", "ancho", "corr_px"]), ("resumen_ancho", ["bordes", "ancho"]),
                   ("resumen_lugar", ["lugar", "ancho"]), ("resumen_video", ["video", "ancho"])):
        T = tabla(g)
        T.to_csv(AQUI / f"{nom}.csv", index=False)
        print(nom); print(T.to_string())
    C = pd.concat([pd.read_csv(f) for f in sorted(P.glob("tercios_*.csv"))])
    C.to_csv(AQUI / "tercios.csv", index=False)
    print(C[C.tipo == "contraccion"].to_string())
    print(C.groupby("tipo").min_sobre_max.describe().round(3).to_string())
    print(C[C.tipo != "contraccion"].groupby(["video", "tipo"]).min_sobre_max.max().unstack().round(2).to_string())
    S.to_csv(AQUI / "secuencia.csv", index=False)
    print(S.to_string())


if __name__ == "__main__":
    if sys.argv[1] == "medir":
        for n in sys.argv[2:] or ref.VIDEOS:
            medir(n)
    elif sys.argv[1] == "tercios":      # los 7 reportables
        for n in sys.argv[2:] or [v for v in ref.VIDEOS if v not in (
                "Video_613", "Video_068_hw30", "Video_304", "Video_341")]:
            tercios(n)
    else:
        resumir()
