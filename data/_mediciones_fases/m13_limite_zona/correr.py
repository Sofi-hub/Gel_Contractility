"""Medicion 13 (pendientes, 2026-12-16): LIMITE de variacion de grosor de la zona util (6 %), 5 y 8 %.

Los 11 videos por bordes de tests/referencia.py. Cada uno se vuelve a procesar DESDE EL VIDEO con
main.py --roi-max-variacion 5 y 8 (opcion de consola que ya existe: no se toca src/ ni scripts/), con
los mismos argumentos que la referencia, en una carpeta aparte (las series quedan fuera del repo,
en --series). El 6 % es la serie vigente de data/processed_data/ (no se vuelve a procesar).
Sobre cada serie se calcula la "huella" de la regresion (tests/referencia.py: conteo, reportable,
k, ruido, amplitudes, tren, cinetica) y se leen los diagnosticos del Excel: error de modelo,
residuo medio y fraccion de columnas descartadas.

Uso:  python data/_mediciones_fases/m13_limite_zona/correr.py --series "<carpeta temporal>"
      (~100 s por video y grado; 22 corridas)
"""
import argparse
import json
import subprocess
import sys
import time
import warnings
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ / "tests"))
import referencia as ref                       # noqa: E402
from src.output_paths import buscar_serie      # noqa: E402

warnings.filterwarnings("ignore")
GRADOS = [5, 8]
META = ["ROI metodo", "ROI variacion grosor (%)", "ROI cumple criterio", "ROI x_start", "ROI x_end", "n_columnas usadas", "half_window", "frames rechazados",
        "frames baja calidad", "outlier_frac medio", "residuo medio borde sup (px)",
        "residuo medio borde inf (px)", "error de modelo borde sup (px)",
        "error de modelo borde inf (px)", "error de modelo peor / grosor (%)", "grosor medio (px)"]


def fila(nombre, grado, serie, frec):
    h = ref.huella(serie, frec)
    _, meta = ref.leer_serie(serie)
    f = {"video": nombre, "limite_pct": grado, "eventos": h["n_eventos"],
         "reportable": h["conteo_reportable"], "k": h["k_usado"], "meseta": h["meseta_k_rango"],
         "ruido_px": h["ruido_canal_px"], "amp_px": h["amplitud_traslacion_px"],
         "amp_pct": h["amplitud_relativa_pct"], "n_estim": h["n_estimulados"],
         "periodo_s": h["periodo_s"], "ttp_s": h["ttp_s"], "rt50_s": h["rt50_s"],
         "veredicto": h["veredicto_calidad"],
         "tiempos_s": json.dumps([round(x, 3) for x in h["tiempos_s"]])}
    f.update({m: meta.get(m) for m in META})
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--series", required=True, help="carpeta para las series nuevas (fuera del repo)")
    a = ap.parse_args()
    base = Path(a.series)
    filas = []
    t0 = time.time()
    for nombre, (video, extra, frec) in ref.VIDEOS.items():
        filas.append(fila(nombre, 6, buscar_serie(ref.PROCESADOS / nombre), frec))
        for g in GRADOS:
            out = base / f"v{g}" / nombre
            serie = out / f"serie_temporal_{Path(video).stem}.xlsx"
            if not serie.exists():
                cmd = [sys.executable, "main.py", "--video", str(ref.CRUDOS / video),
                       "--output-dir", str(out), "--base-tiempo", "pts", *extra,
                       "--roi-max-variacion", str(g)]
                p = subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True)
                if p.returncode:
                    print(f"{nombre} {g}%: FALLO\n{p.stderr[-2000:]}", flush=True)
                    continue
            filas.append(fila(nombre, g, serie, frec))
            print(f"{nombre} {g}%: {filas[-1]['eventos']} "
                  f"{'rep' if filas[-1]['reportable'] else 'NR'} ({time.time() - t0:.0f} s)",
                  flush=True)
        pd.DataFrame(filas).to_csv(AQUI / "corridas.csv", index=False)
    print("FIN")


if __name__ == "__main__":
    main()
