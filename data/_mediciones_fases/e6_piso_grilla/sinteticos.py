"""MEDICION (solo LEE, no toca el programa): ¿el piso de 2 eventos tiene respaldo? (paso 8, E6).

Series sinteticas de 70 s a 30 fps, por la deteccion ENTERA de contraction_report.analizar (como
tests/test_deteccion.py), con piso 1 (hoy), 2 y 3. El piso se aplica igual que en medir.py.

Escenarios (ruido sigma = 0.04 px, blanco rho=0 y correlacionado rho=0.6; y colas pesadas t de
Student con 3 grados de libertad):
  ruido puro                        no hay nada: todo conteo reportable es falso
  1 / 2 sacudidas (A x sigma)       saltos de 2 fotogramas en un solo sentido: NO son contracciones
  1 / 2 / 3 eventos reales          pulsos tipo 491 (subida 0.3 s, meseta 0.7 s), A x sigma
Se cuenta en que fraccion de las series sale "conteo reportable" y con cuantos eventos.

    python data/_mediciones_fases/e6_piso_grilla/sinteticos.py [n_semillas]
"""
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).parent
RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts"))
import contraction_report as cr  # noqa: E402

FPS, DUR, SIGMA = 30.0, 70.0, 0.04
ORIG = cr.elegir_k_meseta
PISOS = (1, 2, 3)


def ruido(n, rng, tipo):
    if tipo == "t3":
        return SIGMA * rng.standard_t(3, n) / np.sqrt(3)
    rho = 0.6 if tipo == "rho0.6" else 0.0
    e = rng.normal(0, SIGMA * np.sqrt(1 - rho ** 2), n)
    x = np.empty(n)
    x[0] = rng.normal(0, SIGMA)
    for i in range(1, n):
        x[i] = rho * x[i - 1] + e[i]
    return x


def pulso491(t, t0, A):
    y = np.zeros_like(t)
    s = (t >= t0) & (t < t0 + 0.3)
    y[s] = A * (t[s] - t0) / 0.3
    m = (t >= t0 + 0.3) & (t < t0 + 1.0)
    y[m] = A
    b = t >= t0 + 1.0
    y[b] = A * 0.5 ** ((t[b] - t0 - 1.0) / 0.1)
    return y


def serie(esc, A, sem, tipo):
    rng = np.random.default_rng(sem)
    t = np.arange(0, DUR, 1 / FPS)
    y = np.zeros_like(t)
    cuantos = int(esc[0]) if esc[0].isdigit() else 0
    tiempos = np.sort(rng.uniform(5, DUR - 5, cuantos)) if cuantos else []
    for t0 in tiempos:
        if "sacudida" in esc:
            i = int(t0 * FPS)
            y[i:i + 2] += A * SIGMA
        else:
            y += pulso491(t, t0, A * SIGMA)
    return t, 400.0 + y + ruido(len(t), rng, tipo)


def correr(args):
    esc, A, sem, tipo = args
    t, v = serie(esc, A, sem, tipo)
    df = pd.DataFrame({"time_s": t, "center_px": v, "thickness_px": 250 + 0 * t})
    fila = {"escenario": esc, "A_sigma": A, "semilla": sem, "ruido": tipo}
    for piso in PISOS:
        def elegir(estab, *a, **kw):
            e = estab.copy()
            e.loc[e["eventos"] < piso, "falsos_control"] = 10 ** 6
            return ORIG(e, *a, **kw)
        cr.elegir_k_meseta = elegir
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = cr.analizar(df, "center_px", None, None, None, 1.5, separar=False)
        fila[f"rep_p{piso}"] = bool(r["conteo_reportable"])
        fila[f"n_p{piso}"] = int(r["n_eventos"] or 0)
    cr.elegir_k_meseta = ORIG
    return fila


ESCENARIOS = [("ruido puro", 0)] + [(f"{c} sacudida{'s' if c > 1 else ''}", A)
                                     for c in (1, 2) for A in (8, 15, 30)] \
             + [(f"{c} evento{'s' if c > 1 else ''} real{'es' if c > 1 else ''}", A)
                for c in (1, 2, 3) for A in (8, 15, 30)]

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    trabajos = [(e, A, s, tipo) for e, A in ESCENARIOS for tipo in ("rho0", "rho0.6", "t3")
                for s in range(n)]
    with ProcessPoolExecutor() as ex:
        filas = list(ex.map(correr, trabajos, chunksize=8))
    t = pd.DataFrame(filas)
    t.to_csv(AQUI / "sinteticos_detalle.csv", index=False)
    g = t.groupby(["escenario", "A_sigma"], sort=False)
    res = pd.DataFrame({
        "series": g.size(),
        **{f"reportable piso {p} (%)": g[f"rep_p{p}"].mean().mul(100).round(1) for p in PISOS},
        "rep. con 1 ev, piso 1 (%)": g[["rep_p1","n_p1","rep_p2","n_p2"]].apply(lambda d: 100 * ((d.rep_p1) & (d.n_p1 == 1)).mean()).round(1),
        "rep. con 2 ev, piso 2 (%)": g[["rep_p1","n_p1","rep_p2","n_p2"]].apply(lambda d: 100 * ((d.rep_p2) & (d.n_p2 == 2)).mean()).round(1),
    }).reset_index()
    res.to_csv(AQUI / "sinteticos.csv", index=False)
    pd.set_option("display.width", 250)
    print(res.to_string(index=False))
