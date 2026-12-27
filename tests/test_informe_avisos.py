"""
tests/test_informe_avisos.py  -  el informe (y la pestana Resultados) muestran TODOS los avisos
que guardaron los Excel, tambien al analizar un solo video. Solo lee: no recalcula nada.

Uso:  python tests/test_informe_avisos.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts"))

import informe  # noqa: E402

fallas = []


def chequear(cond, texto):
    print(("  OK  " if cond else "  FALLA ") + texto)
    if not cond:
        fallas.append(texto)


SERIE = {"base de tiempo": "pts", "ROI metodo": "auto", "ROI cumple criterio": True, "frames totales": 1000,
         "frames rechazados": 0, "frames baja calidad": 0, "ROI contiene cintura": True,
         "aviso gel oscuro": None, "orientacion dudosa": False, "rotacion eleccion": "automatica"}
RES = {"conteo_reportable": True, "avisos": None, "conteo_estable_ventana": True}


def av(serie=None, res=None):
    return informe.avisos({"serie": {**SERIE, **(serie or {})}, "res": {**RES, **(res or {})}})


chequear(av() == [], "video sin problemas: ningun aviso")
chequear(av({"aviso gel oscuro": float("nan")}, {"avisos": float("nan"), "aviso_textura_chica": ""}) == [],
         "celdas vacias (NaN): ningun aviso")
dos = av(res={"avisos": "video muy corto (12.0 s) | muy pocos eventos (1): mirar"})
chequear(dos == ["Video muy corto (12.0 s)", "Muy pocos eventos (1): mirar"], f"columna avisos: {dos}")
casos = [({"base de tiempo": "frames"}, None, "marcas de tiempo"),
         ({"orientacion dudosa": True}, None, "Orientación dudosa"),
         ({"gel oscuro (imagen invertida)": "si"}, None, "método de bordes"),
         ({"aviso gel oscuro": "el gel se ve mas oscuro"}, None, "El gel se ve mas oscuro"),
         ({"ROI metodo": "manual"}, None, "a mano"),
         ({"ROI metodo": "franja_completa"}, None, "zona plana"),
         ({"ROI contiene cintura": False}, None, "cintura"),
         ({"ROI cumple criterio": False}, None, "planitud"),
         ({"frames rechazados": 30}, None, "3 % de los fotogramas"),
         ({"fotogramas con bordes en el limite (%)": 35.0}, None, "pegados al límite"),
         (None, {"fotogramas_sin_medida": 4}, "4 fotograma(s) sin medida"),
         (None, {"ventana_corta": True}, "a mano y es corta"),
         (None, {"ventana_origen": "minimo"}, "contracciones lentas"),
         (None, {"aviso_textura_chica": "respuesta chica"}, "Respuesta chica"),
         (None, {"eventos_movimiento_parcial": 1}, "burbuja")]
for serie, res, txt in casos:
    a = av(serie, res)
    chequear(len(a) == 1 and txt in a[0], f"{serie or res} -> {a}")
chequear(av({"gel oscuro (imagen invertida)": "si", "metodo": "textura"}) == [], "gel oscuro con textura: sin aviso")

# un limite repetido en dos archivos: que no se separen
import main  # noqa: E402
chequear(abs(100 * main.UMBRAL_LIMITE - informe.LIMITE_BORDES_PCT) < 1e-9, "mismo limite que main.py")

# caso real: 491 tiene 2 contracciones y el aviso guardado en el Excel
c = RAIZ / "data" / "processed_data" / "Video_491_EXP5_CTRL1_36HZ"
if c.is_dir():
    h = informe.armar_html(informe.leer(c))
    chequear(re.search("Muy pocos eventos", h) is not None, "Video_491: 'Muy pocos eventos' sale en el informe")
print("\nTODO OK" if not fallas else f"\n{len(fallas)} FALLA(S)")
sys.exit(1 if fallas else 0)
