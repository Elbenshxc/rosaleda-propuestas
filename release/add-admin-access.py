"""Add the production administration link after verifying the approved release."""
from pathlib import Path
import re
import sys

ROOT = Path(sys.argv[1])
ADMIN_URL = "https://rosaleda-panel.krevoaguascalientes.workers.dev/"
FOOTER = re.compile(r'(<div class="footer-bottom">.*?)(</nav>\s*</div>)', re.S)
LANG = re.compile(r'<html\b[^>]*\blang="([^"]+)"', re.I)
LABELS = {
    "es": ("Información legal", "Información y acceso", "Acceso administrativo"),
    "en": ("Legal information", "Information and access", "Administrative access"),
}

routes = (
    "index.html", "equipo/index.html", "portafolio/index.html", "contacto/index.html",
    "preguntas-frecuentes/index.html", "privacidad/index.html",
    "terminos-y-condiciones/index.html", "terminos-de-servicio/index.html",
    "equipo/adri/index.html", "equipo/aldo-adame/index.html",
    "equipo/arantxa/index.html", "equipo/mayra/index.html",
    "portafolio/carpa-en-olivo/index.html", "portafolio/entre-arboles/index.html",
    "portafolio/flores-de-jardin/index.html", "portafolio/velas-y-tonos-vino/index.html",
)
expected = {ROOT / prefix / route for prefix in ("", "en") for route in routes}
updated = set()

for path in sorted(ROOT.rglob("*.html")):
    source = path.read_text(encoding="utf-8")
    match = FOOTER.search(source)
    if not match:
        if path in expected:
            raise RuntimeError(f"Missing footer in {path}")
        continue
    lang_match = LANG.search(source)
    if not lang_match or lang_match.group(1).lower() not in LABELS:
        raise RuntimeError(f"Unexpected language in {path}")
    old_label, new_label, link_label = LABELS[lang_match.group(1).lower()]
    footer = match.group(1)
    if ADMIN_URL not in footer:
        footer = footer.replace(f'aria-label="{old_label}"', f'aria-label="{new_label}"', 1)
        footer += f'<a href="{ADMIN_URL}" class="admin-access">{link_label}</a>'
    edited = source[:match.start()] + footer + match.group(2) + source[match.end():]
    if edited.count(f'href="{ADMIN_URL}" class="admin-access"') != 1:
        raise RuntimeError(f"Expected exactly one administrative link in {path}")
    path.write_text(edited, encoding="utf-8")
    updated.add(path)

missing = expected - updated
if missing:
    raise RuntimeError(f"Missing approved routes: {sorted(map(str, missing))}")
print(f"Verified administrative access on {len(updated)} Spanish and English pages.")
