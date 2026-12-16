"""Medicion 11 (pendientes, 2026-12-16): sensibilidad de las REGLAS de la separacion
estimuladas / espontaneas (src/rhythm_split.py) a sus valores fijados por criterio:

  captura minima   min_captura = 0.75   (75 % de los pulsos con respuesta)
  amplitud         AMP_COMPATIBLE = (0.5, 2.0)   (R5 sacar y R6 rescatar)
  busqueda         ventana_frac = 0.10  (dirigida: 0.9-1.1 x el periodo configurado)
  rescate          rescate_frac = 0.10  (R6: "dudosa" hasta +-10 % del periodo)

Se varia UNA regla por vez (las otras en su valor vigente).

A) Sinteticos (rs.separar directo, 30 fps, 70 s, 0.1 Hz configurado, periodo real 9.95-10.12 s,
   desvio de 15 ms): 7 escenarios x 12 semillas; se sabe cual es estimulada. Se anota si se
   confirma el tren y cuantas estimuladas se pierden o espontaneas se cuentan como estimuladas.
B) Videos: los 20 de tests/referencia.py con su serie vigente y su frecuencia de referencia,
   contraction_report.analizar entero (conteo igual; solo cambia la separacion).

No toca src/ ni scripts/: cambia EN MEMORIA, solo dentro de este proceso, rs.AMP_COMPATIBLE y
envuelve rs.separar para fijar los otros tres valores (analizar llama rs.separar por el modulo).

Uso:  python data/_mediciones_fases/m11_reglas_separacion/correr.py   (~20-40 min)
"""
import functools
import sys
import time
import warnings
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
for p in (RAIZ, RAIZ / "scripts", RAIZ / "tests"):
    sys.path.insert(0, str(p))
from src import rhythm_split as rs             # noqa: E402

warnings.filterwarnings("ignore")
RES = 1 / 30.0
DUR = 70.0
SEPARAR0 = rs.separar
AMP0 = rs.AMP_COMPATIBLE

VIGENTE = dict(min_captura=0.75, amp=(0.5, 2.0), ventana_frac=0.10, rescate_frac=0.10)
VARIANTES = [("vigente", {})]
VARIANTES += [(f"captura {c:g}", {"min_captura": c}) for c in (0.6, 0.67, 0.8, 0.9)]
VARIANTES += [(f"amplitud {lo:g}-{hi:g}", {"amp": (lo, hi)})
              for lo, hi in ((0.33, 3.0), (0.67, 1.5), (0.8, 1.25))]
VARIANTES += [(f"busqueda {v:g}", {"ventana_frac": v}) for v in (0.05, 0.2)]
VARIANTES += [(f"rescate {v:g}", {"rescate_frac": v}) for v in (0.05, 0.2)]


def aplicar(cambios):
    v = {**VIGENTE, **cambios}
    rs.AMP_COMPATIBLE = v["amp"]

    def sep(*a, **kw):
        kw.update(min_captura=v["min_captura"], ventana_frac=v["ventana_frac"],
                  rescate_frac=v["rescate_frac"])
        return SEPARAR0(*a, **kw)
    rs.separar = sep


def restaurar():
    rs.AMP_COMPATIBLE, rs.separar = AMP0, SEPARAR0


# ----------------------------------------------------------------- sinteticos
def q(x):
    return np.round(np.asarray(x, float) / RES) * RES


def espont(rng, tasa, lejos):
    n = rng.poisson(tasa * (DUR - 1))
    out = []
    while len(out) < n:
        x = rng.uniform(0.5, DUR - 0.5)
        if np.min(np.abs(np.r_[lejos, out, -99] - x)) > 0.4:
            out.append(x)
    return np.array(out)


def escenario(nombre, semilla):
    """Devuelve instantes, amplitudes y verdad (True = estimulada)."""
    rng = np.random.default_rng(1000 + semilla)
    T = rng.uniform(9.95, 10.12)
    fase = rng.uniform(3.0, 7.0)
    ran = fase + T * np.arange(6)
    a_tren = 6.8 * np.exp(rng.normal(0, 0.15, 6))
    responde = np.ones(6, bool)
    extra_t, extra_a = [], []
    tasa = 0.15
    if nombre == "falla 1 del medio":
        responde[2] = False
    elif nombre == "fallan 2 del medio":
        responde[[2, 3]] = False
    elif nombre == "fatiga":
        a_tren *= np.linspace(1.0, 0.35, 6)
    elif nombre == "intrusa en el pulso que falla":
        responde[3] = False
        extra_t = [ran[3] + rng.choice([-1, 1]) * rng.uniform(0.05, 0.6)]
        extra_a = [6.8 * rng.uniform(0.2, 0.45)]
    elif nombre == "solo espontaneas":
        responde[:] = False
        tasa = 0.3
    elif nombre == "espontaneas densas":
        tasa = 0.5
    est = ran[responde] + rng.normal(0, 0.015, responde.sum())
    esp = np.r_[espont(rng, tasa, np.r_[ran, extra_t]), extra_t]
    a_esp = np.r_[6.8 * rng.uniform(0.2, 1.5, len(esp) - len(extra_t)), extra_a]
    t = np.r_[est, esp]
    a = np.r_[a_tren[responde], a_esp]
    verdad = np.r_[np.ones(len(est), bool), np.zeros(len(esp), bool)]
    o = np.argsort(t)
    return q(t[o]), a[o], verdad[o]


