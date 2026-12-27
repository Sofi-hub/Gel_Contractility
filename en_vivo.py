"""
en_vivo.py
----------
Visor EN VIVO, orientativo: mientras se graba, muestra si la franja se mueve.

    python en_vivo.py                          (o doble clic en EnVivo.bat)
    python en_vivo.py --reproducir video.mp4   ventana de prueba que pasa un video en bucle

No habla con el microscopio: le saca imagenes a la ventana de ZEISS Labscope, que tiene
que estar abierta. NO reemplaza al analisis: no cuenta contracciones, no mide cinetica y no
guarda nada. El video se graba con Labscope, como siempre, y se analiza despues.

Partes (de la captura a la pantalla):
  CapturaVentana   la imagen de una ventana de Windows (ctypes, sin dependencias nuevas)
  Motor            calibra 5 s y mide center_px con src.pipeline.process_frame, SIN cambiarlo
  Trabajo          dos hilos: uno captura, otro mide SIEMPRE la ultima imagen (saltea si se atrasa)
  App              la ventana

Mediciones y limites: data/_mediciones_fases/en_vivo/LEEME.md
"""
from __future__ import annotations

import argparse
import collections
import ctypes
import os
import sys
import threading
import time
from dataclasses import dataclass, field

import cv2
import numpy as np

from src import io_utils, preprocessing
from src.pipeline import PipelineConfig, process_frame

CALIBRACION_S = 5.0        # con 1 s la zona sale parecida; 5 s tolera mejor una contraccion al empezar
VENTANA_S = 30.0           # lo que se ve en la curva
CONGELADA_S = 3.0          # sin ninguna imagen nueva durante este tiempo -> aviso
RECIENTE_S = 2.0           # tramo que miran los avisos de borde
GROSOR_CHICO_PX = 150      # con la imagen a la mitad, 466 (100 px de grosor) exageraba 2.3 veces
SACUDIDA_PX = 1.0          # corrimiento del FONDO, en px de la imagen capturada
SACUDIDA_EXPLICADA = 0.5   # parte del cambio del fondo que ese corrimiento tiene que explicar
SACUDIDA_MAX_PX = 30       # un corrimiento mayor no se puede comprobar: no se avisa
RESIDUO_PX = 3.0           # bordes que ya no forman una curva: la franja no esta donde se busca
SACUDIDA_MOSTRAR_S = 5.0   # cuanto queda escrito el aviso
RECORTE_MIN_PX = 130       # la zona del metodo exige 120 px de ancho


# --------------------------------------------------------------------------
# Captura de una ventana (solo Windows)
# --------------------------------------------------------------------------
class SinSenal(Exception):
    """No hay imagen; el texto dice por que y se muestra tal cual."""


_API = None
EXCLUIR = 0x11              # WDA_EXCLUDEFROMCAPTURE


def _api():
    """user32 / gdi32 con los tipos declarados (sin eso, en 64 bits los handles se cortan)."""
    global _API
    if _API is not None:
        return _API
    if not sys.platform.startswith("win"):
        raise SinSenal("La captura de ventanas solo funciona en Windows.")
    from ctypes import wintypes as w
    u, g = ctypes.WinDLL("user32"), ctypes.WinDLL("gdi32")
    ent, pv = ctypes.c_int, ctypes.c_void_p
    for f, res, args in (
        (u.IsWindow, w.BOOL, [w.HWND]), (u.IsIconic, w.BOOL, [w.HWND]),
        (u.IsWindowVisible, w.BOOL, [w.HWND]),
        (u.GetWindowRect, w.BOOL, [w.HWND, ctypes.POINTER(w.RECT)]),
        (u.GetWindowTextLengthW, ent, [w.HWND]),
        (u.GetWindowTextW, ent, [w.HWND, w.LPWSTR, ent]),
        (u.GetWindowThreadProcessId, w.DWORD, [w.HWND, ctypes.POINTER(w.DWORD)]),
        (u.GetDC, w.HDC, [w.HWND]), (u.ReleaseDC, ent, [w.HWND, w.HDC]),
        (u.PrintWindow, w.BOOL, [w.HWND, w.HDC, w.UINT]),
        (u.GetAncestor, w.HWND, [w.HWND, w.UINT]), (u.WindowFromPoint, w.HWND, [w.POINT]),
        (u.SetWindowDisplayAffinity, w.BOOL, [w.HWND, w.DWORD]),
        (u.GetWindowDisplayAffinity, w.BOOL, [w.HWND, ctypes.POINTER(w.DWORD)]),
        (g.CreateCompatibleDC, w.HDC, [w.HDC]), (g.DeleteDC, w.BOOL, [w.HDC]),
        (g.CreateDIBSection, w.HBITMAP, [w.HDC, pv, w.UINT, ctypes.POINTER(pv), w.HANDLE, w.DWORD]),
        (g.SelectObject, w.HGDIOBJ, [w.HDC, w.HGDIOBJ]), (g.DeleteObject, w.BOOL, [w.HGDIOBJ]),
        (g.BitBlt, w.BOOL, [w.HDC, ent, ent, ent, ent, w.HDC, ent, ent, w.DWORD]),
    ):
        f.restype, f.argtypes = res, args
    _API = (u, g, w)
    return _API


