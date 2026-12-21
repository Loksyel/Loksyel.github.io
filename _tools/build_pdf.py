"""Builds the About-me PDF straight into the site: _tools/pdf/cv.html -> cv/Anastasiia_Gromova_Portfolio.pdf.
Edit cv.html (texts, skills, thumbnails in _tools/pdf/thumbs), run this, then commit and push: the site's
"About me · PDF" button always opens this file. Uses headless Chrome (or Edge).

The neon glow (headings, numbers, photo ring) is NOT a CSS text-shadow in the PDF: Chrome writes blurred shadows
as soft masks that iPhone's PDF viewer draws as solid pink boxes. So the glow is rendered once by Chrome into a
transparent PNG per page (GLOW_CSS below) and laid under the page content as a plain image, which every viewer
shows correctly. Last, the PDF is flattened (pdf_flatten.py) so LinkedIn, job sites and mail previews never show it blank.
To make another element glow, add its selector to GLOW_CSS and to GLOW_ABOVE."""
import os
import pathlib
import re
import shutil
import subprocess
import sys

from PIL import Image

TOOLS = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(TOOLS)
PDF_DIR = os.path.join(TOOLS, "pdf")
SRC = os.path.join(PDF_DIR, sys.argv[1] if len(sys.argv) > 1 else "cv.html")
OUT = os.path.join(SITE, "cv", "Anastasiia_Gromova_Portfolio.pdf")
SCALE = 2                      # glow layer resolution, device px per CSS px
PAGE_W, PAGE_H = 793.7, 1122.52  # A4 in CSS px

GLOW_CSS = """
*,*::before,*::after{background:transparent!important;color:transparent!important;-webkit-text-fill-color:transparent!important;
  border-color:transparent!important;box-shadow:none!important;text-shadow:none!important}
img{opacity:0!important}
.photo{opacity:1!important;object-position:-9999px 0!important;box-shadow:0 0 18px rgba(255,79,224,.55)!important}
h1{text-shadow:0 0 14px rgba(255,79,224,.55)!important}
.stat b,.card h2{text-shadow:0 0 10px rgba(255,79,224,.6)!important}
"""
GLOW_ABOVE = ".card h2,.stat b{position:relative;z-index:2}"
LAYER_CSS = ".glowlayer{position:absolute;left:0;top:0;width:210mm;height:297mm;z-index:0;pointer-events:none}"

BROWSERS = [
    shutil.which("chrome"), shutil.which("msedge"),
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]
browser = next((b for b in BROWSERS if b and os.path.exists(b)), None)
if not browser:
    sys.exit("Chrome or Edge not found")


def chrome(*args):
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--virtual-time-budget=8000", *args], check=True, capture_output=True)


html = open(SRC, encoding="utf-8").read()
pages = html.count('<section class="page">')
tmp_glow = os.path.join(PDF_DIR, "_glow_pass.html")
tmp_print = os.path.join(PDF_DIR, "_print.html")
shot = os.path.join(PDF_DIR, "_glow_shot.png")
layers = [os.path.join(PDF_DIR, f"_glow_p{i + 1}.png") for i in range(pages)]
try:
    # 1. glow only, on a transparent background
    open(tmp_glow, "w", encoding="utf-8").write(html.replace("</style>", GLOW_CSS + "</style>", 1))
    chrome(f"--window-size={round(PAGE_W)},{round(PAGE_H * pages) + 2}", f"--force-device-scale-factor={SCALE}",
           "--default-background-color=00000000", f"--screenshot={shot}", pathlib.Path(tmp_glow).as_uri())
    full = Image.open(shot).convert("RGBA")
    for i, path in enumerate(layers):
        top = round(i * PAGE_H * SCALE)
        full.crop((0, top, full.width, top + round(PAGE_H * SCALE))).save(path, optimize=True)

    # 2. the real page with the glow layers underneath the content
    parts = html.replace("</style>", GLOW_ABOVE + LAYER_CSS + "</style>", 1).split('<section class="page">')
    for i in range(1, len(parts)):
        k = parts[i].rfind("</section>")
        parts[i] = parts[i][:k] + f'<img class="glowlayer" src="{os.path.basename(layers[i - 1])}" alt="">' + parts[i][k:]
    open(tmp_print, "w", encoding="utf-8").write('<section class="page">'.join(parts))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    chrome("--no-pdf-header-footer", f"--print-to-pdf={OUT}", pathlib.Path(tmp_print).as_uri())
finally:
    for p in [tmp_glow, tmp_print, shot, *layers]:
        if os.path.exists(p):
            os.remove(p)
# 3. flatten: one plain image per page + invisible text + links, so every preview service can show it
sys.path.insert(0, TOOLS)
from pdf_flatten import flatten  # noqa: E402
flatten(OUT, OUT, "Anastasiia Gromova - Senior Technical Animator")
print("PDF:", OUT, round(os.path.getsize(OUT) / 1e6, 2), "MB")
