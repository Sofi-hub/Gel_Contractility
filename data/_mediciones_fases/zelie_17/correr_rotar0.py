"""Paso 1 (main.py) de los 17 de Zelie con --rotar 0 (el gel esta HORIZONTAL; la
regla automatica los gira por error, ver LEEME). Mismo comando que la ventana
(interfaz.armar_comandos) + "--rotar 0". Despues, pasos 2 y 4 + tabla con
    python scripts/procesar_carpeta.py --carpeta <copias Zelie_*> --pasos "2 4"

    python data/_mediciones_fases/zelie_17/correr_rotar0.py <carpeta con Zelie_Video_0xx.mp4>
"""
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))
import interfaz  # noqa: E402

carpeta_videos = Path(sys.argv[1])
for v in sorted(carpeta_videos.glob("Zelie_Video_*.mp4")):
    salida = RAIZ / "data" / "processed_data" / v.stem
    salida.mkdir(parents=True, exist_ok=True)
    (titulo, cmd), = interfaz.armar_comandos(str(v), str(salida), True, False, False)
    cmd = cmd + ["--rotar", "0"]
    print(f"=== {v.name}", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    (salida / f"consola_paso1_{v.stem}.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
    print("  codigo", r.returncode, flush=True)
