"""Medicion 9, PROPUESTA (no implementada): escalera de ventanas mas larga.

Hoy, si ninguna contraccion es "clara" con la ventana provisoria de 10 s, se prueban ventanas de
2, 3, 4 y 6 s (WIN_ESCALERA). Una contraccion con meseta de 6 s no se ve con ninguna. Aca se
prueba, EN MEMORIA (cr.WIN_ESCALERA cambiado solo en este proceso), la escalera
2, 3, 4, 6, 9, 12, 18 s, y se compara contra la vigente en:
  1. los sinteticos de correr.py de 3, 4 y 6 s;
  2. 10 series de SOLO RUIDO de 150 s (con y sin deriva): no tiene que aparecer ningun conteo
     reportable;
  3. los 20 videos de referencia: no tiene que cambiar nada.

Uso:  python data/_mediciones_fases/m09_contracciones_largas/propuesta_escalera.py   (~3 min)
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
for p in (AQUI, RAIZ, RAIZ / "scripts", RAIZ / "tests"):
    sys.path.insert(0, str(p))
import correr as c                              # noqa: E402
import contraction_report as cr                # noqa: E402
import referencia as ref                       # noqa: E402
from src.output_paths import buscar_serie      # noqa: E402

warnings.filterwarnings("ignore")
VIGENTE = cr.WIN_ESCALERA
LARGA = (2.0, 3.0, 4.0, 6.0, 9.0, 12.0, 18.0)


def correr(df, escalera):
    cr.WIN_ESCALERA = escalera
    try:
        return cr.analizar(df, "center_px", None, None, None, 1.5, separar=False)
    finally:
        cr.WIN_ESCALERA = VIGENTE


def fila(a):
    return {"eventos": a["n_eventos"], "reportable": a["conteo_reportable"],
            "ventana_s": a["win_s_usado"], "origen": a["ventana_origen"]}


def main():
    filas = []
    for D in [3.0, 4.0, 6.0]:
        sep = max(10.0, 3 * D + 6)
        t0s = 5.0 + sep * np.arange(c.N_EV)
        t = np.arange(int((t0s[-1] + D + 8.0) * c.FPS)) / c.FPS
        for forma in c.FORMAS:
            for A in c.AMPLITUDES:
                senal = sum(c.evento(t, x, D, A * c.RUIDO, forma) for x in t0s)
                for der in c.DERIVA:
                    deriva = 10 * c.RUIDO * np.sin(2 * np.pi * t / 60.0) if der else 0.0
                    for sem in c.SEMILLAS:
                        v = 120 + senal + deriva + np.random.default_rng(sem).normal(0, c.RUIDO, len(t))
                        df = pd.DataFrame({"time_s": t, "center_px": v,
                                           "thickness_px": np.full(len(t), 80.0)})
                        for nom, esc in (("vigente", VIGENTE), ("larga", LARGA)):
                            filas.append({"caso": "sintetico", "duracion_s": D, "forma": forma,
                                          "A_ruido": A, "deriva": der, "semilla": sem,
                                          "escalera": nom, **fila(correr(df, esc))})
        print(f"  D={D} listo", flush=True)
    t = np.arange(int(150 * c.FPS)) / c.FPS
    for sem in range(5):
        for der in c.DERIVA:
            deriva = 10 * c.RUIDO * np.sin(2 * np.pi * t / 60.0) if der else 0.0
            v = 120 + deriva + np.random.default_rng(50 + sem).normal(0, c.RUIDO, len(t))
            df = pd.DataFrame({"time_s": t, "center_px": v, "thickness_px": np.full(len(t), 80.0)})
            for nom, esc in (("vigente", VIGENTE), ("larga", LARGA)):
                filas.append({"caso": "solo_ruido", "deriva": der, "semilla": sem,
                              "escalera": nom, **fila(correr(df, esc))})
    print("  solo ruido listo", flush=True)
    for nombre in ref.TODOS:
        df = pd.read_excel(buscar_serie(ref.PROCESADOS / nombre), sheet_name=0)
        for nom, esc in (("vigente", VIGENTE), ("larga", LARGA)):
            filas.append({"caso": "referencia", "video": nombre, "escalera": nom,
                          **fila(correr(df, esc))})
    pd.DataFrame(filas).to_csv(AQUI / "propuesta_escalera.csv", index=False)
    print("FIN")


if __name__ == "__main__":
    main()
