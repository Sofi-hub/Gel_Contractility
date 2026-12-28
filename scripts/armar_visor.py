"""Arma entrega/VisorEnVivo_<fecha>.zip: el visor en vivo con su propio Python adentro.

    .venv\\Scripts\\python.exe scripts/armar_visor.py

    .venv\\Scripts\\python.exe scripts/armar_visor.py --liviano

Con --liviano arma VisorEnVivo_agregado_<fecha>.zip (pocos KB): solo los archivos que faltan, para
copiar dentro de la carpeta Gel_Contractility de una entrega YA instalada. No reemplaza ninguno.

Sin --liviano, la computadora del laboratorio no necesita instalar nada ni tener internet: se descomprime
y se abre EnVivo.bat. Lleva solo el visor (no el analisis) y ningun video ni resultado.
Los textos salen sin nombres de personas (armar_entrega.copiar). Requiere Windows de 64 bits.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from armar_entrega import PROHIBIDO, SALIDA, copiar  # noqa: E402

DEST = SALIDA / "VisorEnVivo"
PAQUETES = ["PIL", "cv2", "dateutil", "numpy", "numpy.libs", "pandas", "pandas.libs", "scipy",
            "scipy.libs", "sv_ttk", "tzdata", "six.py", "sklearn", "joblib", "narwhals", "cloudpickle", "threadpoolctl.py"]
LICENCIAS = ["pillow", "opencv", "python_dateutil", "numpy", "pandas", "scipy", "sv_ttk", "tzdata", "six", "scikit_learn",
             "joblib", "narwhals", "cloudpickle", "threadpoolctl"]
MODULOS = ["__init__", "io_utils", "preprocessing", "edge_detection", "estadistica", "robust_fitting",
           "pipeline", "output_paths"]
SOBRA = shutil.ignore_patterns("__pycache__", "tests", "test", "site-packages", "idlelib", "ensurepip",
                               "turtledemo", "lib2to3", "opencv_videoio_ffmpeg*", "_test*.pyd",
                               "*.pyc", "*.pyi", "*.lib", "direct_url.json", "RECORD")

BAT = """@echo off
rem Doble clic: abre el visor en vivo. Usa el Python que viene en esta carpeta.
cd /d "%~dp0"
if not exist "python\\python.exe" (
    echo Primero hay que descomprimir el archivo .zip entero en una carpeta.
    pause
    exit /b 1
)
"python\\python.exe" en_vivo.py
if errorlevel 1 (
    echo.
    echo El visor no pudo seguir. Sacar una foto de esta ventana y enviarla.
    pause
)
"""

LEEME = """VISOR EN VIVO (orientativo)
Version del {fecha} ({git})

Muestra, mientras se graba, si la franja del gel se mueve. NO cuenta contracciones, no guarda
nada y no reemplaza al analisis: el video se graba con Labscope, como siempre.
Es una primera version y todavia no se probo con Labscope. No usarla en un experimento
importante hasta hacer la prueba 3.

ABRIRLO (no hay que instalar nada; Windows de 64 bits)
1. Clic derecho en el .zip > Extraer todo. No abrirlo desde adentro del .zip.
   Conviene una ruta corta, por ejemplo C:\\VisorEnVivo.
2. Abrir Labscope con la imagen en vivo, al 100 %.
3. Doble clic en EnVivo.bat. La primera vez puede tardar hasta un minuto.
   Se abre tambien una ventana negra: dejarla abierta.
   Si Windows o el antivirus lo bloquean, no saltearlo: consultar con quien administra
   la computadora.

USARLO
1. En "Ventana", elegir la de Labscope y tocar Iniciar.
2. Marcar con el mouse la imagen del gel, con algo de fondo y sin los menus.
3. Esperar 5 segundos sin tocar nada. Despues aparece la curva.
No tapar Labscope con otra ventana. Si se cambia el tamano de Labscope, marcar la zona de nuevo.
Si se mueve el gel o el enfoque, tocar Recalibrar.

QUE PROBAR (unos 20 minutos)
1. Se ve la imagen del gel al tocar Iniciar?
   Si sale negra: Detener, cambiar "Captura" a "ventana" y probar otra vez.
2. La curva se mueve cuando el gel se contrae?
   Anotar cuantas imagenes por segundo dice.
3. LA MAS IMPORTANTE: molesta a la grabacion?
   Grabar con Labscope 2 minutos con el visor midiendo y 2 minutos con el visor cerrado,
   con la misma configuracion.

QUE ENVIAR
- Los dos videos de la prueba 3, tal como salen de Labscope, indicando cual es cual.
- Una captura del visor midiendo (con Win + Shift + S el visor no sale, a proposito:
  sacarla con el telefono).
- Las imagenes por segundo, el titulo exacto de la ventana de Labscope y la version de Windows.
- Si aparece un texto en rojo o un error, una foto.

BORRARLO: cerrar el visor y borrar la carpeta. No deja nada instalado.
"""


ABRIR_LIVIANO = """ABRIRLO (con el programa Gel_Contractility ya instalado: seccion 3 de su manual)
1. Descomprimir este .zip y copiar los tres archivos DENTRO de la carpeta Gel_Contractility,
   al lado de Analizar.bat. No reemplaza ningun archivo.
