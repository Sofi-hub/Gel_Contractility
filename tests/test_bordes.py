"""Borde subpíxel (src/edge_detection.py) y process_frame (src/pipeline.py), sobre
sintéticos de posición CONOCIDA. Paso 4 de docs/revision-general-2026-11.md (2026-11-26).

    python tests/test_bordes.py

1. Escalón suave (erf, sigma 1.5 px) en 21 posiciones entre 50.0 y 52.0 px: el borde
   subpíxel tiene error < 0.1 px, en los dos sentidos (superior e inferior).
2. Una columna sin borde (perfil plano o con gradiente < min_gradient) sale NaN, no
   un número inventado.
3. Un borde en la última muestra de la ventana no se interpola: sale NaN. 3b: cerca del
   extremo de la ventana el error es el mismo que lejos (< 0.02 px; arreglado 2026-12-14).
4. process_frame cuenta los bordes pegados (<= 2 px) al límite de la ventana
   (n_bordes_en_limite, lo que usa main.py para pasar a +-30).
5. Comportamiento ACTUAL de E11 (revisión 2026-11): si la ventana se recorta contra
   el borde de la imagen, un borde pegado a ese límite recortado NO cuenta como
   "en el límite". Se deja documentado; cambia si se arregla E11.
"""
from __future__ import annotations
import sys
from math import erf
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from src import edge_detection as ed  # noqa: E402
from src.pipeline import PipelineConfig, process_frame  # noqa: E402

ok = True


def check(nombre, cond):
    global ok
    print(f"  {'OK   ' if cond else 'FALLA'} {nombre}")
    ok &= bool(cond)


def escalon(y0, n=120, sigma=1.5, bajo=40.0, alto=190.0, sube=True):
    """Perfil de intensidad con un borde en y0 (subpíxel), suavizado como erf."""
    y = np.arange(n, dtype=float)
    s = np.array([0.5 * (1 + erf((v - y0) / (sigma * np.sqrt(2)))) for v in y])
    if not sube:
        s = 1 - s
    return bajo + (alto - bajo) * s


# 1. posición subpíxel conocida
errs_sup, errs_inf = [], []
for y0 in np.linspace(50.0, 52.0, 21):
    p = ed.subpixel_edge_parabolic(escalon(y0), 35, 65, polarity=1)
    q = ed.subpixel_edge_parabolic(escalon(y0, sube=False), 35, 65, polarity=-1)
    errs_sup.append(abs(p.y - y0) if p.valid else np.inf)
    errs_inf.append(abs(q.y - y0) if q.valid else np.inf)
check(f"borde superior: error máximo {max(errs_sup):.3f} px en 21 posiciones (< 0.1)",
      max(errs_sup) < 0.1)
check(f"borde inferior: error máximo {max(errs_inf):.3f} px en 21 posiciones (< 0.1)",
      max(errs_inf) < 0.1)

# 2. columna sin borde
plano = ed.subpixel_edge_parabolic(np.full(120, 100.0), 35, 65, polarity=1)
check("perfil plano: no válido y NaN", (not plano.valid) and np.isnan(plano.y))
debil = ed.subpixel_edge_parabolic(escalon(50.3, alto=46.0), 35, 65, polarity=1, min_gradient=5.0)
check(f"gradiente {debil.quality:.2f} < min_gradient 5: no válido", not debil.valid)
check("polaridad al revés (borde que baja buscado como superior): no válido",
      not ed.subpixel_edge_parabolic(escalon(50.3, sube=False), 35, 65, polarity=1).valid)

# 3. borde en el extremo de la ventana: no se interpola
extremo = ed.subpixel_edge_parabolic(escalon(64.0, sigma=0.5), 35, 65, polarity=1)
check("borde en la última muestra de la ventana: no válido (no se puede interpolar)",
      not extremo.valid)

