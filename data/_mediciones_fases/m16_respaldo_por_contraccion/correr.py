"""Medicion 16: tres pruebas de respaldo por contraccion informada. Ver LEEME.md (criterios previos).
Uso:  python correr.py medir [video ...]   (lee videos, de a uno; guarda por_fotograma/<video>.csv)
      python correr.py resumir             (tablas; no lee videos)
      python correr.py sacudidas           (613 y la rafaga de 583; no lee videos)
Antes: scripts/motion_check.py --output-dir motion_check/<video> (lo lanza 'medir')."""
import subprocess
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
import referencia as ref                          # noqa: E402
import contraction_report as cr                   # noqa: E402
from src.estadistica import detrend_median        # noqa: E402
from src.output_paths import buscar_serie         # noqa: E402
warnings.filterwarnings("ignore")
VID = ["Video_prueba", "Video_063_CTRL1_5V", "Video_268_EXP3_FAPS2_40V", "Video_466_EXP5_FAPS4_40V",
       "Video_583_EXP6_CTRL4_40V", "Video_476", "Video_491_EXP5_CTRL1_36HZ"]
EXTRA = ["Video_613"]
ZONAS = [f"{a}_{b}" for a in ("arriba", "abajo") for b in ("izq", "centro", "der")]
SHIFTS = (0.5, 1.0, 2.0)
TOL = 2 / 30
T_EQ = 10.0


def cargar(n):
    p = buscar_serie(ref.PROCESADOS / n)
    h = pd.read_excel(p, sheet_name=None)
    df = h["diagnostics"]
    R = dict(zip(h["resumen"].iloc[:, 0], h["resumen"].iloc[:, 1]))
    a = cr.analizar(df, "center_px", None, None, None, 1.5, frecuencia_estimulo=ref.VIDEOS[n][2])
    return p, df, R, a


def lejos(t, tp, s):
    q = np.ones(len(t), bool)
    for x in tp:
        q &= np.abs(t - x) > s
    return q


def chica(f):
    return cv2.resize(cv2.GaussianBlur(f, (0, 0), 3), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA
                      ).astype(np.float32)


