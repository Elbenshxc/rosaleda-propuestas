"""Rebase only the approved pink site to its independent production domain.
Original GitHub Pages build remains untouched.
"""
from pathlib import Path
import shutil,sys,re
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote

src=Path(sys.argv[1]); dst=Path(sys.argv[2])
if dst.exists(): shutil.rmtree(dst)
shutil.copytree(src,dst)
old='https://elbenshxc.github.io/rosaleda-propuestas/propuesta-dos/'
new='https://rosaledastudio.com/'
admin='https://admin.rosaledastudio.com/'
prefix='/rosaleda-propuestas/propuesta-dos/'
for p in dst.rglob('*'):
    if p.is_file() and p.suffix.lower() in ('.html','.css','.js','.json','.xml','.txt','.svg'):
        s=p.read_text()
        s=s.replace(old,new).replace('https://rosaleda-panel.krevoaguascalientes.workers.dev/',admin)
        s=s.replace('https://elbenshxc.github.io','https://rosaledastudio.com')
        s=s.replace(prefix,'/').replace(r'\/rosaleda-propuestas\/propuesta-dos\/',r'\/')
        p.write_text(s)
# Do not ship design-only identity screens as part of the client's public site.
for location in (dst/'identidad',dst/'en'/'identidad'):
    if location.exists(): shutil.rmtree(location)
# All approved routes should continue to resolve from the new root.
class Check(HTMLParser):
    def __init__(self,p): super().__init__(); self.p=p; self.bad=[]
    def handle_starttag(self,tag,attrs):
        for key,val in attrs:
            if key not in ('src','href','action') or not val: continue
            u=urlsplit(val)
            if u.scheme and u.netloc!='rosaledastudio.com': continue
            if val.startswith('#') or not u.path:continue
            if u.netloc or u.path.startswith('/'): target=dst/unquote(u.path.lstrip('/'))
            else: target=self.p.parent/unquote(u.path)
            if not target.is_file() and not (target/'index.html').is_file():self.bad.append((key,val))
pages=list(dst.rglob('index.html'))
assert len(pages)==32,len(pages)
errors=[]
for p in pages:
    s=p.read_text()
    assert 'rosaleda-propuestas/propuesta-dos/' not in s,p
    assert 'https://admin.rosaledastudio.com/' in s,p
    parser=Check(p)
    parser.feed(s);errors.extend((str(p.relative_to(dst)),key,v) for key,v in parser.bad)
if errors:
    raise RuntimeError('Unresolved links/assets: '+str(errors[:25]))
# Explicit 404 rather than returning the homepage for missing files.
(dst/'404.html').write_text('<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Rosaleda Studio</title><body style="background:#ae806e;color:#efe1cc;font:1.2rem Georgia;text-align:center;padding:20vh 24px"><h1>Rosaleda Studio</h1><p>La página no está disponible / Page not found</p><a style="color:inherit" href="/">Volver al inicio / Home</a></body></html>')
# Canonical host for www handled without another Worker invocation on main host.
(dst/'_headers').write_text('/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n')
print(f'Verified {len(pages)} production routes and their links.')
