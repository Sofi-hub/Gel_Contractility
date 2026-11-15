"""MEDICION (no cambia el programa): cuantos videos de Zelie se rescatan con el
giro correcto y con la imagen invertida. Por video, cinco corridas del main.py y
del reporte de siempre (sin --frecuencia-estimulo), con --base-tiempo pts:

  A  como esta                  (--rotar auto: el programa los gira por error)
  B  giro correcto              (--rotar 0; el gel esta horizontal, ver fotogramas/)
  C  giro correcto + invertida  (255 - gris antes de todo; correr_main.py)
  D  giro correcto + textura    (--metodo textura)
  E  (extra) giro correcto + invertida + textura

    python data/_mediciones_fases/zelie_rescate/rescate.py            corre lo que falte
    python data/_mediciones_fases/zelie_rescate/rescate.py --tabla    solo arma la tabla y las figuras

Salidas en corridas/<variante>/Video_0xx/ (aparte de processed_data).
Tabla: tabla_rescate.csv. Figuras: figuras/Video_0xx.png.
"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
AQUI = Path(__file__).parent
sys.path.insert(0, str(RAIZ))
PY = sys.executable
VIDEOS = RAIZ / "data/raw_videos/Zelie-20261111T184700Z-1-001/Zelie"
CORTOS = ["008", "010", "012", "016"]          # < 20 s: fuera de la cuenta
NUMS = [f"{i:03d}" for i in range(1, 18) if f"{i:03d}" not in CORTOS]
VARIANTES = {   # nombre: (argumentos extra de main.py, invertir)
    "A_como_esta": ([], False),
    "B_rotar0": (["--rotar", "0"], False),
    "C_rotar0_invertida": (["--rotar", "0"], True),
    "D_rotar0_textura": (["--rotar", "0", "--metodo", "textura"], False),
    "E_rotar0_invertida_textura": (["--rotar", "0", "--metodo", "textura"], True),
}
CENTROIDE = pd.read_csv(RAIZ / "data/_mediciones_fases/zelie_17/centroide.csv").set_index("video")


def correr(tarea):
    var, num = tarea
    extra, invertir = VARIANTES[var]
    out = AQUI / "corridas" / var / f"Video_{num}"
    out.mkdir(parents=True, exist_ok=True)
    if list(out.glob("contracciones_*.xlsx")) or (out / "FALLO.txt").exists():
        return
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "ZELIE_INVERTIR": "1" if invertir else "0"}
    cmd = [PY, str(AQUI / "correr_main.py"), "--video", str(VIDEOS / f"Video_{num}.mp4"),
           "--output-dir", str(out), "--base-tiempo", "pts"] + extra
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       cwd=str(RAIZ), env=env)
    (out / "consola_main.txt").write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
    serie = list(out.glob("serie_temporal_*.xlsx"))
    if r.returncode or not serie:
        (out / "FALLO.txt").write_text(f"main.py codigo {r.returncode}\n{r.stderr[-3000:]}", encoding="utf-8")
        print(f"  {var} {num}: main.py FALLO", flush=True)
        return
    r = subprocess.run([PY, str(RAIZ / "scripts/contraction_report.py"), "--input", str(serie[0])],
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       cwd=str(RAIZ), env=env)
    (out / "consola_reporte.txt").write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
    if r.returncode:
        (out / "FALLO.txt").write_text(f"reporte codigo {r.returncode}\n{r.stderr[-3000:]}", encoding="utf-8")
    print(f"  {var} {num}: listo (reporte codigo {r.returncode})", flush=True)


def _f(x):
    try:
        x = float(x)
        return x if x == x else None
    except (TypeError, ValueError):
        return None


def leer(var, num):
    """Numeros de los Excel de una corrida (no recalcula nada del programa)."""
    out = AQUI / "corridas" / var / f"Video_{num}"
    fila = {"video": num, "variante": var[0]}
    serie = list(out.glob("serie_temporal_*.xlsx"))
    if not serie:
        fila["estado"] = "main.py fallo"
        return fila
    x = pd.ExcelFile(serie[0])
    r = x.parse("resumen")
    m = dict(zip(r.iloc[:, 0].astype(str), r.iloc[:, 1]))
    d = x.parse("diagnostics")
    rot = int(_f(m.get("rotacion (grados)")) or 0)
    yt, yb = float(d["y_top_px"].median()), float(d["y_bottom_px"].median())
    a, b = (int(v) for v in CENTROIDE.loc[f"Video_{num}", "filas_franja"].split("-"))
    fila.update(
        rotacion=rot, metodo=m.get("metodo", "bordes"),
        roi_cumple=(bool(_f(m["ROI cumple criterio"])) if "ROI cumple criterio" in m else None),
        roi_x=f"{m.get('ROI x_start')}-{m.get('ROI x_end')}",
        roi_variacion_pct=_f(m.get("ROI variacion grosor (%)")),
        nitidez=_f(m.get("nitidez del borde en la zona (mediana)")),
        half_window=m.get("half_window"),
        franja_y=f"{yt:.0f}-{yb:.0f}", grosor_px=round(yb - yt, 1),
        contraste_franja=_f(m.get("contraste de la franja")),
        sin_borde_pct=round(100 * float((d["frame_quality"] != "OK").mean()), 1),
    )
    # la franja medida, es el gel? (filas del gel de zelie_17/centroide.csv; solo sin girar)
    if rot == 0:
        inter = max(0.0, min(yb, b) - max(yt, a))
        union = max(yb, b) - min(yt, a)
        fila["solape_con_gel"] = round(inter / union, 2) if union > 0 else 0.0
    else:
        fila["solape_con_gel"] = None      # girado: la "franja" corta al gel de traves
    contr = list(out.glob("contracciones_*.xlsx"))
    if not contr:
        fila["estado"] = "reporte fallo"
        return fila
    hojas = pd.read_excel(contr[0], sheet_name=None)
    res = next(v for k, v in hojas.items() if k.startswith("resumen")).iloc[0]
    ruido = _f(res.get("ruido_canal_px"))
    fila.update(
        estado="ok", ruido_px=ruido,
        ruido_pct_grosor=(round(100 * ruido / fila["grosor_px"], 4) if ruido and fila["grosor_px"] > 0 else None),
        reportable=bool(res.get("conteo_reportable")), n_eventos=int(_f(res.get("n_eventos")) or 0),
        motivo=str(res.get("motivo_no_reportable")) if res.get("motivo_no_reportable") == res.get("motivo_no_reportable") else "",
        conteo_por_ventana=str(res.get("conteo_por_ventana", "")),
        signo=_f(res.get("signo")),
        amplitud_px=_f(res.get("amplitud_px")), amplitud_pct=_f(res.get("amplitud_relativa_pct")),
    )
    ev = next((v for k, v in hojas.items() if k.startswith("eventos")), None)
    if ev is not None and len(ev):
        fila["eventos_s"] = " ".join(f"{t:.1f}" for t in ev["tiempo_s"])
        if fila["amplitud_px"] is None:
            fila["amplitud_px"] = round(float(ev["amplitud_px"].median()), 3)
    return fila


def figura(num, filas):
    """Primer fotograma con la franja que midio cada variante (y las filas del gel)."""
    import cv2
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cap = cv2.VideoCapture(str(VIDEOS / f"Video_{num}.mp4"))
    ok, f0 = cap.read()
    cap.release()
    g = cv2.cvtColor(f0, cv2.COLOR_BGR2GRAY)
    a, b = (int(v) for v in CENTROIDE.loc[f"Video_{num}", "filas_franja"].split("-"))
    fig, ax = plt.subplots(1, len(filas), figsize=(4.2 * len(filas), 3.2))
    for eje, fl in zip(ax, filas):
        rot = fl.get("rotacion") or 0
        img = cv2.rotate(g, cv2.ROTATE_90_CLOCKWISE) if rot == 90 else g
        if fl["variante"] in "CE":
            img = 255 - img
        eje.imshow(img, cmap="gray", vmin=0, vmax=255)
        if fl.get("franja_y"):
            yt, yb = (float(v) for v in fl["franja_y"].split("-"))
            try:
                x0, x1 = (float(v) for v in fl["roi_x"].split("-"))
            except ValueError:
                x0, x1 = 0, img.shape[1]
            eje.add_patch(plt.Rectangle((x0, yt), x1 - x0, yb - yt, fill=False, ec="tab:orange", lw=1.5))
        if rot == 0:
            eje.axhline(a, color="cyan", lw=0.8, ls="--")
            eje.axhline(b, color="cyan", lw=0.8, ls="--")
        rep = "CONFIABLE" if fl.get("reportable") else "NO REP."
        eje.set_title(f"{num} {fl['variante']}: {rep}, {fl.get('n_eventos', '-')} ev., "
                      f"ruido {fl.get('ruido_px') or float('nan'):.2f} px\n"
                      f"franja {fl.get('franja_y')} (gel {a}-{b}), giro {rot}", fontsize=8)
        eje.axis("off")
    fig.suptitle("naranja = franja que midio el programa; celeste = filas del gel (centroide)", fontsize=8)
    fig.tight_layout()
    (AQUI / "figuras").mkdir(exist_ok=True)
    fig.savefig(AQUI / "figuras" / f"Video_{num}.png", dpi=80)
    plt.close(fig)


if __name__ == "__main__":
    if "--tabla" not in sys.argv:
        tareas = [(v, n) for n in NUMS for v in VARIANTES]
        with ThreadPoolExecutor(2) as ex:      # 2 videos a la vez x 2 procesos = 4 nucleos
            list(ex.map(correr, tareas))
    filas = []
    for n in NUMS:
        fs = [leer(v, n) for v in VARIANTES]
        filas += fs
        figura(n, fs)
    df = pd.DataFrame(filas)
    df.to_csv(AQUI / "tabla_rescate.csv", index=False)
    print(df.to_string())
