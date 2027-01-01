"""Add production administration access to the approved release."""
from pathlib import Path
import re
import sys

ROOT = Path(sys.argv[1])
ADMIN_URL = "https://rosaleda-panel.krevoaguascalientes.workers.dev/"
FOOTER = re.compile(r'(<div class="footer-bottom">.*?)(</nav>\s*</div>)', re.S)
HEADER = re.compile(r'<header\b.*?</header>', re.S)
LANGUAGE_PICKER = '<div class="language-switch language-dropdown" data-language-picker>'
STYLESHEET = '<link rel="stylesheet" href="/rosaleda-propuestas/propuesta-dos/admin-access.css?v=4">'
PROFILE_ICON = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" '
                'fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">'
                '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="9" r="3"/>'
                '<path d="M5.7 19c.7-3.2 3-5 6.3-5s5.6 1.8 6.3 5"/></svg>')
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
    header = HEADER.search(edited)
    if header and LANGUAGE_PICKER in header.group(0):
        header_html = header.group(0)
        admin = (f'<a class="header-admin-link" href="{ADMIN_URL}" '
                 f'aria-label="{link_label}" title="{link_label}">{PROFILE_ICON}</a>')
        header_html = re.sub(r'<a class="header-admin-link"[^>]*>.*?</a>', '', header_html, count=1, flags=re.S)
        picker = re.search(re.escape(LANGUAGE_PICKER) + r'.*?</nav>\s*</div>', header_html, re.S)
        if not picker:
            raise RuntimeError(f"Missing language picker ending in {path}")
        header_html = header_html[:picker.start()] + admin + header_html[picker.start():]
        edited = edited[:header.start()] + header_html + edited[header.end():]
    elif path in expected:
        raise RuntimeError(f"Missing header language picker in {path}")
    if path in expected and edited.count('class="header-admin-link"') != 1:
        raise RuntimeError(f"Expected exactly one header administrative link in {path}")
    edited = re.sub(r'<link rel="stylesheet" href="/rosaleda-propuestas/propuesta-dos/admin-access\.css(?:\?[^"]*)?">', STYLESHEET, edited)
    if STYLESHEET not in edited:
        if '</head>' not in edited:
            raise RuntimeError(f"Missing head in {path}")
        edited = edited.replace('</head>', STYLESHEET + '</head>', 1)
    path.write_text(edited, encoding="utf-8")
    updated.add(path)

missing = expected - updated
if missing:
    raise RuntimeError(f"Missing approved routes: {sorted(map(str, missing))}")
print(f"Verified header and footer administrative access on {len(updated)} Spanish and English pages.")

