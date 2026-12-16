"""Medicion 7 (pendientes, 2026-12-16): SENTIDO de la contraccion con sacudidas hacia el otro lado.

Hoy el sentido (signo) se elige por mayoria: cuantos fotogramas se apartan > 4 x ruido hacia
cada lado (contraction_report._signo_evento). Si hay mas fotogramas de sacudida hacia un lado
que de contraccion hacia el otro, el sentido sale al reves. Se mide:

A. SINTETICOS PUROS (90 s, 30 fps, ruido normal 0.05 px): 6 contracciones cada 14 s hacia +
   (rapida: subida 0.07 s, RT50 0.10 s; lenta: subida 0.30 s, RT50 0.20 s), de 15 o 25 x ruido.
   Sacudidas hacia -, en cantidad M = 0, 6, 12, 24, 48, de S = 10, 20, 40 x ruido, de dos formas:
   "corta" (subida 0.03 s, RT50 0.03 s: 2-3 fotogramas) y "media" (subida 0.10 s, RT50 0.20 s,
   del largo de una contraccion). Posiciones al azar a > 1 s de toda contraccion. 3 semillas.
B. SERIE REAL de los 7 reportables (como m01): se suman M = 6, 12, 24, 48 sacudidas "media" hacia
   el lado CONTRARIO al de sus contracciones, de S = 10, 20, 40 x ruido del video, a > 1 s de los
   eventos ya detectados. 2 semillas.

Deteccion ENTERA y automatica (contraction_report.analizar, sin separacion por ritmo).
No toca src/ ni scripts/: solo los llama.

C. PROPUESTA medida, no implementada: aviso si TAMBIEN hay meseta hacia el lado contrario
   (misma regla, columnas cambiadas). Se anota en A y B, y en los 20 de referencia (falsas alarmas).

Uso:  python data/_mediciones_fases/m07_sentido_sacudidas/correr.py   (~5 min)
"""
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
for p in (RAIZ, RAIZ / "scripts", RAIZ / "tests"):
    sys.path.insert(0, str(p))
import referencia as ref                       # noqa: E402
import contraction_report as cr                # noqa: E402
from src.output_paths import buscar_serie      # noqa: E402
from src.estadistica import mad, detrend_median  # noqa: E402

warnings.filterwarnings("ignore")

FPS, RUIDO, DUR_S = 30.0, 0.05, 90.0
T_CONTR = np.arange(6.0, 84.0, 14.0)            # 6 contracciones
FORMAS_C = {"rapida": (0.07, 0.10), "lenta": (0.30, 0.20)}
FORMAS_S = {"corta": (0.03, 0.03), "media": (0.10, 0.20)}
A_C = [15, 25]
M_SAC = [0, 6, 12, 24, 48]
S_SAC = [10, 20, 40]
SEMILLAS_A = [0, 1, 2]
SEMILLAS_B = [0, 1]
REPORTABLES = ["Video_prueba", "Video_063_CTRL1_5V", "Video_268_EXP3_FAPS2_40V",
               "Video_466_EXP5_FAPS4_40V", "Video_583_EXP6_CTRL4_40V",
               "Video_491_EXP5_CTRL1_36HZ", "Video_476"]
TOL_S = 0.25


def pulso(t, t0, subida, rt50, A):
    y = np.zeros_like(t)
    s = (t >= t0) & (t < t0 + subida)
    y[s] = A * (t[s] - t0) / subida
    b = t >= t0 + subida
    y[b] = A * 0.5 ** ((t[b] - t0 - subida) / rt50)
    return y


def posiciones(t, ok, evitar, n, rng, lejos=1.0, sep=0.6):
    cand = t[ok & (t > t[0] + 1) & (t < t[-1] - 2)]
    for x in evitar:
        cand = cand[np.abs(cand - x) > lejos]
    cand = cand.copy()
    rng.shuffle(cand)
    out = []
    for x in cand:
        if all(abs(x - e) > sep for e in out):
            out.append(x)
        if len(out) == n:
            break
    return np.sort(np.array(out))


def emparejados(td, tref, tol):
    n, usado = 0, np.zeros(len(td), bool)
    for x in tref:
        if len(td) == 0:
            break
        d = np.abs(td - x)
        d[usado] = np.inf
        j = int(np.argmin(d))
        if d[j] <= tol:
            usado[j] = True
            n += 1
    return n


def lados(v, fps, win_s):
    """Lo mismo que mira _signo_evento: fotogramas > 4 x ruido hacia cada lado."""
    r = detrend_median(v, fps, win_s)
    m = mad(r)
    return int(np.sum(r > 4 * m)), int(np.sum(r < -4 * m))


def opuesta(a):
    """PROPUESTA (no implementada): la misma regla de la meseta, mirando el OTRO lado.
    Se usa el escaneo que ya hizo analizar con las columnas cambiadas: los eventos del
    lado opuesto pasan a ser el conteo, y los del lado elegido, el control."""
    e = a["estabilidad"].rename(columns={"eventos": "falsos_control", "falsos_control": "eventos"})
    return cr.elegir_k_meseta(e)


