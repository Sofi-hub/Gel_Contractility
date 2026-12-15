"""Figura de la medicion 3: medido / verdadero contra el desplazamiento puesto, por video."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
AQUI = Path(__file__).resolve().parent
m = pd.read_csv(AQUI / "mediciones.csv")
m = m[m.metodo == "bicubica"].assign(r=lambda x: x.medido / x.s)
fig, axs = plt.subplots(1, 2, figsize=(12, 4.5))
for i, (v, g) in enumerate(m.groupby("video")):
    q = g.groupby("s").r.quantile([.1, .5, .9]).unstack()
    c = plt.cm.tab20(i / 11)
    lab = v.split("_EXP")[0].replace("_hw30", "").replace("_CTRL1_5V", "")
    axs[0].plot(q.index, q[0.5], "-o", ms=3, color=c, label=lab)
    axs[1].plot(q.index, q[0.9] - q[0.1], "-o", ms=3, color=c, label=lab)
axs[0].axhline(1, color="k", lw=.8)
axs[0].set_ylabel("medido / puesto (mediana de 15 fotogramas)")
axs[1].set_ylabel("dispersion entre fotogramas (p90 - p10 de medido/puesto)")
for ax in axs:
    ax.set_xscale("log"); ax.set_xlabel("desplazamiento puesto (px)"); ax.grid(alpha=.3)
axs[1].legend(fontsize=7)
fig.suptitle("Medicion 3 (2026-12-15): traslacion conocida de fotogramas reales en reposo, 11 videos")
fig.tight_layout()
fig.savefig(AQUI / "exactitud.png", dpi=120)
