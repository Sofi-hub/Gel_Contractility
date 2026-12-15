"""Figura de la medicion 1: % de sinteticas detectadas contra amplitud (x ruido), por video."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
AQUI = Path(__file__).resolve().parent
d = pd.read_csv(AQUI / "corridas.csv")
b = pd.read_csv(AQUI / "base.csv").set_index("video")
fig, axs = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
for ax, forma in zip(axs, ["rapida", "lenta"]):
    x = d[d.forma == forma]
    for i, (v, g) in enumerate(x.groupby("video")):
        p = g.groupby("f").apply(lambda h: 100 * h.detectadas.sum() / h.inyectadas.sum())
        ls = "-" if b.reportable[v] else ":"
        ax.plot(p.index, p.values, ls, marker="o", ms=3, color=plt.cm.tab20(i / 11), label=v.split("_EXP")[0].replace("_hw30", ""))
    ax.set_title(f"contraccion {forma}")
    ax.set_xlabel("amplitud sintetica / ruido del video")
    ax.grid(alpha=.3)
axs[0].set_ylabel("% de sinteticas detectadas")
axs[1].legend(fontsize=7, loc="lower right", title="linea punteada: NO REPORTABLE", title_fontsize=7)
fig.suptitle("Medicion 1, sensibilidad (2026-12-15): 6 sinteticas x 5 posiciones por punto, sobre la serie real")
fig.tight_layout()
fig.savefig(AQUI / "sensibilidad.png", dpi=120)
