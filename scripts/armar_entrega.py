"""Arma la carpeta que se manda a Tecnun: entrega/Gel_Contractility/ y su .zip.

    python -m pip install markdown-it-py        (una vez; no hace falta para usar el programa)
    python scripts/armar_entrega.py

Copia solo lo que hace falta para usar el programa (sin .venv, videos, resultados, tests ni
mediciones) y pasa los documentos a PDF con Edge o Chrome. Si la carpeta ya existe, la rehace.
No toca nada fuera de entrega/.
"""
from __future__ import annotations

import base64
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from markdown_it import MarkdownIt

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "entrega"
DEST = SALIDA / "Gel_Contractility"

ARCHIVOS = ["Analizar.bat", "interfaz.py", "visor.py", "comparar.py", "main.py",
            "configuracion.ini", "requirements.txt"]
SCRIPTS = ["contraction_report.py", "motion_check.py", "signal_check.py", "informe.py",
           "procesar_carpeta.py"]
DOCS = {"docs/tecnun/manual-de-uso.md": "1 - Manual de uso",
        "docs/tecnun/documento-tecnico.md": "2 - Documento tecnico",
        "docs/requisitos-de-uso.md": "3 - Requisitos de uso",
        "docs/guia-salida-consola.md": "4 - Guia de la consola"}
NAVEGADORES = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
               r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
               r"C:\Program Files\Google\Chrome\Application\chrome.exe"]

CSS = """@page{size:A4;margin:18mm 16mm}
body{font:10.5pt/1.45 "Segoe UI",Arial,sans-serif;color:#1b1f24}
h1{font-size:19pt;margin:0 0 8pt}h2{font-size:14pt;margin:18pt 0 6pt;border-bottom:1px solid #d8dde3}
h3{font-size:11.5pt;margin:12pt 0 4pt}h1,h2,h3{break-after:avoid}
table{border-collapse:collapse;width:100%;font-size:9pt;margin:6pt 0}
th,td{border:1px solid #cfd5dc;padding:3pt 5pt;text-align:left;vertical-align:top;overflow-wrap:break-word}
th{background:#f1f3f5}tr,img{break-inside:avoid}img{max-width:100%;border:1px solid #d8dde3}
code{font:9pt Consolas,monospace;background:#f1f3f5;overflow-wrap:break-word}
pre{background:#f1f3f5;padding:6pt;white-space:pre-wrap;break-inside:avoid}pre code{background:none}
blockquote{margin:6pt 0;padding:4pt 10pt;border-left:4px solid #2e7d4f;background:#f3f8f5}
hr{border:0;margin:6pt 0}"""


def a_pdf(md: Path, pdf: Path, navegador: str, tmp: Path) -> None:
    t = md.read_text(encoding="utf-8")
    por_nombre = {Path(k).name: v for k, v in DOCS.items()}

    def enlace(m):          # un enlace a otro .md no sirve en el PDF: se nombra el PDF
        n = Path(m[2]).name
        return f"{m[1]} (\u00ab{por_nombre[n]}.pdf\u00bb)" if n in por_nombre else m[1]
    t = re.sub(r"(?<!!)\[([^\]]+)\]\(([^)#]+\.md)\)", enlace, t)
    t = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)",
               lambda m: f"![{m[1]}](data:image/png;base64,"
               + base64.b64encode((md.parent / m[2]).read_bytes()).decode() + ")", t)
    cuerpo = MarkdownIt("commonmark", {"html": False}).enable("table").render(t)
    html = tmp / f"{md.stem}.html"
    html.write_text(f"<!doctype html><html lang=es><meta charset=utf-8><title>{pdf.stem}</title>"
                    f"<style>{CSS}</style><body>{cuerpo}</body></html>", encoding="utf-8")
    subprocess.run([navegador, "--headless", "--disable-gpu", f"--user-data-dir={tmp / 'perfil'}",
                    "--no-pdf-header-footer", f"--print-to-pdf={pdf}", html.as_uri()],
                   check=True, capture_output=True, timeout=120)
    if not pdf.is_file():
        raise RuntimeError(f"No se genero {pdf}")


def main() -> None:
    navegador = next((n for n in NAVEGADORES if Path(n).is_file()), None)
    if navegador is None:
        raise SystemExit("Hace falta Edge o Chrome para generar los PDF.")
    if DEST.exists():
        shutil.rmtree(DEST)
    for d in ("src", "scripts", "documentos", "data/raw_videos", "data/processed_data"):
        (DEST / d).mkdir(parents=True)
    for a in ARCHIVOS:
        shutil.copy2(RAIZ / a, DEST / a)
    for f in (RAIZ / "src").glob("*.py"):
        shutil.copy2(f, DEST / "src" / f.name)
    for s in SCRIPTS:
        shutil.copy2(RAIZ / "scripts" / s, DEST / "scripts" / s)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for md, nombre in DOCS.items():
            a_pdf(RAIZ / md, DEST / "documentos" / f"{nombre}.pdf", navegador, Path(tmp))
    git = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RAIZ, capture_output=True, text=True)
    fecha = time.strftime("%Y-%m-%d")
    (DEST / "LEEME.txt").write_text(
        "Contractilidad de geles 3D\n"
        f"Version del {fecha} ({git.stdout.strip()})\n\n"
        "1. Abrir \"documentos\\1 - Manual de uso.pdf\" y seguir la seccion 3 (instalacion, una sola vez).\n"
        "2. Doble clic en Analizar.bat.\n\n"
        "Si algo falla al instalar, mandar el texto completo del error y la version de Windows.\n",
        encoding="utf-8")
    (DEST / "data/raw_videos/LEEME.txt").write_text("Aca se pueden guardar los videos.\n", encoding="utf-8")
    (DEST / "data/processed_data/LEEME.txt").write_text("Aca quedan los resultados.\n", encoding="utf-8")
    z = shutil.make_archive(str(SALIDA / f"Gel_Contractility_{fecha}"), "zip", SALIDA, "Gel_Contractility")
    print(f"Carpeta: {DEST}\nZip:     {z}  ({Path(z).stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
