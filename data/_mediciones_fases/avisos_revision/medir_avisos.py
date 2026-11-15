"""Revisión 2026-11-15, paso 1: dónde cae el umbral de cada aviso nuevo, medido en los
11 de Tecnun + 9 de Andrés + 17 de Zelie ANTES de programar nada. Solo LEE: las series
ya guardadas en data/processed_data y el primer fotograma de cada video.

    python data/_mediciones_fases/avisos_revision/medir_avisos.py

Qué mide por video (tabla_avisos.csv):
  duracion_s            de la serie (aviso de video corto)
  cociente_orient       el guardado en la hoja resumen (aviso de orientación dudosa)
  dentro / fuera        brillo (gris) de la franja medida y de las dos bandas pegadas a
                        ella, en el primer fotograma (aviso de gel más oscuro que el fondo).
                        Franja = entre la mediana de y_top_px y de y_bottom_px, columnas de
                        la zona; se le saca 15 % del grosor por lado. Bandas = medio grosor
                        hacia afuera, a 15 % del borde.
  n_eventos, reportable, forzada_periodo_s
                        de la hoja resumen del reporte VIGENTE (no se recalcula)
  aviso_*               qué aviso salta en cada video con los umbrales elegidos

Además: las 8 series de Zelie medidas por textura con la franja fijada a mano
(zelie_17/forzada_1hz_series.npz), que son las que dan "1 contracción confiable".
"""
from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ)); sys.path.insert(0, str(RAIZ / "tests")); sys.path.insert(0, str(RAIZ / "scripts"))
import referencia as ref                 # noqa: E402
import contraction_report as cr          # noqa: E402
from src import io_utils                 # noqa: E402
import main as programa                  # noqa: E402
brillo_franja_y_fondo = programa.brillo_franja_y_fondo   # la misma función que usa el aviso
aviso_gel_oscuro = getattr(programa, "aviso_gel_oscuro", None)

PROC = RAIZ / "data/processed_data"
CRUDOS = RAIZ / "data/raw_videos"

videos = [("Tecnun", c, CRUDOS / v, f) for c, (v, _, f) in ref.VIDEOS.items()]
videos += [("Andres", f"{v}V_{n}", CRUDOS / f"Videos_Andres/{v}V/{n}.mp4", [0.1])
           for v in (10, 20, 40) for n in (1, 2, 3)]
videos += [("Zelie", f"Zelie_Video_{n:03d}", next(CRUDOS.glob(f"Zelie*/Zelie/Video_{n:03d}.mp4")), None)
           for n in range(1, 18)]


def resumen_guardado(carpeta: str) -> dict:
    """La hoja resumen del reporte VIGENTE (contracciones_<carpeta>.xlsx): los numeros
    que se informan hoy. No se recalcula nada (recalcular los 17 de Zelie, con ~100
    candidatos cada uno, tarda mas de 10 min por la prueba del tren)."""
    x = next((PROC / carpeta).glob("contracciones_*.xlsx"))
    h = pd.read_excel(x, sheet_name=None)
    fila = h[next(k for k in h if k.startswith("resumen"))].iloc[0].to_dict()
    return {k: (None if isinstance(v, float) and np.isnan(v) else v) for k, v in fila.items()}


def reporte(df, frec):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return cr.analizar(df, "center_px", None, None, None, 1.5, frecuencia_estimulo=frec)


filas = []
for grupo, carpeta, video, frec in videos:
    serie = next((PROC / carpeta).glob("serie_temporal_*.xlsx"))
    df, meta = ref.leer_serie(serie)
    r = resumen_guardado(carpeta)
    rot = int(float(meta.get("rotacion (grados)", 0) or 0))
    _, f0 = next(io_utils.frame_generator(video, end_frame=1, rotacion=rot))
    esc = float(meta.get("textura escala (1 = tamano original)", 1) or 1)
    # el fotograma está en px del original; con textura en 4K la zona x se guardó achicada
    b = brillo_franja_y_fondo(f0, float(np.nanmedian(df["y_top_px"])),
                              float(np.nanmedian(df["y_bottom_px"])),
                              int(float(meta["ROI x_start"]) / esc), int(float(meta["ROI x_end"]) / esc))
    # las series de Tecnun (2026-10-08) son anteriores al cociente guardado: ahi se
    # mide sobre el primer fotograma (el programa lo mide sobre el mapa de maximos)
    c = meta.get("cociente de orientacion")
    c = float(c) if c is not None and c == c else round(io_utils.cociente_orientacion(f0), 3)
    filas.append({
        "grupo": grupo, "video": carpeta, "metodo": meta.get("metodo", "bordes"),
        "frecuencia_dada": frec[0] if frec else None,
        "duracion_s": round(float(r["duracion_s"]), 1),
        "cociente_orient": c, "rotacion": rot,
        "gira_la_regla": c < 1.0,
        "dentro": b["dentro"], "fuera_arriba": b["fuera_arriba"], "fuera_abajo": b["fuera_abajo"],
        "n_eventos": int(r["n_eventos"]), "reportable": bool(r["conteo_reportable"]),
        "forzada_periodo_s": round(float(r["forzada_periodo_s"]), 3) if r.get("forzada_periodo_s") else None,
        "aviso_orientacion": io_utils.dudosa_orientacion(c) if hasattr(io_utils, "dudosa_orientacion") else "",
        "aviso_gel_oscuro": bool(aviso_gel_oscuro(b)) if aviso_gel_oscuro else "",
        "avisos_reporte": " | ".join(x.split(":")[0].split("(")[0].strip()
                                     for x in cr.avisos_reporte(r, frec)),
    })
    print(filas[-1], flush=True)

# Zelie por textura con la franja fijada a mano (series guardadas en zelie_17)
z = np.load(AQUI.parent / "zelie_17/forzada_1hz_series.npz")
for stem in sorted({k[:-2] for k in z.files if k.endswith("_t")}):
    t, dy = z[f"{stem}_t"], z[f"{stem}_dy"]
    df = pd.DataFrame({"time_s": t, "center_px": dy, "thickness_px": 250.0})
    r = reporte(df, None)
    filas.append({"grupo": "Zelie (textura, franja fijada)", "video": stem, "metodo": "textura",
                  "duracion_s": round(r["duracion_s"], 1), "n_eventos": r["n_eventos"],
                  "reportable": bool(r["conteo_reportable"]),
                  "avisos_reporte": " | ".join(x.split(":")[0].split("(")[0].strip()
                                               for x in cr.avisos_reporte(r, None))})
    print(filas[-1], flush=True)

t = pd.DataFrame(filas)
t.to_csv(AQUI / "tabla_avisos.csv", index=False)
print(t.to_string(index=False))
