"""Medicion 8: MuscleMotion (salidas de septiembre) contra las contracciones vigentes, pico a pico.
No corre MuscleMotion ni lee videos. Ver LEEME.md. Uso: python correr.py"""
import re
import sys
import warnings
from pathlib import Path
import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
for p in (RAIZ, RAIZ / "scripts", RAIZ / "tests"):
    sys.path.insert(0, str(p))
import referencia as ref                          # noqa: E402
import contraction_report as cr                   # noqa: E402
from src.output_paths import buscar_serie         # noqa: E402
warnings.filterwarnings("ignore")
RES = {"Video_063_CTRL1_5V": f"{ref.OK}/Video_063_CTRL1_5V_-Contr-Results",
       "Video_268_EXP3_FAPS2_40V": f"{ref.OK}/Video_268_EXP3_FAPS2_40V_-Contr-Results",
       "Video_466_EXP5_FAPS4_40V": f"{ref.OK}/Video_466_EXP5_FAPS4_40V_-Contr-Results",
       "Video_583_EXP6_CTRL4_40V": f"{ref.OK}/Video_583_EXP6_CTRL4_40V_-Contr-Results",
       "Video_491_EXP5_CTRL1_36HZ": f"{ref.OK}/Video_491_EXP5_CTRL1_36HZ_-Contr-Results",
       "Video_476": f"{ref.RAR}/Video_476_EXP5_FAPS5_40V_-Contr-Results",
       "Video_613": f"{ref.RAR}/Video_613_EXP6_CTRL7_40V_-Contr-Results",
       "Video_068_hw30": f"{ref.RAR}/Video_068_FAPS2_5V-1-Contr-Results",
       "Video_304": f"{ref.RAR}/Video_304_EXP3_FAPS1_1HZ_-Contr-Results"}
TOL = 8        # fotogramas (~0.27 s): donde cae el maximo de cada pico


def emparejar(pe, fr, D, tol=TOL):
    """Une contracciones (fotograma del video pe) con picos de MuscleMotion (fotograma suyo fr).
    Desfase = pe - fr: entre 0 y D (los fotogramas que ImageJ no importo), y solo puede crecer (+-tol).
    Entre las cadenas con mas parejas, gana la de desfase mas parejo. Devuelve [(i, j)]."""
    nodos = [(i, j) for i in range(len(pe)) for j in range(len(fr)) if -tol <= pe[i] - fr[j] <= D + tol]
    mejor = {}
    for i, j in nodos:                                   # ordenados por i, despues por j
        L = pe[i] - fr[j]
        op = [((-1, 0.0), None)]
        for p in nodos:
            if p[0] >= i:
                break
            Lp = pe[p[0]] - fr[p[1]]
            if p[1] < j and L >= Lp - tol:
                (c, v), _ = mejor[p]
                op.append(((c - 1, v + abs(L - Lp)), p))
        mejor[(i, j)] = min(op, key=lambda o: o[0])
    if not mejor:
        return []
    q = min(mejor, key=lambda x: mejor[x][0])
    par = []
    while q is not None:
        par.append(q)
        q = mejor[q][1]
    return par[::-1]