def listar_ventanas() -> list[tuple[int, str]]:
    """(hwnd, titulo) de las ventanas visibles que no son de este programa; Labscope primero."""
    u, _, w = _api()
    salida = []

    @ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
    def ver(h, _l):
        n = u.GetWindowTextLengthW(h)
        if n and u.IsWindowVisible(h):
            pid = w.DWORD()
            u.GetWindowThreadProcessId(h, ctypes.byref(pid))
            r = w.RECT()
            u.GetWindowRect(h, ctypes.byref(r))
            if pid.value != os.getpid() and (u.IsIconic(h) or
                                             (r.right - r.left > 150 and r.bottom - r.top > 150)):
                b = ctypes.create_unicode_buffer(n + 1)
                u.GetWindowTextW(h, b, n + 1)
                salida.append((int(h), b.value))
        return True

    u.EnumWindows(ver, 0)
    claves = ("labscope", "zeiss", "stemi")
    return sorted(salida, key=lambda v: not any(c in v[1].lower() for c in claves))


def excluida(hwnd: int) -> bool:
    """Windows confirma que esa ventana no sale en las capturas de pantalla?"""
    u, _, w = _api()
    v = w.DWORD()
    return bool(u.GetWindowDisplayAffinity(hwnd, ctypes.byref(v))) and v.value == EXCLUIR


class CapturaVentana:
    """Imagen (BGR, copia propia) de la ventana `hwnd`.

    Modo "pantalla" (el de siempre): BitBlt de lo que se ve. No le pide nada al programa
    capturado, asi que no puede frenar una grabacion; a cambio la ventana tiene que estar a la
    vista, y `tapada()` avisa si no lo esta.
    Modo "ventana": PrintWindow. Funciona aunque este tapada, pero el programa capturado se
    tiene que redibujar en cada imagen: es mas lento y puede molestarlo mientras graba."""

    def __init__(self, hwnd: int, modo: str = "pantalla"):
        self.hwnd, self.modo = hwnd, modo
        self._dc = self._bmp = self._viejo = None
        self._buf, self._tam = None, None

    def _preparar(self, ancho, alto):
        if self._tam == (ancho, alto):
            return
        self.cerrar()
        _, g, _ = _api()
        self._dc = g.CreateCompatibleDC(None)
        # BITMAPINFOHEADER: 32 bits por pixel, alto negativo = de arriba hacia abajo
        info = (ctypes.c_int32 * 11)(40, ancho, -alto, 1 | (32 << 16))
        bits = ctypes.c_void_p()
        self._bmp = g.CreateDIBSection(self._dc, info, 0, ctypes.byref(bits), None, 0)
        if not self._bmp:
            self.cerrar()
            raise SinSenal("Windows no pudo reservar memoria para la imagen.")
        self._viejo = g.SelectObject(self._dc, self._bmp)
        self._buf = np.ctypeslib.as_array(
            ctypes.cast(bits, ctypes.POINTER(ctypes.c_uint8)), (alto, ancho, 4))
        self._tam = (ancho, alto)

    def leer(self) -> np.ndarray:
        u, g, w = _api()
        if not u.IsWindow(self.hwnd):
            raise SinSenal("La ventana elegida se cerró. Abrila, tocá Actualizar y volvé a iniciar.")
        if u.IsIconic(self.hwnd):
            raise SinSenal("La ventana elegida está minimizada: restaurala.")
        r = w.RECT()
        u.GetWindowRect(self.hwnd, ctypes.byref(r))
        ancho, alto = r.right - r.left, r.bottom - r.top
        if ancho <= 0 or alto <= 0:
            raise SinSenal("La ventana elegida no tiene tamaño.")
        self._preparar(ancho, alto)
        if self.modo == "ventana":
            ok = u.PrintWindow(self.hwnd, self._dc, 2)     # 2 = PW_RENDERFULLCONTENT
            if ok and self._lisa():
                raise SinSenal("La ventana entrega una imagen vacía: usá Captura: pantalla.")
        else:
            pantalla = u.GetDC(None)
            try:
                # coordenadas del escritorio completo: sirven tambien las negativas
                ok = g.BitBlt(self._dc, 0, 0, ancho, alto, pantalla, r.left, r.top, 0x00CC0020)
            finally:
                u.ReleaseDC(None, pantalla)
        if not ok:
            raise SinSenal("Windows no entregó la imagen de la ventana.")
        g.GdiFlush()
        # COPIA contigua: OpenCV no puede dibujar sobre una vista de 3 de los 4 canales, y el
        # bufer se reescribe en la proxima lectura.
        return cv2.cvtColor(self._buf, cv2.COLOR_BGRA2BGR)

    def _lisa(self) -> bool:
        """Imagen de un solo tono en el centro (el marco puede venir bien y el contenido negro)."""
        h, a = self._buf.shape[:2]
        c = self._buf[h // 4: 3 * h // 4: 4, a // 4: 3 * a // 4: 4, :3]
        return c.size > 0 and int(c.max()) - int(c.min()) <= 2

    def tapada(self, recorte=None) -> bool:
        """Hay otra ventana encima de la zona? (5 x 5 puntos). No cuenta la que esta
        excluida de las capturas, como la de este visor (App._ocultar_de_capturas)."""
        if self.modo != "pantalla":
            return False
        u, _, w = _api()
        r = w.RECT()
        if not u.GetWindowRect(self.hwnd, ctypes.byref(r)):
            return False
        x0, y0, x1, y1 = recorte or (0, 0, r.right - r.left, r.bottom - r.top)
        for fx in (.05, .275, .5, .725, .95):
            for fy in (.05, .275, .5, .725, .95):
                p = w.POINT(int(r.left + x0 + fx * (x1 - x0)), int(r.top + y0 + fy * (y1 - y0)))
                h = u.GetAncestor(u.WindowFromPoint(p), 2)
                if h and h != self.hwnd and not excluida(h):
                    return True
        return False

    def cerrar(self):
        if self._dc:
            _, g, _ = _api()
            self._buf = None
            if self._bmp:
                g.SelectObject(self._dc, self._viejo)
                g.DeleteObject(self._bmp)
            g.DeleteDC(self._dc)
        self._dc = self._bmp = self._viejo = self._tam = None


# --------------------------------------------------------------------------
# Motor: la medida, sin ventanas ni hilos
# --------------------------------------------------------------------------
def movimiento_fondo(ref: np.ndarray, act: np.ndarray) -> tuple[float, float]:
    """(corrimiento en px, fraccion explicada) entre dos recortes del FONDO.

    La correlacion de fase propone un corrimiento, pero sobre un fondo casi liso inventa
    (hasta 300 px en videos quietos). Por eso se COMPRUEBA: se corre la referencia esa
    cantidad y se mira que parte de la diferencia entre las dos imagenes desaparece."""
    a, b = (cv2.GaussianBlur(v.astype(np.float32), (0, 0), 2) for v in (ref, act))
    h, w = a.shape
    m = SACUDIDA_MAX_PX
    if h <= 2 * m + 8 or w <= 2 * m + 8:
        return 0.0, 0.0
    (dx, dy), _ = cv2.phaseCorrelate(a, b, cv2.createHanningWindow((w, h), cv2.CV_32F))
    d = float(np.hypot(dx, dy))
    if not np.isfinite(d) or d > m:
        return 0.0, 0.0
    c = cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (w, h))
    dentro = (slice(m, h - m), slice(m, w - m))
    antes = float(np.var(b[dentro] - a[dentro]))
    despues = float(np.var(b[dentro] - c[dentro]))
    return d, max(0.0, 1.0 - despues / antes) if antes > 0 else 0.0


