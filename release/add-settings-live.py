"""Attach published contact/FAQ data to every approved Spanish and English route."""
from pathlib import Path
import sys
root=Path(sys.argv[1])
css='<link rel="stylesheet" href="/rosaleda-propuestas/propuesta-dos/settings-live.css?v=1">'
script='<script defer src="/rosaleda-propuestas/propuesta-dos/settings-live.js?v=1"></script>'
pages=[p for p in root.rglob('index.html') if 'class="social-connections"' in p.read_text()]
assert len(pages)==32, f'Unexpected approved page count: {len(pages)}'
for p in pages:
    s=p.read_text()
    assert s.count('</head>')==1 and s.count('class="social-connections"')==1, p
    assert 'settings-live.js' not in s
    p.write_text(s.replace('</head>',css+script+'</head>',1))
print(f'Connected settings on {len(pages)} approved routes.')
