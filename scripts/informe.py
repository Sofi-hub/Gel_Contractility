"""
informe.py
----------
Un informe de UNA página por video, para mandar al equipo sin abrir los Excel.

    python scripts/informe.py --carpeta data/processed_data/<video>

No calcula nada: lee lo que ya guardaron los pasos 1-3 en la carpeta
(serie_temporal_*.xlsx, contracciones_*.xlsx, movimiento_*.xlsx si está, las
figuras y consola_<video>.txt si está) y arma informe_<carpeta>.html.
Es un solo archivo, con las figuras adentro: se puede mandar por mail tal cual
y se abre con doble clic en cualquier navegador (también se imprime a PDF
desde el navegador).

Sirve también para resultados viejos: no hace falta volver a correr nada.
"""
from __future__ import annotations

import argparse
import base64
import datetime as _dt
import html
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts"))
import procesar_carpeta as pc                  # noqa: E402
from src.excel import read_excel as leer_excel  # noqa: E402
from src.output_paths import buscar_serie      # noqa: E402
from src.cinetica import partir_ic             # noqa: E402
from contraction_report import BASAL_DEF_10S, BASAL_DEF_ESTIM, BASAL_DEF_10S_TREN  # noqa: E402

FIGURAS = [  # (prefijo, título, explicación)
    ("09_contracciones", "Contracciones detectadas",
     "Posición de la franja del gel en el tiempo (sin deriva). Cada marca es una contracción."),
    ("10_ritmo", "Ritmo: estimuladas y espontáneas",
     "Qué contracciones siguen al estimulador (enganche de fase) y cuáles no."),
    ("11_cinetica", "Forma de la contracción",
     "Contracciones alineadas en el pico y su mediana (línea azul): subida (TTP) y relajación (RT50)."),
    ("00_roi_profile", "Zona del gel analizada",
     "La zona elegida automáticamente: la parte más plana y angosta del gel, lejos de los anclajes."),
    ("05_estabilidad_umbral", "Control del umbral",
     "El conteo tiene que mantenerse igual en un rango amplio de umbrales, sin falsos de control."),
    ("07_movimiento", "Confirmación por un segundo método",
     "Movimiento medido por intensidad, sin usar los bordes."),
]


def _num(x):
    try:
        v = float(x)
        return None if v != v else v
    except (TypeError, ValueError):
        return None


def _f(x, fmt=".2f", vacio="—"):
    v = _num(x)
    return vacio if v is None else format(v, fmt)


def _rango(txt: str, fmt: str = ".2f") -> str:
    try:
        a, b = partir_ic(txt)
        return f"{a:{fmt}}–{b:{fmt}}"
    except (TypeError, ValueError):
        return html.escape(str(txt))