def medir(n):
    p, df, R, a = cargar(n)
    assert int(R["rotacion (grados)"]) == 0
    video = ref.CRUDOS / ref.VIDEOS[n][0]
    mc = AQUI / "motion_check" / n
    if n in VID and not list(mc.glob("movimiento_*.xlsx")):
        subprocess.run([sys.executable, str(RAIZ / "scripts/motion_check.py"), "--video", str(video),
                        "--serie", str(p), "--output-dir", str(mc)], check=True, stdout=subprocess.DEVNULL)
    t = df.time_s.to_numpy(float)
    tp = np.asarray(a["tiempos_s"], float) if n in VID else np.array([])
    top, bot = df.y_top_px.median(), df.y_bottom_px.median()
    x0, x1 = int(R["ROI x_start"]), int(R["ROI x_end"])
    cap = cv2.VideoCapture(str(video))
    W, H = int(cap.get(3)), int(cap.get(4))
    ys = {"arriba": (10, int(top - 130)), "abajo": (int(bot + 130), H - 10)}
    xs = {"izq": (10, W // 3), "centro": (W // 3, 2 * W // 3), "der": (2 * W // 3, W - 10)}
    caj = {f"{i}_{j}": (*ys[i], *xs[j]) for i in ys for j in xs}
    caj["gel"] = (int(top - 40), int(bot + 40), x0, x1)
    q = np.flatnonzero(lejos(t, tp, 2.0))
    iref = q[np.linspace(0, len(q) - 1, 40).astype(int)]
    ival = set(q[np.linspace(5, len(q) - 6, 15).astype(int)].tolist())
    acc, na = 0, 0
    for i in iref:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i))
        ok, f = cap.read()
        if ok:                      # algun salto cerca del final puede fallar; es solo la referencia
            acc, na = acc + chica(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)), na + 1
    assert na >= 30
    I0 = acc / na
    gy, gx = np.gradient(I0)
    P = {}
    for z, (a0, a1, b0, b1) in caj.items():
        s = (slice(a0 // 2, a1 // 2), slice(b0 // 2, b1 // 2))
        # corrimiento +d hacia abajo: I(y) = I0(y-d) -> I - I0 = -d*gy  (px de la imagen a mitad: x2)
        A = np.stack([-gy[s].ravel(), -gx[s].ravel(), I0[s].ravel(), np.ones(I0[s].size)], 1)
        P[z] = (s, np.linalg.pinv(A)[0].astype(np.float32))

    def dy(im):
        d = im - I0
        return {z: 2 * float(w @ d[s].ravel()) for z, (s, w) in P.items()}
    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    filas, val = [], []
    for i in range(len(df)):
        ok, f = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        m0 = dy(chica(g))
        filas.append({"frame": i, "time_s": t[i], **m0})
        if i in ival:
            for d in SHIFTS:
                g2 = cv2.warpAffine(g, np.float32([[1, 0, 0], [0, 1, d]]), (W, H), flags=cv2.INTER_CUBIC,
                                    borderMode=cv2.BORDER_REPLICATE)
                m = dy(chica(g2))
                val += [{"video": n, "frame": i, "agregado_px": d, "zona": z, "recuperado_px": m[z] - m0[z]}
                        for z in m]
    (AQUI / "por_fotograma").mkdir(exist_ok=True)
    pd.DataFrame(filas).round(4).to_csv(AQUI / "por_fotograma" / f"{n}.csv", index=False)
    pd.DataFrame(val).round(4).to_csv(AQUI / "por_fotograma" / f"validacion_{n}.csv", index=False)
    print(n, len(filas), "fotogramas", flush=True)


def reposo(v, t, tc, despues):
    w = (t >= tc + .3) & (t <= tc + 1) if despues else (t >= tc - 1) & (t <= tc - .3)
    return np.nanmedian(v[w]) if w.sum() >= 3 else np.nan


def tam_max(v, t, i, sg, desp):
    return float(np.nanmax(sg * (v[max(0, i - 3):i + 4] - reposo(v, t, t[i], desp))))


def tam_med(v, t, i, desp):
    return float(np.nanmean(v[max(0, i - 1):i + 2]) - reposo(v, t, t[i], desp))


def ajustar(s, y):
    T, f = np.polyfit(s, y, 1)
    return T, f


def alinea_max(ti):
    """max de contracciones a <= TOL de un reloj con T en +-10 % y fase libre (anclada en cada una)."""
    Ts = np.arange(9, 11.0001, .01)[:, None, None]
    D = ti[None, :, None] - ti[None, None, :]
    return int((np.abs(D - np.round(D / Ts) * Ts) <= TOL).sum(1).max())


def reloj(ti, est, rng):
    """{indice: (error, p)} con reloj ajustado sin la contraccion; p_video."""
    te = ti[est]
    s = np.round((te - te[0]) / T_EQ)
    out = {}
    for j, e in enumerate(est):
        k = np.arange(len(est)) != j
        T, f = ajustar(s[k], te[k])
        pr = f + T * s[j]
        u = pr + rng.uniform(-T / 2, T / 2, 10000)
        dmin = np.abs(u[:, None] - ti[None]).min(1)
        out[e] = (te[j] - pr, float((dmin <= TOL).mean()))
    obs = alinea_max(ti)
    nul = [alinea_max(ti + rng.uniform(-5, 5, len(ti))) for _ in range(2000)]
    return out, obs, float((1 + np.sum(np.array(nul) >= obs)) / 2001), max(nul)


def resumir(videos=VID):
    rng = np.random.default_rng(0)
    F, V, Z = [], [], []
    for n in videos:
        _, df, R, a = cargar(n)
        t = df.time_s.to_numpy(float)
        fps = 1 / np.median(np.diff(t))
        sg = int(a["signo"])
        pk = np.asarray(a["_picos"], int)
        tp = t[pk]
        c = detrend_median(df.center_px.to_numpy(float), fps)
        mv = pd.read_excel(next((AQUI / "motion_check" / n).glob("movimiento_*.xlsx")), sheet_name="movimiento")
        assert np.array_equal(mv.frame, df.frame)
        dv = detrend_median(mv.desp_vert_px.to_numpy(float), fps)
        fo = pd.read_csv(AQUI / "por_fotograma" / f"{n}.csv")
        assert len(fo) == len(df)
        B = {z: detrend_median(fo[z].to_numpy(float), fps) for z in ZONAS + ["gel"]}
        va = pd.read_csv(AQUI / "por_fotograma" / f"validacion_{n}.csv")
        va["g"] = va.recuperado_px / va.agregado_px
        g = va.groupby(["zona", "agregado_px"]).g.median().unstack()
        tc = np.arange(1.5, t[-1] - 1.5, .5)
        ic = np.searchsorted(t, tc[lejos(tc, tp, 2.0)])
        Ca = {d: np.array([tam_max(dv, t, i, sg, d) for i in ic]) for d in (False, True)}
        Cb = {z: np.nanpercentile([abs(tam_med(B[z], t, i, False)) for i in ic], 95) for z in B}
        gr = (a.get("ritmo") or {}).get("grupo_por_evento")
        gr = [str(x) for x in gr] if gr is not None else ["tren 36 Hz"] * len(pk)
        est = [i for i, x in enumerate(gr) if x == "estimulados"]
        ci = a["_cinetica"]
        col = [k for k in ci.columns if "onset" in k and k.endswith("_s")]
        ti = ci[col[0]].to_numpy(float) if col else tp.copy()
        ti = np.where(np.isfinite(ti), ti, tp)
        rel, pv, obs = {}, np.nan, 0
        if est:
            rel, obs, pv, nmax = reloj(ti, est, rng)
        for z in B:
            Z.append({"video": n, "zona": z, **{f"recupera_{d}": g.loc[z, d] for d in SHIFTS},
                      "control_p95_px": Cb[z]})
        for j, i in enumerate(pk):
            desp = t[i] - 1 < t[0] - .3 or np.isnan(reposo(dv, t, t[i], False))
            ab = tam_max(c, t, i, sg, desp)
            ai = tam_max(dv, t, i, sg, desp)
            pa = "a favor" if ai > np.nanmax(Ca[desp]) and .5 <= ai / ab <= 1.5 else "en contra"
            med = [z for z in ZONAS if g.loc[z].between(.8, 1.2).all() and Cb[z] < ab / 3]
            vz = {z: tam_med(B[z], t, i, desp) for z in B}
            mb = float(np.median([abs(vz[z]) for z in med])) if med else np.nan
            pb = "no medible" if not med else "a favor" if mb < ab / 3 else "en contra"
            err, p = rel.get(j, (np.nan, np.nan))
            pc = "no aplica" if j not in rel else (
                "a favor" if abs(err) <= TOL and p <= .05 and pv <= .01 else "en contra")
            nf = [pa, pb, pc].count("a favor")
            F.append({"video": n, "n": j + 1, "pico_s": t[i], "grupo": gr[j], "bordes_px": ab,
                      "intensidad_px": ai, "control_max_px": np.nanmax(Ca[desp]), "n_controles": len(ic),
                      "cociente": ai / ab, "reposo": "despues" if desp else "antes", "a_intensidad": pa,
                      "zonas_medibles": len(med), "fondo_mediana_px": mb,
                      "fondo_max_px": max((abs(vz[z]) for z in med), default=np.nan),
                      "bordes_media3_px": abs(tam_med(c, t, i, desp)),
                      "gel_mismo_metodo_px": sg * vz["gel"], "b_fondo": pb,
                      "error_reloj_ms": 1000 * err, "p_reloj_azar": p, "c_reloj": pc, "a_favor": nf,
                      "floja": "en contra" in (pa, pb, pc) or nf < 2, **{f"z_{z}": vz[z] for z in ZONAS}})
        V.append({"video": n, "contracciones": len(pk), "n_controles": len(ic), "alineadas_reloj": obs,
                  "p_video_reloj": pv, "col_inicio": col[0] if col else "pico"})
    F = pd.DataFrame(F).round(4)
    F.to_csv(AQUI / "contracciones.csv", index=False)
    pd.DataFrame(V).to_csv(AQUI / "videos.csv", index=False)
    pd.DataFrame(Z).round(4).to_csv(AQUI / "zonas_fondo.csv", index=False)
    pd.set_option("display.width", 220, "display.max_columns", 40, "display.max_rows", 100)
    print(pd.DataFrame(V).to_string())
    print(pd.DataFrame(Z).round(3).to_string())
    print(F.drop(columns=[c for c in F if c.startswith("z_")]).round(3).to_string())
    print(F.groupby(["video", "a_favor"]).size().unstack(fill_value=0))


def sacudidas():
    """Control real: en 613 (vibracion del montaje) y en la rafaga final de 583, se mueve el fondo?
    Tamano = desvio robusto (MAD) de la serie sin deriva; y su correlacion con center_px."""
    out = []
    for n, t0, t1, q0, q1 in (("Video_613", 65, 72, 20, 60), ("Video_583_EXP6_CTRL4_40V", 70, 74, 54, 60)):
        _, df, _, _ = cargar(n)
        t = df.time_s.to_numpy(float)
        fps = 1 / np.median(np.diff(t))
        fo = pd.read_csv(AQUI / "por_fotograma" / f"{n}.csv")
        c = detrend_median(df.center_px.to_numpy(float), fps)
        va = pd.read_csv(AQUI / "por_fotograma" / f"validacion_{n}.csv")
        w, q = (t >= t0) & (t <= t1), (t >= q0) & (t <= q1)
        for z in ["bordes"] + ZONAS + ["gel"]:
            v = c if z == "bordes" else detrend_median(fo[z].to_numpy(float), fps)
            m = w & np.isfinite(v) & np.isfinite(c)
            g = va[(va.zona == z) & (va.agregado_px == 1)].recuperado_px.median()
            out.append({"video": n, "tramo_s": f"{t0}-{t1}", "zona": z, "recupera_1px": g,
                        "desvio_px": np.std(v[m]), "desvio_quieto_px": np.nanstd(v[q]),
                        "max_px": np.nanmax(np.abs(v[m])), "corr_con_bordes": np.corrcoef(v[m], c[m])[0, 1]})
    o = pd.DataFrame(out).round(3)
    o.to_csv(AQUI / "sacudidas.csv", index=False)
    print(o.to_string())


if __name__ == "__main__":
    if sys.argv[1] == "medir":
        for n in sys.argv[2:] or VID + EXTRA:
            medir(n)
    elif sys.argv[1] == "sacudidas":
        sacudidas()
    else:
        resumir(sys.argv[2:] or VID)
