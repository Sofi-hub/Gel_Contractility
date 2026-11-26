"""Timestamps y fotogramas perdidos (src/pipeline.py, process_video). Paso 4 de
docs/revision-general-2026-11.md (2026-11-26).

    python tests/test_tiempos.py

Se graba un video sintético chico (60 fotogramas) y se REEMPLAZAN sus marcas de tiempo
por series sintéticas conocidas (se intercepta io_utils.read_pts_and_max_projection; el
mapa de máximos es el del video). Casos:

1. Regulares a 30 fps: 0 perdidos, eje = marcas.
2. Un hueco de 5 intervalos (4 fotogramas perdidos) y otro de 2 (1 perdido): 5 perdidos,
   2 huecos, y el eje respeta los huecos (no los "come" como fotograma / fps).
3. Fotogramas TARDÍOS (dt 1.5 seguido de 0.5, H14): 0 perdidos.
4. Tiempos "inventados" (todos los dt iguales): dt_identicos_frac = 1 (dispara el aviso).
5. E8 (comportamiento ACTUAL, revisión 2026-11): con MENOS marcas que fotogramas, los
   fotogramas sobrantes caen a fotograma / fps SIN AVISO y la base sigue diciendo "pts".
   Esperado que cambie si se arregla E8.
"""
from __future__ import annotations
import contextlib
import io
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from src import io_utils  # noqa: E402
from src.pipeline import PipelineConfig, process_video  # noqa: E402

ok = True
N, FPS = 60, 30.0


def check(nombre, cond):
    global ok
    print(f"  {'OK   ' if cond else 'FALLA'} {nombre}")
    ok &= bool(cond)


def gel(h=200, w=300):
    y = np.arange(h)[:, None]
    franja = 1 / (1 + np.exp(-(y - 70) / 1.5)) - 1 / (1 + np.exp(-(y - 140) / 1.5))
    rng = np.random.default_rng(len(_frames))
    img = 40 + 150 * franja + np.zeros((h, w))
    return np.clip(img + rng.normal(0, 1.5, img.shape), 0, 255).astype(np.uint8)


_frames: list = []
_original = io_utils.read_pts_and_max_projection


def correr(ruta, pts):
    def falso(video_path, stride=5):
        _, mp = _original(video_path, stride=stride)
        return np.asarray(pts, float), mp
    io_utils.read_pts_and_max_projection = falso
    try:
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            df = process_video(str(ruta), PipelineConfig(base_tiempo="pts"), verbose=True)
    finally:
        io_utils.read_pts_and_max_projection = _original
    return df, salida.getvalue()


with tempfile.TemporaryDirectory() as tmp:
    ruta = Path(tmp) / "t.avi"
    f0 = gel()
    vw = cv2.VideoWriter(str(ruta), cv2.VideoWriter_fourcc(*"FFV1"), FPS, (f0.shape[1], f0.shape[0]), False)
    for _ in range(N):
        f = gel(); _frames.append(f); vw.write(f)
    vw.release()

    dt = 1 / FPS
    # 1. regulares, con un jitter chico (como los reales: no todos idénticos)
    jit = np.random.default_rng(1).normal(0, 2e-4, N)
    reg = np.arange(N) * dt + jit
    df, _ = correr(ruta, reg)
    check(f"regulares: {df.attrs['frames_faltantes']:.0f} perdidos, base {df.attrs['base_tiempo']}, "
          "eje = marcas", df.attrs["frames_faltantes"] == 0 and df.attrs["base_tiempo"] == "pts"
          and np.allclose(df["time_s"], reg - reg[0]))

    # 2. huecos: después del fotograma 20 se pierden 4 (dt = 5), después del 40 se pierde 1 (dt = 2)
    pasos = np.full(N - 1, dt)
    pasos[20], pasos[40] = 5 * dt, 2 * dt
    hue = np.concatenate([[0], np.cumsum(pasos)]) + jit
    df, _ = correr(ruta, hue)
    check(f"huecos de 5 y 2 intervalos: {df.attrs['frames_faltantes']:.0f} perdidos (5), "
          f"{df.attrs['n_huecos_pts']} huecos (2)",
          df.attrs["frames_faltantes"] == 5 and df.attrs["n_huecos_pts"] == 2)
    dur = df["time_s"].iloc[-1]
    check(f"el eje respeta los huecos: dura {dur:.3f} s (con fotograma / fps serían "
          f"{(N - 1) / FPS:.3f} s)", abs(dur - (N - 1 + 5) * dt) < 2e-3)

    # 3. tardíos (H14): dt 1.5 seguido de 0.5, cinco veces
    pasos = np.full(N - 1, dt)
    for i in (5, 15, 25, 35, 45):
        pasos[i], pasos[i + 1] = 1.5 * dt, 0.5 * dt
    tar = np.concatenate([[0], np.cumsum(pasos)]) + jit
    df, _ = correr(ruta, tar)
    check(f"fotogramas tardíos (1.5 + 0.5): {df.attrs['frames_faltantes']:.0f} perdidos (0), "
          f"{df.attrs['n_huecos_pts']} huecos (0)",
          df.attrs["frames_faltantes"] == 0 and df.attrs["n_huecos_pts"] == 0)
    # el límite: 1.8 intervalos cuenta como hueco solo si es más
    pasos = np.full(N - 1, dt); pasos[30] = 1.7 * dt
    df, _ = correr(ruta, np.concatenate([[0], np.cumsum(pasos)]) + jit)
    check("un dt de 1.7 intervalos no es hueco", df.attrs["n_huecos_pts"] == 0)

    # 4. tiempos inventados: todos los dt iguales
    df, _ = correr(ruta, np.arange(N) * dt)
    check(f"tiempos inventados: dt idénticos {100 * df.attrs['dt_identicos_frac']:.0f} % (100)",
          df.attrs["dt_identicos_frac"] > 0.99)

    # 5. E8 ACTUAL: 5 marcas menos que fotogramas
    corto = hue[:N - 5]
    df, txt = correr(ruta, corto)
    t = df["time_s"].to_numpy()
    sobrantes = t[N - 5:]
    check(f"E8 ACTUAL: con {len(corto)} marcas y {N} fotogramas, los 5 últimos usan "
          f"fotograma / fps ({sobrantes[0]:.3f} s, menor que el anterior {t[N - 6]:.3f} s: "
          f"el eje RETROCEDE)", np.allclose(sobrantes, np.arange(N - 5, N) / FPS)
          and sobrantes[0] < t[N - 6])
    check(f"E8 ACTUAL: base de tiempo sigue diciendo '{df.attrs['base_tiempo']}' y no hay AVISO "
          f"en la consola. Esperado que cambie si se arregla E8.",
          df.attrs["base_tiempo"] == "pts" and "AVISO" not in txt)

print("\nTODO OK" if ok else "\nHAY FALLAS")
sys.exit(0 if ok else 1)