def _img(p: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()


def leer(carpeta: Path) -> dict:
    """Todo lo que el informe necesita, leído de la carpeta. No recalcula nada."""
    d: dict = {"carpeta": carpeta, "fila": pc.leer_fila(carpeta), "serie": {}, "res": {}}
    serie = buscar_serie(carpeta)
    if serie.is_file():
        r = leer_excel(serie, sheet_name="resumen")
        d["serie"] = dict(zip(r["Métrica"].astype(str), r["Valor"]))
    contr = sorted(carpeta.glob("contracciones_*.xlsx"))
    if contr:
        h = leer_excel(contr[0], sheet_name=None)
        res = pc._hoja(h, "resumen")
        if res is not None and len(res):
            d["res"] = res.iloc[0].to_dict()
        d["eventos"] = pc._hoja(h, "eventos")
    mov = sorted(carpeta.glob("movimiento_*.xlsx"))
    if mov:
        try:
            d["veredicto"] = leer_excel(mov[0], sheet_name="veredicto").iloc[0].to_dict()
        except Exception:
            pass
    return d


def frase_resultado(d: dict) -> tuple[str, str]:
    """(clase, frase) en palabras simples."""
    f, res = d["fila"], d["res"]
    if not res:
        return "gris", "Todavía no se buscaron contracciones (falta el paso 2)."
    n = f.get("eventos") or 0
    if not f.get("reportable"):
        mot = f.get("motivo_no_reportable") or "no hay meseta en el escaneo del umbral"
        tf = texto_forzada(res)
        if tf and tf.startswith("HAY"):
            return "mal", (f"<b>El conteo NO es reportable</b> ({html.escape(mot)}): no informar "
                           f"cuántas contracciones hay. Pero la <b>respuesta forzada</b> muestra "
                           f"respuesta al estimulador: <b>{_f(res.get('forzada_amplitud_pct'), '.3f')} % "
                           f"del grosor</b> ({_f(res.get('forzada_amplitud_px'))} px, mediana de los "
                           f"pulsos; ver la tabla).")
        return "mal", (f"<b>El conteo NO es reportable</b> ({html.escape(mot)}). Hay {n} "
                       f"candidatos, pero no se distinguen del ruido con seguridad: no informar "
                       f"números de este video. Las figuras quedan para revisar qué pasó.")
    if n == 0:
        return "gris", "No se detectaron contracciones."
    amp = (f"{_f(f.get('amplitud_pct'))} % del grosor en reposo "
           f"({_f(f.get('amplitud_px'))} px)")
    if f.get("tren") == "si":
        fr = _num(f.get("frecuencia_Hz"))
        return "bien", (f"<b>{n} contracciones</b>; <b>{f.get('n_estimulados')}</b> siguen al "
                        f"estimulador a {_f(fr, '.3g')} Hz (período {_f(f.get('periodo_s'), '.4f')} ± "
                        f"{_f(f.get('periodo_err_s'), '.4f')} s, captura {_f(f.get('captura_pct'), '.0f')} %). "
                        f"Amplitud de las estimuladas (mediana): <b>{amp}</b>.")
    return "bien", (f"<b>{n} contracciones</b>, sin un tren de estímulo detectable "
                    f"(se tratan como espontáneas). Amplitud mediana: <b>{amp}</b>.")


def texto_basal(res: dict, tren=None) -> str:
    """C8: el resumen de la basal tal como lo guardó el reporte (hoja resumen).
    `tren`: la columna "tren" de procesar_carpeta.leer_fila ("si" / "no"; None = no se sabe).

    No afirma "antes del estímulo" si no se encontró el tren (revisión 2026-11-15, como la
    consola). basal_definicion = "0-10 s" vale tanto sin tren como con un tren que empieza
    después de los 10 s (Video_prueba): por eso hace falta `tren` para distinguirlos."""
    t = res.get("basal_resumen") if res else None
    if not isinstance(t, str) or not t:
        return "— (resultado anterior al 2026-10-15: aparece al rehacer el paso 2)"
    fin = _num(res.get("basal_fin_s"))
    tramo = f"0–{fin:.1f} s: " if fin is not None else ""
    if t.startswith("sin basal"):
        # lo guarda resumen_basal con < 10 fotogramas medidos (p. ej. la ROI falla): no se
        # sabe si el video empieza con el estímulo, así que no se repite esa afirmación
        return tramo + "sin datos medibles en la basal"
    dfn = res.get("basal_definicion")
    if dfn in (BASAL_DEF_ESTIM, BASAL_DEF_10S_TREN) or (dfn == BASAL_DEF_10S and tren == "si"):
        cual = " (antes de la primera estimulada)"
    elif dfn == BASAL_DEF_10S and tren == "no":
        cual = " (no se sabe cuándo empezó el estímulo)"
    else:  # resultado viejo, o sin saber si hubo tren: como antes
        cual = ""
    return (f"0–{fin:.1f} s{cual}: " if fin is not None else "") + t


def texto_forzada(res: dict):
    """Respuesta forzada (2026-10-19), tal como la guardó el reporte. None si no se calculó
    (conteo reportable, sin --frecuencia-estimulo o resultado anterior)."""
    if not res or _num(res.get("forzada_p")) is None:
        return None
    p = _num(res.get("forzada_p"))
    per = _num(res.get("forzada_periodo_s"))
    hay = str(res.get("forzada_hay_respuesta")).strip().lower() in ("true", "1", "1.0")
    if not hay:
        return (f"sin respuesta al estímulo distinguible de los controles "
                f"(período {per:.2f} s, p = {p:.3f})")
    n, tot = _num(res.get("forzada_n_responden")), _num(res.get("forzada_n_pulsos"))
    ic = res.get("forzada_amplitud_ic95_pct")
    ic = f"; IC 95 %: {_rango(ic, '.3f')} %" if isinstance(ic, str) and ic else ""
    return (f"HAY respuesta al estímulo (p = {p:.3f}; {n:.0f} de {tot:.0f} pulsos sobre los controles; "
            f"período {per:.2f} s): {_num(res.get('forzada_amplitud_pct')):.3f} % del grosor = "
            f"{_num(res.get('forzada_amplitud_px')):.2f} px (mediana de los pulsos{ic}). "
            f"No es un conteo: no ve espontáneas y el resultado sigue NO REPORTABLE. "
            + texto_forzada_cinetica(res))


def texto_forzada_cinetica(res: dict) -> str:
    """Cinética de la respuesta al estímulo (2026-10-27), pulso a pulso. Es un
    número aparte del conteo: ver src/forzada.py y
    data/_mediciones_fases/cinetica_forzada/LEEME.md."""
    if not res or not _num(res.get("forzada_cinetica_n_pulsos")):
        return ""
    partes = []
    for m in ("ttp", "rt50"):
        n_med = _num(res.get(f"forzada_{m}_n_medibles")) or 0
        n_cru = _num(res.get(f"forzada_{m}_n_con_cruce")) or 0
        if str(res.get(f"forzada_{m}_reportable")).strip().lower() in ("true", "1", "1.0"):
            ic = res.get(f"forzada_{m}_ic95_ms")
            ic = f" (IC95 {ic} ms)" if ic and str(ic) != "nan" else ""
            partes.append(f"{m.upper()} {_num(res.get(f'forzada_{m}_ms')):.0f} ms{ic}")
        else:
            c = _num(res.get(f"forzada_{m}_cota_ms"))
            partes.append(f"{m.upper()} < {c:.0f} ms (solo cota, medible en {n_med:.0f} "
                          f"de {n_cru:.0f} pulsos)" if c is not None
                          else f"{m.upper()}: sin cruce")
    return ("Cinética de la respuesta al estímulo (pulso a pulso, no es un conteo): "
            + " · ".join(partes) + ".")


def cinetica_txt(res: dict, m: str) -> str:
    if not res or not _num(res.get(f"{m}_n_eventos")):
        return "—"
    if not res.get("conteo_reportable"):
        return "no se informa (conteo no reportable)"
    if bool(res.get(f"{m}_reportable")):
        ic = res.get(f"{m}_ic95_s")
        ic_t = ""
        if isinstance(ic, str) and partir_ic(ic):
            a, b = partir_ic(ic)
            ic_t = f" (IC 95 %: {1000 * a:.0f}–{1000 * b:.0f} ms)"
        return f"{1000 * float(res[f'{m}_s']):.0f} ms{ic_t}"
    return (f"menos de {1000 * float(res[f'{m}_cota_sup_s']):.0f} ms "
            f"(más rápida que la cámara: a 30 fps no se puede dar un valor)")


def texto_calidad(res: dict) -> str:
    """'CON RESERVA: ...' tal como lo guardo el reporte; vacio si no hay (o es viejo)."""
    v, t = (res or {}).get("veredicto_calidad"), (res or {}).get("calidad_texto")
    if v is None or v != v:
        return ""
    return f"{str(v).upper()}: {t}" if isinstance(t, str) else str(v).upper()


LIMITE_BORDES_PCT = 20.0     # el mismo de main.py (UMBRAL_LIMITE)


def _mayuscula(t: str) -> str:
    t = t.strip()
    return t[:1].upper() + t[1:]


def _si(x) -> bool:
    """Un si/no guardado en Excel (True, 1, "True", "si"); vacio o viejo = no."""
    return str(x).strip().lower() in ("true", "1", "1.0", "si")


def avisos(d: dict) -> list[str]:
    """Todos los avisos del video, armados SIEMPRE con lo que guardaron los Excel (2026-12-27).
    Antes, si habia consola guardada (carpeta entera) se usaba solo esa, y si no (un video)
    faltaban varios: el mismo video mostraba avisos distintos segun como se analizo."""
    s, res, out = d["serie"], d["res"], []
    if s.get("base de tiempo") == "frames":
        out.append("El video no trae marcas de tiempo usables: los tiempos se armaron con "
                   "fotograma / fps y pueden estar corridos si la cámara perdió fotogramas.")
    if _si(s.get("orientacion dudosa")) and s.get("rotacion eleccion") == "automatica":
        out.append("Orientación dudosa: no está claro si el gel está horizontal o vertical, y el video "
                   "no se giró. Mirar la figura de la zona del gel.")
    if _si(s.get("gel oscuro (imagen invertida)")) and str(s.get("metodo", "bordes")) != "textura":
        out.append("Gel oscuro con el método de bordes: los números no son confiables. Usar textura.")
    if isinstance(s.get("aviso gel oscuro"), str) and s["aviso gel oscuro"]:
        out.append(_mayuscula(s["aviso gel oscuro"]))
    if s.get("ROI metodo") == "manual":
        out.append("La zona analizada se eligió a mano, no por el método automático.")
    elif s.get("ROI metodo") in ("solo_nitidez", "franja_completa", "fallback_margin"):
        out.append("No se encontró una zona plana del gel con el criterio normal; se usó uno más "
                   "flojo. Mirar la figura de la zona antes de confiar en los números.")
    if str(s.get("ROI contiene cintura")).strip().lower() in ("false", "0", "0.0"):
        out.append("La zona analizada no incluye la parte más angosta del gel (la cintura).")
    n_mal = (_num(s.get("frames rechazados")) or 0) + (_num(s.get("frames baja calidad")) or 0)
    n_tot = _num(s.get("frames totales")) or 0
    if n_tot and n_mal / n_tot > 0.01:
        out.append(f"{100 * n_mal / n_tot:.0f} % de los fotogramas sin borde o dudosos.")
    lim = _num(s.get("fotogramas con bordes en el limite (%)")) or 0
    if lim > LIMITE_BORDES_PCT:
        out.append(f"En el {lim:.0f} % de los fotogramas hay bordes pegados al límite de la ventana "
                   f"de búsqueda: el borde verdadero puede estar afuera.")
    if (_num(s.get("textura fotogramas recortados")) or 0) > 0:
        out.append(f"En {int(s['textura fotogramas recortados'])} fotogramas el gel se corrió más de lo que "
                   f"el método por textura puede medir ({s.get('textura limite del corrimiento (px)')} px): "
                   f"la amplitud puede estar recortada. No informarla.")
    if _num(s.get("ROI cumple criterio")) == 0:
        out.append("La zona analizada no cumple el criterio de planitud (el grosor varía más del 6 %).")
    if (_num(s.get("frames faltantes (%)")) or 0) >= 1:
        out.append(f"La cámara perdió ~{_f(s.get('frames faltantes (%)'), '.1f')} % de los "
                   f"fotogramas (el eje de tiempo lo tiene en cuenta).")
    if "fallo" in str(s.get("half_window eleccion", "")):
        out.append(f"El gel se movía mucho: la búsqueda del borde se agrandó sola a "
                   f"±{_f(s.get('half_window'), '.0f')} px.")
    if (_num(s.get("timestamps identicos (%)")) or 0) >= 99:
        out.append("Los intervalos entre fotogramas son todos iguales: el archivo probablemente "
                   "no trae los tiempos reales de la cámara (no se pueden detectar fotogramas perdidos).")
    cr = _num(s.get("cintura: columnas seguidas (px)"))
    if cr is not None and cr < (_num(s.get("ROI ancho minimo exigido (px)")) or 120):
        out.append(f"La parte más angosta del gel abarca solo {cr:.0f} px: la zona analizada no "
                   f"puede ser plana y ancha a la vez.")
    ni = _num(s.get("nitidez del borde en la zona (mediana)"))
    if ni is not None and ni < 12:
        out.append("Los bordes del gel tienen poco contraste: la medida es más ruidosa "
                   "(revisar enfoque e iluminación).")
    if res and res.get("conteo_estable_ventana") is False:
        out.append("El conteo cambia según la ventana usada para quitar la deriva.")
    if res and (_num(res.get("eventos_junto_al_borde")) or 0) > 0:
        out.append(f"{int(res['eventos_junto_al_borde'])} contracción(es) muy cerca del inicio o "
                   f"del final del video: su amplitud es menos segura.")
    if res and (_num(res.get("eventos_junto_a_hueco")) or 0) > 0:
        out.append(f"{int(res['eventos_junto_a_hueco'])} contracción(es) junto a un fotograma sin medida.")
    if (res and str(res.get("conteo_reportable")) in ("True", "1", "1.0")
            and (_num(res.get("eventos_movimiento_parcial")) or 0) > 0):
        out.append(f"{int(res['eventos_movimiento_parcial'])} contracción(es) en que una parte de la "
                   f"zona casi no se movió: puede ser una burbuja. Mirar el video en ese instante.")
    if res and (_num(res.get("fotogramas_sin_medida")) or 0) > 0:
        out.append(f"{int(res['fotogramas_sin_medida'])} fotograma(s) sin medida: no se rellenan.")
    if res and _si(res.get("ventana_corta")):
        out.append("La ventana para quitar la deriva se fijó a mano y es corta: puede recortar "
                   "las contracciones.")
    if res and res.get("ventana_origen") == "minimo":
        out.append("No se pudo medir cuánto dura cada contracción; la ventana usada para quitar la "
                   "deriva (2 s) puede recortar las contracciones lentas.")
    # los que el reporte ya guarda escritos (sin acentos, como en la consola)
    guardados = [res.get("aviso_textura_chica")] + str(res.get("avisos") or "").split(" | ") if res else []
    out += [_mayuscula(a) for a in guardados
            if isinstance(a, str) and a.strip() and a.strip().lower() not in ("nan", "none")]
    return out


CSS = """
:root{--fg:#1b1f24;--bg:#fff;--mut:#5b6470;--lin:#d8dde3;--bien:#e8f5ec;--bienb:#2e7d4f;
--mal:#fdecea;--malb:#b03a2e;--gris:#f1f3f5;--grisb:#6c757d}
@media (prefers-color-scheme:dark){:root{--fg:#e6e9ee;--bg:#15181c;--mut:#9aa4b0;--lin:#2c3238;
--bien:#173324;--bienb:#5cc48a;--mal:#3a1d1a;--malb:#ef8a7f;--gris:#22272c;--grisb:#a0a8b0}}
body{font-family:system-ui,Segoe UI,Arial,sans-serif;color:var(--fg);background:var(--bg);
max-width:980px;margin:0 auto;padding:24px 16px;line-height:1.45}
h1{font-size:1.5rem;margin:0 0 4px}h2{font-size:1.1rem;margin:28px 0 8px}
.mut{color:var(--mut);font-size:.9rem}
.res{border-left:5px solid;padding:12px 16px;border-radius:6px;margin:16px 0}
.bien{background:var(--bien);border-color:var(--bienb)}.mal{background:var(--mal);border-color:var(--malb)}
.gris{background:var(--gris);border-color:var(--grisb)}
table{border-collapse:collapse;width:100%}td{padding:6px 8px;border-bottom:1px solid var(--lin);vertical-align:top}
td:first-child{color:var(--mut);width:38%}
figure{margin:18px 0}figure img{max-width:100%;border:1px solid var(--lin);border-radius:4px;background:#fff}
figcaption{font-size:.9rem;color:var(--mut)}ul{padding-left:20px}
@media print{body{max-width:none}figure{break-inside:avoid}}
"""


def armar_html(d: dict) -> str:
    carpeta: Path = d["carpeta"]
    nombre = carpeta.name
    f, s, res = d["fila"], d["serie"], d["res"]
    clase, frase = frase_resultado(d)
    video = re.split(r"[\\/]", str(s.get("video", nombre)))[-1]
    filas = [
        ("Video", html.escape(video)),
        ("Duración", f"{_f(s.get('duracion segun PTS (s)') or res.get('duracion_s'), '.1f')} s, "
                     f"{_f(s.get('frames totales') or res.get('n_frames'), '.0f')} fotogramas a "
                     f"{_f(s.get('fps segun PTS') or res.get('fps'), '.0f')} fps"),
        ("Contracciones", f"{f.get('eventos', '—')}"
                          + ("" if f.get("reportable") is None else
                             (" (conteo reportable)" if f.get("reportable") else " (NO reportable)"))),
    ]
    if f.get("tren") == "si":
        filas.append(("Tren de estímulo", f"{f.get('n_estimulados')} estimuladas; período "
                      f"{_f(f.get('periodo_s'), '.4f')} ± {_f(f.get('periodo_err_s'), '.4f')} s "
                      f"({_f(f.get('frecuencia_Hz'), '.4g')} Hz); captura {_f(f.get('captura_pct'), '.0f')} %"))
    elif res:
        filas.append(("Tren de estímulo", "no se encontró"))
    if f.get("reportable") and _num(f.get("amplitud_pct")) is not None:
        ic = res.get("amplitud_relativa_ic95_pct")
        filas.append((f"Amplitud, mediana ({f.get('amplitud_grupo') or 'todas'})",
                      f"<b>{_f(f.get('amplitud_pct'))} %</b> del grosor en reposo = "
                      f"{_f(f.get('amplitud_px'))} px"
                      + (f"<br><span class='mut'>IC 95 % de la mediana: {_rango(ic)} %</span>"
                         if isinstance(ic, str) else "")))
        tc = texto_calidad(res)
        if tc:
            filas.append(("Calidad de la respuesta", html.escape(tc)))
        filas.append(("Tiempo al pico (TTP), mediana", cinetica_txt(res, "ttp")))
        filas.append(("Relajación al 50 % (RT50), mediana", cinetica_txt(res, "rt50")))
    if res:
        filas.append(("Basal", html.escape(texto_basal(res, f.get("tren")))))
    tf = texto_forzada(res)
    if tf:
        filas.append(("Respuesta forzada (al reloj del estimulador)", html.escape(tf)))
    v = d.get("veredicto")
    if v:
        tam = _num(v.get("tamano_por_contraccion_mediana")) or _num(v.get("pendiente_desp_vert_sobre_center_px"))
        filas.append(("Confirmación (2.º método)",
                      html.escape(str(v.get("veredicto", "")))
                      + (f"<br><span class='mut'>tamaño {abs(tam):.2f} veces; correlación "
                         f"{abs(_num(v.get('correlacion')) or 0):.2f}</span>" if tam else "")))
    filas.append(("Zona analizada", f"columnas {_f(s.get('ROI x_start'), '.0f')}–{_f(s.get('ROI x_end'), '.0f')}"
                  f"; grosor en reposo ~{_f(s.get('grosor medio (px)'), '.0f')} px"
                  + ("" if _num(s.get("ROI cumple criterio")) != 0 else " (<b>no cumple el criterio</b>)")))

    av = avisos(d)
    figs = []
    for pref, tit, exp in FIGURAS:
        p = sorted(carpeta.glob(f"{pref}_*.png"))
        if p:
            figs.append(f"<figure><h2>{tit}</h2><img src='{_img(p[0])}' alt='{tit}'>"
                        f"<figcaption>{exp}</figcaption></figure>")
    commit = s.get("commit")
    pie = (f"Generado el {_dt.datetime.now():%Y-%m-%d %H:%M} a partir de los archivos de "
           f"<code>{html.escape(str(carpeta))}</code>. Este informe no calcula nada: resume lo que "
           f"guardaron los pasos del análisis" + (f" (versión {html.escape(str(commit))})" if commit else "")
           + ". Todas las medidas en píxeles; la amplitud en % del grosor permite comparar videos.")
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Informe {html.escape(nombre)}</title><style>{CSS}</style></head><body>
<h1>Informe: {html.escape(nombre)}</h1>
<div class="mut">Contractilidad del gel medida por la posición de sus bordes</div>
<div class="res {clase}">{frase}</div>
<h2>Números</h2><table>{''.join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in filas)}</table>
<h2>Avisos</h2>{'<ul>' + ''.join(f'<li>{html.escape(a)}</li>' for a in av) + '</ul>' if av else '<p class="mut">Ninguno.</p>'}
{''.join(figs)}
<p class="mut" style="margin-top:32px">{pie}</p>
</body></html>"""


def generar(carpeta: Path) -> Path:
    carpeta = Path(carpeta)
    out = carpeta / f"informe_{carpeta.name}.html"
    out.write_text(armar_html(leer(carpeta)), encoding="utf-8")
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--carpeta", required=True, help="Carpeta de resultados de un video")
    a = p.parse_args()
    c = Path(a.carpeta)
    if not c.is_dir():
        sys.exit(f"No existe la carpeta: {c}")
    if not buscar_serie(c).is_file():
        sys.exit(f"En {c} no hay serie_temporal: correr primero el paso 1.")
    print(f"Informe: {generar(c)}")


if __name__ == "__main__":
    main()
