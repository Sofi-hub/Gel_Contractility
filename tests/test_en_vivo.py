"""Visor en vivo (en_vivo.py): el motor, los hilos y la captura, sin Labscope.

    python tests/test_en_vivo.py

1. El motor da EXACTAMENTE el center_px de process_frame y sigue un pulso conocido.
2. Avisos: sacudida (se mueve todo) si, contraccion (solo el gel) no; sin gel no inventa curva.
3. Gel vertical y gel oscuro.
4. Los hilos: cambio de tamaño, error interno e imagen congelada se avisan, no mueren callados.
5. La captura de una ventana propia, tapada por otra (solo si hay pantalla en Windows).
"""
from __future__ import annotations
import sys
import time
from pathlib import Path

import cv2
import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
import en_vivo as V  # noqa: E402
from src.pipeline import process_frame  # noqa: E402

ok = True


def check(nombre, cond, extra=""):
    global ok
    print(f"  {'OK   ' if cond else 'FALLA'} {nombre} {extra}")
    ok &= bool(cond)


H, W = 420, 400
FONDO = cv2.GaussianBlur(np.random.default_rng(1).normal(0, 60, (H + 40, W)), (0, 0), 3)
_rng = np.random.default_rng(2)


def gel(desp=0.0, golpe=0):
    """Franja de 160 px sobre un fondo con textura. `desp` mueve el gel; `golpe`, todo."""
    y = np.arange(H)[:, None] - desp - golpe
    franja = 1 / (1 + np.exp(-(y - 130) / 1.5)) - 1 / (1 + np.exp(-(y - 290) / 1.5))
    img = 45 + 150 * franja + FONDO[20 - golpe:20 - golpe + H] * (1 - franja)
    return np.clip(img + _rng.normal(0, 1.5, (H, W)), 0, 255).astype(np.uint8)


def pulso(t):
    return 4.0 * np.exp(-((t - 4.0) / 0.15) ** 2)


def correr(cuadro, dur=6.0, **kw):
    m, est = V.Motor(calibracion_s=2.0, **kw), []
    for k in range(int(dur * 30)):
        est.append(m.procesar(cuadro(k / 30), k / 30))
    return m, est


def aviso(est, texto):
    return any(texto in a for e in est for a in e.avisos)


m, est = correr(lambda t: gel(pulso(t)))
check("calibra y mide", est[-1].fase == "midiendo", f"zona {est[-1].zona}")
t, v = m.curva()
i = int(np.nanargmax(v))
check("ve el pulso de 4 px (2.5 % de 160 px) en su instante",
      abs(v[i] - 2.5) < 0.15 and abs(t[i] - 4.0) < 0.05, f"{v[i]:.2f} % en {t[i]:.2f} s")
f = gel(2.0)
m.procesar(f, 6.0)
r = process_frame(f, m.x, m.roi["top_guess"], m.roi["bottom_guess"], m.config)
check("center_px identico al de process_frame", m.serie[-1][1] == r["center_px"])
check("una contraccion no es sacudida", not aviso(est, "sacudida"))
_, est = correr(lambda t: gel(golpe=5 if t >= 4 else 0))
check("si se mueve todo, avisa sacudida", aviso(est, "sacudida"))
_, est = correr(lambda t: gel(40.0 if t > 3 else 0))
check("franja fuera de alcance: pide recalibrar", aviso(est, "Recalibrar"))

m, est = correr(lambda t: gel(5 * (pulso(t) + pulso(t - 1.5))))     # el primero sale recortado
check("se mueve 20 px: ensancha la busqueda a +-30 y sigue entero el siguiente",
      m.config.half_window == 30 and abs(np.nanmax(m.curva()[1]) - 12.5) < 1.0, f"{np.nanmax(m.curva()[1]):.1f} %")
m.reiniciar()
check("recalibrar vuelve a +-15", m.config.half_window == 15)
liso = lambda s: np.clip(120 + np.random.default_rng(s).normal(0, 2, (200, 300)), 0, 255).astype(np.uint8)
check("fondo liso con ruido: no inventa corrimiento",
      max(V.movimiento_fondo(liso(i), liso(i + 50))[1] for i in range(20)) < V.SACUDIDA_EXPLICADA)

m, est = correr(lambda t: _rng.integers(40, 50, (H, W), dtype=np.uint8), dur=3)
check("sin gel: lo dice y no dibuja curva", est[-1].fase == "sin_zona" and len(m.curva()[0]) == 0)

giro = lambda im: cv2.rotate(im, cv2.ROTATE_90_COUNTERCLOCKWISE)
m, est = correr(lambda t: giro(gel(pulso(t))), rotacion=90)
check("gel vertical: el mismo pulso", abs(np.nanmax(m.curva()[1]) - 2.5) < 0.15)
im = np.zeros((H, W), np.uint8)
im[100, 30] = 255
y, x = np.argwhere(cv2.rotate(giro(im), cv2.ROTATE_90_CLOCKWISE) == 255)[0]
vx, vy = V.volver(x, y, 90, (H, W))
check("los bordes se dibujan en su lugar con el gel girado", giro(im)[vy, vx] == 255)
m, est = correr(lambda t: 255 - gel(pulso(t)), gel_oscuro=True)
check("gel oscuro: el mismo pulso", abs(np.nanmax(m.curva()[1]) - 2.5) < 0.15)