@dataclass
class Estado:
    """Lo que la pantalla necesita para dibujar (una foto del motor)."""
    fase: str = "calibrando"            # calibrando | midiendo | sin_zona
    progreso: float = 0.0
    avisos: list = field(default_factory=list)
    grosor_px: float = float("nan")
    zona: tuple | None = None           # (x_ini, x_fin), en la imagen ya girada
    bordes: tuple | None = None         # (y_sup, y_inf) del ultimo fotograma, idem
    rotacion: int = 0
    forma: tuple = (0, 0)


class Motor:
    """Recibe imagenes en gris de la zona marcada y devuelve center_px.

    La medida de cada fotograma es la del programa (`process_frame`). Lo unico distinto es
    de donde sale la zona: aca de los primeros segundos, no del video entero."""

    def __init__(self, rotacion: int | None = None, gel_oscuro: bool = False,
                 calibracion_s: float = CALIBRACION_S):
        self.rotacion_pedida, self.gel_oscuro = rotacion, gel_oscuro
        self.calibracion_s = calibracion_s
        self.config = PipelineConfig()
        self.reiniciar()

    def reiniciar(self):
        self.max_proj, self.t0, self.n_calib = None, None, 0
        self.roi = self.x = None
        self.rot = 0
        self.fase, self.nota = "calibrando", ""
        self.serie = collections.deque()     # (t, center_px o NaN)
        self.grosores = collections.deque(maxlen=300)
        self.recientes = collections.deque()  # (t, sin medida, fraccion en el limite, residuo)
        self.config.half_window = PipelineConfig().half_window
        self.fondo, self.ref_fondo, self.t_ref, self.n = None, None, 0.0, 0
        self.t_sacudida = -1e9
        self.progreso, self.ultimo_borde, self.forma = 0.0, None, (0, 0)

    def procesar(self, gris: np.ndarray, t: float) -> Estado:
        if self.gel_oscuro:
            gris = 255 - gris
        if self.fase == "calibrando":
            self._calibrar(gris, t)
        elif self.fase == "midiendo":
            self._medir(io_utils.rotar(gris, self.rot), t)
        return self.estado(t)

    def _calibrar(self, gris, t):
        if self.max_proj is None:
            self.max_proj, self.t0 = gris.copy(), t
        else:
            np.maximum(self.max_proj, gris, out=self.max_proj)
        self.n_calib += 1
        self.progreso = min(1.0, (t - self.t0) / max(self.calibracion_s, 1e-9))
        if self.progreso < 1.0 or self.n_calib < 10:
            return
        mp, dudosa = self.max_proj, False
        if self.rotacion_pedida is None:
            self.rot, _, dudosa = io_utils.elegir_rotacion(mp)
        else:
            self.rot = self.rotacion_pedida
        mp = io_utils.rotar(mp, self.rot)
        self.forma = mp.shape
        c = self.config
        try:
            roi = preprocessing.auto_detect_roi(
                mp, thickness_tolerance=c.roi_thickness_tolerance,
                min_gradient_for_roi=c.roi_min_gradient, max_thickness_slope=c.roi_max_slope,
                n_columns=c.n_columns, min_column_spacing_px=c.roi_min_column_spacing_px,
                min_columns=c.roi_min_columns, max_variacion_pct=c.roi_max_variacion_pct)
        except Exception:
            roi = None
        q = (roi or {}).get("roi_quality", {})
        # Los mismos niveles flojos que hacen avisar a describe_roi. En vivo no se sigue: una
        # curva sobre los menus de Labscope parece una medida y no lo es.
        if roi is None or q.get("method") in ("solo_nitidez", "franja_completa", "fallback_margin"):
            self.fase = "sin_zona"
            return
        self.roi = roi
        n = int(q.get("n_columnas_usadas") or c.n_columns)
        self.x = np.linspace(roi["x_start"], roi["x_end"] - 1, n).astype(int)
        if not q.get("cumple_criterio_aceptacion"):
            self.nota = "el grosor varía mucho dentro de la zona: marcá una parte más pareja"
        elif dudosa:
            self.nota = "orientación dudosa: si el gel está vertical, elegí Gel: vertical"
        self._elegir_fondo(mp.shape[0])
        self.fase = "midiendo"

    def _elegir_fondo(self, alto):
        """La franja de filas mas alta que quede fuera del gel (con 40 px de margen)."""
        xs, xe = self.roi["x_start"], self.roi["x_end"]
        arriba = int(np.nanmin(self.roi["top_guess"][xs:xe])) - 40
        abajo = int(np.nanmax(self.roi["bottom_guess"][xs:xe])) + 40
        a, b = (0, arriba) if arriba >= alto - abajo else (abajo, alto)
        self.fondo = (max(0, a), min(alto, b)) if b - a >= 32 else None

    def _medir(self, img, t):
        r = process_frame(img, self.x, self.roi["top_guess"], self.roi["bottom_guess"], self.config)
        mal = r["frame_quality"] == "REJECTED"
        self.serie.append((t, r["center_px"]))
        while self.serie and t - self.serie[0][0] > VENTANA_S:
            self.serie.popleft()
        if not mal:
            self.grosores.append(r["thickness_px"])
        self.ultimo_borde = None if mal else (r["y_top_px"], r["y_bottom_px"])
        self.recientes.append((t, mal, r["n_bordes_en_limite"] / (2 * len(self.x)),
                               np.nan if mal else max(r["residual_top_px"], r["residual_bottom_px"])))
        while self.recientes and t - self.recientes[0][0] > RECIENTE_S:
            self.recientes.popleft()
        # Como el programa, que pasa solo de +-15 a +-30 px si el borde se sale (068): aca, si
        # se sale en 3 fotogramas de los ultimos 2 s. Queda asi hasta recalibrar.
        if (self.config.half_window < 30
                and sum(ma or li > 0.2 for _, ma, li, _ in self.recientes) >= 3):
            self.config.half_window = 30
            self.recientes.clear()
        self.n += 1
        if self.fondo and self.n % 3 == 1:      # ~10 veces por segundo alcanza
            xs, xe = self.roi["x_start"], self.roi["x_end"]
            f = img[self.fondo[0]:self.fondo[1], xs:xe]
            if self.ref_fondo is not None:
                d, explica = movimiento_fondo(self.ref_fondo, f)
                if d >= SACUDIDA_PX and explica >= SACUDIDA_EXPLICADA:
                    self.t_sacudida = t
            if self.ref_fondo is None or t - self.t_ref >= 1.0:   # contra ~1 s antes: la
                self.ref_fondo, self.t_ref = f.copy(), t          # deriva lenta no es sacudida

    @property
    def grosor(self) -> float:
        return float(np.median(self.grosores)) if self.grosores else float("nan")

    def curva(self) -> tuple[np.ndarray, np.ndarray]:
        """(t, desplazamiento en % del grosor) respecto de la mediana de lo que se ve.
        Positivo = hacia abajo en la imagen (o a un costado, si el gel es vertical)."""
        if not self.serie:
            return np.empty(0), np.empty(0)
        t, c = np.array(self.serie, float).T
        if not np.isfinite(c).any():
            return t, np.full(len(t), np.nan)
        return t, 100.0 * (c - np.nanmedian(c)) / self.grosor

    def estado(self, t: float) -> Estado:
        avisos = []
        if self.fase == "sin_zona":
            avisos.append("No se encontró la franja del gel. Marcá de nuevo la zona (solo la imagen, "
                          "sin menús) y revisá el enfoque.")
        elif self.fase == "midiendo":
            if t - self.t_sacudida < SACUDIDA_MOSTRAR_S:
                avisos.append("Posible sacudida: también se movió el fondo, no solo el gel.")
            if len(self.recientes) >= 5:
                _, mal, limite, residuo = np.array(self.recientes, float).T
                if mal.mean() > 0.5:
                    avisos.append("Borde perdido: tocá Recalibrar.")
                elif np.median(limite) > 0.2 or np.nanmedian(residuo) > RESIDUO_PX:
                    avisos.append("La franja ya no está donde se calibró: tocá Recalibrar.")
            if self.grosor < GROSOR_CHICO_PX:
                avisos.append(f"La franja se ve chica ({self.grosor:.0f} px de grosor): poné la imagen "
                              "de Labscope al 100 %; así las amplitudes pueden salir exageradas.")
            if self.nota:
                avisos.append("Zona: " + self.nota + ".")
        zona = (self.roi["x_start"], self.roi["x_end"]) if self.roi else None
        return Estado(self.fase, self.progreso, avisos, self.grosor, zona, self.ultimo_borde,
                      self.rot, self.forma)


