// The exact approved ROSALEDA layout is retained. Updates are made only from
// an explicitly published snapshot, not from the administrative draft.
(() => {
 const main=document.querySelector('main.team-page,main.profile-page[data-team-profile]');
 if(!main)return;
 const API='https://rosaleda-panel.krevoaguascalientes.workers.dev/api/public/team';
 const BASE='https://elbenshxc.github.io/rosaleda-propuestas/propuesta-dos/';
 const lang=document.documentElement.lang==='en'?'en':'es';
 const listURL=BASE+(lang==='en'?'en/':'')+'equipo/';
 const write=(root,selector,value)=>{const el=root.querySelector(selector);if(el&&typeof value==='string')el.textContent=value;};
 function mediaURL(value){
  const u=new URL(value);
  if(u.origin===new URL(BASE).origin&&/^\/rosaleda-propuestas\/propuesta-dos\/(fotos|team-photos)\/[\w-]+\.webp$/.test(u.pathname))return u.href;
  if(u.origin===new URL(API).origin&&/^\/api\/public\/team\/image\/[a-f0-9-]{36}$/.test(u.pathname))return u.href;
  throw Error('Archivo publicado inválido');
 }
 function photo(root,selector,url,name){
  const img=root.querySelector(selector);if(!img)return;
  if(url){img.removeAttribute('srcset');img.removeAttribute('sizes');img.src=mediaURL(url)}
  if(typeof name==='string')img.alt=name;
 }
 function makeMember(id){
  const member=document.createElement('article');member.className='equal-member';member.dataset.teamMember=id;
  const img=document.createElement('img');img.loading='lazy';img.decoding='async';img.alt='';
  const copy=document.createElement('div');copy.className='equal-member-copy';
  const name=document.createElement('h2'),role=document.createElement('p'),description=document.createElement('p');
  role.className='team-role';copy.append(name,role,description);member.append(img,copy);return member;
 }
 function updateList(c){
  write(main,'.page-opening h1',c[lang]?.title);
  const list=main.querySelector('.equal-team');
  const originals=new Map([...list.querySelectorAll(':scope > .equal-member')].map(el=>[el.dataset.teamMember,el]));
  for(const item of c.items){
   const member=originals.get(item.id)||makeMember(item.id),t=item[lang]||{};
   photo(member,':scope > img',item.url,t.name);
   write(member,'.equal-member-copy h2',t.name);write(member,'.team-role',t.role);write(member,'.equal-member-copy p:not(.team-role)',t.description);
   list.append(member);originals.delete(item.id);
  }
  for(const member of originals.values())member.remove();
  if(!c.items.length)list.remove();
  const vision=main.querySelector('.team-statement');
  if(vision){
   if(!c.vision)vision.remove();
   else{photo(vision,'.statement-image img',c.vision.url);write(vision,'.team-statement-label',c.vision[lang]?.visionTitle);write(vision,'div:not(.statement-image) > p:not(.team-statement-label)',c.vision[lang]?.vision);}
  }
 }
 function updateProfile(c){
  const person=c.items.find(x=>x.id===main.dataset.teamProfile);
  if(!person){location.replace(listURL);return}
  const t=person[lang]||{};
  photo(main,'.profile-photo',person.url,t.name);
  write(main,'.member-name',t.name);write(main,'.member-role',t.role);write(main,'.member-note p',t.description);
  if(typeof t.name==='string')document.title=t.name+' · Rosaleda Studio';
 }
 async function connect(){
  try{
   const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),6500);let data;
   try{const r=await fetch(API,{credentials:'omit',cache:'no-store',signal:controller.signal});if(!r.ok)return;data=await r.json()}finally{clearTimeout(timeout)}
   if(!Number.isSafeInteger(data.revision)||data.revision<0)return;
   if(data.revision>0&&data.content){
    const c=data.content;
    if(!Array.isArray(c.items)||c.items.length>40)return;
    for(const item of c.items)if(item.url)mediaURL(item.url);
    if(c.vision?.url)mediaURL(c.vision.url);
    if(main.classList.contains('team-page'))updateList(c);else updateProfile(c);
   }
   main.dataset.publishedRevision=String(data.revision);
  }catch{/* If the endpoint is temporarily unavailable, keep the approved static site. */}
 }
 connect();
 addEventListener('pageshow',e=>{if(e.persisted)location.reload()});
})();
