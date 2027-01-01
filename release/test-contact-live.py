"""Exercise the actual contact form scripts with mocked network responses."""
from pathlib import Path
import shutil, tempfile, subprocess, json, re, sys
site=Path(sys.argv[1])
chrome=shutil.which('google-chrome') or shutil.which('chromium') or shutil.which('chromium-browser')
if not chrome:
    print('::warning::No Chrome installed; skipping contact browser test')
    sys.exit(0)
source='\n'.join(re.sub(r'^import .*?;\s*$', '', (site/f).read_text(), flags=re.M).replace('export function','function') for f in ('contact-validation.js','contact-language.js','contact-live.js'))
css=(site/'contact-live.css').read_text()
tests=r"""
const check=(v,m)=>{if(!v)throw Error(m)};
const f=document.querySelector('#quote-form'),success=document.querySelector('#quote-success'),status=document.querySelector('#quote-status');
const click=()=>f.dispatchEvent(new Event('submit',{bubbles:true,cancelable:true}));
const wait=()=>new Promise(r=>setTimeout(r,25));
const fill=()=>{for(const [key,value] of Object.entries({name:'Prueba aislada',email:'test@example.invalid',phone:'+52 4490000000',date:'2099-05-10',guests:'110',budget:'125000',city:'Ciudad de prueba',venue:'Jardín',message:'Ejemplo aislado'}))f.elements[key].value=value;f.elements.consent.checked=true;};
(async()=>{
 try{
  click();await wait();
  check(calls.length===0,'invalid form must not send');check(f.elements.name.getAttribute('aria-invalid')==='true','required name');check(f.elements.consent.getAttribute('aria-invalid')==='true','required consent');
  check(status.textContent===(document.documentElement.lang==='en'?'Please check the highlighted fields.':'Revisa los campos señalados.'),'localized error');
  fill();f.elements.website.value='bot';click();await wait();check(calls.length===0,'honeypot blocked');f.elements.website.value='';
  mode='fail';click();click();await wait();
  check(calls.length===1,'one request despite double click');check(!f.hidden&&success.hidden,'no false confirmation');
  check(f.elements.name.value==='Prueba aislada','data preserved after failed response');
  check(calls[0].url==='https://rosaleda-panel.krevoaguascalientes.workers.dev/api/inquiries/submit','real endpoint');
  check(calls[0].credentials==='omit','no cookies');check(calls[0].payload.lang===document.documentElement.lang,'language');
  check(calls[0].payload.guests===110&&calls[0].payload.budget===125000&&calls[0].payload.consent===true,'fields and consent');
  const id=calls[0].payload.requestId;
  mode='reject';click();await wait();check(calls.length===2&&calls[1].payload.requestId===id,'retry id preserved on network error');check(f.elements.email.value==='test@example.invalid','network error preserves data');
  mode='rate';click();await wait();check(status.textContent.includes('15'),'rate limit messaging');check(success.hidden,'rate limited stays form');
  mode='ok';click();await wait();
  check(calls.length===4&&calls[3].payload.requestId===id,'same request on success');
  check(f.hidden&&!success.hidden,'success replaces form');check(getComputedStyle(f).display==='none','form actually hidden with CSS');check(document.querySelector('#quote-receipt').textContent==='ROS-ABCDEF1234','receipt');
  document.querySelector('#quote-another').click();check(!f.hidden&&success.hidden,'second enquiry');check(f.elements.name.value==='','cleared after success');
  fill();click();await wait();check(calls.length===5&&calls[4].payload.requestId!==id,'new enquiry id');
  document.body.dataset.test='pass';
 }catch(e){document.body.dataset.test='fail';document.body.dataset.error=e.message;}
})();
"""
def fixture(page,lang):
    main=re.search(r'<main\b[^>]*>.*?</main>',page.read_text(),re.S).group(0)
    mock="""const calls=[];let mode='fail';
    if(!crypto.randomUUID){let i=0;crypto.randomUUID=()=>('aaaaaaaa-aaaa-4aaa-aaaa-'+String(++i).padStart(12,'0'));}
    window.fetch=async(url,options)=>{calls.push({url,credentials:options.credentials,payload:JSON.parse(options.body)});const m=mode;await new Promise(r=>setTimeout(r,5));if(m==='reject')throw Error('Offline');return {ok:m==='ok',status:m==='ok'?201:m==='rate'?429:503,json:async()=>m==='ok'?{received:true,receipt:'ROS-ABCDEF1234'}:{error:'Service error'}}};
    """
    return '<!doctype html><html lang="'+lang+'"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src \'unsafe-inline\'; style-src \'unsafe-inline\'"><style>#quote-form{display:grid}'+css+'</style></head><body class="rose-edition">'+main+'<script>'+mock+source+'\n'+tests+'</script></body></html>'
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
    for lang,base in [('es',site),('en',site/'en')]:
        run(folder,lang+'-form',fixture(base/'contacto/index.html',lang))
    run_all(folder)
