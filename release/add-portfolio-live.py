"""Connect both languages without replacing any approved archive markup."""
from pathlib import Path
import sys
root=Path(sys.argv[1])
ids=('velas-y-tonos-vino','carpa-en-olivo','flores-de-jardin','entre-arboles')
tag='<link rel="stylesheet" href="/rosaleda-propuestas/propuesta-dos/portfolio-live.css?v=1"><script src="/rosaleda-propuestas/propuesta-dos/portfolio-live.js?v=1" defer></script>'
for folder in (root,root/'en'):
    for path in (folder/'index.html',folder/'portafolio/index.html',*(folder/'portafolio'/id/'index.html' for id in ids)):
        page=path.read_text()
        if path.parent.name in ids:
            marker='<main id="contenido" class="rose-portfolio project-gallery">'
            assert page.count(marker)==1
            page=page.replace(marker,marker[:-1]+' data-portfolio-project="'+path.parent.name+'">')
        assert page.count('</head>')==1 and 'portfolio-live.js' not in page
        path.write_text(page.replace('</head>',tag+'</head>',1))
print('Connected 12 existing ES/EN portfolio and home routes.')
