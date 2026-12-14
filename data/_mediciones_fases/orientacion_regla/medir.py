"""Paso 5 de la revisión 2026-11: alternativas a la regla de orientación (SOLO MEDIR).
Para cada video: cociente de orientación (src/io_utils), giro ACTUAL (gira si < 1) y
  (a) no girar en la duda (0.4-2): gira solo si el cociente < 0.4;
  (b) decidir por dónde se sigue la franja: auto_detect_roi sobre el mapa de máximos
      en las dos orientaciones (0 y 90); gana la de mayor fracción de columnas con la
      franja seguida (n_franja_seguida / ancho); empate -> 0.
      b_siempre: se aplica a todos; b_duda: solo en la zona dudosa (fuera, regla actual).
El giro es lo ÚNICO que cambia entre reglas: si el giro elegido es el mismo que el
actual, todo lo de después (eventos, conteo, veredicto) es idéntico bit a bit.

    python data/_mediciones_fases/orientacion_regla/medir.py [--zelie]
"""
from __future__ import annotations
import csv
import sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ)); sys.path.insert(0, str(RAIZ / "tests"))
from src import io_utils, preprocessing  # noqa: E402
from referencia import TODOS, CRUDOS  # noqa: E402

LO, HI = io_utils.DUDA_ORIENTACION


def seguida(mp, rot):
    img = io_utils.rotar(mp, rot)
    roi = preprocessing.auto_detect_roi(img)
    q = roi["roi_quality"]
    return q.get("n_franja_seguida", 0) / img.shape[1], q.get("cumple_criterio_aceptacion")


videos = {k: CRUDOS / v for k, (v, _, _) in TODOS.items()}
if "--zelie" in sys.argv:
    z = CRUDOS / "Zelie-20261111T184700Z-1-001" / "Zelie"
    videos = {f"Zelie_{p.stem}": p for p in sorted(z.glob("*.mp4"))}
filas = []
for nombre, p in videos.items():
    _, mp = io_utils.read_pts_and_max_projection(p, stride=5)
    c = io_utils.cociente_orientacion(mp)
    actual = io_utils.elegir_rotacion(mp)[0]
    a = 90 if c < LO else 0
    f0, ok0 = seguida(mp, 0); f90, ok90 = seguida(mp, 90)
    b = 90 if f90 > f0 else 0
    duda = io_utils.dudosa_orientacion(c)
    bd = b if duda else actual
    fila = dict(video=nombre, cociente=round(c, 3), dudosa=duda, actual=actual, a=a,
                seguida_0=round(f0, 3), seguida_90=round(f90, 3), acepta_0=ok0, acepta_90=ok90,
                b_siempre=b, b_duda=bd)
    filas.append(fila); print(fila, flush=True)
out = Path(__file__).with_name("zelie.csv" if "--zelie" in sys.argv else "validados.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
print("cambian respecto de la actual:",
      {k: [f["video"] for f in filas if f[k] != f["actual"]] for k in ("a", "b_siempre", "b_duda")})
