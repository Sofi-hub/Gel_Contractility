"""MEDICION E5 (no cambia el programa): regenera las series por textura de los 5 videos
de Zelie con eventos largos (005, 007, 011, 014, 017), con la franja fijada a mano,
igual que la variante `como_esta` de data/_mediciones_fases/zelie_17/textura_franja_fija.py
(esas series no quedaron guardadas). Salida en deriva_e5/series_zelie/Zelie_Video_0xx/.

    python data/_mediciones_fases/deriva_e5/series_zelie.py [005 007 ...]
"""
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

Z17 = RAIZ / "data/_mediciones_fases/zelie_17"
FILAS = {r.video: tuple(int(x) for x in r.filas_franja.split("-"))
         for r in pd.read_csv(Z17 / "centroide.csv").itertuples()}


def franja_fija(a, b):
    """Copia de textura_franja_fija.franja_fija con margen del programa."""
    def f(ref, x0, x1):
        p = ref[:, x0:x1].mean(axis=1).astype(np.float64)
        s = max(2.0, len(p) / 200)
        p = cv2.GaussianBlur(p.reshape(-1, 1), (1, 0), sigmaX=0, sigmaY=s).ravel()
        m = int(round(textura.MARGEN * (b - a)))
        return max(0, a - m), min(len(p), b + m), float(b - a), p
    return f


for num in sys.argv[1:] or ["005", "007", "011", "014", "017"]:
    stem = f"Video_{num}"
    video = next((RAIZ / "data/raw_videos").glob(f"Zelie*/Zelie/{stem}.mp4"))
    a, b = FILAS[stem]
    out = AQUI / "series_zelie" / f"Zelie_{stem}"
    out.mkdir(parents=True, exist_ok=True)
    print(f"\n===== {stem}  filas del gel {a}-{b} =====", flush=True)
    textura.franja = franja_fija(a, b)
    sys.argv = ["main.py", "--video", str(video), "--output-dir", str(out),
                "--base-tiempo", "pts", "--metodo", "textura", "--rotar", "0"]
    programa.main()
