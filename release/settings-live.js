// The approved static design remains the fallback until an explicit publication.
(() => {
 const API='https://rosaleda-panel.krevoaguascalientes.workers.dev/api/public/settings';
 const lang=document.documentElement.lang==='en'?'en':'es';
 const band=document.querySelector('.rose-footer .social-band');
 const nav=band?.querySelector('.social-connections');
 const faq=document.querySelector('main.faq-page');
 const selectors={email:'a[href^="mailto:"]',whatsapp:'a[href^="https://wa.me/"]',instagram:'a[href^="https://www.instagram.com/"]'};
 const string=(x,max)=>typeof x==='string'&&x.trim().length>0&&x.length<=max;
 function validateContact(kind,x){
  if(!x||!string(x.value,254)||typeof x.url!=='string')throw Error('Invalid contact');
  if(kind==='email'&&/^[^\s@<>?&#]+@[^\s@<>?&#]+\.[^\s@<>?&#]+$/.test(x.value)&&x.url==='mailto:'+encodeURIComponent(x.value).replace('%40','@'))return;
  if(kind==='whatsapp'&&/^\+[1-9]\d{7,14}$/.test(x.value)&&x.url==='https://wa.me/'+x.value.slice(1))return;
  if(kind==='instagram'&&/^[a-z0-9_](?:[a-z0-9._]{0,28}[a-z0-9_])?$/.test(x.value)&&!x.value.includes('..')&&x.url==='https://www.instagram.com/'+x.value+'/')return;
  throw Error('Invalid contact');
 }
 function validate(c){
  if(!c||!c.contact||!c.faq||!Array.isArray(c.faq.items)||c.faq.items.length>30)throw Error('Invalid settings');
  for(const kind of Object.keys(c.contact)){
   if(!Object.hasOwn(selectors,kind))throw Error('Invalid contact type');
   validateContact(kind,c.contact[kind]);
  }
  for(const l of ['es','en']){
   if(!string(c.faq.title?.[l],120))throw Error('Invalid title');
   for(const item of c.faq.items)if(!string(item?.[l]?.question,220)||!string(item?.[l]?.answer,2000))throw Error('Invalid FAQ');
  }
 }
 function apply(c){
  if(nav){
   for(const [kind,selector] of Object.entries(selectors)){
    const link=nav.querySelector(selector);
    if(!link)continue;
    const data=c.contact[kind];
    if(!data){link.hidden=true;link.removeAttribute('href');continue;}
    link.href=data.url;
    if(kind==='instagram')link.setAttribute('aria-label',(lang==='en'?'Rosaleda on Instagram, @':'Instagram de Rosaleda, @')+data.value);
   }
   band.hidden=!Object.keys(c.contact).length;
  }
  if(faq){
   const heading=faq.querySelector('h1.display-title'),list=faq.querySelector('.faq-questions');
   if(!heading||!list)return;
   const items=c.faq.items.map(x=>x[lang]);
   if(heading.textContent!==c.faq.title[lang])heading.textContent=c.faq.title[lang];
   const previous=[...list.querySelectorAll('.contact-question')];
   if(previous.length===items.length&&previous.every((el,i)=>el.querySelector('summary')?.textContent===items[i].question&&el.querySelector('.contact-answer p')?.textContent===items[i].answer))return;
   const fragment=document.createDocumentFragment();
   for(const item of items){
    const details=document.createElement('details');details.className='contact-question';details.setAttribute('name','contact-faq');
    const summary=document.createElement('summary');summary.textContent=item.question;
    const answer=document.createElement('div');answer.className='contact-answer';
    const p=document.createElement('p');p.textContent=item.answer;
    answer.append(p);details.append(summary,answer);fragment.append(details);
   }
   list.replaceChildren(fragment);
   list.hidden=!items.length;
  }
 }
 async function connect(){
  if(!nav&&!faq)return;
  try{
   const timer=new AbortController(),timeout=setTimeout(()=>timer.abort(),5000);
   let data;
   try{const r=await fetch(API,{credentials:'omit',cache:'no-store',signal:timer.signal});if(!r.ok)return;data=await r.json()}finally{clearTimeout(timeout)}
   if(!Number.isSafeInteger(data.revision)||data.revision<0)return;
   if(data.revision>0){validate(data.content);apply(data.content)}
   document.documentElement.dataset.settingsRevision=String(data.revision);
  }catch{/* Keep the last approved static layout on a network or validation error. */}
 }
 connect();
 addEventListener('pageshow',e=>{if(e.persisted)location.reload()});
})();
