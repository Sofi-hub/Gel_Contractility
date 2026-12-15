"""Medicion 1 (pendientes, 2026-12-15): SENSIBILIDAD de la deteccion.

Se suman contracciones sinteticas de amplitud conocida (f x ruido) a la serie
center_px REAL de cada uno de los 11 videos, en tramos lejos (> 2 s) de los
eventos que el metodo ya detecta, y se corre la deteccion ENTERA
(contraction_report.analizar: detrend automatico, escaneo de k, meseta).
No toca src/ ni scripts/: solo los llama.

Por corrida se anota: cuantas sinteticas se detectan, si los eventos reales
siguen detectados, cuantos eventos nuevos aparecen que no son ni reales ni
sinteticos, si el conteo sigue reportable y el k elegido.

Uso:  python data/_mediciones_fases/m01_sensibilidad/correr.py [--rapido]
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

warnings.filterwarnings("ignore")

FACTORES = [4, 6, 8, 10, 12, 14, 16, 18, 20, 24, 28, 32, 40]         # amplitud = f x ruido del video
FORMAS = {"rapida": (0.07, 0.10), "lenta": (0.30, 0.20)}   # (subida s, RT50 s)
SEMILLAS = [0, 1, 2, 3, 4]
N_INY = 6                                      # sinteticas por corrida
LEJOS_S = 2.0                                  # distancia minima a un evento real
SEP_S = 4.0                                    # separacion entre sinteticas
TOL_S = 0.25                                   # tolerancia para emparejar picos


def pulso(t, t0, subida, rt50, A):
    y = np.zeros_like(t)
    s = (t >= t0) & (t < t0 + subida)
    y[s] = A * (t[s] - t0) / subida
    b = t >= t0 + subida
    y[b] = A * 0.5 ** ((t[b] - t0 - subida) / rt50)
    return y


def emparejar(t_det, t_ref, tol):
    """Cuantos de t_ref tienen un t_det a <= tol (cada detectado se usa una vez)."""
    usados = np.zeros(len(t_det), bool)
    n = 0
    for x in t_ref:
        if len(t_det) == 0:
            break
        d = np.abs(t_det - x)
        d[usados] = np.inf
        j = int(np.argmin(d))
        if d[j] <= tol:
            usados[j] = True
            n += 1
    return n, usados


def elegir_posiciones(t, ok, t_reales, rng, subida):
    lejos = np.ones_like(t, bool) & ok
    for x in t_reales:
        lejos &= np.abs(t - x) > LEJOS_S
    # dejar 2 s en los bordes del video (la mediana movil ahi es menos confiable)
    lejos &= (t > t[0] + 2) & (t < t[-1] - 3)
    cand = t[lejos]
    rng.shuffle(cand)
    elegidas = []
    for x in cand:
        if all(abs(x - e) > SEP_S for e in elegidas):
            elegidas.append(x)
        if len(elegidas) == N_INY:
            break
    return np.sort(np.array(elegidas))


def main():
    rapido = "--rapido" in sys.argv
    factores = [3, 6] if rapido else FACTORES
    semillas = [0] if rapido else SEMILLAS
    filas, base_filas = [], []
    for nombre in ref.VIDEOS:
        df = pd.read_excel(buscar_serie(ref.PROCESADOS / nombre), sheet_name=0)
        t = df["time_s"].to_numpy(float)
        v0 = df["center_px"].to_numpy(float)
        ok = np.isfinite(v0)
        t0c = time.time()
        a0 = cr.analizar(df, "center_px", None, None, None, 1.5, separar=False)
        dt = time.time() - t0c
        picos0 = np.asarray(a0["_picos"], int)
        t_reales = t[picos0]
        m = a0["ruido_canal_px"]
        signo = a0["signo"]
        amp_real = a0["_r"][picos0] / m if len(picos0) else np.array([])
        base_filas.append({
            "video": nombre, "eventos": a0["n_eventos"], "reportable": a0["conteo_reportable"],
            "k_usado": a0["k_usado"], "ruido_px": m, "signo": signo,
            "amp_real_sobre_ruido_min": float(np.min(amp_real)) if len(amp_real) else np.nan,
            "amp_real_sobre_ruido_mediana": float(np.median(amp_real)) if len(amp_real) else np.nan,
            "seg_por_corrida": dt})
        print(f"{nombre}: {a0['n_eventos']} ev, rep={a0['conteo_reportable']}, k={a0['k_usado']:.2f}, "
              f"ruido={m:.4f} px, {dt:.1f} s", flush=True)
        for forma, (sub, rt50) in FORMAS.items():
            for sem in semillas:
                rng = np.random.default_rng(1000 * sem + sum(nombre.encode()) % 997)
                pos = elegir_posiciones(t, ok, t_reales, rng, sub)
                for f in factores:
                    A = f * m
                    y = sum(pulso(t, x, sub, rt50, A) for x in pos)
                    df2 = df.copy()
                    df2["center_px"] = v0 + signo * y
                    a = cr.analizar(df2, "center_px", None, None, None, 1.5, separar=False)
                    pk = np.asarray(a["_picos"], int)
                    td = t[pk]
                    # instante del pico sintetico ~ final de la subida
                    n_sin, us_s = emparejar(td, pos + sub, TOL_S + sub)
                    resto = td[~us_s]
                    n_real, us_r = emparejar(resto, t_reales, TOL_S)
                    filas.append({
                        "video": nombre, "forma": forma, "semilla": sem, "f": f, "A_px": A,
                        "inyectadas": len(pos), "detectadas": n_sin,
                        "reales_base": len(t_reales), "reales_conservadas": n_real,
                        "extra": int((~us_r).sum()), "signo_igual": a["signo"] == signo,
                        "reportable": a["conteo_reportable"], "k_usado": a["k_usado"],
                        "eventos_total": a["n_eventos"]})
                print(f"   {forma} sem {sem} listo", flush=True)
        pd.DataFrame(base_filas).to_csv(AQUI / "base.csv", index=False)
        pd.DataFrame(filas).to_csv(AQUI / "corridas.csv", index=False)
    print("FIN")


if __name__ == "__main__":
    main()
