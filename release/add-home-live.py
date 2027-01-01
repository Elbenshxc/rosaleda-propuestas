from pathlib import Path
import sys
root=Path(sys.argv[1])
tag='<link rel="stylesheet" href="/rosaleda-propuestas/propuesta-dos/home-live.css?v=1"><script src="/rosaleda-propuestas/propuesta-dos/home-live.js?v=1" defer></script>'
for path in [root/'index.html',root/'en/index.html']:
    page=path.read_text()
    assert 'class="editorial-home"' in page and page.count('</head>')==1
    assert 'home-live.js' not in page
    path.write_text(page.replace('</head>',tag+'</head>',1))
