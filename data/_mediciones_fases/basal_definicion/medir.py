"""Medicion basal 2026-12-14: aplica las tres variantes al reporte (en memoria) y compara la huella."""
import sys
from pathlib import Path
import numpy as np
R=Path.cwd(); sys.path.insert(0,str(R/"tests")); sys.path.insert(0,str(R)); sys.path.insert(0,str(R/"scripts"))
import referencia as ref
import contraction_report as cr
from src.output_paths import buscar_serie
orig=cr.resumen_basal
NUEVO="0-10 s (antes de la primera estimulada)"
def nuevo(t,r,ev,g,res):
    out=orig(t,r,ev,g,res)
    rit=res.get("ritmo") or {}
    # (b) tercer valor: hay tren y empieza despues de 10 s
    if out["basal_definicion"]==cr.BASAL_DEF_10S and rit.get("hay_estimulacion"):
        out["basal_definicion"]=NUEVO
    # (c) video corto: fin no pasa del ultimo instante
    tf=float(np.nanmax(t))
    if out["basal_fin_s"]>tf:
        out["basal_fin_s"]=tf
        if "basal_resumen" in out: out["basal_resumen"]=out["basal_resumen"].replace(f"en {cr.BASAL_MAX_S:.1f} s",f"en {tf:.1f} s")
    # (a) texto sin afirmar que empieza con el estimulo
    if out.get("basal_resumen","").startswith("sin basal"):
        out["basal_resumen"]="sin basal (menos de 10 fotogramas medidos antes del fin de la basal)"
    return out
cr.resumen_basal=nuevo
refj=ref.cargar_referencia()["videos"]
for n,(vid,extra,frec) in ref.TODOS.items():
    h=ref.huella(buscar_serie(ref.PROCESADOS/n),frec)
    d=ref.diferencias(refj[n],h)
    print(f"{n:28s}", "IDENTICO" if not d else d)