# --------------------------------------------------------------------------
# Los dos hilos
# --------------------------------------------------------------------------
class Trabajo:
    """captura -> (solo la ultima imagen) -> medida. La pantalla lee `foto()`."""

    def __init__(self, captura, fps: float = 30.0):
        self.captura, self.periodo = captura, 1.0 / fps
        self.motor: Motor | None = None
        self.recorte = None                  # (x0, y0, x1, y1) en px de la ventana
        self.forma_recorte = None            # tamaño de la ventana cuando se marco
        self._cv = threading.Condition()
        self._seguir = True
        self._img, self._t, self._num = None, 0.0, 0
        self._lock = threading.Lock()        # protege al motor
        self.sin_senal, self.problema, self.error = "", "", ""   # captura, zona, interno
        self.t_nueva = time.perf_counter()
        self.estado: Estado | None = None
        self.medidos = collections.deque(maxlen=60)
        self.hilos = [threading.Thread(target=self._proteger, args=(f,), daemon=True)
                      for f in (self._capturar, self._medir)]

    def iniciar(self):
        for h in self.hilos:
            h.start()

    def detener(self):
        with self._cv:
            self._seguir = False
            self._cv.notify_all()
        for h in self.hilos:
            h.join(timeout=2.0)

    def _proteger(self, f):
        """Un hilo que falla lo DICE en la ventana (el programa anterior moria callado)."""
        try:
            f()
        except Exception as e:
            self.error = f"Error interno ({type(e).__name__}: {e}). Tocá Detener y volvé a iniciar."

    def fijar_zona(self, recorte, forma, motor: Motor):
        with self._lock:
            self.recorte, self.forma_recorte, self.motor = recorte, forma, motor
            self.estado, self.problema = None, ""
            self.medidos.clear()

    def recalibrar(self):
        with self._lock:
            if self.motor:
                self.motor.reiniciar()
                self.estado = None

    def _capturar(self):
        siguiente = time.perf_counter()
        try:
            while self._seguir:
                try:
                    img = self.captura.leer()
                    t = time.perf_counter()
                    with self._cv:
                        self._img, self._t = img, t
                        self._num += 1
                        self._cv.notify_all()
                    self.sin_senal = ""
                except SinSenal as e:
                    self.sin_senal = str(e)
                    time.sleep(0.3)
                siguiente = max(siguiente + self.periodo, time.perf_counter())
                time.sleep(max(0.0, siguiente - time.perf_counter()))
        finally:
            self.captura.cerrar()

    def _medir(self):
        visto, anterior = 0, None
        while True:
            with self._cv:
                self._cv.wait_for(lambda: not self._seguir or self._num != visto)
                if not self._seguir:
                    return
                visto, img, t = self._num, self._img, self._t
            with self._lock:
                if self.motor is None:
                    self.t_nueva = t
                    continue
                if img.shape[:2] != self.forma_recorte:
                    # la zona marcada ya no cae en el mismo lugar: no se sigue midiendo
                    self.motor, self.estado = None, None
                    self.problema = "La ventana cambió de tamaño: marcá la zona de nuevo."
                    continue
                x0, y0, x1, y1 = self.recorte
                gris = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
                # la misma imagen capturada dos veces no es un fotograma nuevo
                if anterior is not None and np.array_equal(gris, anterior):
                    continue
                anterior, self.t_nueva = gris, t
                self.estado = self.motor.procesar(gris, t)
                self.medidos.append(t)

    def foto(self):
        """(imagen, estado, curva, por segundo, avisos) para dibujar."""
        with self._cv:
            img = self._img
        with self._lock:
            est = self.estado
            curva = self.motor.curva() if self.motor else (np.empty(0), np.empty(0))
            hay_motor = self.motor is not None
            m = list(self.medidos)
        ahora = time.perf_counter()
        m = [x for x in m if ahora - x < 2.0]
        ritmo = (len(m) - 1) / (m[-1] - m[0]) if len(m) > 2 else 0.0
        avisos = [a for a in (self.error, self.sin_senal, self.problema) if a]
        if not avisos and hay_motor and ahora - self.t_nueva > CONGELADA_S:
            avisos.append("La imagen no cambia: ¿Labscope está en vivo?")
        if est:
            avisos += est.avisos
        return img, est, curva, ritmo, avisos


