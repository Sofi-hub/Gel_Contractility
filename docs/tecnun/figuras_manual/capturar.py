"""Saca las capturas del manual de uso (abre la ventana real unos segundos, no guarda resultados).
    .venv\\Scripts\\python.exe docs/tecnun/figuras_manual/capturar.py      (desde la carpeta del proyecto)
Usa rutas relativas para que no se vean carpetas personales."""
import os
import sys
import tkinter as tk
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
os.chdir(RAIZ)
sys.path[:0] = [str(RAIZ), str(RAIZ / "scripts")]
from PIL import ImageGrab  # noqa: E402
import interfaz            # noqa: E402
import visor               # noqa: E402
import comparar            # noqa: E402

SALIDA = Path(__file__).resolve().parent
_listar = visor.listar_carpetas      # la lista de la captura, sin nombres de personas
visor.listar_carpetas = lambda base: [p for p in _listar(base) if not p.name.startswith("Zelie")]
interfaz.CONFIG["carpeta_resultados"] = Path("data/processed_data")
vistas = {}
for mod, cls in ((visor, "PestanaResultados"), (comparar, "PestanaComparar")):
    def envolver(C):
        ini = C.__init__

        def nuevo(self, *a, **k):
            ini(self, *a, **k)
            vistas[C.__name__] = self
        C.__init__ = nuevo
    envolver(getattr(mod, cls))


def hijos(w):
    for h in w.winfo_children():
        yield h
        yield from hijos(h)


def guion(root):
    def foto(nombre):
        im = ImageGrab.grab(window=int(root.wm_frame(), 16)).convert("RGB")
        im = im.crop(im.getbbox())      # sin el marco negro
        im.thumbnail((1600, 1600))
        im.save(SALIDA / f"{nombre}.png", optimize=True)
        print(nombre, im.size, flush=True)

    root.geometry("1960x1080+0+0")
    yield 1
    nb = next(w for w in root.winfo_children() if w.winfo_class() == "TNotebook")
    campos = [w for w in hijos(root.nametowidget(nb.tabs()[0])) if w.winfo_class() == "TEntry"]
    for w, txt in zip(campos, ("data\\raw_videos\\Video_268_EXP3_FAPS2_40V.mp4", None,
                               "data\\processed_data\\Video_268_EXP3_FAPS2_40V", "0.1")):
        if txt:
            w.delete(0, "end"); w.insert(0, txt)
    yield 0.8; foto("1_analizar")
    nb.select(1); yield 4
    v = vistas["PestanaResultados"]
    v.elegir("Video_268_EXP3_FAPS2_40V"); yield 4
    v.mover(1)
    yield 0.8; foto("2_resultados_grafico")
    v.sub.select(0); yield 0.8; foto("3_resultados_numeros")
    v.sub.select(2); yield 0.8; foto("4_resultados_pulsos")
    v.sub.select(1); v.elegir("Video_613"); yield 4; yield 0.8; foto("5_no_reportable")
    nb.select(2); yield 3
    c = vistas["PestanaComparar"]
    c.lista.selection_set("Video_268_EXP3_FAPS2_40V", "Video_466_EXP5_FAPS4_40V", "Video_583_EXP6_CTRL4_40V")
    next(w for w in hijos(root) if w.winfo_class() == "TButton" and w["text"] == "Comparar").invoke()
    yield 5
    c.sub.select(2); yield 0.8; foto("7_comparar_grafico")
    root.destroy()


bucle = tk.Misc.mainloop


def con_guion(root, n=0):
    g = guion(root)

    def paso():
        try:
            s = next(g)
        except StopIteration:
            return
        except Exception:
            root.destroy()
            raise
        root.after(int(1000 * s), paso)
    root.after(500, paso)
    bucle(root, n)


tk.Misc.mainloop = con_guion
interfaz.main()