def main():
    rng = np.random.default_rng(0)
    res, det = [], []
    for n, rel in RES.items():
        c = ref.CRUDOS / rel
        log = (c / "Log_file.txt").read_text(encoding="latin-1")
        fr = np.array([int(x) for x in re.search(r"\(frames\):\s*([\d,\s]+?)\s*Elapsed", log)[1].split(",")])
        con, ov = np.loadtxt(c / "contraction.txt"), np.loadtxt(c / "Overview-results.txt")
        assert len(fr) == len(ov) and np.abs(con[fr, 1] - ov[:, 7]).max() < .002   # el fotograma es el del pico
        amp = ov[:, 8]
        df = pd.read_excel(buscar_serie(ref.PROCESADOS / n), sheet_name="diagnostics")
        t = df.time_s.to_numpy(float)
        a = cr.analizar(df, "center_px", None, None, None, 1.5, separar=False)     # el conteo no usa el tren
        D = len(df) - len(con)
        fv = np.minimum(np.round(fr * len(df) / len(con)).astype(int), len(df) - 1)  # faltan de forma pareja
        fila = {"video": n, "reportable": bool(a["conteo_reportable"]), "fotogramas_video": len(df),
                "fotogramas_MM": len(con), "faltan": D, "picos_MM": len(fr),
                "avisos_MM": len(re.findall(r"false at peak: \d+", log)),
                "picos_MM_con_aviso": len(set(re.findall(r"false at peak: (\d+)", log)))}
        if fila["reportable"]:
            pe = np.asarray(a["_picos"], int)
            r = np.asarray(a["_r"])
            rango = pd.Series(-amp).rank(method="min").to_numpy(int)
            for tol in (4, TOL, 15):
                fila[f"coinciden_tol{tol}"] = len(emparejar(pe, fr, D, tol))
            crudo = np.abs(t[pe][:, None] - fr[None] / 30)
            fila["a_menos_0.27s_sin_corregir"] = int((crudo.min(1) <= TOL / 30).sum())
            err = np.array([t[pe[i]] - t[fv[j]] for i, j in emparejar(pe, fr, D)])
            fila.update(error_max_sin_corregir_s=max(abs(t[pe[i]] - fr[j] / 30) for i, j in emparejar(pe, fr, D)),
                        error_mediano_corregido_s=np.median(err), error_max_corregido_s=np.abs(err).max())
            az = [len(emparejar(np.sort((pe + u) % len(df)), fr, D)) for u in rng.integers(60, len(df) - 60, 300)]
            fila.update(azar_media=np.mean(az), p_azar=(1 + np.sum(np.array(az) >= len(emparejar(pe, fr, D)))) / 301)
            par = emparejar(pe, fr, D)
            mj, mi = {j: i for i, j in par}, {i: j for i, j in par}
            fila.update(este_metodo=len(pe), coinciden=len(par), solo_MM=len(fr) - len(par),
                        solo_este=len(pe) - len(par),
                        rangos_MM=" ".join(map(str, sorted(rango[j] for j in mj))),
                        amp_MM_coinciden_min=amp[list(mj)].min(),
                        amp_MM_solo_max=np.delete(amp, list(mj)).max(),
                        amp_MM_solo_mediana=np.median(np.delete(amp, list(mj))),
                        desfases=" ".join(str(pe[i] - fr[j]) for i, j in par))
            for j in range(len(fr)):
                i = mj.get(j)
                det.append({"video": n, "origen": "solo MuscleMotion" if i is None else "ambos",
                            "fotograma_MM": fr[j], "t_MM_s": fr[j] / 30, "t_corregido_s": t[fv[j]], "t_real_min_s": t[fr[j]],
                            "t_real_max_s": t[min(fr[j] + D, len(t) - 1)], "amp_MM": amp[j], "rango_MM": rango[j],
                            "t_este_s": np.nan if i is None else t[pe[i]],
                            "amp_este_px": np.nan if i is None else r[pe[i]],
                            "desfase_fotogramas": np.nan if i is None else pe[i] - fr[j]})
            for i in range(len(pe)):
                if i not in mi:
                    det.append({"video": n, "origen": "solo este metodo", "t_este_s": t[pe[i]], "amp_este_px": r[pe[i]]})
        res.append(fila)
    R, Dt = pd.DataFrame(res).round(4), pd.DataFrame(det).round(3)
    R.to_csv(AQUI / "resumen.csv", index=False)
    Dt.to_csv(AQUI / "picos.csv", index=False)
    pd.set_option("display.width", 220, "display.max_columns", 50, "display.max_rows", 300)
    print(R.T.to_string())
    print(Dt[Dt.origen != "solo MuscleMotion"].to_string())
    print(Dt[(Dt.origen == "solo MuscleMotion")].sort_values(["video", "amp_MM"]).groupby("video").tail(3).to_string())


if __name__ == "__main__":
    main()
