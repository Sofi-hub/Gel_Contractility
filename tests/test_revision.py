"""Revisión general 2026-11-15 (docs/revision-general-2026-11.md): E1, E2, E3 y los avisos.

  E1  con --k a mano FUERA de la zona estable no se dice "conteo confiable";
      dentro de la zona estable, sí (y da lo mismo que el automático).
  E2  un video de menos de 8 s con --frecuencia-estimulo no hace caer el reporte:
      avisa, sigue y guarda el Excel.
  E3  el IC 95 % guardado como "lo-hi" se lee bien con extremo negativo o muy chico.
  Avisos: video corto, pocos eventos, frecuencia con < 4 eventos, respuesta forzada
      fuera de 0.1 Hz, "basal" sin afirmar "antes del estímulo", orientación dudosa
      sin afirmar "VERTICAL", gel más oscuro que el fondo.

Todo sobre sintéticos: no depende de data/processed_data.

    python tests/test_revision.py
"""
from __future__ import annotations

import contextlib
import io
import subprocess
import sys
import tempfile
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ)); sys.path.insert(0, str(RAIZ / "scripts"))
import contraction_report as cr          # noqa: E402
import informe                           # noqa: E402
import main as programa                  # noqa: E402
from src import cinetica, forzada, io_utils   # noqa: E402

ok = True
FPS = 30.0


def check(nombre, cond):
    global ok
    print(f"  {'OK   ' if cond else 'FALLA'} {nombre}")
    ok &= bool(cond)


