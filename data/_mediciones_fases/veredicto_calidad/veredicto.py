"""MEDICION (solo LEE): qué veredicto de calidad daría cada video ya procesado, con los cortes
decididos en docs/requisitos-de-uso.md §D (< 10 no medible, 10-15 con reserva, >= 15 sin reservas),
contra el conteo vigente. No toca el programa.

Fuente: ../requisitos_uso/amplitud_sobre_ruido.csv (correr antes amplitud_sobre_ruido.py), que lee
amplitud_traslacion_px / ruido_canal_px de la hoja resumen de cada contracciones_<video>.xlsx.

    python data/_mediciones_fases/veredicto_calidad/veredicto.py
"""
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).parent
t = pd.read_csv(AQUI.parent / "requisitos_uso" / "amplitud_sobre_ruido.csv")


def veredicto(x):
    if pd.isna(x):
        return "— (sin eventos)"
    return "no medible" if x < 10 else ("con reserva" if x < 15 else "sin reservas")


t["veredicto"] = t.amp_sobre_ruido.map(veredicto)
t["conteo"] = t.reportable.map({True: "reportable", False: "NO REPORTABLE"})
t["choque"] = (t.veredicto == "no medible") & t.reportable
t["cambia_lectura"] = (t.veredicto == "con reserva") & t.reportable
t = t[["carpeta", "eventos", "conteo", "amp_sobre_ruido", "veredicto", "choque", "cambia_lectura", "motivo"]]
t.to_csv(AQUI / "veredicto.csv", index=False)
print(t.to_string(index=False))
