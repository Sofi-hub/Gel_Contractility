"""
io_utils.py
-----------
Utilidades de entrada/salida: lectura de video frame a frame y
guardado de resultados. Mantenemos esto separado del resto para que
el pipeline no dependa de cómo llegan los frames (video, carpeta de
TIFFs, stack de ImageJ, etc.) — si mañana cambiás la fuente de datos,
solo tocás este archivo.
"""

from __future__ import annotations
from pathlib import Path
from typing import Generator, Optional
import os

import cv2
import numpy as np


# ---- orientación del gel (2026-10-15, videos de Andrés: gel VERTICAL) ----
# Todo el pipeline supone el gel HORIZONTAL (bordes arriba y abajo de cada
# columna). Si en el video está vertical, cada fotograma se gira 90° apenas se
# lee y el resto no cambia. Con rotacion = 0 no se toca nada (mismo objeto: los
# 11 videos de referencia dan idéntico bit a bit).
ROTACIONES = {0: None, 90: cv2.ROTATE_90_CLOCKWISE, 270: cv2.ROTATE_90_COUNTERCLOCKWISE}


def rotar(img: np.ndarray, rotacion: int) -> np.ndarray:
    """Gira la imagen `rotacion` grados en sentido horario (0, 90 o 270)."""
    if not rotacion:
        return img
    return cv2.rotate(img, ROTACIONES[int(rotacion)])


def cociente_orientacion(img: np.ndarray) -> float:
    """Variación del perfil promedio a lo largo de y dividida por la de x.
    Gel horizontal: > 1 (medido en los 11 videos: 3.0-13.8). Vertical: < 1
    (los mismos girados: 0.07-0.33; captura de Andrés: 0.05).
    data/_mediciones_fases/orientacion/."""
    g = img.astype(float)
    py, px = g.mean(axis=1), g.mean(axis=0)
    vy = np.percentile(py, 95) - np.percentile(py, 5)
    vx = np.percentile(px, 95) - np.percentile(px, 5)
    return float(vy / max(vx, 1e-9))


# Revisión 2026-11-15 (solo el AVISO; la regla de giro no cambia). La duda iba de
# 0.5 a 2 y dejaba afuera a Zelie 009, 010 y 011 (0.47-0.50), que la regla gira por
# error (gel horizontal sobre fondo claro). Medido: validados horizontales 2.8-13.8,
# validados verticales 0.04-0.09 (los horizontales girados: 0.07-0.33); Zelie
# 0.47-0.96. Con 0.4 avisan los 17 de Zelie y ninguno de los 20 validados
# (data/_mediciones_fases/avisos_revision/LEEME.md).
DUDA_ORIENTACION = (0.4, 2.0)


def dudosa_orientacion(cociente: float) -> bool:
    return bool(DUDA_ORIENTACION[0] <= cociente <= DUDA_ORIENTACION[1])


def elegir_rotacion(max_proj: np.ndarray) -> tuple[int, float, bool]:
    """(rotación en grados, cociente, dudosa). Se gira si el cociente es < 1.
    'dudosa' si está entre 0.4 y 2 (solo dispara un aviso; ningún video validado cae ahí)."""
    c = cociente_orientacion(max_proj)
    return (90 if c < 1.0 else 0), c, dudosa_orientacion(c)


def texto_orientacion(rot: int, cociente: float, dudosa: bool, automatica: bool,
                      figura: str) -> list[str]:
    """Líneas de consola sobre la orientación (solo texto). Con la orientación dudosa
    NO se afirma "el gel está VERTICAL": con fondo claro la regla gira por error un
    gel horizontal (los 17 de Zelie)."""
    if not automatica:
        return [f"  Cada fotograma se gira {rot}° (fijado con --rotar)."] if rot else []
    if dudosa:
        if rot:
            return [f"  AVISO: orientación dudosa (cociente {cociente:.2f}; claro = menos de "
                    f"{DUDA_ORIENTACION[0]:g} o más de {DUDA_ORIENTACION[1]:g}). El programa GIRA "
                    f"cada fotograma {rot}° porque el gel parece vertical, pero no es seguro: "
                    f"con fondo claro la regla se equivoca. Mirar {figura}; si el gel está "
                    f"horizontal en el video, volver a correr con --rotar 0."]
        return [f"  AVISO: orientación dudosa (cociente {cociente:.2f}; claro = menos de "
                f"{DUDA_ORIENTACION[0]:g} o más de {DUDA_ORIENTACION[1]:g}). El video NO se gira "
                f"(el gel parece horizontal). Mirar {figura}; si está vertical, volver a "
                f"correr con --rotar 90."]
    if rot:
        return [f"  El gel está VERTICAL en el video: cada fotograma se gira {rot}° "
                f"(cociente de orientación {cociente:.2f}; < 1 = vertical)."]
    return []



# --gel-oscuro (2026-11-26): invertir cada fotograma (255 - valor) AL LEERLO, antes de
# pasarlo a gris, de girarlo y de todo lo demas. Va por variable de entorno para que la
# vean tambien los procesos hijos (--procesos N). Apagada por defecto: el camino de
# siempre no cambia. Medido en data/_mediciones_fases/zelie_rescate/ (variante E).
_ENV_INVERTIR = "GEL_CONTRACTILITY_INVERTIR"


def fijar_gel_oscuro(activar: bool) -> None:
    if activar:
        os.environ[_ENV_INVERTIR] = "1"
    else:
        os.environ.pop(_ENV_INVERTIR, None)


def gel_oscuro_activo() -> bool:
    return os.environ.get(_ENV_INVERTIR) == "1"


def _leer(cap):
    ok, f = cap.read()
    if ok and gel_oscuro_activo():
        f = 255 - f
    return ok, f


