"""Builds the About-me PDF straight into the site: _tools/pdf/cv.html -> cv/Anastasiia_Hromova_Portfolio.pdf.
Edit cv.html (texts, skills, thumbnails in _tools/pdf/thumbs), run this, then commit and push: the site's
"About me · PDF" button always opens this file. Uses headless Chrome (or Edge)."""
import os
import pathlib
import shutil
import subprocess
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(TOOLS)
SRC = os.path.join(TOOLS, "pdf", sys.argv[1] if len(sys.argv) > 1 else "cv.html")
OUT = os.path.join(SITE, "cv", "Anastasiia_Hromova_Portfolio.pdf")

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

os.makedirs(os.path.dirname(OUT), exist_ok=True)
subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                "--virtual-time-budget=8000",  # let web fonts and images load
                f"--print-to-pdf={OUT}", pathlib.Path(SRC).as_uri()],
               check=True, capture_output=True)
print("PDF:", OUT, round(os.path.getsize(OUT) / 1e6, 2), "MB")