class Falsa:
    """Captura simulada: `f(n)` da la imagen BGR n-esima o levanta un error."""
    modo = "ventana"

    def __init__(self, f):
        self.f, self.n = f, 0

    def leer(self):
        self.n += 1
        return self.f(self.n)

    def cerrar(self):
        pass


base = [cv2.cvtColor(gel(), cv2.COLOR_GRAY2BGR) for _ in range(8)]


def esperar(tr, texto, seg=8.0):
    fin = time.time() + seg
    while time.time() < fin:
        if any(texto in a for a in tr.foto()[4]):
            return True
        time.sleep(0.02)
    return False


def trabajo(f, calib=0.5):
    tr = V.Trabajo(Falsa(f), 30)
    tr.fijar_zona((0, 0, W, H), (H, W), V.Motor(calibracion_s=calib))
    tr.iniciar()
    return tr


achicar = {"si": False}
tr = trabajo(lambda n: base[n % 8][:300, :300].copy() if achicar["si"] else base[n % 8])
fin = time.time() + 8
while time.time() < fin and not (tr.estado and tr.estado.fase == "midiendo"):
    time.sleep(0.02)
check("los hilos calibran y miden", tr.estado is not None and tr.estado.fase == "midiendo")
tr.problema = "La zona marcada es muy chica"
time.sleep(0.3)
check("un aviso de zona no se borra solo", any("muy chica" in a for a in tr.foto()[4]))
achicar["si"] = True
check("ventana mas chica: avisa y no muere", esperar(tr, "cambió de tamaño") and tr.hilos[1].is_alive())
tr.detener()
check("los hilos terminan al detener", not any(h.is_alive() for h in tr.hilos))


def rompe(n):
    raise ValueError("prueba")


tr = trabajo(rompe)
check("un error interno se muestra", esperar(tr, "Error interno"))
tr.detener()
tr = trabajo(lambda n: base[0])
check("imagen congelada: avisa", esperar(tr, "no cambia"))
tr.detener()


def sin(n):
    raise V.SinSenal("La ventana elegida está minimizada")


tr = trabajo(sin)
check("sin señal: avisa el motivo", esperar(tr, "minimizada"))
tr.detener()

try:
    import tkinter as tk
    raiz = tk.Tk()
except Exception as e:
    raiz = None
    print(f"  (sin pantalla, no se prueba la captura: {e})")
if raiz is not None and sys.platform.startswith("win"):
    raiz.geometry("400x300+60+60")
    raiz.attributes("-topmost", True)      # que no la tape otra ventana del escritorio
    c = tk.Canvas(raiz, bg="#00ff00", highlightthickness=0)
    c.pack(fill="both", expand=True)
    c.create_rectangle(150, 100, 250, 200, fill="#0000ff")      # que no sea lisa
    tapa = tk.Toplevel(raiz, bg="#ff0000")
    tapa.geometry("500x420+30+30")
    tapa.attributes("-topmost", True)
    raiz.update()
    tapa.lift()
    for _ in range(10):
        raiz.update()
        time.sleep(0.03)
    u, _, _ = V._api()
    hwnd = u.GetAncestor(raiz.winfo_id(), 2)
    cap = V.CapturaVentana(hwnd)
    im = cap.leer()
    check("modo pantalla: ve lo que se ve", np.mean((im[..., 2] > 200) & (im[..., 1] < 60)) > 0.6)
    check("avisa que otra ventana la tapa", cap.tapada())
    u.SetWindowDisplayAffinity(u.GetAncestor(tapa.winfo_id(), 2), 0x11)
    for _ in range(8):
        raiz.update()
        time.sleep(0.03)
    im = cap.leer()
    check("la propia, excluida de las capturas, no se mide a si misma",
          not cap.tapada() and np.mean((im[..., 1] > 200) & (im[..., 2] < 60)) > 0.5
          and np.mean((im[..., 2] > 200) & (im[..., 1] < 60)) < 0.02)
    cap.cerrar()
    cap = V.CapturaVentana(hwnd, "ventana")
    im = cap.leer()
    verde = np.mean((im[..., 1] > 200) & (im[..., 2] < 60))
    rojo = np.mean((im[..., 2] > 200) & (im[..., 1] < 60))
    check("modo ventana: captura la ventana tapada", verde > 0.6 and rojo < 0.02,
          f"verde {verde:.0%}, rojo {rojo:.0%}")
    cv2.putText(im, "x", (5, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0))   # fallaba en el visor viejo
    check("se puede dibujar sobre la captura", im.flags["C_CONTIGUOUS"])
    raiz.destroy()
    try:
        cap.leer()
        check("ventana cerrada: avisa", False)
    except V.SinSenal:
        check("ventana cerrada: avisa", True)
    cap.cerrar()

print("TODO OK" if ok else "HAY FALLAS")
raise SystemExit(0 if ok else 1)