def frame_generator(
    video_path: str | Path,
    start_frame: int = 0,
    end_frame: Optional[int] = None,
    rotacion: int = 0,
) -> Generator[tuple[int, np.ndarray], None, None]:
    """
    Generador perezoso de frames en escala de grises.

    Usamos un generador (yield) en vez de cargar todo el video en RAM:
    para videos largos de microscopía esto es la diferencia entre
    correr el pipeline o quedarte sin memoria.

    Yields
    ------
    (frame_index, frame_gray) : tupla con el índice del frame (int)
        y la imagen en escala de grises (np.ndarray, dtype=uint8).
    """
    video_path = str(video_path)
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise IOError(f"No se pudo abrir el video: {video_path}")

    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
    idx = start_frame

    try:
        while True:
            if end_frame is not None and idx >= end_frame:
                break
            ret, frame = _leer(cap)
            if not ret:
                break
            if frame.ndim == 3:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            yield idx, rotar(frame, rotacion)
            idx += 1
    finally:
        cap.release()


def read_pts_seconds(video_path: str | Path) -> np.ndarray:
    """Timestamp de presentacion de cada frame, en segundos.

    POR QUE HACE FALTA: `time = frame / fps` supone que no falta ningun
    frame. Si la grabacion perdio frames, ese eje se come el hueco y los
    eventos parecen MAS JUNTOS de lo que fueron. Paso en Video_466: su
    periodo de estimulacion medido por indice de frame daba 9.508 s (un
    +5.15% de error contra los 0.1 Hz configurados), y medido sobre los
    timestamps del contenedor da 10.008 s, indistinguible de lo configurado.
    Le faltaba ~4.8% de los frames.

    OJO con el desfasaje: `CAP_PROP_POS_MSEC` leido ANTES de `read()`
    devuelve el timestamp del frame ANTERIOR. Hay que leerlo despues.
    Verificado contra `ffprobe -show_entries packet=pts_time` (ordenado,
    porque los packets vienen en orden de decodificacion y con B-frames no
    son monotonos): coincide exacto, 0.000 ms de diferencia.
    """
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise IOError(f"No se pudo abrir el video: {video_path}")
    out = []
    try:
        while True:
            ret, _ = cap.read()
            if not ret:
                break
            out.append(cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0)
    finally:
        cap.release()
    return np.asarray(out, dtype=float)


def read_pts_and_max_projection(video_path: str | Path, stride: int = 5
                                 ) -> tuple[np.ndarray, np.ndarray]:
    """Timestamps (s) y mapa de maximos en UNA sola lectura del video.

    Da exactamente lo mismo que `read_pts_seconds` + `compute_max_projection`
    (verificado bit a bit en Video_prueba), pero lee el video una vez en vez
    de dos: leer el video era ~40 % del tiempo de main.py (2026-10-08).
    """
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise IOError(f"No se pudo abrir el video: {video_path}")
    pts, max_proj, idx = [], None, 0
    try:
        while True:
            # 2026-10-11: los fotogramas que no entran en el mapa de maximos solo
            # se "agarran" (grab), sin pasarlos a imagen: mismo timestamp, ~25 %
            # menos de tiempo en esta lectura (verificado bit a bit).
            if idx % stride == 0:
                ret, frame = _leer(cap)
            else:
                ret, frame = cap.grab(), None
            if not ret:
                break
            pts.append(cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0)
            if frame is not None:
                if frame.ndim == 3:
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                max_proj = frame.copy() if max_proj is None else np.maximum(max_proj, frame)
            idx += 1
    finally:
        cap.release()
    if max_proj is None:
        raise IOError(f"No se pudo leer ningún frame de: {video_path}")
    return np.asarray(pts, dtype=float), max_proj


def get_video_metadata(video_path: str | Path) -> dict:
    """Devuelve fps, cantidad de frames y resolución. Útil para el eje
    temporal de los gráficos finales (segundos en vez de # de frame)."""
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise IOError(f"No se pudo abrir el video: {video_path}")
    meta = {
        "fps": cap.get(cv2.CAP_PROP_FPS),
        "n_frames": int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
        "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
        "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
    }
    cap.release()
    return meta


def compute_max_projection(
    video_path: str | Path,
    stride: int = 1,
    max_frames: Optional[int] = None,
) -> np.ndarray:
    """
    Calcula el maxProjectStack directamente desde el video, sin pasar
    por ImageJ: para cada píxel, se queda con el valor máximo de
    intensidad observado a lo largo de todos los frames procesados.
    Es exactamente lo que hace ImageJ con "Z Project > Max Intensity",
    solo que acá lo hacemos frame a frame con np.maximum, sin cargar
    el video completo en memoria de una sola vez.

    Parameters
    ----------
    stride : procesa 1 de cada `stride` frames. Para el propósito de
             esto (ubicar dónde hubo movimiento en algún momento del
             video), no hace falta usar TODOS los frames — con
             stride=5 en un video largo ya alcanza y es mucho más
             rápido. Usá stride=1 si el video es corto.
    max_frames : límite opcional de frames a procesar (por si el
             video es muy largo y con los primeros N ya alcanza para
             capturar el rango de movimiento).

    Returns
    -------
    Imagen 2D (uint8) con el mismo alto/ancho que los frames del
    video, lista para pasarle a preprocessing.auto_detect_roi.
    """
    max_proj = None
    n_used = 0

    for idx, frame in frame_generator(video_path):
        if idx % stride != 0:
            continue
        if max_proj is None:
            max_proj = frame.copy()
        else:
            max_proj = np.maximum(max_proj, frame)
        n_used += 1
        if max_frames is not None and n_used >= max_frames:
            break

    if max_proj is None:
        raise IOError(f"No se pudo leer ningún frame de: {video_path}")

    return max_proj