ESCENARIOS = ["6 de 6", "falla 1 del medio", "fallan 2 del medio", "fatiga",
              "intrusa en el pulso que falla", "espontaneas densas", "solo espontaneas"]
N_SEM = 12


def tarea(args):
    var, cambios, esc, sem, frec = args
    t, a, verdad = escenario(esc, sem)
    aplicar(cambios)
    try:
        r = rs.separar(t, a, duracion_s=DUR, resolucion_s=RES, frecuencia_configurada_Hz=frec)
    finally:
        restaurar()
    g = np.asarray(r["grupo_por_evento"])
    est, dud = g == "estimulados", g == "estimulados_dudosos"
    return {"variante": var, "escenario": esc, "semilla": sem,
            "busqueda": "dirigida" if frec else "libre", "n_verdaderas": int(verdad.sum()),
            "tren": bool(r["hay_estimulacion"]), "n_estimuladas": int(est.sum()),
            "n_dudosas": int(dud.sum()),
            "perdidas": int((verdad & ~est & ~dud).sum()),
            "esp_como_estimulada": int((~verdad & est).sum()),
            "esp_como_dudosa": int((~verdad & dud).sum())}


def sinteticos():
    tareas = [(v, c, e, s, 0.1) for v, c in VARIANTES for e in ESCENARIOS for s in range(N_SEM)]
    tareas += [(v, c, e, s, None) for v, c in VARIANTES if "busqueda" not in v
               for e in ("6 de 6", "solo espontaneas") for s in range(N_SEM)]
    with Pool(4) as pool:
        filas = pool.map(tarea, tareas, chunksize=4)
    return pd.DataFrame(filas)


# ----------------------------------------------------------------- videos
def videos():
    import referencia as ref
    import contraction_report as cr
    from src.output_paths import buscar_serie
    filas = []
    for nombre, (_, _, frec) in ref.TODOS.items():
        df = pd.read_excel(buscar_serie(ref.PROCESADOS / nombre), sheet_name=0)
        for var, cambios in VARIANTES:
            aplicar(cambios)
            try:
                r = cr.analizar(df, "center_px", None, None, None, 1.5, frecuencia_estimulo=frec)
            finally:
                restaurar()
            rit = r.get("ritmo") or {}
            g = np.asarray(rit.get("grupo_por_evento", []))
            filas.append({"video": nombre, "frecuencia": frec[0] if frec else None,
                          "variante": var, "eventos": r["n_eventos"],
                          "reportable": r["conteo_reportable"],
                          "tren": bool(rit.get("hay_estimulacion", False)),
                          "n_estimuladas": rit.get("n_estimulados"),
                          "n_ranuras": rit.get("n_ranuras"),
                          "n_dudosas": int((g == "estimulados_dudosos").sum()),
                          "sacadas": len(rit.get("sacados_tiempo_amplitud", [])),
                          "periodo_s": rit.get("periodo_s"), "p": rit.get("p_valor"),
                          "estimuladas_idx": " ".join(map(str, np.flatnonzero(g == "estimulados"))),
                          "dudosas_idx": " ".join(map(str, np.flatnonzero(g == "estimulados_dudosos")))})
        print(f"{nombre}: listo", flush=True)
    return pd.DataFrame(filas)


def main():
    t0 = time.time()
    s = sinteticos()
    s.to_csv(AQUI / "sinteticos.csv", index=False)
    res = (s.groupby(["busqueda", "escenario", "variante"], sort=False)
           .agg(series=("tren", "size"), con_tren=("tren", "sum"),
                perdidas=("perdidas", "sum"), esp_como_estimulada=("esp_como_estimulada", "sum"),
                esp_como_dudosa=("esp_como_dudosa", "sum"), n_verdaderas=("n_verdaderas", "sum"))
           .reset_index())
    res.to_csv(AQUI / "sinteticos_resumen.csv", index=False)
    print(f"sinteticos: {len(s)} corridas ({time.time() - t0:.0f} s)", flush=True)
    v = videos()
    v.to_csv(AQUI / "videos.csv", index=False)
    print(f"FIN ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
