"""Paso 1 (antes de correr): por video, resolucion, fps declarado y real (PTS),
duracion, % de fotogramas perdidos, contraste de la franja y orientacion.
Tambien los 6 de OK, para comparar. Solo LEE los videos.

    python data/_mediciones_fases/zelie_17/previo.py

Contraste de la franja: en el fotograma del medio (gris, ya girado si hace falta)
perfil promedio a lo largo de y; contraste = (p95 - p5) / p50 del perfil.
Nitidez del borde: maximo |d perfil / dy| / (p95 - p5)  (1/px: cuanto del salto
total ocurre en 1 px; escalon perfecto = 1). Ruido de imagen: std de la
diferencia entre dos fotogramas seguidos / sqrt(2), en niveles de gris.
Guarda previo.csv y un PNG del fotograma del medio por video (fotogramas/).
"""
import sys
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))
from src.io_utils import read_pts_and_max_projection, elegir_rotacion, rotar  # noqa: E402

AQUI = Path(__file__).parent
ZELIE = sorted((RAIZ / "data/raw_videos").glob("Zelie*/Zelie/*.mp4"))
OK = sorted((RAIZ / "data/raw_videos").glob("OK*/OK/*.mp4")) + [RAIZ / "data/raw_videos/Video_prueba.mp4"]


def medir(p: Path, grupo: str) -> dict:
    cap = cv2.VideoCapture(str(p))
    fps = cap.get(cv2.CAP_PROP_FPS)
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()
    pts, mp = read_pts_and_max_projection(p)
    rot, coc, dudosa = elegir_rotacion(mp)
    n = len(pts)
    dt = np.diff(pts)
    dt_med = float(np.median(dt))
    fps_real = 1.0 / dt_med
    dur = float(pts[-1] - pts[0])
    # perdidos: huecos > 1.5 x 33.3 ms (captura nominal 30 fps); los de Zelie
    # tienen dt irregular (26-36 ms), por eso NO se usa la mediana
    nom = 1 / 30.0
    falt = sum(int(round(d / nom)) - 1 for d in dt if d > 1.5 * nom)
    perd = 100 * falt / (n + falt)
    jitter = float(np.std(dt) * 1000)
    cap = cv2.VideoCapture(str(p))
    cap.set(cv2.CAP_PROP_POS_FRAMES, n // 2)
    _, f1 = cap.read(); _, f2 = cap.read()
    cap.release()
    g1 = rotar(cv2.cvtColor(f1, cv2.COLOR_BGR2GRAY), rot).astype(float)
    g2 = rotar(cv2.cvtColor(f2, cv2.COLOR_BGR2GRAY), rot).astype(float)
    prof = g1.mean(axis=1)
    p5, p50, p95 = np.percentile(prof, [5, 50, 95])
    rango = max(p95 - p5, 1e-9)
    nit = float(np.max(np.abs(np.diff(cv2.GaussianBlur(prof.reshape(-1, 1), (1, 3), 0).ravel()))) / rango)
    ruido = float(np.std(g1 - g2) / np.sqrt(2))
    (AQUI / "fotogramas").mkdir(exist_ok=True)
    cv2.imencode(".png", g1.astype(np.uint8))[1].tofile(str(AQUI / "fotogramas" / f"{grupo}_{p.stem}_medio.png"))
    return {"grupo": grupo, "video": p.stem, "ancho": w, "alto": h, "fotogramas": n,
            "fps_declarado": round(fps, 3), "fps_real_pts": round(fps_real, 3),
            "duracion_s": round(dur, 2), "perdidos_pct": round(perd, 2),
            "hueco_max_s": round(float(dt.max()), 3), "dt_std_ms": round(jitter, 1), "fps_medio": round((n - 1) / dur, 2),
            "orientacion": "vertical (gira 90)" if rot else "horizontal",
            "cociente_orient": round(coc, 2), "orient_dudosa": dudosa,
            "contraste_franja": round(rango / max(p50, 1e-9), 3),
            "rango_gris": round(rango, 1), "nitidez_borde": round(nit, 3),
            "ruido_imagen_gris": round(ruido, 2),
            "ruido_rel_rango": round(ruido / rango, 4)}


filas = []
for grupo, lista in (("Zelie", ZELIE), ("OK", OK)):
    for p in lista:
        try:
            filas.append(medir(p, grupo))
        except Exception as e:  # anotar y seguir
            filas.append({"grupo": grupo, "video": p.stem, "error": repr(e)})
        print(filas[-1], flush=True)
df = pd.DataFrame(filas)
df.to_csv(AQUI / "previo.csv", index=False)
print(df.to_string())
