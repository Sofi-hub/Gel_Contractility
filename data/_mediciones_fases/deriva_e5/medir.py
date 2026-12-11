"""MEDICION E5 (paso 7 de docs/revision-general-2026-11.md). NO cambia el programa: las
variantes reemplazan `contraction_report.ventana_deriva` solo dentro de este script.

Problema: la ventana de la deriva (>= 3 x el evento mas largo, minimo 2 s) mide la
duracion solo con eventos >= 10 x ruido. Si ninguno llega, queda en 2 s sin aviso, y con
eventos de ~1 s la mediana de 2 s "baja con el evento" (tests/test_deriva.py: 0 de 5).

Variantes:
  A    actual.
  B8   igual, pero la duracion se mide con eventos >= 8 x ruido (en vez de 10).
  B6   idem con 6 x ruido.
  C    si no se pudo medir la duracion (ningun evento claro), escalera de ventanas
       2 -> 3 -> 4 -> 6 s: la primera cuyo conteo tiene meseta (0 falsos de control) y es
       el mismo con 0.75 / 1 / 1.5 x. Si ninguna, 2 s (como hoy). Con duracion medida, igual que A.
  D    = A en numeros; solo cuenta en cuantos casos se dispararia un aviso nuevo
       ("no se pudo medir la duracion de los eventos: ventana en 2 s").

    python data/_mediciones_fases/deriva_e5/medir.py

Salidas: tabla_sinteticos.csv, tabla_videos.csv (en esta carpeta) y resumen en consola.
"""
from __future__ import annotations
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
AQUI = Path(__file__).parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts"))
sys.path.insert(0, str(RAIZ / "tests"))
import contraction_report as cr  # noqa: E402
import referencia as ref  # noqa: E402

ORIGINAL = cr.ventana_deriva
ESCALERA = (2.0, 3.0, 4.0, 6.0)


def _ventana(win, d):
    return {"win_s": float(np.ceil(win * 10) / 10), **d}


def ventana_k(k_claro):
    def f(v, fps):
        d = cr.duracion_eventos(v, fps, k_claro=k_claro)
        dmax = d["duracion_max_s"]
        return _ventana(cr.WIN_MIN_S if not np.isfinite(dmax)
                        else max(cr.WIN_MIN_S, cr.WIN_FACTOR * dmax), d)
    return f


def ventana_escalera(v, fps):
    base = ORIGINAL(v, fps)
    if np.isfinite(base["duracion_max_s"]):
        return base
    for w in ESCALERA:
        conteos = {cr._contar(v, fps, f * w, None) for f in cr.WIN_ESTABILIDAD}
        if len(conteos) == 1 and None not in conteos:
            return {**base, "win_s": w}
    return base


VARIANTES = {"A": ORIGINAL, "B8": ventana_k(8.0), "B6": ventana_k(6.0), "C": ventana_escalera}


def correr(df, variante, frecuencia=None):
    cr.ventana_deriva = VARIANTES[variante]
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = cr.analizar(df, "center_px", None, None, None, 1.5,
                            frecuencia_estimulo=frecuencia)
    finally:
        cr.ventana_deriva = ORIGINAL
    picos = r["_picos"]
    return {"win": r["win_s_usado"], "n": int(r["n_eventos"]),
            "rep": bool(r["conteo_reportable"]),
            "amp": float(np.median(np.asarray(r["_r"])[picos])) if len(picos) else np.nan,
            "falsos": int(len(r["_falsos"])),
            "dur_medida": bool(np.isfinite(r["duracion_evento_max_s"])),
            "por_ventana": r["conteo_por_ventana"]}


# ------------------------------------------------------------------ sinteticos
FPS, RUIDO = 30.0, 0.05


def sintetico(dur, veces, al_inicio=False, seed=3):
    t = np.arange(int(60 * FPS)) / FPS
    a = veces * RUIDO
    centros = list(np.arange(8, 58, 10.0))
    if al_inicio:
        centros[0] = dur / 2 + 0.3          # el primero empieza a 0.3 s
    v = np.zeros_like(t)
    for c in centros:
        v += a / (1 + np.exp(-(t - (c - dur / 2)) / 0.05)) / (1 + np.exp((t - (c + dur / 2)) / 0.05))
    v += np.random.default_rng(seed).normal(0, RUIDO, len(t))
    return pd.DataFrame({"time_s": t, "center_px": 120 + v, "thickness_px": np.full(len(t), 80.0)}), a


