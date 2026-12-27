"""
comparar.py
-----------
La pestaña "Comparar" de la ventana (interfaz.py): dos o más resultados de
data/processed_data (nuevos o viejos) lado a lado.

  * tabla con los números principales, una columna por resultado;
  * la contracción promedio de cada uno superpuesta, en % del grosor en reposo
    (dibujo: alineada en el pico, mismo grupo que la amplitud informada);
  * la amplitud de cada uno con su IC 95 % (si el resultado es anterior al IC,
    solo el punto).

Regla de siempre: NO calcula ningún número. La tabla y la amplitud salen de los
Excel (las mismas funciones del visor y del informe); la curva promedio es solo
un dibujo. La parte de datos está en visor.py y se prueba en tests/test_visor.py.
"""
from __future__ import annotations

import threading
from pathlib import Path

import numpy as np

import visor

# colores distinguibles (mismo orden en la curva, la amplitud y el encabezado)
VISTAS = ["Forma y amplitud", "Forma normalizada (cinética)",
          "TTP y RT50 de cada pulso", "Amplitud pulso a pulso",
          "Respuesta forzada (no es un conteo)"]

PALETA = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#ff7f0e",
          "#17becf", "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22"]


class PestanaComparar(visor.PestanaBase):
    def __init__(self, padre, base: Path):
        px, k, Figure, FigureCanvasTkAgg, NavigationToolbar2Tk = self._arranque(padre, base)
        tk, ttk = self.tk, self.ttk
        self.rs: list[visor.Resultado] = []

        frm = ttk.Frame(padre)
        frm.pack(fill="both", expand=True)
        pan = ttk.PanedWindow(frm, orient="horizontal")
        pan.pack(fill="both", expand=True)

        # ---- izquierda: elegir ----
        izq = ttk.Frame(pan, padding=(6, 6))
        pan.add(izq, weight=0)
        ttk.Label(izq, text="Elegí 2 o más (Ctrl o Shift + clic)").pack(anchor="w")
        self.v_buscar = tk.StringVar()
        self.v_buscar.trace_add("write", lambda *_: self._llenar())
        self.e_buscar = ttk.Entry(izq, textvariable=self.v_buscar)
        self.e_buscar.pack(fill="x", pady=(2, 6))
        self.lista = ttk.Treeview(izq, show="tree", selectmode="extended", height=20)
        self.lista.column("#0", width=px(300), stretch=True)
        self.lista.pack(fill="both", expand=True)
        self.lista.bind("<Double-1>", lambda _e: self.comparar())
        bot = ttk.Frame(izq)
        # abajo de todo y reservado antes que la lista (si no, la lista lo tapaba)
        bot.pack(side="bottom", fill="x", pady=(6, 6), before=self.lista)
        ttk.Button(bot, text="Comparar", style="Accent.TButton",
                   command=self.comparar).pack(side="left")
        ttk.Button(bot, text="Actualizar", command=self.refrescar).pack(side="left", padx=4)
        ttk.Button(bot, text="Otra carpeta...", command=self._elegir_base).pack(side="left")

        # ---- derecha: tabla + gráfico ----
        der = ttk.Frame(pan, padding=(8, 6))
        pan.add(der, weight=4)
        self.titulo = ttk.Label(der, text="Elegí resultados a la izquierda y apretá Comparar",
                                style="Seccion.TLabel")
        self.titulo.pack(anchor="w")
        self.estado = ttk.Label(der, text="", foreground="gray")
        self.estado.pack(side="bottom", anchor="w")
        # qué pulsos se comparan: vale para la tabla, los pulsos y el gráfico
        sel = ttk.Frame(der)
        sel.pack(fill="x", pady=(4, 0))
        ttk.Label(sel, text="Pulsos que se comparan:").pack(side="left")
        self.v_modo = tk.StringVar(value=visor.MODOS_SELECCION["informado"])
        cb = ttk.Combobox(sel, textvariable=self.v_modo, state="readonly", width=32,
                          values=list(visor.MODOS_SELECCION.values()))
        cb.pack(side="left", padx=4)
        cb.bind("<<ComboboxSelected>>", lambda _e: self._rehacer())
        ttk.Label(sel, text="N =").pack(side="left", padx=(6, 2))
        self.v_n = tk.IntVar(value=3)
        sp = ttk.Spinbox(sel, from_=1, to=50, width=3, textvariable=self.v_n, command=self._rehacer)
        sp.pack(side="left")
        sp.bind("<Return>", lambda _e: self._rehacer())
        # dos sub-pestañas: tabla o grafico (juntos, todo quedaba chico)
        self.sub = ttk.Notebook(der)
        self.sub.pack(fill="both", expand=True, pady=(4, 0))
        t_tab = ttk.Frame(self.sub, padding=(0, 6))
        t_graf = ttk.Frame(self.sub, padding=(0, 4))
        t_pul = ttk.Frame(self.sub, padding=(0, 6))
        self.sub.add(t_tab, text="  Tabla  ")
        self.sub.add(t_pul, text="  Pulsos elegidos  ")
        self.sub.add(t_graf, text="  Gráfico  ")
        cp = ttk.Frame(t_pul)
        cp.pack(fill="both", expand=True)
        self.tab_pul = ttk.Treeview(cp, show="headings", height=10)
        spy = ttk.Scrollbar(cp, orient="vertical", command=self.tab_pul.yview)
        spx = ttk.Scrollbar(cp, orient="horizontal", command=self.tab_pul.xview)
        self.tab_pul.configure(yscrollcommand=spy.set, xscrollcommand=spx.set)
        self.tab_pul.grid(row=0, column=0, sticky="nsew")
        spy.grid(row=0, column=1, sticky="ns")
        spx.grid(row=1, column=0, sticky="ew")
        cp.columnconfigure(0, weight=1)
        cp.rowconfigure(0, weight=1)
        bp = ttk.Frame(t_pul)
        bp.pack(fill="x", pady=(6, 0))
        ttk.Button(bp, text="Guardar pulsos...", command=self._guardar_pulsos).pack(side="left")
        ttk.Label(bp, text="un renglón por pulso elegido de cada video (de la hoja cinetica)",
                  foreground="gray").pack(side="left", padx=8)
        bt = ttk.Frame(t_tab)
        bt.pack(side="bottom", fill="x", pady=(6, 0))
        ttk.Button(bt, text="Guardar tabla...", command=self._guardar_tabla).pack(side="left")
        ttk.Label(bt, text="todo sale de los Excel", foreground="gray").pack(side="left", padx=8)
        caja = ttk.Frame(t_tab)
        caja.pack(fill="both", expand=True)
        self.tabla = ttk.Treeview(caja, show="headings", height=8)
        self.tabla.bind("<<TreeviewSelect>>", self._ver_fila)
        self.sub.bind("<<NotebookTabChanged>>", self._cerrar_fila, add="+")
        sx = ttk.Scrollbar(caja, orient="horizontal", command=self.tabla.xview)
        sy = ttk.Scrollbar(caja, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(xscrollcommand=sx.set, yscrollcommand=sy.set)
        self.tabla.grid(row=0, column=0, sticky="nsew")
        sy.grid(row=0, column=1, sticky="ns")
        sx.grid(row=1, column=0, sticky="ew")
        caja.columnconfigure(0, weight=1)
        caja.rowconfigure(0, weight=1)
        self._px = px

        barra = ttk.Frame(t_graf)
        barra.pack(fill="x", pady=(2, 2))
        ttk.Button(barra, text="Guardar gráfico...", command=self._guardar_png).pack(side="left")
        ttk.Label(barra, text="Vista:").pack(side="left", padx=(12, 2))
        self.v_vista = tk.StringVar(value=VISTAS[0])
        cv = ttk.Combobox(barra, textvariable=self.v_vista, state="readonly", width=30, values=VISTAS)
        cv.pack(side="left")
        cv.bind("<<ComboboxSelected>>", lambda _e: self._dibujar())
        ttk.Label(barra, text="curvas: solo dibujo · números: de los Excel",
                  foreground="gray").pack(side="left", padx=8)
        der = t_graf

        try:
            dpi = max(80.0, min(200.0, 0.85 * 96.0 * k))
        except Exception:
            dpi = 100.0
        self.fig = Figure(figsize=(9, 4), dpi=dpi)
        self.canvas = FigureCanvasTkAgg(self.fig, master=der)
        tb = NavigationToolbar2Tk(self.canvas, der, pack_toolbar=False)
        tb.update()
        tb.pack(fill="x")
        # ancho pedido chico: el grafico igual ocupa todo; si pide mucho, el panel
        # de la lista no se puede acomodar
        self.canvas.get_tk_widget().configure(width=300, height=200)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self._ancho_inicial_lista(pan, px(330))
        self._carpetas: list[Path] = []
        self.refrescar()

    # ---------------- lista ----------------
    def refrescar(self):
        self._carpetas = visor.listar_carpetas(self.base)
        self._llenar()
        self.estado.config(text=f"{len(self._carpetas)} resultados en {self.base}")

    def _llenar(self):
        q = self.v_buscar.get().lower().strip()
        sel = set(self.lista.selection())
        self.lista.delete(*self.lista.get_children())
        for c in self._carpetas:
            if not q or q in c.name.lower() or c.name in sel:
                self.lista.insert("", "end", iid=c.name, text=c.name)
        for s in sel:
            if self.lista.exists(s):
                self.lista.selection_add(s)

    # ---------------- comparar ----------------
    def comparar(self):
        from tkinter import messagebox
        nombres = list(self.lista.selection())
        if len(nombres) < 2:
            messagebox.showinfo("Comparar", "Elegí al menos 2 resultados (Ctrl + clic).")
            return
        self.estado.config(text=f"Leyendo {len(nombres)} resultados...")
        carpetas = [self.base / n for n in nombres]

        def trabajo():
            rs, errores = [], []
            for c in carpetas:
                try:
                    rs.append(visor.leer_resultado(c))
                except Exception as e:
                    errores.append(f"{c.name}: {e}")
            self.raiz.after(0, lambda: self._mostrar(rs, errores))
        threading.Thread(target=trabajo, daemon=True).start()

    def _modo(self) -> tuple[str, int]:
        inv = {v: k for k, v in visor.MODOS_SELECCION.items()}
        try:
            n = max(1, int(self.v_n.get()))
        except Exception:
            n = 3
        return inv.get(self.v_modo.get(), "informado"), n

    def _rehacer(self):
        if self.rs:
            self._mostrar(self.rs, [])

    def _filas(self):
        modo, n = self._modo()
        filas = visor.tabla_comparar(self.rs)
        if modo != "informado":
            filas = filas + visor.tabla_seleccion(self.rs, modo, n)
        return filas

    def _mostrar(self, rs, errores):
        self.rs = rs
        self.titulo.config(text=f"Comparando {len(rs)} resultados")
        filas = self._filas()
        cols = ["m"] + [f"r{i}" for i in range(len(rs))]
        self.tabla.configure(columns=cols, height=len(filas))
        self.tabla.heading("m", text="")
        self.tabla.column("m", width=self._px(190), stretch=False, anchor="w")
        for i, r in enumerate(rs):
            self.tabla.heading(f"r{i}", text=f"{i + 1} · {r.carpeta.name}")
            self.tabla.column(f"r{i}", width=self._px(230), stretch=True, anchor="w")
        self.tabla.delete(*self.tabla.get_children())
        for a, vals in filas:
            self.tabla.insert("", "end", values=[a] + vals)
        self._llenar_pulsos()
        self._dibujar()
        txt = "Listo." if not errores else "No pude leer: " + "; ".join(errores)
        if any(visor.ic_amplitud(r) is None and r.fila.get("reportable") for r in rs):
            txt += "  Punto hueco = resultado anterior al IC 95 % (se agrega al rehacer el paso 2)."
        self.estado.config(text=txt)

    def _ver_fila(self, _e=None):
        """Clic en una fila: su texto completo abajo (en la columna los largos se cortan)."""
        sel = self.tabla.selection()
        if not sel:
            return
        v = self.tabla.item(sel[0], "values")
        self.estado.config(text=f"{v[0]}:\n" + "\n".join(
            f"  {r.carpeta.name}: {x}" for r, x in zip(self.rs, v[1:])),
            justify="left", wraplength=max(400, self.tabla.winfo_width()))

    def _cerrar_fila(self, _e=None):
        """Al cambiar de pestaña se cierra ese texto: si no, aplasta el gráfico."""
        if self.tabla.selection():
            self.tabla.selection_remove(*self.tabla.selection())
            self.estado.config(text="Listo.")

    def _llenar_pulsos(self):
        modo, n = self._modo()
        df = visor.pulsos_comparar(self.rs, modo, n)
        self._df_pul = df
        cols = list(df.columns) if len(df) else ["resultado"]
        self.tab_pul.configure(columns=cols)
        for c in cols:
            self.tab_pul.heading(c, text=c)
            self.tab_pul.column(c, width=self._px(230 if c == "resultado" else 100),
                                anchor="w" if c == "resultado" else "center", stretch=False)
        self.tab_pul.delete(*self.tab_pul.get_children())
        for _, f in df.iterrows():
            self.tab_pul.insert("", "end", values=[f[c] for c in cols])

    def _guardar_pulsos(self):
        if not self.rs or getattr(self, "_df_pul", None) is None:
            return
        from tkinter import filedialog
        f = filedialog.asksaveasfilename(defaultextension=".xlsx", initialdir=str(self.base),
                                         initialfile="pulsos_comparados.xlsx",
                                         filetypes=[("Excel", "*.xlsx"), ("CSV", "*.csv")])
        if f:
            if f.lower().endswith(".csv"):
                self._df_pul.to_csv(f, index=False, encoding="utf-8-sig")
            else:
                self._df_pul.to_excel(f, index=False)
            self.estado.config(text=f"Pulsos guardados en {f}")

    def _eventos(self, r):
        modo, n = self._modo()
        if modo == "informado":
            return [int(v) for v in r.cin["evento"][visor.eventos_principales(r)]] if r.cin is not None else []
        return visor.eventos_para_comparar(r, modo, n)[0]

    def _dibujar(self):
        self.fig.clear()
        rs = self.rs
        if not rs:
            self.canvas.draw_idle()
            return
        vista = self.v_vista.get()
        if vista == VISTAS[1]:
            self._dibujar_normalizada()
        elif vista == VISTAS[2]:
            self._dibujar_ttp_rt50()
        elif vista == VISTAS[3]:
            self._dibujar_pulso_a_pulso()
        elif vista == VISTAS[4]:
            self._dibujar_forzada()
        else:
            self._dibujar_forma()
        self.fig.tight_layout()
        self.canvas.draw_idle()

    def _dibujar_normalizada(self):
        """Media de los pulsos de cada video dividida por su máximo: compara la
        FORMA (subida y bajada) sin que importe el tamaño. Dibujo."""
        ax = self.fig.add_subplot(111)
        for i, r in enumerate(self.rs):
            lag, ys, ym = visor.pulsos_para_dibujar(r, self._eventos(r), half_s=1.0)
            if lag is None or not np.isfinite(ym).any() or np.nanmax(ym) <= 0:
                continue
            ax.plot(1000 * lag, ym / np.nanmax(ym), color=PALETA[i % len(PALETA)], lw=1.8,
                    marker=".", ms=3, label=f"{i + 1} · {r.carpeta.name} (media de {len(ys)})")
        for y, lab in ((0.5, "50 %"), (0.1, "10 %")):
            ax.axhline(y, color="#bbb", lw=0.7, ls="--")
            ax.text(-990, y + 0.02, lab, fontsize=7, color="gray")
        ax.axvline(0, color="#bbb", lw=0.5)
        ax.set_xlim(-1000, 1000)
        ax.set_xlabel("ms desde el pico")
        ax.set_ylabel("fracción del máximo")
        ax.set_title("Forma normalizada (media de los pulsos elegidos / su máximo): subida y relajación "
                     "sin importar el tamaño · cada punto = 1 fotograma (33 ms)", fontsize=9)
        ax.legend(fontsize=7, loc="upper right")
        ax.grid(alpha=0.25)

    def _dibujar_ttp_rt50(self):
        """TTP y RT50 de cada pulso elegido (hoja cinetica). Lleno = medible;
        triángulo hueco = solo cota (no medible a 30 fps: el valor real está por debajo)."""
        axs = [self.fig.add_subplot(1, 2, k + 1) for k in range(2)]
        for ax, m, nom in zip(axs, ("ttp", "rt50"), ("TTP (inicio → pico)", "RT50 (pico → 50 %)")):
            for i, r in enumerate(self.rs):
                col = PALETA[i % len(PALETA)]
                v = visor.valores_pulsos(r, self._eventos(r))
                if not len(v) or m + "_s" not in v:
                    continue
                x = i + np.linspace(-0.15, 0.15, len(v)) if len(v) > 1 else np.array([float(i)])
                med = v[m + "_medible"].astype(bool).to_numpy()
                ax.plot(x[med], 1000 * v[m + "_s"].to_numpy(float)[med], "o", color=col, ms=5)
                ax.plot(x[~med], 1000 * v[m + "_max_s"].to_numpy(float)[~med], "v", mfc="white",
                        color=col, ms=6)
                d = visor.media_seleccion(r, v["evento"])
                if d.get(m + "_n_medibles"):
                    ax.hlines(1000 * d[m + "_s"], i - 0.25, i + 0.25, color=col, lw=2)
            ax.set_xticks(range(len(self.rs)))
            ax.set_xticklabels([str(i + 1) for i in range(len(self.rs))])
            ax.set_xlim(-0.6, len(self.rs) - 0.4)
            ax.set_ylim(bottom=0)
            ax.set_xlabel("resultado (orden de la tabla)")
            ax.set_ylabel("ms")
            ax.set_title(nom, fontsize=9)
            ax.grid(alpha=0.25, axis="y")
        self.fig.suptitle("Cada pulso: ● medible · ▽ no medible a 30 fps (el valor real es MENOR que el "
                          "triángulo) · raya = media de los medibles", fontsize=8, color="gray")

    def _dibujar_pulso_a_pulso(self):
        """Amplitud de cada pulso elegido en el orden en que ocurrieron (¿se cansa?)."""
        ax = self.fig.add_subplot(111)
        for i, r in enumerate(self.rs):
            v = visor.valores_pulsos(r, self._eventos(r))
            if not len(v):
                continue
            ax.plot(np.arange(1, len(v) + 1), v["amplitud_relativa_pct"], "o-",
                    color=PALETA[i % len(PALETA)], ms=5, lw=1.2,
                    label=f"{i + 1} · {r.carpeta.name}")
        ax.set_xlabel("pulso elegido n.º (en orden de tiempo)")
        ax.set_ylabel("amplitud (% del grosor)")
        ax.set_ylim(bottom=0)
        ax.xaxis.get_major_locator().set_params(integer=True)
        ax.set_title("Amplitud de cada pulso elegido, en orden: ¿se mantiene o cae?", fontsize=9)
        ax.legend(fontsize=7)
        ax.grid(alpha=0.25)

    def _dibujar_forzada(self):
        """Respuesta forzada media de cada resultado (dibujo, % del grosor) y la
        amplitud de cada pulso con la mediana informada y su IC 95 % (Excel; los
        resultados anteriores al IC, 2026-11-11, solo la mediana)."""
        gs = self.fig.add_gridspec(1, 3)
        ax = self.fig.add_subplot(gs[0, :2])
        ax2 = self.fig.add_subplot(gs[0, 2])
        for i, r in enumerate(self.rs):
            col = PALETA[i % len(PALETA)]
            lag, segs, media = visor.forzada_para_dibujar(r)
            f = visor.px_a_pct_forzada(r)
            if lag is None or f is None:
                ax2.text(i, 0, "sin\nforz.", ha="center", va="bottom", fontsize=7, color="gray")
                continue
            ax.plot(lag, f * media, color=col, lw=1.8,
                    label=f"{i + 1} · {r.carpeta.name} (media de {len(segs)} pulsos)")
            a = f * r.forzada["amplitud_px"].to_numpy(float)
            resp = r.forzada["responde"].astype(bool).to_numpy()
            x = i + (np.linspace(-0.15, 0.15, len(a)) if len(a) > 1 else np.zeros(1))
            ax2.plot(x[resp], a[resp], "o", color=col, ms=4, alpha=0.7)
            ax2.plot(x[~resp], a[~resp], "o", mfc="white", color=col, ms=4, alpha=0.7)
            amp = float(r.res["forzada_amplitud_pct"])
            ax2.hlines(amp, i - 0.25, i + 0.25, color=col, lw=2.2)
            ic = visor.ic_forzada(r)
            if ic:
                ax2.errorbar([i + 0.3], [amp], yerr=[[amp - ic[0]], [ic[1] - amp]], fmt="none",
                             ecolor=col, capsize=4, lw=1.5)
        ax.axhline(0, color="#999", lw=0.5)
        ax.axvline(0, color="#bbb", lw=0.5)
        ax.set_xlabel("s desde el pulso del estimulador")
        ax.set_ylabel("% del grosor en reposo")
        ax.set_title(f"Respuesta forzada media (dibujo) · {visor.AVISO_FORZADA}", fontsize=9,
                     color="#b03a2e")
        if ax.get_legend_handles_labels()[0]:
            ax.legend(fontsize=7, loc="upper left")
        ax.grid(alpha=0.25)
        ax2.set_xticks(range(len(self.rs)))
        ax2.set_xticklabels([str(i + 1) for i in range(len(self.rs))])
        ax2.set_xlim(-0.6, len(self.rs) - 0.4)
        ax2.set_ylim(bottom=0)
        ax2.set_xlabel("resultado (orden de la tabla)")
        ax2.set_ylabel("amplitud (% del grosor)")
        ax2.set_title("Cada pulso (hueco: no responde)\nraya = amplitud informada (mediana) ± IC 95 %", fontsize=9)
        ax2.grid(alpha=0.25, axis="y")

    def _dibujar_forma(self):
        rs = self.rs
        gs = self.fig.add_gridspec(1, 3)
        ax = self.fig.add_subplot(gs[0, :2])
        ax2 = self.fig.add_subplot(gs[0, 2])
        modo, nsel = self._modo()
        for i, r in enumerate(rs):
            col = PALETA[i % len(PALETA)]
            rep = bool(r.fila.get("reportable"))
            if modo == "informado":
                lag, y, n = visor.promedio_para_dibujar(r)
                if lag is not None:
                    grupo = r.fila.get("amplitud_grupo") or "todas"
                    lab = f"{i + 1} · {r.carpeta.name} (n={n}, {grupo if rep else 'NO reportable'})"
                    ax.plot(lag, y, color=col, lw=1.5 if rep else 1.0, ls="-" if rep else "--", label=lab)
            else:
                ev, txt = visor.eventos_para_comparar(r, modo, nsel)
                lag, ys, ym = visor.pulsos_para_dibujar(r, ev)
                if lag is not None:
                    for _, y in ys:
                        ax.plot(lag, y, color=col, lw=0.6, alpha=0.35)
                    lab = (f"{i + 1} · {r.carpeta.name}: media de {len(ys)} ({txt})"
                           + ("" if rep else " NO reportable"))
                    ax.plot(lag, ym, color=col, lw=2.0, ls="-" if rep else "--", label=lab)
                    d = visor.media_seleccion(r, ev)
                    ax2.plot([i + 0.18], [d["amplitud_pct"]], "D", color=col, ms=5,
                             mfc="white" if not rep else col, alpha=0.8)
            amp = r.fila.get("amplitud_pct") if rep else None
            if amp is not None:
                ic = visor.ic_amplitud(r)
                if ic:
                    ax2.errorbar([i], [amp], yerr=[[amp - ic[0]], [ic[1] - amp]], fmt="o",
                                 color=col, capsize=4, ms=6)
                else:
                    ax2.plot([i], [amp], "o", mfc="white", color=col, ms=6)
            else:
                ax2.text(i, 0, "NO\nrep.", ha="center", va="bottom", fontsize=7, color="gray")
        ax.axhline(0, color="#999", lw=0.5)
        ax.axvline(0, color="#bbb", lw=0.5)
        ax.set_xlabel("s desde el pico")
        ax.set_ylabel("% del grosor en reposo")
        ax.set_title("Contracción promedio (media; dibujo, alineada en el pico)" if modo == "informado"
                     else "Pulsos elegidos (finos) y su media (gruesa), alineados en el pico",
                     fontsize=9)

        ax.legend(fontsize=7, loc="upper left")
        ax.grid(alpha=0.25)
        ax2.set_xticks(range(len(rs)))
        ax2.set_xticklabels([str(i + 1) for i in range(len(rs))])
        ax2.set_xlim(-0.6, len(rs) - 0.4)
        ax2.set_ylim(bottom=0)
        ax2.set_xlabel("resultado (orden de la tabla)")
        ax2.set_ylabel("amplitud, mediana (% del grosor)")
        ax2.set_title("Amplitud informada\n(mediana) ± IC 95 %\n(punto hueco: resultado sin IC)"
                      + ("" if modo == "informado" else "\nrombo = media de los pulsos elegidos"), fontsize=9)
        ax2.grid(alpha=0.25, axis="y")

    # ---------------- guardar ----------------
    def _guardar_tabla(self):
        if not self.rs:
            return
        from tkinter import filedialog
        f = filedialog.asksaveasfilename(defaultextension=".xlsx", initialdir=str(self.base),
                                         initialfile="comparacion.xlsx",
                                         filetypes=[("Excel", "*.xlsx"), ("CSV", "*.csv")])
        if f:
            modo, n = self._modo()
            extra = visor.tabla_seleccion(self.rs, modo, n) if modo != "informado" else None
            visor.guardar_tabla_comparar(self.rs, Path(f), extra)
            self.estado.config(text=f"Tabla guardada en {f}")

    def _guardar_png(self):
        if not self.rs:
            return
        from tkinter import filedialog
        f = filedialog.asksaveasfilename(defaultextension=".png", initialdir=str(self.base),
                                         initialfile="comparacion.png", filetypes=[("PNG", "*.png")])
        if f:
            self.fig.savefig(f, dpi=150)
            self.estado.config(text=f"Gráfico guardado en {f}")
