"""Connect the two approved forms to the real intake endpoint."""
from pathlib import Path
import sys
root=Path(sys.argv[1])
old='action="/rosaleda-propuestas/propuesta-dos/api/solicitudes"'
new='action="https://rosaleda-panel.krevoaguascalientes.workers.dev/api/inquiries/submit"'
old_script='src="/rosaleda-propuestas/propuesta-dos/contact.js"'
new_script='src="/rosaleda-propuestas/propuesta-dos/contact-live.js?v=1"'
css='<link rel="stylesheet" href="/rosaleda-propuestas/propuesta-dos/contact-live.css?v=1">'
for folder in (root,root/'en'):
    p=folder/'contacto/index.html'
    page=p.read_text()
    assert page.count(old)==1 and page.count(old_script)==1 and page.count('</head>')==1
    page=page.replace(old,new).replace(old_script,new_script).replace('</head>',css+'</head>',1)
    p.write_text(page)
print('Connected both approved contact forms (ES/EN).')
