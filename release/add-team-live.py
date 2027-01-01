from pathlib import Path
import sys
root=Path(sys.argv[1])
ids=('aldo-adame','mayra','arantxa','adri')
tag='<script src="/rosaleda-propuestas/propuesta-dos/team-live.js?v=1" defer></script>'
for folder in (root/'equipo',root/'en/equipo'):
    listing=folder/'index.html'
    page=listing.read_text()
    assert page.count('<article class="equal-member">')==len(ids)
    for id in ids:
        page=page.replace('<article class="equal-member">','<article class="equal-member" data-team-member="'+id+'">',1)
    assert page.count('</head>')==1 and 'team-live.js' not in page
    listing.write_text(page.replace('</head>',tag+'</head>',1))
    for id in ids:
        file=folder/id/'index.html'
        page=file.read_text()
        original='<main id="contenido" class="editorial-section profile-page">'
        assert page.count(original)==1 and page.count('</head>')==1
        page=page.replace(original,original[:-1]+' data-team-profile="'+id+'">')
        file.write_text(page.replace('</head>',tag+'</head>',1))
