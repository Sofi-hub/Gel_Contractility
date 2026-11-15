"""MEDICION (no cambia el programa): `--metodo textura` en videos de Zelie con la
FRANJA FIJADA A MANO. Hoy textura falla en Zelie solo porque `textura.franja`
busca una franja CLARA y elige el fondo del pocillo (filas 583-1080). Aca se
reemplaza esa funcion, solo dentro de este script, por las filas del gel que dio
`centroide.py` (centroide.csv) y se corre el `main.py` y el reporte de siempre.

Dos variantes:
  como_esta      margen = MARGEN (0.15 x grosor), igual que el programa. La zona
                 comparada (franja menos 40 px por lado) queda DENTRO del gel.
  bordes_dentro  margen = 40 + 30 px: los dos bordes del gel entran en la zona comparada.

    python data/_mediciones_fases/zelie_17/textura_franja_fija.py [001 009 011]

Salidas en textura_franja_fija/<variante>/Zelie_Video_0xx/ (aparte de processed_data).
"""
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
AQUI = Path(__file__).parent
sys.path.insert(0, str(RAIZ))
import main as programa  # noqa: E402
from src import textura  # noqa: E402

FILAS = {r.video: tuple(int(x) for x in r.filas_franja.split("-"))
         for r in pd.read_csv(AQUI / "centroide.csv").itertuples()}
VARIANTES = {"como_esta": None, "bordes_dentro": textura.MARGEN_CORRIMIENTO + 30}


def franja_fija(a, b, margen_px):
    def f(ref, x0, x1):
        p = ref[:, x0:x1].mean(axis=1).astype(np.float64)
        s = max(2.0, len(p) / 200)
        p = cv2.GaussianBlur(p.reshape(-1, 1), (1, 0), sigmaX=0, sigmaY=s).ravel()
        m = int(round(textura.MARGEN * (b - a))) if margen_px is None else margen_px
        return max(0, a - m), min(len(p), b + m), float(b - a), p
    return f


if "--solo-como-esta" in sys.argv:      # el resto de los videos: solo la variante del programa
    sys.argv.remove("--solo-como-esta")
    VARIANTES.pop("bordes_dentro")
nums = sys.argv[1:] or ["001", "009", "011"]
for num in nums:
    stem = f"Video_{num}"
    video = next((RAIZ / "data/raw_videos").glob(f"Zelie*/Zelie/{stem}.mp4"))
    a, b = FILAS[stem]
    for var, margen in VARIANTES.items():
        out = AQUI / "textura_franja_fija" / var / f"Zelie_{stem}"
        out.mkdir(parents=True, exist_ok=True)
        print(f"\n===== {stem}  variante {var}  filas del gel {a}-{b} =====", flush=True)
        textura.franja = franja_fija(a, b, margen)
        sys.argv = ["main.py", "--video", str(video), "--output-dir", str(out),
                    "--base-tiempo", "pts", "--metodo", "textura", "--rotar", "0"]
        programa.main()
        serie = next(out.glob("serie_temporal_*.xlsx"))
        r = subprocess.run([sys.executable, str(RAIZ / "scripts/contraction_report.py"),
                            "--input", str(serie)], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", cwd=str(RAIZ))
        (out / "consola_reporte.txt").write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
        print(r.stdout[-2500:], flush=True)
        if r.returncode:
            print("ERROR reporte:", r.stderr[-1500:], flush=True)
