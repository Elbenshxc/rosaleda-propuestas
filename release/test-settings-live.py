"""Check the approved footer and FAQ with published settings (isolated browser)."""
from pathlib import Path
import shutil,tempfile,subprocess,json,re,sys
site=Path(sys.argv[1])
chrome=shutil.which('google-chrome') or shutil.which('chromium') or shutil.which('chromium-browser')
if not chrome:raise RuntimeError('Chrome is required for settings UI tests')
source=(site/'settings-live.js').read_text()
css=(site/'settings-live.css').read_text()
tests=r"""
const check=(v,m)=>{if(!v)throw Error(m)};
const wait=()=>new Promise(r=>setTimeout(r,30));
(async()=>{
 try{
  await wait();
  const doc=document.documentElement,nav=document.querySelector('.social-connections'),links=[...nav.querySelectorAll('a')],list=document.querySelector('.faq-questions'),en=doc.lang==='en';
  check(calls.length===1&&calls[0].url==='https://rosaleda-panel.krevoaguascalientes.workers.dev/api/public/settings'&&calls[0].credentials==='omit','request must be anonymous');
  check(document.querySelector('.footer-bottom').innerHTML===initialLegal,'legal navigation unchanged');
  if(['zero','offline','malformed'].includes(mode)){
   check(nav.innerHTML===initialNav,'static footer preserved');
   check(!list||list.innerHTML===initialFaq,'approved FAQ preserved');
   check(mode==='zero'?doc.dataset.settingsRevision==='0':!doc.dataset.settingsRevision,'fallback revision');
  }else{
   check(doc.dataset.settingsRevision==='2','published revision applied');
   if(mode==='empty'){
    check(document.querySelector('.social-band').hidden,'empty band hidden');
    check(getComputedStyle(document.querySelector('.social-band')).display==='none','hidden band has no space');
    if(list)check(list.hidden&&!list.children.length,'empty FAQ hidden');
   }else{
    check(links[0].hidden&&!links[0].hasAttribute('href'),'hidden Instagram');
    check(getComputedStyle(links[0]).display==='none','hidden link has no space');
    check(links[1].getAttribute('href')==='https://wa.me/524490000000','WhatsApp updated');
    check(links[2].getAttribute('href')==='mailto:published@example.invalid','email updated');
    check(links[1].querySelector('svg')&&links[2].querySelector('svg'),'original icons preserved');
    if(list){
     check(document.querySelector('h1').textContent===(en?'New title':'Nuevo título'),'localized title');
     check(list.children.length===2,'visible questions only');
     const [first,second]=list.children;
     check(first.querySelector('summary').textContent===(en?'Second question':'Segunda pregunta'),'FAQ order');
     check(second.querySelector('summary').textContent===(en?'New question':'Nueva pregunta'),'new FAQ');
     check(first.querySelector('p').textContent==='<img src=x onerror=alert(1)>','plain text, not HTML');
     check(!first.querySelector('img'),'no script injection');
     first.querySelector('summary').click();check(first.open,'opens accordion');
     second.querySelector('summary').click();check(second.open&&!first.open,'one open at a time');
    }
   }
  }
  document.body.dataset.test='pass';
 }catch(e){document.body.dataset.test='fail';document.body.dataset.error=e.message;}
})();
"""
mock=r"""
const calls=[],nav0=document.querySelector('.social-connections');
const initialNav=nav0.innerHTML,initialLegal=document.querySelector('.footer-bottom').innerHTML,initialFaq=document.querySelector('.faq-questions')?.innerHTML;
const contact={whatsapp:{value:'+524490000000',url:'https://wa.me/524490000000'},email:{value:'published@example.invalid',url:'mailto:published@example.invalid'}};
const faq={title:{es:'Nuevo título',en:'New title'},items:[{id:'second',es:{question:'Segunda pregunta',answer:'<img src=x onerror=alert(1)>'},en:{question:'Second question',answer:'<img src=x onerror=alert(1)>'}},{id:'new',es:{question:'Nueva pregunta',answer:'Respuesta'},en:{question:'New question',answer:'Answer'}}]};
window.fetch=async(url,options)=>{calls.push({url,credentials:options.credentials});if(mode==='offline')throw Error('offline');const data=mode==='zero'?{revision:0,content:null}:{revision:2,content:{contact:mode==='empty'?{}:mode==='malformed'?{email:{value:'x',url:'javascript:alert(1)'}}:contact,faq:mode==='empty'?{title:faq.title,items:[]}:faq}};return{ok:true,json:async()=>data}};
"""
cases={}
for lang,base in [('es',site),('en',site/'en')]:
 for page in ['preguntas-frecuentes/index.html','index.html']:
  content=(base/page).read_text()
  footer=re.search(r'<footer\b[^>]*>.*?</footer>',content,re.S).group(0)
  main=re.search(r'<main\b[^>]*>.*?</main>',content,re.S).group(0) if 'preguntas' in page else ''
  for mode in ['zero','offline','malformed','published','empty']:
   cases[f'{lang}-{page.split("/")[0]}-{mode}']='<!doctype html><html lang="'+lang+'"><head><meta charset="utf-8"><style>'+css+'</style></head><body>'+main+footer+'<script>const mode='+json.dumps(mode)+';'+mock+source+tests+'</script></body></html>'
encoded=json.dumps(cases,ensure_ascii=False).replace('<','\\u003c')
harness="""<!doctype html><html><head><meta charset="utf-8"></head><body><script>
const cases=CASES,results={};
for(const [name,html] of Object.entries(cases)){const f=document.createElement('iframe');f.name=name;f.srcdoc=html;f.width=name.startsWith('es')?390:1440;f.height=844;document.body.append(f);}
const interval=setInterval(()=>{for(const f of document.querySelectorAll('iframe')){const d=f.contentDocument?.body?.dataset;if(d?.test)results[f.name]={status:d.test,error:d.error||''};}if(Object.keys(results).length===Object.keys(cases).length){const out=document.createElement('pre');out.id='results';out.textContent=JSON.stringify(results);document.body.append(out);clearInterval(interval);}},40);
</script></body></html>""".replace('CASES',encoded)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp)/'harness.html';p.write_text(harness)
 result=subprocess.run([chrome,'--headless','--no-sandbox','--disable-gpu','--disable-dev-shm-usage','--disable-background-networking','--no-first-run','--virtual-time-budget=7000','--dump-dom',p.as_uri()],capture_output=True,text=True,timeout=60)
 m=re.search(r'<pre id="results">([^<]+)</pre>',result.stdout)
 if not m:raise RuntimeError('Browser test produced no results: '+result.stderr[-1500:])
 results=json.loads(m.group(1))
 for name,out in results.items():
  if out['status']!='pass':raise RuntimeError(name+' failed: '+out['error'])
  print('PASS',name)
 assert len(results)==len(cases)
