"""
Medicion (2026-12-14): respuesta a cada tren de estimulacion en 491 (36 Hz x2) y 341
(5 Hz; 10 Hz no ubicado) y curva amplitud-frecuencia. SOLO MIDE: lee los Excel vigentes
(serie_temporal_* y contracciones_*), no toca el pipeline ni ningun resultado.

Inicios de tren: los de ../trenes_frecuencia/tabla_trenes.csv (NO se vuelven a buscar).
Un tren sin candidato (p > 0.05) queda "no ubicado" y no se mide.

Senal: s = signo * (center_px - mediana movil), eje time_s (PTS). signo, ruido (MAD del
canal) y k = los del reporte vigente (hoja resumen). Ventana de la deriva W = max(win del
reporte, 3 x 1.5 s) -- la respuesta a un tren de 1 s puede durar ~1.5 s y la regla es
ventana >= 3 x el evento mas largo. Sensibilidad: todo se repite con 0.75/1/1.5 x W.
NaN quedan NaN (src.estadistica no interpola).

Por tren (ventana de respuesta = [t0, t0 + 1.5 s), criterios fijados antes de mirar):
  nivel previo  = mediana de s en [t0 - 2, t0)
  amplitud max  = max(s) - nivel previo (px y % del grosor en reposo = mediana de
                  thickness_px en el basal 0-10 s)
  amplitud media= media(s) - nivel previo en [t0, t0 + 1 s)
  contracciones = picos con altura y prominencia >= k*ruido (sobre s - nivel previo),
                  src.estadistica.buscar_picos, sin separacion minima
  respuesta:
    no responde   si amplitud max < k*ruido
    fusiona       si la senal queda > 50 % del max durante >= 70 % del tren (1 s)
    sigue         si n contracciones >= 0.8 x pulsos y entre picos baja a < 50 % del max
    parcial       el resto
    A 36 Hz (> fps/2) "sigue" no se puede ver: solo fusiona (sostenida) / no.
  actividad antes/despues: mediana de MAD por ventanas de 1 s en [t0-10, t0) y
    [t0+1.5, t0+11.5), dividida por la del basal 0-10 s.
Controles: (a) 40 ventanas de 1.5 s del basal con la misma medida: fraccion que pasa
k*ruido; (b) la senal invertida en la ventana del tren.

Correr: python data/_mediciones_fases/trenes_respuesta/medir_respuesta.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))
from src.estadistica import buscar_picos, detrend_median, mad  # noqa: E402

AQUI = Path(__file__).resolve().parent
PD = RAIZ / "data" / "processed_data"
TRENES = AQUI.parent / "trenes_frecuencia" / "tabla_trenes.csv"
VIDEOS = {
    "341": (PD / "Video_341" / "serie_temporal_Video_341_EXP3_FAPS6_5_10HZ.xlsx",
            PD / "Video_341" / "contracciones_Video_341.xlsx"),
    "491": (PD / "Video_491_EXP5_CTRL1_36HZ" / "serie_temporal_Video_491_EXP5_CTRL1_36HZ.xlsx",
            PD / "Video_491_EXP5_CTRL1_36HZ" / "contracciones_Video_491_EXP5_CTRL1_36HZ.xlsx"),
}
BASAL = 10.0
TREN = 1.0       # duracion del tren (equipo)
RESP = 1.5       # ventana de respuesta
PRE = 2.0
P_MAX = 0.05
N_CTRL = 40
FACT = (0.75, 1.0, 1.5)


def leer(fs, fc):
    d = pd.read_excel(fs, sheet_name="diagnostics")
    x = pd.read_excel(fc, sheet_name=None)
    r = [v for k, v in x.items() if k.startswith("resumen")][0].iloc[0]
    t = d["time_s"].to_numpy(float)
    return (t, d["center_px"].to_numpy(float), d["thickness_px"].to_numpy(float),
            float(r["fps"]), int(r["signo"]), float(r["ruido_canal_px"]),
            float(r["k_usado"]), float(r["win_s_usado"]), bool(r["conteo_reportable"]))


def act_mediana(t, s, a, b):
    """Mediana de la MAD en ventanas de 1 s (paso 0.25 s) dentro de [a, b)."""
    v = [mad(s[(t >= x) & (t < x + 1.0)]) for x in np.arange(a, b - 1.0 + 1e-9, 0.25)]
    v = [q for q in v if np.isfinite(q)]
    return float(np.median(v)) if v else np.nan


def medir(t, s, t0, umbral, f_hz, fps):
    pre = s[(t >= t0 - PRE) & (t < t0)]
    nivel = float(np.nanmedian(pre)) if np.isfinite(pre).any() else np.nan
    m = (t >= t0) & (t < t0 + RESP)
    y = s[m] - nivel
    tt = t[m]
    if not np.isfinite(y).any():
        return None
    amax = float(np.nanmax(y))
    amed = float(np.nanmean(s[(t >= t0) & (t < t0 + TREN)] - nivel))
    # picos buscados con 1 s de margen a cada lado (un pico en el borde de la ventana no
    # lo ve find_peaks); se quedan los que caen dentro de la ventana de respuesta
    mc = (t >= t0 - 1.0) & (t < t0 + RESP + 1.0)
    pkc, _ = buscar_picos(s[mc] - nivel, height=umbral, prominence=umbral)
    tpk = t[mc][pkc]
    pk = np.searchsorted(tt, tpk[(tpk >= t0) & (tpk < t0 + RESP)])
    mt = tt < t0 + TREN
    frac_sost = float(np.mean(y[mt] > 0.5 * amax)) if amax > 0 else 0.0
    pulsos = f_hz * TREN
    if amax < umbral:
        resp = "no responde"
    elif frac_sost >= 0.7:
        resp = "fusiona (sostenida)"
    elif f_hz > fps / 2:
        resp = "no sostenida (36 Hz: no se puede ver si sigue)"
    else:
        baja = len(pk) >= 2 and all(np.nanmin(y[a:b + 1]) < 0.5 * amax for a, b in zip(pk[:-1], pk[1:]))
        resp = "sigue" if (len(pk) >= 0.8 * pulsos and baja) else "parcial"
    return dict(nivel=nivel, amax=amax, amed=amed, n_pk=len(pk), t_pk=tt[pk], frac=frac_sost,
                resp=resp, pulsos=pulsos)


tr = pd.read_csv(TRENES, dtype={"video": str})
filas, curvas, figs = [], {}, {}
for nombre, (fs, fc) in VIDEOS.items():
    t, c, g, fps, sg, ruido, k, win_rep, rep = leer(fs, fc)
    W = max(win_rep, 3 * RESP)
    umbral = k * ruido
    grosor = float(np.nanmedian(g[t < BASAL]))
    s_por_W = {f: sg * detrend_median(c, fps, f * W) for f in FACT}
    s = s_por_W[1.0]
    act_b = act_mediana(t, s, 0.0, BASAL)
    # control (a): ventanas del basal
    ctrl = [medir(t, s, x, umbral, 5.0, fps) for x in np.linspace(PRE, BASAL - RESP, N_CTRL)]
    ctrl_amax = np.array([q["amax"] for q in ctrl if q])
    pasa_ctrl = float(np.mean(ctrl_amax >= umbral))
    figs[nombre] = (t, s, umbral, [], grosor)
    for _, row in tr[tr["video"] == nombre].iterrows():
        f_hz = float(str(row["frecuencia"]).split()[0])
        base = dict(video=nombre, tren=int(row["tren"]), frecuencia_Hz=f_hz, p_ubicacion=row["p"],
                    k=k, ruido_px=round(ruido, 4), umbral_px=round(umbral, 3),
                    conteo_video_reportable=rep, grosor_reposo_px=round(grosor, 1),
                    ventana_deriva_s=round(W, 2))
        if row["p"] > P_MAX:
            filas.append({**base, "respuesta": "tren no ubicado (no se mide)"})
            curvas.setdefault(nombre, []).append((f_hz, np.nan, umbral / grosor * 100))
            continue
        t0 = float(row["inicio_s"])
        r = medir(t, s, t0, umbral, f_hz, fps)
        inv = medir(t, -s, t0, umbral, f_hz, fps)
        sens = [medir(t, s_por_W[f], t0, umbral, f_hz, fps) for f in FACT]
        antes = act_mediana(t, s, max(0.0, t0 - 10), t0)
        despues = act_mediana(t, s, t0 + RESP, min(t[-1], t0 + RESP + 10))
        filas.append({**base, "inicio_s": t0, "pulsos_esperados": r["pulsos"],
                      "contracciones_en_tren": r["n_pk"],
                      "t_picos_s": " ".join(f"{x:.2f}" for x in r["t_pk"]),
                      "amp_max_px": round(r["amax"], 3),
                      "amp_max_pct": round(r["amax"] / grosor * 100, 3),
                      "amp_media_px": round(r["amed"], 3),
                      "amp_media_pct": round(r["amed"] / grosor * 100, 3),
                      "x_ruido": round(r["amax"] / ruido, 1),
                      "frac_sostenida": round(r["frac"], 2), "respuesta": r["resp"],
                      "amp_max_px_W075_1_15": " / ".join(f"{q['amax']:.3f}" for q in sens),
                      "respuesta_W075_1_15": " / ".join(q["resp"] for q in sens),
                      "control_invertida_amax_px": round(inv["amax"], 3),
                      "control_invertida_resp": inv["resp"],
                      "control_basal_frac_pasa": round(pasa_ctrl, 3),
                      "actividad_antes_rel": round(antes / act_b, 2),
                      "actividad_despues_rel": round(despues / act_b, 2)})
        curvas.setdefault(nombre, []).append((f_hz, r["amax"] / grosor * 100, umbral / grosor * 100))
        figs[nombre][3].append((t0, f_hz, r))
    print(f"Video_{nombre}: fps {fps:.2f}, signo {sg}, ruido {ruido:.4f} px, k {k}, umbral {umbral:.3f} px, "
          f"grosor reposo {grosor:.1f} px, W {W:.2f} s, actividad basal {act_b:.4f} px, "
          f"controles basales que pasan el umbral {pasa_ctrl:.0%}")

tabla = pd.DataFrame(filas)
tabla.to_csv(AQUI / "tabla_respuesta.csv", index=False)

# figuras de diagnostico
for nombre, (t, s, umbral, trs, grosor) in figs.items():
    n = max(1, len(trs))
    fig = plt.figure(figsize=(13, 4 + 3.2 * n))
    ax0 = fig.add_subplot(n + 1, 1, 1)
    ax0.plot(t, s, lw=0.6, color="k")
    ax0.axhline(umbral, color="tab:red", ls="--", lw=0.7, label=f"k*ruido = {umbral:.3f} px")
    ax0.axvspan(0, BASAL, color="0.9", label="basal")
    for t0, f_hz, _ in trs:
        ax0.axvspan(t0, t0 + TREN, color="tab:blue", alpha=0.3)
        ax0.text(t0, ax0.get_ylim()[1] * 0.9, f"{f_hz:g} Hz", fontsize=8)
    ax0.set_title(f"Video_{nombre}: center_px sin deriva (signo aplicado); trenes sombreados")
    ax0.set_ylabel("px"); ax0.legend(fontsize=8, loc="upper right")
    for i, (t0, f_hz, r) in enumerate(trs):
        ax = fig.add_subplot(n + 1, 1, i + 2)
        m = (t >= t0 - 10) & (t < t0 + 11.5)
        ax.plot(t[m], s[m] - r["nivel"], lw=0.8, color="k")
        ax.axvspan(t0, t0 + TREN, color="tab:blue", alpha=0.3, label="tren (1 s)")
        ax.axvspan(t0 + TREN, t0 + RESP, color="tab:blue", alpha=0.1, label="cola de respuesta")
        ax.axhline(umbral, color="tab:red", ls="--", lw=0.7)
        ax.axhline(r["amax"], color="tab:orange", ls=":", lw=0.8, label=f"max {r['amax']:.3f} px")
        for tp in r["t_pk"]:
            ax.axvline(tp, color="tab:orange", lw=0.6)
        ax.set_title(f"tren {f_hz:g} Hz en {t0:.2f} s: {r['resp']}, {r['n_pk']} contracciones, "
                     f"{r['amax'] / grosor * 100:.2f} % del grosor", fontsize=9)
        ax.set_ylabel("px (desde nivel previo)"); ax.legend(fontsize=7, loc="upper right")
    ax.set_xlabel("tiempo (s, PTS)")
    fig.tight_layout(); fig.savefig(AQUI / f"respuesta_{nombre}.png", dpi=110); plt.close(fig)

for nombre, pts in curvas.items():
    fig, ax = plt.subplots(figsize=(6, 4))
    for f_hz, a, u in pts:
        if np.isfinite(a):
            ax.plot(f_hz, a, "o", color="tab:blue")
        else:
            ax.plot(f_hz, u, "x", color="tab:gray", ms=10)
            ax.annotate("no ubicado", (f_hz, u), textcoords="offset points", xytext=(5, 5), fontsize=8)
    ax.axhline(pts[0][2], color="tab:red", ls="--", lw=0.8, label="umbral k*ruido")
    ax.set_xscale("log"); ax.set_xlim(2, 60)
    ax.set_xticks([2, 5, 10, 20, 36, 60]); ax.set_xticklabels(["2", "5", "10", "20", "36", "60"])
    ax.set_ylim(0, 1.4 * max([p[2] for p in pts] + [p[1] for p in pts if np.isfinite(p[1])]))
    ax.set_xlabel("frecuencia del tren (Hz)"); ax.set_ylabel("amplitud max (% grosor en reposo)")
    ax.set_title(f"Video_{nombre}: amplitud-frecuencia ({sum(np.isfinite(p[1]) for p in pts)} puntos)")
    ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(AQUI / f"curva_{nombre}.png", dpi=110); plt.close(fig)

pd.set_option("display.width", 250, "display.max_columns", 50, "display.max_colwidth", 60)
print(tabla.T.to_string())
