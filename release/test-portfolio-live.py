"""Isolated browser regressions using mocked publication snapshots."""
from pathlib import Path
import shutil, tempfile, subprocess, json, re, sys
site=Path(sys.argv[1])
chrome=shutil.which('google-chrome') or shutil.which('chromium') or shutil.which('chromium-browser')
if not chrome:
    print('::warning::No Chrome installed; skipping portfolio browser test')
    sys.exit(0)
source=(site/'portfolio-live.js').read_text()
original='\n'.join((site/p).read_text() for p in ('home-weddings.js','gallery-viewer.js','zoom-gallery.js'))
base='https://elbenshxc.github.io/rosaleda-propuestas/propuesta-dos/'
api='https://rosaleda-panel.krevoaguascalientes.workers.dev/api/public/portfolio/'
image=api+'image/aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa'
video=api+'video/bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb'
def texts(name,eng):return {'es':{'name':name,'description':'Descripción publicada'},'en':{'name':eng,'description':'Published description'}}
def g(url,type='image'):return {'type':type,'url':url}
payload={'revision':5,'content':{'es':{'title':'Portafolio publicado'},'en':{'title':'Published portfolio'},'items':[
    {'id':'carpa-en-olivo',**texts('Fer y Armando editado','Fer & Armando edited'),'gallery':[g(base+'fotos/img-0762-2160.webp'),g(video,'video'),g(base+'fotos/img-0747-2160.webp')]},
    {'id':'new-wedding',**texts('<b>Nueva boda</b>','<b>New wedding</b>'),'gallery':[g(image),g(video,'video')]},
    {'id':'velas-y-tonos-vino',**texts('Karla y Darío editado','Karla & Darío edited'),'gallery':[g(base+'fotos/img-9517-1280.webp'),g(image)]}
]}}
def fixture(page,lang,payload,assertions,setup=''):
    main=re.search(r'<main\b[^>]*>.*?</main>',page.read_text(),re.S).group(0)
    mock='window.fetch=async()=>({ok:true,json:async()=>('+json.dumps(payload,ensure_ascii=False)+')});'
    before="const before=document.querySelector('main').innerHTML;const check=(v,m)=>{if(!v)throw Error(m);};"
    after="setTimeout(()=>{try{"+assertions+"document.body.dataset.test='pass';}catch(e){document.body.dataset.test='fail';document.body.dataset.error=e.message;}},30);"
    return '<!doctype html><html lang="'+lang+'"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src \'unsafe-inline\'; img-src \'none\'; media-src \'none\'"></head><body>'+main+'<script>'+original+mock+setup+before+source+after+'</script></body></html>'
cases={}
def run(folder,name,html):
    cases[name]=html
def run_all(folder):
    # The test frames are local, contain no live credentials, and mock all requests.
    encoded=json.dumps(cases,ensure_ascii=False).replace('<','\\u003c')
    harness="""<!doctype html><html><head><meta charset="utf-8"></head><body><script>
    const cases=CASES; const results={};
    for(const [name,html] of Object.entries(cases)){
      const frame=document.createElement('iframe');frame.name=name;
      frame.srcdoc=html;frame.width=name.startsWith('es')?390:1440;frame.height=844;
      document.body.append(frame);
    }
    const interval=setInterval(()=>{
      for(const frame of document.querySelectorAll('iframe')){
        let status=frame.contentDocument?.body?.dataset;
        if(status?.test)results[frame.name]={status:status.test,message:status.error||''};
      }
      if(Object.keys(results).length===Object.keys(cases).length){
        const out=document.createElement('pre');out.id='results';
        out.textContent=JSON.stringify(results);document.body.append(out);clearInterval(interval);
      }
    },30);</script></body></html>""".replace('CASES',encoded)
    p=folder/'harness.html';p.write_text(harness)
    result=subprocess.run([chrome,'--headless','--no-sandbox','--disable-gpu','--disable-dev-shm-usage','--disable-background-networking','--no-first-run','--virtual-time-budget=6000','--dump-dom',p.as_uri()],capture_output=True,text=True,timeout=45)
    m=re.search(r'<pre id="results">([^<]+)</pre>',result.stdout)
    if not m:
        raise RuntimeError('Browser test produced no results: '+result.stderr[-1200:])
    results=json.loads(m.group(1))
    for name,out in results.items():
        if out['status']!='pass':raise RuntimeError(name+' failed: '+out['message'])
        print('PASS',name)
    assert len(results)==len(cases)
with tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp)
    for lang,basefolder in [('es',site),('en',site/'en')]:
        page=basefolder/'portafolio/index.html'
        run(folder,lang+'-baseline',fixture(page,lang,{'revision':0,'content':None},"check(document.querySelector('main').dataset.portfolioRevision==='0','revision zero');check(document.querySelector('main').innerHTML===before,'no visual change');"))
        name='<b>Nueva boda</b>' if lang=='es' else '<b>New wedding</b>'
        title='Portafolio publicado' if lang=='es' else 'Published portfolio'
        run(folder,lang+'-published',fixture(page,lang,payload,"check(document.querySelector('main').dataset.portfolioRevision==='5','revision');check([...document.querySelectorAll('.portfolio-story')].map(c=>c.dataset.project).join(',')==='carpa-en-olivo,new-wedding,velas-y-tonos-vino','order and hidden weddings');check(document.querySelector('[data-project=new-wedding] .project-name').textContent==="+json.dumps(name)+",'literal text');check(!document.querySelector('[data-project=new-wedding] b'),'no injection');check(document.querySelector('#portfolio-title').textContent==="+json.dumps(title)+",'section title');const c=document.querySelector('[data-project=carpa-en-olivo] .wedding-carousel');check(c.querySelector('.wedding-slide[data-position=center] img').src.endsWith('img-0762-2160.webp'),'selected cover');check(c.querySelectorAll('.wedding-slide').length===3,'gallery order/count');c.querySelector('[data-wdot=\"1\"]').click();check(c.querySelector('.wedding-slide[data-position=center] video').controls,'video controls');check(c.querySelector('.carousel-expand').hidden,'no image zoom on video');c.querySelector('[data-wdot=\"2\"]').click();check(!c.querySelector('video').controls,'inactive video');c.querySelector('.carousel-expand').click();check(document.querySelector('dialog[open] img').src.endsWith('img-0747-2160.webp'),'zoom current photo');document.querySelector('dialog[open] .viewer-close').click();"))
        detail=basefolder/'portafolio/carpa-en-olivo/index.html'
        run(folder,lang+'-detail',fixture(detail,lang,payload,"check(document.querySelector('.gallery-heading h1').textContent==="+json.dumps('Fer y Armando editado' if lang=='es' else 'Fer & Armando edited')+",'detail text');check(document.querySelectorAll('.wedding-slide').length===3,'detail gallery');"))
        home=basefolder/'index.html'
        run(folder,lang+'-home',fixture(home,lang,payload,"check(document.querySelector('[data-project=velas-y-tonos-vino] .project-name').textContent==='Custom home title','explicit home text preserved');check(document.querySelector('[data-project=velas-y-tonos-vino] .wedding-slide[data-position=center] img').src.endsWith('img-9517-1280.webp'),'home gallery synced');check(!document.querySelector('[data-project=new-wedding]'),'home selection preserved');", "window.rosaledaHomeReady=Promise.resolve();const h=document.querySelector('[data-project=velas-y-tonos-vino] .project-name');h.textContent='Custom home title';h.setAttribute('data-home-override','');"))
        empty={'revision':6,'content':{'items':[],'es':{},'en':{}}}
        run(folder,lang+'-empty',fixture(page,lang,empty,"check(!document.querySelector('.portfolio-story'),'all hidden');"))
    run_all(folder)
