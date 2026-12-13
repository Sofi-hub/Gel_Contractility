"""Veredicto de calidad de la respuesta (2026-12-13; requisitos-de-uso.md D).

respuesta / ruido < 10 = "no medible", 10-15 = "con reserva", >= 15 = "sin reservas"; solo con conteo
reportable y al menos un evento. Se exige:
  1. las fronteras exactas (9.99 / 10 / 14.99 / 15);
  2. sin veredicto si el conteo es NO REPORTABLE, sin eventos o sin ruido medible;
  3. el texto de "con reserva" dice que NO es una medicion mala;
  4. el informe y la tabla de carpeta muestran lo guardado (y vacio en resultados viejos).

Correr con:  python tests/test_veredicto.py
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts"))
import contraction_report as cr    # noqa: E402
import informe                     # noqa: E402


def v(x, rep=True):
    return cr.veredicto_calidad(x, 1.0, rep)["veredicto_calidad"]


assert v(9.99) == "no medible", v(9.99)
assert v(10.0) == "con reserva"
assert v(14.99) == "con reserva"
assert v(15.0) == "sin reservas"
assert v(66.0) == "sin reservas"
print("fronteras 10 y 15: OK")

assert v(30.0, rep=False) is None
assert v(float("nan")) is None
assert cr.veredicto_calidad(2.0, 0.0, True)["veredicto_calidad"] is None
x = cr.veredicto_calidad(1.5, 0.1, False)["respuesta_sobre_ruido"]
assert abs(x - 15.0) < 1e-9          # el cociente se guarda igual, para diagnostico
print("sin veredicto si NO REPORTABLE / sin eventos / sin ruido: OK")

t = cr.veredicto_calidad(1.49, 0.1, True)["calidad_texto"]
assert "NO quiere decir que la medicion este mal" in t, t
assert "14.9" in t
print("texto de 'con reserva': OK")

res = cr.veredicto_calidad(1.49, 0.1, True)
assert informe.texto_calidad(res).startswith("CON RESERVA: ")
assert informe.texto_calidad({}) == ""
assert informe.texto_calidad({"veredicto_calidad": float("nan")}) == ""
print("informe muestra lo guardado: OK")
print("TODO OK")
