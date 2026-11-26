"""main.py --gel-oscuro (2026-11-26): invertir cada fotograma al leerlo.

Sintético: gel OSCURO con textura que se corre en vertical (corrimiento CONOCIDO,
subpíxel, por Fourier) sobre un fondo CLARO con textura que NO se mueve.
1. Sin la opción, la textura busca una franja clara, toma el fondo (quieto) y no
   mide el corrimiento (pendiente medido/real < 0.3).
2. Con la opción (io_utils.fijar_gel_oscuro), mide el corrimiento a +-5 %.
3. main.py --gel-oscuro --metodo textura lo registra en la hoja resumen; sin la
   opción queda "no", y la variable se apaga al terminar.
4. La ventana y la carpeta pasan --gel-oscuro solo si se marca.

    python tests/test_gel_oscuro.py
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from src import io_utils, textura  # noqa: E402
import interfaz  # noqa: E402

FPS, PER = 30.0, 4.0
AMPS = [1.0, 2.0, 4.0]


def _tex(h, w, seed, s=2.0):
    rng = np.random.default_rng(seed)
    return cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), s)


def video_gel_oscuro(ruta: Path, h=360, w=480):
    y = np.arange(h)[:, None]
    banda = 1 / (1 + np.exp(-(y - 110) / 6.0)) - 1 / (1 + np.exp(-(y - 250) / 6.0))
    gel = 60 + 25 * _tex(h, w, 1)              # gel oscuro con textura (se mueve)
    fondo = 200 + 20 * _tex(h, w, 2)           # fondo claro con textura (quieto)
    n = int(FPS * PER * (len(AMPS) + 1))
    t = np.arange(n) / FPS
    forma = lambda s: np.where(s < 0, 0, np.where(s < 0.1, s / 0.1, np.exp(-(s - 0.1) / 0.3)))
    d = sum(A * forma(t - PER * (j + 1)) for j, A in enumerate(AMPS))
    ky = np.fft.fftfreq(h)[:, None]
    Fg, Fb = np.fft.fft(gel, axis=0), np.fft.fft(banda * np.ones((1, w)), axis=0)
    rng = np.random.default_rng(0)
    vw = cv2.VideoWriter(str(ruta), cv2.VideoWriter_fourcc(*"mp4v"), FPS, (w, h), False)
    for i in range(n):
        sh = np.exp(-2j * np.pi * ky * d[i])
        g = np.real(np.fft.ifft(Fg * sh, axis=0))
        b = np.real(np.fft.ifft(Fb * sh, axis=0))
        img = fondo * (1 - b) + g * b + rng.normal(0, 2, (h, w))
        vw.write(np.clip(img, 0, 255).astype(np.uint8))
    vw.release()
    return d


def pendientes(m, d):
    dy = m["dy"] - np.median(m["dy"][: int(FPS * 3)])
    out = []
    for j, A in enumerate(AMPS):
        t0 = PER * (j + 1)
        tt = np.arange(len(d)) / FPS
        sel = (tt >= t0) & (tt < t0 + 1.5) & (np.abs(d) > 0.2 * A)
        out.append(float(np.sum(dy[sel] * d[sel]) / np.sum(d[sel] ** 2)))
    return out


def main():
    fallos = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        v = tmp / "sint_gel_oscuro.mp4"
        d = video_gel_oscuro(v)

        io_utils.fijar_gel_oscuro(False)
        sin = pendientes(textura.medir(v, rotacion=0), d)
        ok = all(abs(c) < 0.3 for c in sin)
        print(f"[{'OK' if ok else 'FALLA'}] sin --gel-oscuro no se mide el gel: medido/real "
              + ", ".join(f"{c:.2f}" for c in sin) + " (exige < 0.3)")
        if not ok:
            fallos.append("sin opcion")

        io_utils.fijar_gel_oscuro(True)
        try:
            con = pendientes(textura.medir(v, rotacion=0), d)
        finally:
            io_utils.fijar_gel_oscuro(False)
        ok = all(abs(c - 1) <= 0.05 for c in con)
        print(f"[{'OK' if ok else 'FALLA'}] con --gel-oscuro se mide el corrimiento conocido: "
              + ", ".join(f"A={A:g} px -> {c:.3f}" for A, c in zip(AMPS, con)) + " (exige 1 +- 0.05)")
        if not ok:
            fallos.append("con opcion")

        for flag, esperado in (([], "no"), (["--gel-oscuro"], "si")):
            out = tmp / f"out_{esperado}"
            r = subprocess.run([sys.executable, str(RAIZ / "main.py"), "--video", str(v),
                                "--output-dir", str(out), "--rotar", "0", "--metodo", "textura"]
                               + flag, cwd=str(RAIZ), capture_output=True, text=True,
                               encoding="utf-8", errors="replace")
            serie = out / "serie_temporal_sint_gel_oscuro.xlsx"
            valor = None
            if r.returncode == 0 and serie.is_file():
                res = pd.read_excel(serie, sheet_name="resumen")
                valor = dict(zip(res["Métrica"], res["Valor"])).get("gel oscuro (imagen invertida)")
            ok = valor == esperado
            print(f"[{'OK' if ok else 'FALLA'}] main.py {' '.join(flag) or '(sin opcion)'}: "
                  f"resumen dice gel oscuro = {valor!r} (espera {esperado!r})")
            if not ok:
                fallos.append(f"resumen {esperado}")
                print(r.stdout[-2000:], r.stderr[-2000:])
        ok = not io_utils.gel_oscuro_activo()
        print(f"[{'OK' if ok else 'FALLA'}] la inversion queda apagada al terminar")
        if not ok:
            fallos.append("queda prendida")

        c1 = interfaz.armar_comandos(str(v), str(tmp / "o"), True, False, False, metodo="textura")
        c2 = interfaz.armar_comandos(str(v), str(tmp / "o"), True, False, False, metodo="textura",
                                     gel_oscuro=True)
        c3 = interfaz.armar_comando_carpeta(str(tmp), str(tmp / "o"), True, True, False,
                                            metodo="textura", gel_oscuro=True)
        ok = ("--gel-oscuro" not in c1[0][1] and "--gel-oscuro" in c2[0][1]
              and "--gel-oscuro" in c3[0][1])
        print(f"[{'OK' if ok else 'FALLA'}] la ventana pasa --gel-oscuro solo si se marca")
        if not ok:
            fallos.append("ventana")

    print("\nRESULTADO:", "OK" if not fallos else "FALLA " + ", ".join(fallos))
    return 0 if not fallos else 1


if __name__ == "__main__":
    sys.exit(main())
