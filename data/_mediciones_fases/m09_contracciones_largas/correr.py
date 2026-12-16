"""Medicion 9 (pendientes, 2026-12-16): CONTRACCIONES LARGAS (> 2 s).

La ventana de la deriva sale de la duracion de las contracciones claras, medida con una ventana
provisoria de 10 s (duracion_eventos); si no hay claras, escalera 2-3-4-6 s. La prueba sintetica
de E5 llego a 2 s. Aca: sinteticos de 0.5 (referencia), 1, 2, 3, 4 y 6 s.

Serie: 30 fps, ruido normal 0.05 px, 6 contracciones hacia +, separadas max(10 s, 3 x D + 6 s).
- Formas: "meseta" (sube en ~0.15 s, se queda D s, baja en ~0.15 s; como test_deriva) y
  "lenta" (sube lineal en 0.3 D, baja lineal en 0.7 D: dura D en total).
- Amplitud: 10, 15, 25, 40 x ruido.
- Con y sin deriva lenta (seno de 60 s y 10 x ruido de amplitud).
- 3 semillas de ruido.
Deteccion ENTERA y automatica (contraction_report.analizar, sin separacion por ritmo).
Se anota la ventana elegida y su origen, la duracion medida, conteo, reportable, cuantas de las 6
se detectan, eventos de mas, y la amplitud medida / amplitud real (si la ventana se come el evento).

No toca src/ ni scripts/: solo los llama.

Uso:  python data/_mediciones_fases/m09_contracciones_largas/correr.py   (~5 min)
"""
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts"))
import contraction_report as cr                # noqa: E402

warnings.filterwarnings("ignore")

FPS, RUIDO, N_EV = 30.0, 0.05, 6
DURACIONES = [0.5, 1.0, 2.0, 3.0, 4.0, 6.0]
FORMAS = ["meseta", "lenta"]
AMPLITUDES = [10, 15, 25, 40]
DERIVA = [False, True]
SEMILLAS = [0, 1, 2]
TOL_S = 0.3


def evento(t, t0, D, A, forma):
    if forma == "meseta":
        return A / (1 + np.exp(-(t - t0) / 0.05)) / (1 + np.exp((t - (t0 + D)) / 0.05))
    sub = 0.3 * D
    y = np.zeros_like(t)
    s = (t >= t0) & (t < t0 + sub)
    y[s] = A * (t[s] - t0) / sub
    b = (t >= t0 + sub) & (t < t0 + D)
    y[b] = A * (1 - (t[b] - t0 - sub) / (D - sub))
    return y


def main():
    filas = []
    t_ini = time.time()
    for D in DURACIONES:
        sep = max(10.0, 3 * D + 6)
        t0s = 5.0 + sep * np.arange(N_EV)
        dur_total = t0s[-1] + D + 8.0
        t = np.arange(int(dur_total * FPS)) / FPS
        for forma in FORMAS:
            for A in AMPLITUDES:
                senal = sum(evento(t, x, D, A * RUIDO, forma) for x in t0s)
                for der in DERIVA:
                    deriva = 10 * RUIDO * np.sin(2 * np.pi * t / 60.0) if der else 0.0
                    for sem in SEMILLAS:
                        rng = np.random.default_rng(sem)
                        v = 120 + senal + deriva + rng.normal(0, RUIDO, len(t))
                        df = pd.DataFrame({"time_s": t, "center_px": v,
                                           "thickness_px": np.full(len(t), 80.0)})
                        a = cr.analizar(df, "center_px", None, None, None, 1.5, separar=False)
                        pk = np.asarray(a["_picos"], int)
                        td = t[pk]
                        # una contraccion esta detectada si hay un pico DENTRO de ella (+- TOL)
                        dentro = np.zeros(len(pk), bool)
                        det, amps, dobles = 0, [], 0
                        for x in t0s:
                            en = (td >= x - TOL_S) & (td <= x + D + TOL_S)
                            if en.any():
                                det += 1
                                dobles += int(en.sum()) - 1
                                amps.append(float(np.max(a["_r"][pk[en]])) / (A * RUIDO))
                            dentro |= en
                        filas.append({
                            "duracion_s": D, "forma": forma, "A_ruido": A, "deriva": der,
                            "semilla": sem, "ventana_s": a["win_s_usado"],
                            "ventana_origen": a["ventana_origen"],
                            "duracion_medida_s": a.get("duracion_max_s"),
                            "signo_ok": a["signo"] == 1, "eventos": a["n_eventos"],
                            "reportable": a["conteo_reportable"], "k_usado": a["k_usado"],
                            "detectadas": det, "dobles": dobles,
                            "extra": int((~dentro).sum()),
                            "amp_medida_sobre_real": float(np.median(amps)) if amps else np.nan,
                            "motivo": a["meseta_motivo"]})
            print(f"  D={D} {forma} listo ({time.time() - t_ini:.0f} s)", flush=True)
        pd.DataFrame(filas).to_csv(AQUI / "corridas.csv", index=False)
    print("FIN")


if __name__ == "__main__":
    main()
