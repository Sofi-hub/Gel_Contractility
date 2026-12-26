"""Medicion 14, parte D: el aviso YA IMPLEMENTADO, de punta a punta. Ver LEEME.md.
Cada video se procesa entero con src/pipeline.py; en 3 tramos quietos los fotogramas se reemplazan
por los mismos con burbuja (10 fotogramas) y se repite el analisis. Uso: python aviso.py [video ...]"""
import sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
from correr import AQUI, DUR, SEC, cr, deformar, despl, ref, buscar_serie
from src import io_utils
from src.pipeline import COLUMNAS_TERCIOS, PipelineConfig, process_frame, process_video

REPORTABLES = [v for v in ref.VIDEOS if v not in ("Video_613", "Video_068_hw30", "Video_304", "Video_341")]

hilos = ThreadPoolExecutor(6)


def analizar(d):
    return cr.analizar(d, "center_px", None, None, None, 1.5, separar=False)


def uno(n):
    video = str(ref.CRUDOS / ref.VIDEOS[n][0])
    h = pd.read_excel(buscar_serie(ref.PROCESADOS / n), sheet_name=None)
    R = dict(zip(h["resumen"].iloc[:, 0], h["resumen"].iloc[:, 1]))
    cfg = PipelineConfig(half_window=int(R["half_window"]), rotacion=int(R["rotacion (grados)"]))
    df = process_video(video, cfg, verbose=False, n_procesos=6)
    assert np.allclose(df.center_px, h["diagnostics"].center_px, atol=1e-9, equal_nan=True), n
    roi, a = df.attrs["roi"], analizar(df)
    t, sg = df.time_s.to_numpy(float), int(a["signo"])
    ev = [{"video": n, "tipo": "contraccion", "t_s": x, "reparto": r}
          for x, r in zip(a["tiempos_s"], a["_reparto_tercios"])]
    tp = np.asarray(a["tiempos_s"])
    q = np.isfinite(df.center_px.to_numpy()) & (t > 1) & (t < t[-1] - 1)
    for x in tp:
        q &= np.abs(t - x) > 1.5
    cand = np.flatnonzero(q & (np.abs(np.asarray(a["_r"])) < 3 * a["ruido_canal_px"]))
    ini = [i for i in cand if i + DUR < len(t) and q[i:i + DUR].all()]
    ini = [ini[int(round(z * (len(ini) - 1)))] for z in (.15, .5, .85)]
    casos = {(s, lu): df.copy() for s in SEC for lu in ("medio", "extremo")}
    xs = np.linspace(roi["x_start"], roi["x_end"] - 1,
                     int(roi["roi_quality"].get("n_columnas_usadas") or cfg.n_columns)).astype(int)
    top, bot = (np.asarray(roi[k], float) for k in ("top_guess", "bottom_guess"))
    cols = ["center_px", *COLUMNAS_TERCIOS]
    quiero = {i0 + m for i0 in ini for m in range(DUR)}
    for i, f in io_utils.frame_generator(video, rotacion=cfg.rotacion):
        if i > max(quiero):
            break
        if i in quiero:
            def medir(clave):
                s, lu = clave
                g, _ = deformar(f, roi["x_start"], roi["x_end"], s[0], lu, *despl(s[2], s[1], sg), top, bot)
                return process_frame(g, xs, roi["top_guess"], roi["bottom_guess"], cfg)
            for d, z in zip(casos.values(), hilos.map(medir, casos)):
                d.loc[i, cols] = [z[c] for c in cols]
    sec = []
    for (s, lu), d in casos.items():
        b = analizar(d)
        tb, rep = np.asarray(b["tiempos_s"]), b["_reparto_tercios"]
        es = np.array([any(t[i0] - .1 <= x <= t[i0 + DUR] + .1 for i0 in ini) for x in tb], bool)
        nom = f"{s[0]:.0%} {s[1]} px {s[2]}"
        if b["conteo_reportable"]:
            ev += [{"video": n, "tipo": "burbuja", "burbuja": nom, "lugar": lu, "t_s": x, "reparto": r}
                   for x, r in zip(tb[es], rep[es])]
        sec.append({"video": n, "burbuja": nom, "lugar": lu, "reportable": b["conteo_reportable"],
                    "conteo": len(tb), "burbujas_contadas": int(es.sum()),
                    "burbujas_marcadas": int((es & b["_movimiento_parcial"]).sum()),
                    "reales_marcadas": int((~es & b["_movimiento_parcial"]).sum())})
    pd.DataFrame(ev).round(4).to_csv(AQUI / "partes" / f"aviso_eventos_{n}.csv", index=False)
    pd.DataFrame(sec).to_csv(AQUI / "partes" / f"aviso_secuencias_{n}.csv", index=False)
    print(n, "center_px identico al guardado; listo", flush=True)


def resumir():
    P = AQUI / "partes"
    E = pd.concat([pd.read_csv(f) for f in sorted(P.glob("aviso_eventos_*.csv"))])
    S = pd.concat([pd.read_csv(f) for f in sorted(P.glob("aviso_secuencias_*.csv"))])
    E.to_csv(AQUI / "aviso_eventos.csv", index=False)
    S.to_csv(AQUI / "aviso_secuencias.csv", index=False)
    pd.set_option("display.width", 200, "display.max_rows", 300)
    print(E.groupby(["tipo", E.lugar.fillna("-")]).reparto.describe().round(3).to_string())
    print(E[E.tipo == "contraccion"].sort_values("reparto").head(10).to_string())
    for u in (.1, .15, .2, .25, .3, .4):
        print(u, "reales marcadas", int((E[E.tipo == "contraccion"].reparto < u).sum()), "| burbujas marcadas",
              int((E[E.tipo == "burbuja"].reparto < u).sum()), "de", int((E.tipo == "burbuja").sum()))
    C = S[S.reportable & (S.burbujas_contadas > 0)]
    print(C.assign(alguna=C.burbujas_marcadas > 0, todas=C.burbujas_marcadas == C.burbujas_contadas)
          .groupby("lugar")[["alguna", "todas"]].agg(["sum", "size"]).to_string())
    print(C.to_string())


if __name__ == "__main__":
    for v in sys.argv[1:] or REPORTABLES:
        uno(v)
    resumir()