def medir(df, signo_real, t_contr, t_sac, sub_c, sub_s):
    a = cr.analizar(df, "center_px", None, None, None, 1.5, separar=False)
    t = df["time_s"].to_numpy(float)
    td = t[np.asarray(a["_picos"], int)]
    fps = 1.0 / float(np.median(np.diff(t)))
    arriba, abajo = lados(df["center_px"].to_numpy(float), fps, a["win_s_usado"])
    f_contr, f_sac = (arriba, abajo) if signo_real > 0 else (abajo, arriba)
    op = opuesta(a)
    return {"signo_ok": a["signo"] == signo_real, "eventos": a["n_eventos"],
            "meseta_opuesta": op["hay_meseta"], "eventos_opuesta": op.get("n_eventos"),
            "reportable": a["conteo_reportable"], "k_usado": a["k_usado"],
            "contr_detectadas": emparejados(td, t_contr + sub_c, TOL_S + sub_c),
            "sac_contadas": emparejados(td, t_sac + sub_s, TOL_S + sub_s),
            "fot_lado_contr": f_contr, "fot_lado_sac": f_sac,
            "motivo": a["meseta_motivo"]}


def parte_a():
    t = np.arange(int(DUR_S * FPS)) / FPS
    ok = np.ones_like(t, bool)
    filas = []
    for fc, (sc, rc) in FORMAS_C.items():
        for ac in A_C:
            base = sum(pulso(t, x, sc, rc, ac * RUIDO) for x in T_CONTR)
            for fs, (ss, rs) in FORMAS_S.items():
                for M in M_SAC:
                    for S in (S_SAC if M else [0]):
                        for sem in SEMILLAS_A:
                            rng = np.random.default_rng(100 * sem + M + S)
                            ruido = rng.normal(0, RUIDO, len(t))
                            ts = posiciones(t, ok, T_CONTR, M, rng) if M else np.array([])
                            sac = sum((pulso(t, x, ss, rs, S * RUIDO) for x in ts), np.zeros_like(t))
                            df = pd.DataFrame({"time_s": t, "center_px": 120 + base - sac + ruido,
                                               "thickness_px": np.full(len(t), 80.0)})
                            filas.append({"parte": "A", "forma_contr": fc, "A_contr": ac,
                                          "forma_sac": fs, "M_sac": M, "S_sac": S, "semilla": sem,
                                          **medir(df, +1, T_CONTR, ts, sc, ss)})
            print(f"  A {fc} {ac} listo", flush=True)
    return filas


def parte_b():
    ss, rs = FORMAS_S["media"]
    filas = []
    for nombre in REPORTABLES:
        df = pd.read_excel(buscar_serie(ref.PROCESADOS / nombre), sheet_name=0)
        t = df["time_s"].to_numpy(float)
        v0 = df["center_px"].to_numpy(float)
        ok = np.isfinite(v0)
        a0 = cr.analizar(df, "center_px", None, None, None, 1.5, separar=False)
        signo, m = a0["signo"], a0["ruido_canal_px"]
        t_reales = t[np.asarray(a0["_picos"], int)]
        fps = 1.0 / float(np.median(np.diff(t)))
        f0 = lados(v0, fps, a0["win_s_usado"])
        filas.append({"parte": "B", "video": nombre, "M_sac": 0, "S_sac": 0, "semilla": -1,
                      "signo_base": signo, "eventos_base": a0["n_eventos"],
                      "signo_ok": True, "eventos": a0["n_eventos"],
                      "reportable": a0["conteo_reportable"], "k_usado": a0["k_usado"],
                      "contr_detectadas": a0["n_eventos"], "sac_contadas": 0,
                      "fot_lado_contr": f0[0] if signo > 0 else f0[1],
                      "fot_lado_sac": f0[1] if signo > 0 else f0[0],
                      "meseta_opuesta": opuesta(a0)["hay_meseta"]})
        for M in M_SAC[1:]:
            for S in S_SAC:
                for sem in SEMILLAS_B:
                    rng = np.random.default_rng(1000 * sem + 7 * M + S + sum(nombre.encode()) % 997)
                    ts = posiciones(t, ok, t_reales, M, rng)
                    sac = sum(pulso(t, x, ss, rs, S * m) for x in ts)
                    df2 = df.copy()
                    df2["center_px"] = v0 - signo * sac
                    r = medir(df2, signo, t_reales, ts, 0.0, ss)
                    filas.append({"parte": "B", "video": nombre, "M_sac": M, "S_sac": S,
                                  "semilla": sem, "signo_base": signo,
                                  "eventos_base": a0["n_eventos"], **r})
        print(f"  B {nombre} listo", flush=True)
    return filas


def parte_c():
    """Los 20 de referencia, sin nada sumado: daria la propuesta falsas alarmas?"""
    filas = []
    for nombre in ref.TODOS:
        df = pd.read_excel(buscar_serie(ref.PROCESADOS / nombre), sheet_name=0)
        a = cr.analizar(df, "center_px", None, None, None, 1.5, separar=False)
        op = opuesta(a)
        filas.append({"video": nombre, "signo": a["signo"], "eventos": a["n_eventos"],
                      "reportable": a["conteo_reportable"], "meseta_opuesta": op["hay_meseta"],
                      "eventos_opuesta": op.get("n_eventos"), "motivo_opuesta": op["motivo"]})
    return filas


def main():
    t0 = time.time()
    a = parte_a()
    pd.DataFrame(a).to_csv(AQUI / "sinteticos.csv", index=False)
    b = parte_b()
    pd.DataFrame(b).to_csv(AQUI / "videos_reales.csv", index=False)
    pd.DataFrame(parte_c()).to_csv(AQUI / "referencia_20.csv", index=False)
    print(f"FIN ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
