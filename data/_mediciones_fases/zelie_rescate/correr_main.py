"""Corre el main.py de siempre, SIN tocarlo. Si la variable de entorno
ZELIE_INVERTIR=1 esta puesta, cada fotograma que se lee del video se invierte
(255 - valor) ANTES de todo: el gel oscuro sobre fondo claro pasa a ser gel claro
sobre fondo oscuro. Se hace envolviendo cv2.VideoCapture solo dentro de este
proceso (el programa no se entera).

    python data/_mediciones_fases/zelie_rescate/correr_main.py --video ... (los argumentos de main.py)
"""
import os
import sys
from pathlib import Path

import cv2

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))

if os.environ.get("ZELIE_INVERTIR") == "1":
    _Real = cv2.VideoCapture

    class CapturaInvertida:
        def __init__(self, *a, **k):
            self._c = _Real(*a, **k)

        def read(self):
            ok, f = self._c.read()
            return ok, (255 - f if ok else f)

        def retrieve(self, *a, **k):
            ok, f = self._c.retrieve(*a, **k)
            return ok, (255 - f if ok else f)

        def __getattr__(self, nombre):      # grab, get, set, isOpened, release...
            return getattr(self._c, nombre)

    cv2.VideoCapture = CapturaInvertida

if __name__ == "__main__":
    import main as programa
    programa.main()