2. Abrir Labscope con la imagen en vivo, al 100 %.
3. Doble clic en EnVivo.bat. La primera vez puede tardar hasta un minuto.
   Se abre tambien una ventana negra: dejarla abierta.
   Si Windows o el antivirus lo bloquean, no saltearlo: consultar con quien administra
   la computadora.

"""


def liviano(fecha: str, git: str) -> None:
    t = LEEME.format(fecha=fecha, git=git)
    i, j, k = t.index("ABRIRLO"), t.index("USARLO"), t.index("BORRARLO")
    t = t[:i] + ABRIR_LIVIANO + t[j:k] + "BORRARLO: borrar en_vivo.py, EnVivo.bat y LEEME_visor.txt.\n"
    z = SALIDA / f"VisorEnVivo_agregado_{fecha}.zip"
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as h:
        for f in ("en_vivo.py", "EnVivo.bat"):
            copiar(RAIZ / f, Path(tmp) / f)
            h.write(Path(tmp) / f, f)
        h.writestr("LEEME_visor.txt", t.replace("\n", "\r\n").encode("ascii"))
    print(f"Zip: {z}  ({z.stat().st_size / 1e3:.0f} KB)")


def main() -> None:
    if "--liviano" in sys.argv[1:]:
        git = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RAIZ, capture_output=True, text=True)
        return liviano(time.strftime("%Y-%m-%d"), git.stdout.strip())
    base, sp = Path(sys.base_prefix), RAIZ / ".venv" / "Lib" / "site-packages"
    if sys.prefix == sys.base_prefix:
        raise SystemExit("Correrlo con .venv\\Scripts\\python.exe")
    if DEST.exists():
        shutil.rmtree(DEST)
    py = DEST / "python"
    (DEST / "src").mkdir(parents=True)
    py.mkdir()
    # --- Python: el mismo de este proyecto, sin lo que el visor no usa
    for f in ("python.exe", "python3.dll", "python312.dll", "vcruntime140.dll", "vcruntime140_1.dll",
              "LICENSE.txt"):
        shutil.copy2(base / f, py / f)
    for d in ("Lib", "DLLs", "tcl"):
        shutil.copytree(base / d, py / d, ignore=SOBRA)
    for p in PAQUETES:
        o, d = sp / p, py / "Lib" / "site-packages" / p
        if o.is_dir():
            shutil.copytree(o, d, ignore=SOBRA)
        else:
            shutil.copy2(o, d)
    for p in LICENCIAS:
        for o in sp.glob(f"{p}*.dist-info"):
            shutil.copytree(o, py / "Lib" / "site-packages" / o.name, ignore=SOBRA)
    # Con este archivo Python usa SOLO lo de la carpeta, aunque la maquina tenga otro Python
    (py / "python312._pth").write_text("Lib\nDLLs\nLib\\site-packages\n..\n", encoding="ascii")
    # --- el visor
    for f in ("en_vivo.py", "interfaz.py", "configuracion.ini"):
        copiar(RAIZ / f, DEST / f)
    for m in MODULOS:
        copiar(RAIZ / "src" / f"{m}.py", DEST / "src" / f"{m}.py")
    fecha = time.strftime("%Y-%m-%d")
    git = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RAIZ, capture_output=True,
                         text=True).stdout.strip()
    (DEST / "EnVivo.bat").write_text(BAT, encoding="ascii", newline="\r\n")
    (DEST / "LEEME.txt").write_text(LEEME.format(fecha=fecha, git=git), encoding="ascii", newline="\r\n")
    # --- nada personal en lo que es nuestro
    for f in DEST.rglob("*"):
        if f.is_file() and py not in f.parents and PROHIBIDO.search(f.read_text("utf-8")):
            raise SystemExit(f"Queda un nombre en {f}")
    # --- probar lo armado: el test del visor con ESTE Python y ESTE codigo. Hay modulos que se
    # cargan recien al medir (sklearn): que abra la ventana no alcanza.
    t = DEST / "tests" / "test_en_vivo.py"
    t.parent.mkdir()
    shutil.copy2(RAIZ / "tests" / t.name, t)
    pr = subprocess.run([str(py / "python.exe"), "-B", "-X", "utf8", str(t)], cwd=DEST, text=True,
                        capture_output=True, encoding="utf-8", errors="replace")
    shutil.rmtree(t.parent)
    if pr.returncode:
        raise SystemExit("El paquete armado no pasa el test del visor:\n" + (pr.stdout + pr.stderr)[-2000:])
    print("Test del visor con el Python de la carpeta: OK")
    z = SALIDA / f"VisorEnVivo_{fecha}.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as h:
        for f in sorted(DEST.rglob("*")):
            if f.is_file():
                h.write(f, f.relative_to(SALIDA))
    n = sum(f.stat().st_size for f in DEST.rglob("*") if f.is_file())
    print(f"Zip: {z}  ({z.stat().st_size / 1e6:.0f} MB; descomprimido {n / 1e6:.0f} MB)")


if __name__ == "__main__":
    main()
