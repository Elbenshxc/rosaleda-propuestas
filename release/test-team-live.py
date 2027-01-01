"""Browser regression tests using fake snapshots and the exact release markup.
No requests to production or changes to real customer content."""
from pathlib import Path
import shutil, tempfile, subprocess, json, re, sys
site=Path(sys.argv[1])
chrome=shutil.which('google-chrome') or shutil.which('chromium') or shutil.which('chromium-browser')
if not chrome:
    print('::warning::No Chrome installed; skipping browser DOM regression test')
    sys.exit(0)
source=(site/'team-live.js').read_text()
new_image='https://rosaleda-panel.krevoaguascalientes.workers.dev/api/public/team/image/aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa'
data={'revision':2,'content':{'es':{'title':'Equipo actualizado'},'en':{'title':'Updated team'},'items':[
    {'id':'new-test','url':new_image,'es':{'name':'<b>Prueba</b>','role':'Cargo','description':'Biografía'},'en':{'name':'<b>Test</b>','role':'Role','description':'Biography'}},
    {'id':'adri','url':None,'es':{},'en':{}},
    {'id':'mayra','url':new_image,'es':{'name':'Mayra actualizada'},'en':{'name':'Updated Mayra'}}],
    'vision':{'url':new_image,'es':{'visionTitle':'Visión nueva','vision':'Descripción nueva'},'en':{'visionTitle':'New vision','vision':'New description'}}}}
def fixture(page,lang,payload,assertions):
    html=page.read_text()
    main=re.search(r'<main\b[^>]*>.*?</main>',html,flags=re.S).group(0)
    mock='window.fetch=async()=>({ok:true,json:async()=>'+json.dumps(payload,ensure_ascii=False)+'});'
    check='''const before=document.querySelector('main').innerHTML;const check=(v,m)=>{if(!v)throw Error(m);};'''
    after='''setTimeout(()=>{try{'''+assertions+'''document.body.dataset.test='pass';}catch(e){document.body.dataset.test='fail';document.body.dataset.error=e.message;}},20);'''
    return '<!doctype html><html lang="'+lang+'"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src \'unsafe-inline\'; img-src \'none\'"></head><body>'+main+'<script>'+mock+check+source+after+'</script></body></html>'
def run(folder,name,html):
    p=folder/(name+'.html');p.write_text(html)
    result=subprocess.run([chrome,'--headless','--no-sandbox','--disable-gpu','--disable-dev-shm-usage','--disable-background-networking','--virtual-time-budget=2000','--dump-dom',p.as_uri()],capture_output=True,text=True,timeout=30)
    if 'data-test="pass"' not in result.stdout:
        raise RuntimeError(name+' failed: '+re.search(r'<body[^>]*>',result.stdout).group(0) if '<body' in result.stdout else name+' failed: '+result.stderr[-1000:])
    print('PASS',name)
with tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp)
    for lang,base in [('es',site/'equipo'),('en',site/'en/equipo')]:
        listing=base/'index.html'
        run(folder,lang+'-baseline',fixture(listing,lang,{'revision':0,'content':None},'''check(document.querySelector('main').dataset.publishedRevision==='0','revision zero');check(document.querySelector('main').innerHTML===before,'unchanged approved HTML');check(document.querySelectorAll('.equal-member').length===4,'four originals');'''))
        name='<b>Prueba</b>' if lang=='es' else '<b>Test</b>'
        title='Equipo actualizado' if lang=='es' else 'Updated team'
        vision='Descripción nueva' if lang=='es' else 'New description'
        run(folder,lang+'-published',fixture(listing,lang,data,'''check(document.querySelector('main').dataset.publishedRevision==='2','published revision');check([...document.querySelectorAll('.equal-member')].map(x=>x.dataset.teamMember).join(',')==='new-test,adri,mayra','order and visibility');check(document.querySelector('.equal-member h2').textContent==='''+json.dumps(name)+''','safe literal text');check(!document.querySelector('.equal-member h2 b'),'no HTML injection');check(document.querySelector('.page-opening h1').textContent==='''+json.dumps(title)+''','title updated');check(document.querySelector('.team-statement div:not(.statement-image) p:not(.team-statement-label)').textContent==='''+json.dumps(vision)+''','vision updated');check(document.querySelector('.statement-image img').src==='''+json.dumps(new_image)+''','group photo updated');'''))
        empty={'revision':3,'content':{'es':{},'en':{},'items':[],'vision':None}}
        run(folder,lang+'-hidden',fixture(listing,lang,empty,'''check(!document.querySelector('.equal-team')&&!document.querySelector('.team-statement'),'empty list and hidden vision removed');'''))
        profile=base/'mayra/index.html'
        run(folder,lang+'-profile',fixture(profile,lang,data,'''check(document.querySelector('.member-name').textContent==='''+json.dumps('Mayra actualizada' if lang=='es' else 'Updated Mayra')+''','profile updated');check(document.querySelector('.profile-photo').src==='''+json.dumps(new_image)+''','profile photo updated');'''))