# --------------------------------------------------------------------------
# La ventana
# --------------------------------------------------------------------------
AZUL, ROJO, VERDE = "#1f77b4", "#b3261e", "#2e7d32"
CARTEL = "ORIENTATIVO: sirve para ver si la franja se mueve. No es el resultado del análisis."


class App:
    def __init__(self, raiz):
        import tkinter as tk
        from tkinter import ttk
        self.tk, self.raiz = tk, raiz
        self.trabajo: Trabajo | None = None
        self.ventanas, self.arrastre, self.escala, self.foto_tk = [], None, None, None
        self._vuelta, self._tapada = 0, False
        raiz.title("Gel en vivo (orientativo)")
        f = ttk.Frame(raiz, padding=8)
        f.pack(fill="x")
        ttk.Label(f, text="Ventana:").pack(side="left")
        self.combo = ttk.Combobox(f, state="readonly", width=42)
        self.combo.pack(side="left", padx=4)
        ttk.Button(f, text="Actualizar", command=self.actualizar).pack(side="left")
        ttk.Label(f, text="  Gel:").pack(side="left")
        self.gel = ttk.Combobox(f, state="readonly", width=11,
                                values=["automático", "horizontal", "vertical"])
        self.gel.current(0)
        self.gel.pack(side="left", padx=4)
        self.oscuro = tk.BooleanVar(value=False)
        ttk.Checkbutton(f, text="gel oscuro", variable=self.oscuro).pack(side="left")
        f = ttk.Frame(raiz, padding=(8, 0, 8, 8))
        f.pack(fill="x")
        ttk.Label(f, text="Captura:").pack(side="left")
        self.modo = ttk.Combobox(f, state="readonly", width=9, values=["pantalla", "ventana"])
        self.modo.current(0)
        self.modo.pack(side="left", padx=4)
        ttk.Label(f, text="  Capturas/s:").pack(side="left")
        self.fps = ttk.Combobox(f, state="readonly", width=4, values=["30", "15"])
        self.fps.current(0)
        self.fps.pack(side="left", padx=4)
        self.b_ini = ttk.Button(f, text="Iniciar", command=self.alternar)
        self.b_ini.pack(side="left", padx=(12, 4))
        self.b_cal = ttk.Button(f, text="Recalibrar", command=self.recalibrar, state="disabled")
        self.b_cal.pack(side="left")
        tk.Label(raiz, text=CARTEL, bg="#fff3cd", fg="#5c4400").pack(fill="x")
        self.guia = tk.Label(raiz, anchor="w", justify="left", padx=8)
        self.guia.pack(fill="x")
        self.aviso = tk.Label(raiz, anchor="w", justify="left", padx=8, fg=ROJO)
        self.aviso.pack(fill="x")
        self.curva = tk.Canvas(raiz, bg="white", height=230, highlightthickness=0)
        self.curva.pack(side="bottom", fill="x", padx=8, pady=8)
        self.imagen = tk.Canvas(raiz, bg="#222", highlightthickness=0, cursor="crosshair")
        self.imagen.pack(fill="both", expand=True, padx=8)
        self.imagen.bind("<ButtonPress-1>", self._apretar)
        self.imagen.bind("<B1-Motion>", self._mover)
        self.imagen.bind("<ButtonRelease-1>", self._soltar)
        raiz.bind("<Configure>", self._ajustar)
        raiz.protocol("WM_DELETE_WINDOW", self.cerrar)
        self.actualizar()
        self._reloj = raiz.after(100, self.dibujar)

    def _ajustar(self, _e=None):
        for l in (self.guia, self.aviso):
            l.configure(wraplength=max(200, self.raiz.winfo_width() - 24))

    # ---- botones
    def actualizar(self):
        self.ventanas = listar_ventanas()
        self.combo["values"] = [t for _, t in self.ventanas]
        if self.ventanas:
            self.combo.current(0)

    def alternar(self):
        if self.trabajo:
            return self.parar()
        i = self.combo.current()
        if i < 0:
            self.aviso["text"] = "No hay ninguna ventana para elegir: abrí Labscope y tocá Actualizar."
            return
        self.trabajo = Trabajo(CapturaVentana(self.ventanas[i][0], self.modo.get()),
                               float(self.fps.get()))
        self.trabajo.iniciar()
        self.b_ini["text"], self.b_cal["state"] = "Detener", "normal"
        for c in (self.combo, self.fps, self.modo):
            c["state"] = "disabled"

    def _ocultar_de_capturas(self):
        """Que esta ventana no salga en las capturas de pantalla (Windows 10 2004 o mas nuevo):
        si queda encima de Labscope, no se mide a si misma. Se repite mientras corre porque Tk
        cambia el hwnd al dibujar la ventana; si no se puede, `tapada()` la cuenta y avisa."""
        u, _, _ = _api()
        h = u.GetAncestor(self.raiz.winfo_id(), 2)
        if not excluida(h):
            u.SetWindowDisplayAffinity(h, EXCLUIR)

    def parar(self):
        if self.trabajo:
            self.trabajo.detener()
        self.trabajo = None
        self.b_ini["text"], self.b_cal["state"] = "Iniciar", "disabled"
        for c in (self.combo, self.fps, self.modo):
            c["state"] = "readonly"
        self.imagen.delete("all")
        self.curva.delete("all")
        self.aviso["text"] = ""

    def recalibrar(self):
        if self.trabajo:
            self.trabajo.recalibrar()

    def cerrar(self):
        self.raiz.after_cancel(self._reloj)
        if self.trabajo:
            self.trabajo.detener()
        self.raiz.destroy()

    # ---- marcar la zona con el mouse
    def _apretar(self, e):
        if self.trabajo and self.escala:
            self.arrastre = (e.x, e.y, e.x, e.y)

    def _mover(self, e):
        if self.arrastre:
            self.arrastre = (*self.arrastre[:2], e.x, e.y)

    def _soltar(self, _e):
        a, self.arrastre = self.arrastre, None
        if a and self.trabajo and self.escala:
            self.marcar(a)

    def marcar(self, a):
        s, dx, dy, forma = self.escala
        xs, ys = sorted((a[0], a[2])), sorted((a[1], a[3]))
        x0, x1 = (int(np.clip((v - dx) / s, 0, forma[1])) for v in xs)
        y0, y1 = (int(np.clip((v - dy) / s, 0, forma[0])) for v in ys)
        if x1 - x0 < RECORTE_MIN_PX or y1 - y0 < RECORTE_MIN_PX:
            if x1 - x0 > 5 or y1 - y0 > 5:       # un clic suelto no es una zona
                self.trabajo.problema = "La zona marcada es muy chica: marcá la imagen entera del gel."
            return
        rot = {"automático": None, "horizontal": 0, "vertical": 90}[self.gel.get()]
        self.trabajo.fijar_zona((x0, y0, x1, y1), forma, Motor(rot, self.oscuro.get()))

    # ---- dibujo (~12 veces por segundo; no depende de la velocidad de la medida)
    def dibujar(self):
        try:
            self._dibujar()
        finally:
            self._reloj = self.raiz.after(80, self.dibujar)

    def _dibujar(self):
        if not self.trabajo:
            self.guia["text"] = ("1) Abrí Labscope con la imagen al 100 %.  2) Elegí su ventana y tocá "
                                 "Iniciar.  3) Marcá con el mouse la imagen del gel, sin los menús.")
            return
        img, est, curva, ritmo, avisos = self.trabajo.foto()
        self._vuelta += 1
        if self._vuelta % 6 == 1:       # ~2 veces por segundo
            self._ocultar_de_capturas()
            self._tapada = self.trabajo.captura.tapada(
                self.trabajo.recorte if self.trabajo.motor else None)
        if self._tapada:
            avisos.insert(0, "Hay una ventana encima de la imagen y se está midiendo esa. Corréla a un costado.")
        self.aviso["text"] = "\n".join(avisos)
        if est is None:
            self.guia["text"] = "Marcá con el mouse la imagen del gel (con algo de fondo, sin los menús)."
            if self.trabajo.motor:
                self.guia["text"] = "Calibrando..."
        elif est.fase == "calibrando":
            self.guia["text"] = f"Calibrando: {100 * est.progreso:.0f} %"
        elif est.fase == "midiendo":
            self.guia["text"] = f"Midiendo: {ritmo:.0f} imágenes por segundo. Grosor {est.grosor_px:.0f} px."
        else:
            self.guia["text"] = "Sin medida."
        if img is not None and self._vuelta % 2:    # la imagen, a la mitad de ritmo que la curva
            self._dibujar_imagen(img, est)
        self._dibujar_curva(*curva)

    def _dibujar_imagen(self, img, est):
        from PIL import Image, ImageTk
        c = self.imagen
        W, H = c.winfo_width(), c.winfo_height()
        h, a = img.shape[:2]
        s = min(W / a, H / h)
        if s <= 0 or W < 20 or H < 20:
            return
        an, al = max(1, int(a * s)), max(1, int(h * s))
        dx, dy = (W - an) // 2, (H - al) // 2
        self.escala = (s, dx, dy, (h, a))
        v = cv2.resize(img, (an, al), interpolation=cv2.INTER_LINEAR)
        self.foto_tk = ImageTk.PhotoImage(Image.fromarray(cv2.cvtColor(v, cv2.COLOR_BGR2RGB)))
        c.delete("all")
        c.create_image(dx, dy, image=self.foto_tk, anchor="nw")
        rec = self.trabajo.recorte
        if rec and self.trabajo.motor:
            p = lambda x, y: (dx + x * s, dy + y * s)
            c.create_rectangle(*p(rec[0], rec[1]), *p(rec[2], rec[3]), outline="#ffb300", width=2)
            if est and est.bordes and est.zona:
                for y in est.bordes:
                    pts = [volver(x, y, est.rotacion, est.forma) for x in est.zona]
                    c.create_line(*[k for q in pts for k in p(rec[0] + q[0], rec[1] + q[1])],
                                  fill="#00e676", width=2)
        if self.arrastre:
            c.create_rectangle(*self.arrastre, outline="#ffffff", dash=(4, 3), width=2)

    def _dibujar_curva(self, t, v):
        c = self.curva
        c.delete("all")
        W, H, izq, der, arr, aba = c.winfo_width(), c.winfo_height(), 62, 12, 34, 34
        c.create_text(izq, 4, anchor="nw", text="Desplazamiento de la franja (% del grosor), "
                      f"últimos {VENTANA_S:.0f} s", fill="#333")
        ok = np.isfinite(v)
        if ok.sum() < 3 or W < 200:
            return
        # nunca menos de 1 % de alto en total: el ruido no tiene que parecer una contraccion
        lo, hi = float(v[ok].min()), float(v[ok].max())
        medio, semi = (lo + hi) / 2, max(0.5, 0.58 * (hi - lo))
        X = lambda q: W - der - (t[-1] - q) / VENTANA_S * (W - izq - der)
        Y = lambda q: arr + (medio - q) / (2 * semi) * (H - arr - aba) + (H - arr - aba) / 2
        for q in np.linspace(medio - semi, medio + semi, 5):
            c.create_line(izq, Y(q), W - der, Y(q), fill="#e6e6e6")
            c.create_text(izq - 6, Y(q), anchor="e", text=f"{q:.2f}", fill="#555")
        for s in range(0, int(VENTANA_S) + 1, 5):
            c.create_text(X(t[-1] - s), H - 6, anchor="s" if 0 < s < VENTANA_S else ("sw" if s else "se"), text=f"-{s} s" if s else "ahora", fill="#555")
        # los fotogramas sin medida cortan la linea; no se unen
        tramo = []
        for ti, vi in list(zip(t, v)) + [(0, np.nan)]:
            if np.isfinite(vi):
                tramo += [X(ti), Y(vi)]
            else:
                if len(tramo) >= 4:
                    c.create_line(*tramo, fill=AZUL, width=2)
                tramo = []