# 3b. Arreglado el 2026-12-14 (data/_mediciones_fases/borde_limite_ventana/): antes, a menos
# de ~1.5 px de un extremo, np.gradient usaba la diferencia de un solo lado y el borde salia
# corrido hasta ~0.42 px. Ahora el gradiente es central tambien en los extremos.
sesgo = {}
for y0 in (92.4, 92.6, 92.8, 66.2, 66.4):
    p = ed.subpixel_edge_parabolic(escalon(y0), 65, 95, polarity=1)
    sesgo[y0] = p.y - y0
check("cerca del extremo el error es como lejos (< 0.02 px): " +
      ", ".join(f"{k}: {v:+.3f}" for k, v in sesgo.items()),
      all(abs(v) < 0.02 for v in sesgo.values()))

# 4 y 5. process_frame sobre un fotograma sintético (sin CLAHE para que el perfil sea el puesto)
def fotograma(y_sup, y_inf, h=240, w=200):
    sup = escalon(y_sup, n=h)
    inf = escalon(y_inf, n=h, sube=False)
    col = np.minimum(sup, inf)
    return np.clip(np.tile(col[:, None], (1, w)), 0, 255).astype(np.uint8)


cfg = PipelineConfig(use_clahe=False, half_window=15)
x = np.linspace(20, 179, 60).astype(int)
guia_sup, guia_inf = np.full(200, 80.0), np.full(200, 160.0)

r = process_frame(fotograma(80.4, 160.4), x, guia_sup, guia_inf, cfg)
check(f"bordes centrados: center_px {r['center_px']:.3f} (puesto 120.4), grosor "
      f"{r['thickness_px']:.3f} (80.0), 0 en el límite, OK",
      abs(r["center_px"] - 120.4) < 0.1 and abs(r["thickness_px"] - 80.0) < 0.1
      and r["n_bordes_en_limite"] == 0 and r["frame_quality"] == "OK")

# 2026-12-14: con el sesgo arreglado, un borde a 2.2 px del límite ya no "cae" a 1.8 px; se
# prueba a 1.6 px del límite (13.4 px de la guía): cuenta en el límite y se mide bien.
r = process_frame(fotograma(93.4, 173.4), x, guia_sup, guia_inf, cfg)
check(f"bordes a 13.4 px de la guía (+-15): los 120 cuentan en el límite "
      f"({r['n_bordes_en_limite']}); center_px {r['center_px']:.3f} contra 133.4 puesto (< 0.1 px)",
      r["n_bordes_en_limite"] == 120 and abs(r["center_px"] - 133.4) < 0.1)
r = process_frame(fotograma(92.8, 172.8), x, guia_sup, guia_inf, cfg)
check(f"bordes a 12.8 px (2.2 px del límite): no cuentan en el límite ({r['n_bordes_en_limite']}) "
      f"y center_px {r['center_px']:.3f} contra 132.8 (< 0.1 px; antes salía ~0.45 px corrido)",
      r["n_bordes_en_limite"] == 0 and abs(r["center_px"] - 132.8) < 0.1)

r = process_frame(fotograma(110.0, 190.0), x, guia_sup, guia_inf, cfg)   # 30 px: fuera de la ventana
check(f"bordes a 30 px de la guía (fuera de +-15): fotograma {r['frame_quality']}, sin medida",
      r["frame_quality"] == "REJECTED" and np.isnan(r["center_px"]))

# 5. E11 (actual): guía a 5 px del borde superior de la imagen; la ventana se recorta a [0, 20)
guia_sup5 = np.full(200, 5.0)
r = process_frame(fotograma(1.6, 160.4), x, guia_sup5, guia_inf, cfg)
check(f"E11 actual: borde a 1.6 px del límite RECORTADO de la ventana se mide "
      f"(y_top {r['y_top_px']:.2f}) pero NO cuenta en el límite ({r['n_bordes_en_limite']} de 120). "
      f"Cambia si se arregla E11.",
      abs(r["y_top_px"] - 1.6) < 0.15 and r["n_bordes_en_limite"] == 0)

print("\nTODO OK" if ok else "\nHAY FALLAS")
sys.exit(0 if ok else 1)
