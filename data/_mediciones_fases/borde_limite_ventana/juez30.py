"""Juez +-30 (2026-12-14). Para cada columna de cada fotograma mide el borde con:
  viejo15 = subpixel_edge_parabolic de hoy, ventana +-15 (lo que usa el analisis)
  nuevo15 = el arreglo (gradiente central tambien en los extremos), ventana +-15
  juez30  = el de hoy con ventana +-30: el mismo borde queda lejos del extremo, sin sesgo
Se registran solo los bordes que caen a < 3 px de un extremo de la ventana +-15.
No toca src/: envuelve extract_edges_for_frame en memoria y corre process_video en serie.
Uso: python juez30.py <video> <salida.npz>"""
import sys
from pathlib import Path
import numpy as np
R = Path.cwd(); sys.path.insert(0, str(R))
from src import edge_detection as ed, pipeline
from src.pipeline import PipelineConfig, process_video

viejo = ed.subpixel_edge_parabolic

def nuevo(profile, s, e, polarity=1, min_gradient=5.0):
    window = profile[s:e]
    if window.size < 3:
        return ed.EdgePoint(np.nan, 0.0, False)
    if s - 1 >= 0 and e + 1 <= len(profile):
        ext = profile[s - 1:e + 1].astype(float)
        grad = (ext[2:] - ext[:-2]) / 2.0 * polarity
    else:
        grad = np.gradient(window) * polarity
    i = int(np.argmax(grad)); g0 = grad[i]
    if i == 0 or i == len(grad) - 1 or g0 < min_gradient:
        return ed.EdgePoint(np.nan, float(g0), False)
    a, c = grad[i - 1], grad[i + 1]; d = a - 2 * g0 + c
    return ed.EdgePoint(s + i + (0.0 if abs(d) < 1e-9 else 0.5 * (a - c) / d), float(g0), True)

reg = []   # (fotograma, lado, dist_al_extremo_viejo, viejo, nuevo, juez)
fot = [0]
orig_extract = ed.extract_edges_for_frame

def envuelto(frame, x_positions, top_guess, bottom_guess, half_window=15, min_gradient=5.0):
    out = orig_extract(frame, x_positions, top_guess, bottom_guess, half_window, min_gradient)
    h = frame.shape[0]
    cols = frame[:, np.asarray(x_positions)].astype(np.float64)
    for i, x in enumerate(x_positions):
        p = cols[:, i]
        for lado, g, pol in (("sup", top_guess[x], 1), ("inf", bottom_guess[x], -1)):
            s15, e15 = max(0, int(g - 15)), min(h, int(g + 15))
            s30, e30 = max(0, int(g - 30)), min(h, int(g + 30))
            v = viejo(p, s15, e15, pol, min_gradient); n = nuevo(p, s15, e15, pol, min_gradient)
            y = v.y if v.valid else n.y
            if not np.isfinite(y):
                continue
            dist = min(y - s15, (e15 - 1) - y)
            if dist >= 3:
                continue
            j = viejo(p, s30, e30, pol, min_gradient)
            reg.append((fot[0], 0 if lado == "sup" else 1, dist,
                        v.y if v.valid else np.nan, n.y if n.valid else np.nan,
                        j.y if j.valid else np.nan))
    fot[0] += 1
    return out

pipeline.edge_detection.extract_edges_for_frame = envuelto
process_video(sys.argv[1], PipelineConfig(base_tiempo="pts"), verbose=False, n_procesos=1)
np.savez(sys.argv[2], reg=np.array(reg, float))
print(len(reg), "bordes cerca del extremo en", fot[0], "fotogramas")