def volver(x, y, rot, forma):
    """Punto de la imagen girada -> punto de la imagen original. `forma` = la girada."""
    if rot == 90:
        return y, forma[1] - 1 - x
    if rot == 270:
        return forma[0] - 1 - y, x
    return x, y


def reproducir(video: str, ancho: int | None):
    """Ventana de prueba: pasa un video en bucle, a su velocidad, como si fuera Labscope."""
    import tkinter as tk
    from PIL import Image, ImageTk
    cap = cv2.VideoCapture(video)
    if not cap.isOpened():
        raise SystemExit(f"No se pudo abrir {video}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    r = tk.Tk()
    r.title("Labscope de prueba")
    et = tk.Label(r, bd=0)
    et.pack()
    est = {"t0": time.perf_counter(), "n": 0}

    def paso():
        ok, f = cap.read()
        if not ok:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            est.update(t0=time.perf_counter(), n=0)
            return r.after(1, paso)
        est["n"] += 1
        if ancho and ancho != f.shape[1]:
            f = cv2.resize(f, (ancho, round(f.shape[0] * ancho / f.shape[1])), interpolation=cv2.INTER_AREA)
        et.img = ImageTk.PhotoImage(Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)))
        et["image"] = et.img
        falta = est["t0"] + est["n"] / fps - time.perf_counter()
        r.after(max(1, int(1000 * falta)), paso)

    paso()
    r.mainloop()


def main():
    ap = argparse.ArgumentParser(description="Visor en vivo, orientativo")
    ap.add_argument("--reproducir", metavar="VIDEO", help="abrir una ventana de prueba con un video")
    ap.add_argument("--ancho", type=int, help="ancho en px de la ventana de prueba")
    a = ap.parse_args()
    from interfaz import activar_nitidez_windows, aplicar_tema, escalar_letras
    activar_nitidez_windows()       # tambien hace que las coordenadas de captura sean px reales
    if a.reproducir:
        return reproducir(a.reproducir, a.ancho)
    import tkinter as tk
    raiz = tk.Tk()
    raiz.geometry(f"{int(raiz.winfo_screenwidth() * .6)}x{int(raiz.winfo_screenheight() * .8)}+40+30")
    aplicar_tema(raiz, False)
    escalar_letras(raiz)
    App(raiz)
    raiz.mainloop()


if __name__ == "__main__":
    main()
