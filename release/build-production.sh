#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf site site.zip current.zip production
cat release/site.zip.part-* > site.zip
unzip -q site.zip -d site
rm -rf site/propuesta-dos
cat release/revised.zip.part-* > current.zip
unzip -q current.zip -d site
python3 - <<'PY'
from pathlib import Path
for p in Path('site/propuesta-dos').rglob('*'):
    if p.suffix in ('.html', '.css', '.js') and p.is_file():
        s = p.read_text().replace('"rosaleda-propuestas/propuesta-dos/assets/', '"/rosaleda-propuestas/propuesta-dos/assets/').replace("'rosaleda-propuestas/propuesta-dos/assets/", "'/rosaleda-propuestas/propuesta-dos/assets/")
        p.write_text(s)
PY
unzip -oq release/sites-approved-overlay.zip -d site
cp release/approved-layout.css site/propuesta-dos/approved-layout.css
cp release/approved-home-es.html site/propuesta-dos/index.html
cp release/approved-home-en.html site/propuesta-dos/en/index.html
sha256sum --check release/sites-approved.sha256
cp release/admin-access.css site/propuesta-dos/admin-access.css
python3 release/add-admin-access.py site/propuesta-dos
cp release/home-live.{js,css} site/propuesta-dos/
python3 release/add-home-live.py site/propuesta-dos
node --check site/propuesta-dos/home-live.js
cp release/team-live.js site/propuesta-dos/
python3 release/add-team-live.py site/propuesta-dos
node --check site/propuesta-dos/team-live.js
cp release/portfolio-live.{js,css} site/propuesta-dos/
python3 release/add-portfolio-live.py site/propuesta-dos
node --check site/propuesta-dos/portfolio-live.js
cp release/contact-live.{js,css} site/propuesta-dos/
python3 release/add-contact-live.py site/propuesta-dos
node --check site/propuesta-dos/contact-live.js
cp release/settings-live.{js,css} site/propuesta-dos/
python3 release/add-settings-live.py site/propuesta-dos
node --check site/propuesta-dos/settings-live.js
python3 release/production-root.py site/propuesta-dos production
