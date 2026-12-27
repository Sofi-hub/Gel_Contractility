"""Riesgos menores de la revisión 2026-11 (E7, E9, E12), arreglados el 2026-12-27.

  E7   textura: si el gel se corre más de lo medible, se cuenta y se avisa (antes, en silencio).
  E9   dos carpetas que empiezan igual (--compare) o con caracteres raros: ninguna hoja se pierde.
  E12  dos frecuencias con conteo NO REPORTABLE: dice cuál no se evaluó.

    python tests/test_riesgos_menores.py
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "scripts")]
import contraction_report as cr    # noqa: E402
import informe                     # noqa: E402
from src import textura            # noqa: E402

ok = True


def check(nombre, cond):
    global ok
    print(f"  {'OK   ' if cond else 'FALLA'} {nombre}")
    ok &= bool(cond)


def video(ruta, corrimiento, alto_gel=60, h=300, w=400):
    """Franja con textura, quieta 40 fotogramas y después corrida `corrimiento` px."""
    rng = np.random.default_rng(0)
    gel = cv2.GaussianBlur(rng.normal(0, 60, (alto_gel, w)), (0, 0), 2) * 3 + 150
    vw = cv2.VideoWriter(str(ruta), cv2.VideoWriter_fourcc(*"mp4v"), 30.0, (w, h), False)
    for i in range(60):
        f = np.full((h, w), 30.0)
        y = 120 + (corrimiento if i >= 40 else 0)
        f[y:y + alto_gel] = gel
        vw.write(np.clip(f, 0, 255).astype(np.uint8))
    vw.release()


def serie(ruta, amp):
    rng = np.random.default_rng(1)
    t = np.arange(68 * 30) / 30.0
    x = 500 + rng.normal(0, 0.05, len(t))
    for n in range(1, 7):
        s = t - (0.7 + 10 * n)
        x = x + amp * np.where(s < 0, 0, np.where(s < 0.1, s / 0.1, np.exp(-(s - 0.1) / 0.15)))
    ruta.parent.mkdir(parents=True)
    pd.DataFrame({"time_s": t, "center_px": x, "thickness_px": 250.0}).to_excel(
        ruta, sheet_name="diagnostics", index=False)


def reporte(*args):
    p = subprocess.run([sys.executable, str(RAIZ / "scripts" / "contraction_report.py"), *map(str, args)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=RAIZ)
    return p.returncode, p.stdout + p.stderr


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    print("E7: corrimiento mayor al medible por textura")
    for px, espera in ((4, False), (25, True)):
        video(tmp / f"v{px}.mp4", px)
        m = textura.medir(tmp / f"v{px}.mp4", 0)
        check(f"gel fino corrido {px} px: mide {m['dy'][-1]:.1f}, limite {m['limite_px']}, "
              f"{m['n_recortados']} recortados", (m["n_recortados"] > 0) == espera)
    d = {"serie": {"textura fotogramas recortados": 20, "textura limite del corrimiento (px)": "-10 a 10"},
         "res": {}}
    check("el informe lo avisa", any("recortada" in a for a in informe.avisos(d)))
    d["serie"]["textura fotogramas recortados"] = 0
    check("sin recorte, no avisa", not any("recortada" in a for a in informe.avisos(d)))

    print("E9: hojas del Excel")
    check("un nombre normal queda igual", cr.nombres_de_hoja(["Video_268_EXP3_FAPS2_40V"])
          == ["Video_268_EXP3_FAPS2_40V"])
    a = tmp / "Zelie [Video]_005_textura" / "serie_temporal_x.xlsx"
    b = tmp / "Zelie [Video]_005_textura_fija" / "serie_temporal_x.xlsx"
    serie(a, 2.0); serie(b, 3.0)
    rc, txt = reporte("--input", a, "--compare", b)
    check("--compare con carpetas que empiezan igual y con [ ]: termina bien", rc == 0)
    if rc:
        print(txt[-1500:])
    else:
        h = pd.read_excel(next(a.parent.glob("contracciones_*.xlsx")), sheet_name=None)
        for pref in ("resumen_", "eventos_", "estab_", "cinetica_", "cin_grupos_"):
            check(f"dos hojas {pref}*", sum(k.startswith(pref) for k in h) == 2)
        amps = [v["amplitud_px"].median() for k, v in h.items() if k.startswith("eventos_")]
        check(f"cada una con sus datos (amplitudes {amps[0]:.1f} y {amps[-1]:.1f})", amps[-1] > 1.2 * amps[0])

print("E12: segunda frecuencia sin evaluar")
base = {"duracion_s": 68.0, "n_eventos": 0, "conteo_reportable": False, "forzada_p": 0.5,
        "forzada_periodo_s": 10.0, "forzada_periodo_origen": "1/0.1 Hz +-2 %"}
tiene = lambda r, f: any("NO se evaluo" in x for x in cr.avisos_reporte(r, f))
check("0.1 y 0.2 Hz: avisa", tiene(base, [0.1, 0.2]))
check("solo 0.1 Hz: no avisa", not tiene(base, [0.1]))
check("si se uso el periodo del tren medido: no avisa",
      not tiene({**base, "forzada_periodo_origen": "tren medido"}, [0.1, 0.2]))

print("\nTODO OK" if ok else "\nHAY FALLAS")
sys.exit(0 if ok else 1)
