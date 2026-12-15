"""Medicion 4 (conteo a mano a ciegas): copia los 6 videos con un nombre neutro.

Copia cada video crudo a la carpeta que se le indique (FUERA del repositorio, por
ejemplo el Escritorio) como video_A.mp4 ... video_F.mp4, en un orden al azar que
nadie conoce de antemano. La correspondencia letra -> video se guarda en
clave_NO_ABRIR.json, al lado de este script: quien cuenta NO la abre hasta haber
entregado las planillas.

No lee ni muestra ningun resultado del programa. No toca src/ ni scripts/.

Uso:
    python data/_mediciones_fases/m04_conteo_ciegas/preparar_videos.py --destino "C:/Users/<yo>/Desktop/conteo_ciegas"
"""
from __future__ import annotations

import argparse
import json
import secrets
import shutil
import sys
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
CRUDOS = RAIZ / "data" / "raw_videos"
OK = "OK-20260904T142817Z-1-001/OK"
RAR = "RARITOS-20260904T171415Z-1-001/RARITOS"

# Los 6 elegidos (por que estos: LEEME.md, seccion "Que videos").
VIDEOS = [
    f"{OK}/Video_063_CTRL1_5V.mp4",
    f"{OK}/Video_268_EXP3_FAPS2_40V.mp4",
    f"{OK}/Video_583_EXP6_CTRL4_40V.mp4",
    f"{OK}/Video_491_EXP5_CTRL1_36HZ.mp4",
    f"{RAR}/Video_476_EXP5_FAPS5_40V.mp4",
    f"{RAR}/Video_613_EXP6_CTRL7_40V.mp4",
]
LETRAS = "ABCDEF"
CLAVE = AQUI / "clave_NO_ABRIR.json"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--destino", required=True, help="carpeta FUERA del repositorio")
    ap.add_argument("--rehacer", action="store_true",
                    help="permite sobrescribir una clave existente (nueva asignacion al azar)")
    a = ap.parse_args()

    destino = Path(a.destino).resolve()
    if RAIZ in destino.parents or destino == RAIZ:
        print("El destino tiene que estar FUERA del repositorio (si no, se ve el nombre al lado).")
        return 1
    if CLAVE.exists() and not a.rehacer:
        print(f"Ya existe {CLAVE.name}: los videos ya se prepararon. Para otra asignacion, --rehacer.")
        return 1

    faltan = [v for v in VIDEOS if not (CRUDOS / v).exists()]
    if faltan:
        print("Faltan videos crudos:", *faltan, sep="\n  ")
        return 1

    orden = list(VIDEOS)
    rng = secrets.SystemRandom()  # sin semilla: nadie puede reconstruir el orden
    rng.shuffle(orden)

    destino.mkdir(parents=True, exist_ok=True)
    clave = {"fecha": date.today().isoformat(), "videos": {}}
    for letra, rel in zip(LETRAS, orden):
        nuevo = destino / f"video_{letra}.mp4"
        shutil.copyfile(CRUDOS / rel, nuevo)  # copia el contenido; no el nombre ni las fechas
        clave["videos"][letra] = Path(rel).name
        print(f"  video_{letra}.mp4 listo")

    CLAVE.write_text(json.dumps(clave, indent=2, ensure_ascii=False), encoding="utf-8")
    for letra in LETRAS:
        plantilla = AQUI / "planilla_conteo.csv"
        shutil.copyfile(plantilla, destino / f"planilla_{letra}.csv")
    shutil.copyfile(AQUI / "planilla_resumen.csv", destino / "planilla_resumen.csv")
    shutil.copyfile(AQUI / "instrucciones_para_quien_cuenta.md",
                    destino / "instrucciones_para_quien_cuenta.md")
    print(f"\nListo en {destino}. La clave quedo en {CLAVE.name}: NO abrirla hasta entregar las planillas.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