def sinteticos():
    filas = []
    for al_inicio in (False, True):
        for dur in (0.3, 0.6, 1.2, 2.0):
            for veces in (6, 8, 10, 15):
                for seed in (3, 4, 5):
                    df, a = sintetico(dur, veces, al_inicio, seed)
                    for var in VARIANTES:
                        r = correr(df, var)
                        filas.append({"al_inicio": al_inicio, "dur_s": dur, "veces_ruido": veces,
                                      "seed": seed, "variante": var, "win_s": r["win"],
                                      "n": r["n"], "reportable": r["rep"],
                                      "amp_rel": r["amp"] / a if np.isfinite(r["amp"]) else np.nan,
                                      "dur_medida": r["dur_medida"]})
    # control: sin eventos (solo ruido) -> nunca deberia salir conteo confiable > 0
    for seed in range(10):
        t = np.arange(int(60 * FPS)) / FPS
        v = np.random.default_rng(100 + seed).normal(0, RUIDO, len(t))
        df = pd.DataFrame({"time_s": t, "center_px": 120 + v, "thickness_px": np.full(len(t), 80.0)})
        for var in VARIANTES:
            r = correr(df, var)
            filas.append({"al_inicio": False, "dur_s": 0, "veces_ruido": 0, "seed": seed,
                          "variante": var, "win_s": r["win"], "n": r["n"],
                          "reportable": r["rep"], "amp_rel": np.nan, "dur_medida": r["dur_medida"]})
    return pd.DataFrame(filas)


# ------------------------------------------------------------------ videos
def videos():
    casos = [(n, ref.PROCESADOS / n, fr) for n, (_v, _a, fr) in ref.TODOS.items()]
    for z in ("005", "007", "011", "014", "017"):
        casos.append((f"Zelie_{z}", AQUI / "series_zelie" / f"Zelie_Video_{z}", None))
    filas = []
    for nombre, carpeta, fr in casos:
        serie = next(carpeta.glob("serie_temporal_*.xlsx"), None)
        if serie is None:
            print(f"  (sin serie: {nombre})")
            continue
        df, _ = ref.leer_serie(serie)
        for var in VARIANTES:
            r = correr(df, var, fr)
            filas.append({"video": nombre, "variante": var, "win_s": r["win"], "n": r["n"],
                          "reportable": r["rep"], "amp_px": r["amp"], "dur_medida": r["dur_medida"],
                          "por_ventana": r["por_ventana"]})
        print(f"  {nombre}: " + "  ".join(
            f"{f['variante']} {f['win_s']:g}s {f['n']}{'' if f['reportable'] else ' NR'}"
            for f in filas[-len(VARIANTES):]), flush=True)
    return pd.DataFrame(filas)


if __name__ == "__main__":
    print("== sinteticos ==", flush=True)
    s = sinteticos()
    s.to_csv(AQUI / "tabla_sinteticos.csv", index=False)
    g = (s[s.veces_ruido > 0]
         .assign(ok=lambda d: d.reportable & (d.n == 5))
         .groupby(["al_inicio", "dur_s", "veces_ruido", "variante"])
         .agg(win=("win_s", "median"), ok=("ok", "sum"), amp_rel=("amp_rel", "median"))
         .unstack("variante"))
    with pd.option_context("display.width", 200, "display.max_rows", 200):
        print(g)
    ruido = s[s.veces_ruido == 0]
    print("\nsolo ruido, conteo confiable con > 0 eventos (de 10):")
    print(ruido.assign(m=ruido.reportable & (ruido.n > 0)).groupby("variante")["m"].sum())
    print("\n== videos ==", flush=True)
    v = videos()
    v.to_csv(AQUI / "tabla_videos.csv", index=False)