def serie(dur_s=68.0, amp=2.0, ruido=0.05, pinchazos=0, seed=0):
    """center_px con 6 contracciones cada 10.1 s (si entran) y, opcional, `pinchazos`
    hacia el otro lado de ~6 x ruido: dan falsos de control a umbral bajo."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(FPS * dur_s)) / FPS
    x = 500 + rng.normal(0, ruido, len(t))
    forma = lambda s: np.where(s < 0, 0, np.where(s < 0.1, s / 0.1, np.exp(-(s - 0.1) / 0.15)))
    for n in range(1, 7):
        x = x + amp * forma(t - (0.7 + n * 10.1))
    for t0 in rng.uniform(3, max(4, dur_s - 3), pinchazos):
        x = x - 6 * ruido * forma(t - t0)
    return pd.DataFrame({"time_s": t, "center_px": x, "thickness_px": 250.0 + rng.normal(0, ruido, len(t))})


def analizar(df, k=None, frec=None):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return cr.analizar(df, "center_px", k, None, None, 1.5, frecuencia_estimulo=frec)


def consola(f, *a, **kw) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        f(*a, **kw)
    return buf.getvalue()


# ------------------------------------------------------------------ E1
print("E1: --k a mano")
df = serie(pinchazos=12)
auto = analizar(df)
k0, k1 = auto["_k_rango"]
check(f"automatico: 6 contracciones, zona estable k = {k0:g}-{k1:g} (empieza arriba de 3)",
      auto["conteo_reportable"] and auto["n_eventos"] == 6 and k0 > 3.0)
fuera = analizar(df, k=3.0)
check(f"k = 3 a mano (fuera): {fuera['n_eventos']} candidatos, NO reportable",
      not fuera["conteo_reportable"] and "a mano" in fuera.get("motivo_no_reportable", ""))
txt = consola(cr.imprimir, "sintetico", fuera)
check("k = 3 a mano: la consola no dice 'conteo confiable'; dice NO REPORTABLE y por que",
      "conteo confiable" not in txt and "NO REPORTABLE" in txt and "fuera de la zona estable" in txt)
dentro = analizar(df, k=float(np.sqrt(k0 * k1)))
check("k a mano dentro de la zona estable: reportable y el mismo conteo que el automatico",
      dentro["conteo_reportable"] and dentro["n_eventos"] == auto["n_eventos"])
check("k a mano dentro: la consola lo dice ('fijado a mano')",
      "fijado a mano" in consola(cr.imprimir, "sintetico", dentro))
check("automatico: la consola sigue igual ('conteo confiable', sin 'a mano')",
      "conteo confiable" in consola(cr.imprimir, "sintetico", auto)
      and "a mano" not in consola(cr.imprimir, "sintetico", auto))

# ------------------------------------------------------------------ E2
print("E2: video de menos de 8 s con frecuencia")
corto = serie(dur_s=6.0, amp=0.0)
r = analizar(corto, frec=[0.1])
try:
    m = cr._forzada(corto, r, 0.1)
    check("la respuesta forzada no se cae y dice que no se pudo evaluar",
          m.get("forzada_evaluada") is False and "forzada_p" not in m)
except Exception as e:      # noqa: BLE001
    check(f"la respuesta forzada no se cae ({type(e).__name__}: {e})", False)
with tempfile.TemporaryDirectory() as tmp:
    carpeta = Path(tmp) / "corto"
    carpeta.mkdir()
    entrada = carpeta / "serie_temporal_corto.xlsx"
    with pd.ExcelWriter(entrada) as w:
        corto.to_excel(w, sheet_name="diagnostics", index=False)
    p = subprocess.run([sys.executable, str(RAIZ / "scripts/contraction_report.py"), "--input",
                        str(entrada), "--frecuencia-estimulo", "0.1"], capture_output=True,
                       text=True, encoding="utf-8", errors="replace", cwd=str(RAIZ))
    check("el reporte entero termina bien y guarda el Excel",
          p.returncode == 0 and (carpeta / "contracciones_corto.xlsx").exists())
    check("avisa 'video muy corto' y 'no se pudo evaluar'",
          "video muy corto" in p.stdout and "no se pudo evaluar" in p.stdout)
    if p.returncode:
        print(p.stderr[-800:])

# ------------------------------------------------------------------ E3
print("E3: IC con extremo negativo o muy chico")
casos = {"0.05363-0.06074": (0.05363, 0.06074), "-0.12-0.5": (-0.12, 0.5),
         "-0.3--0.1": (-0.3, -0.1), "5e-05-0.3": (5e-05, 0.3), "-2e-05-1.5e-04": (-2e-05, 1.5e-04),
         "183-255": (183.0, 255.0)}
check("partir_ic lee los dos extremos en los 6 casos",
      all(cinetica.partir_ic(t) == v for t, v in casos.items()))
check("partir_ic: None si no es un intervalo",
      cinetica.partir_ic(None) is None and cinetica.partir_ic("nan") is None
      and cinetica.partir_ic("abc-def") is None)
check("informe: el rango negativo se escribe bien", informe._rango("-0.12-0.5") == "-0.12–0.50")
# respuesta forzada con un IC de extremo negativo (pulsos hacia los dos lados)
original = forzada.ic95_mediana
forzada.ic95_mediana = lambda *a, **kw: "-0.12-0.5"
try:
    d = serie(amp=1.5, ruido=0.3)
    m = forzada.respuesta_forzada(d["time_s"].to_numpy(), d["center_px"].to_numpy(), 250.0, 10.1)
    check("respuesta forzada con IC '-0.12-0.5': no se cae y pasa el IC a % del grosor",
          m["forzada_hay_respuesta"] and cinetica.partir_ic(m["forzada_amplitud_ic95_pct"]) == (-0.048, 0.2))
except Exception as e:      # noqa: BLE001
    check(f"respuesta forzada con IC negativo ({type(e).__name__}: {e})", False)
finally:
    forzada.ic95_mediana = original
a = dict(analizar(serie()))
a.update(ttp_reportable=True, ttp_s=0.2, ttp_n_medibles=6, ttp_n_eventos=6, ttp_ic95_s="-0.01-0.25",
         ttp_cota_inf_s=0.1, ttp_cota_sup_s=0.3)
try:
    check("la consola imprime un IC de TTP con extremo negativo",
          "IC 95 % -10-250 ms" in consola(cr.imprimir_cinetica, a))
except Exception as e:      # noqa: BLE001
    check(f"la consola imprime un IC negativo ({type(e).__name__}: {e})", False)

# ------------------------------------------------------------------ avisos del reporte
print("Avisos del reporte")
base = {"duracion_s": 68.0, "n_eventos": 6, "conteo_reportable": True}
check("video normal, 6 eventos, con frecuencia: ningun aviso", cr.avisos_reporte(base, [0.1]) == [])
av = cr.avisos_reporte({**base, "duracion_s": 15.9, "n_eventos": 0, "conteo_reportable": False})
check("15.9 s: 'video muy corto'", len(av) == 1 and "muy corto" in av[0])
av = cr.avisos_reporte({**base, "duracion_s": 33.0}, [0.1])
check("33 s con 0.1 Hz: 'corto para confirmar el tren' (hacen falta ~50 s)",
      len(av) == 1 and "confirmar el tren" in av[0] and "50 s" in av[0])
check("33 s sin frecuencia: ningun aviso", cr.avisos_reporte({**base, "duracion_s": 33.0}) == [])
for n in (1, 2):
    av = cr.avisos_reporte({**base, "n_eventos": n})
    check(f"conteo confiable de {n}: 'muy pocos eventos'", len(av) == 1 and "muy pocos eventos" in av[0])
check("3 eventos sin frecuencia: ningun aviso", cr.avisos_reporte({**base, "n_eventos": 3}) == [])
check("2 candidatos NO reportables: no avisa 'pocos eventos'",
      cr.avisos_reporte({**base, "n_eventos": 2, "conteo_reportable": False}) == [])
av = cr.avisos_reporte({**base, "n_eventos": 3}, [0.1])
check("frecuencia dada y 3 eventos: 'no se pudo buscar el tren ... TODOS'",
      len(av) == 1 and "no se pudo buscar el tren" in av[0] and "TODOS" in av[0])
check("frecuencia dada y 1 candidato NO reportable (Andres 40V_2): no avisa",
      cr.avisos_reporte({**base, "n_eventos": 1, "conteo_reportable": False}, [0.1]) == [])
nr = {**base, "conteo_reportable": False, "forzada_p": 0.34, "forzada_hay_respuesta": False,
      "forzada_snr": 3.0, "forzada_snr_control_max": 4.0, "forzada_periodo_origen": "1/1 Hz +-2 %"}
av = cr.avisos_reporte({**nr, "forzada_periodo_s": 1.0}, [1.0])
check("respuesta forzada a 1 Hz: 'NO VALIDADA a esta frecuencia'", any("NO VALIDADA" in x for x in av))
txt = consola(cr.imprimir_forzada, {**nr, "forzada_periodo_s": 1.0})
check("a 1 Hz la consola no afirma 'no hay respuesta al estimulo'",
      "no hay respuesta al estimulo" not in txt and "NO esta validada" in txt)
check("respuesta forzada a 10.1 s (Andres): ningun aviso y el texto de siempre",
      cr.avisos_reporte({**nr, "forzada_periodo_s": 10.1}, [0.1]) == []
      and "no hay respuesta al estimulo" in consola(cr.imprimir_forzada, {**nr, "forzada_periodo_s": 10.1}))
b = {"basal_resumen": "0 contraccion(es) en 10.0 s", "basal_fin_s": 10.0, "basal_definicion": "0-10 s"}
check("basal sin tren: no dice 'antes del estimulo'",
      "antes del estimulo" not in consola(cr.imprimir_basal, b)
      and "no sabe cuando" in consola(cr.imprimir_basal, b))
b2 = {**b, "basal_fin_s": 8.4, "basal_definicion": "hasta la primera estimulada"}
check("basal con tren: 'hasta la primera contraccion estimulada'",
      "hasta la primera contraccion estimulada" in consola(cr.imprimir_basal, b2))
# 2026-12-14 (data/_mediciones_fases/basal_definicion/): tercer valor, video corto, texto "sin basal"
b3 = {**b, "basal_definicion": cr.BASAL_DEF_10S_TREN}
check("basal con tren despues de 10 s: 'antes de la primera contraccion estimulada', sin 'no sabe'",
      "antes de la primera contraccion estimulada" in consola(cr.imprimir_basal, b3)
      and "no sabe cuando" not in consola(cr.imprimir_basal, b3))
_t = np.arange(0, 6.0, 1 / 30)
_r = np.random.default_rng(0).normal(0, 0.01, len(_t))
_a = cr.resumen_basal(_t, _r, pd.DataFrame(), None, {"conteo_reportable": False})
check(f"video de 6 s: la basal termina con el video ({_a['basal_fin_s']:.2f} s), no en 10 s",
      _a["basal_fin_s"] < 6.0)
_a = cr.resumen_basal(_t[:5], _r[:5], pd.DataFrame(), None, {"conteo_reportable": False})
check("menos de 10 fotogramas: 'sin basal' sin afirmar que el video empieza con el estimulo",
      _a["basal_resumen"].startswith("sin basal") and "estimulo" not in _a["basal_resumen"])

# ------------------------------------------------------------------ avisos de main.py
print("Avisos de main.py")
vert = "\n".join(io_utils.texto_orientacion(90, 0.05, False, True, "00_roi_profile"))
check("vertical claro (0.05): dice VERTICAL y no es un aviso", "VERTICAL" in vert and "AVISO" not in vert)
for c in (0.47, 0.72, 0.96):
    dud = io_utils.dudosa_orientacion(c)
    rot_ = 90 if c < io_utils.DUDA_ORIENTACION[0] else 0   # la regla de elegir_rotacion
    t_ = "\n".join(io_utils.texto_orientacion(rot_, c, dud, True, "00_roi_profile"))
    check(f"cociente {c} (Zelie): no se gira, AVISO de orientacion dudosa, sin afirmar VERTICAL, "
          f"y sugiere --rotar 90", rot_ == 0 and dud and "AVISO" in t_ and "VERTICAL" not in t_
          and "--rotar 90" in t_)
check("cociente 3.0 y 0.33 (validados): no es dudosa",
      not io_utils.dudosa_orientacion(3.0) and not io_utils.dudosa_orientacion(0.33))
check("horizontal claro: no se imprime nada", io_utils.texto_orientacion(0, 5.0, False, True, "x") == [])
check("vertical claro (cociente < 0.4): se gira 90",
      io_utils.elegir_rotacion(np.tile(np.r_[np.zeros(50), np.full(50, 200.0)], (80, 1)))[0] == 90)

img = np.full((400, 300), 40.0)
img[150:250] = 150.0                      # gel claro sobre fondo oscuro (Tecnun)
bc = programa.brillo_franja_y_fondo(img, 150, 250, 50, 250)
check("gel claro sobre fondo oscuro: no avisa", programa.aviso_gel_oscuro(bc) == "")
bo = programa.brillo_franja_y_fondo(255 - img, 150, 250, 50, 250)
check("gel oscuro sobre fondo claro: avisa", "MAS OSCURO" in programa.aviso_gel_oscuro(bo))
check("franja pegada al borde de la imagen: usa la banda que entra",
      programa.aviso_gel_oscuro(programa.brillo_franja_y_fondo(img[130:], 20, 120, 50, 250)) == "")
check("sin franja medida: no avisa ni se cae",
      programa.aviso_gel_oscuro(programa.brillo_franja_y_fondo(img, float("nan"), 250, 50, 250)) == "")

print("\nTODO OK" if ok else "\nHAY FALLAS")
sys.exit(0 if ok else 1)
