// Live portfolio on the approved site. The original galleries remain the
// fallback until a real, explicitly published revision is available.
(() => {
 const main=document.querySelector('main.portfolio-page,main.project-gallery[data-portfolio-project],main.editorial-home');
 if(!main)return;
 const API='https://rosaleda-panel.krevoaguascalientes.workers.dev/api/public/portfolio';
 const BASE='https://elbenshxc.github.io/rosaleda-propuestas/propuesta-dos/';
 const en=document.documentElement.lang==='en',lang=en?'en':'es';
 const listing=BASE+(en?'en/':'')+'portafolio/';
 const existingIds=new Set(['velas-y-tonos-vino','carpa-en-olivo','flores-de-jardin','entre-arboles']);
 const write=(root,selector,value,home=false)=>{
  const el=root.querySelector(selector);
  if(el&&typeof value==='string'&&(!home||!el.hasAttribute('data-home-override')))el.textContent=value;
 };
 function validURL(value,type){
  const u=new URL(value,BASE);
  if(type==='image'&&u.origin===new URL(BASE).origin&&/^\/rosaleda-propuestas\/propuesta-dos\/(fotos|team-photos)\/[\w-]+\.webp$/.test(u.pathname))return u.href;
  if(u.origin===new URL(API).origin&&new RegExp('^/api/public/portfolio/'+type+'/[a-f0-9-]{36}$').test(u.pathname))return u.href;
  throw Error('Archivo publicado inválido');
 }
 function validate(c){
  if(!c||!Array.isArray(c.items)||c.items.length>60)throw Error('Contenido inválido');
  const ids=new Set();
  for(const item of c.items){
   if(typeof item.id!=='string'||!/^[a-zA-Z0-9-]{1,80}$/.test(item.id)||ids.has(item.id)||!Array.isArray(item.gallery)||!item.gallery.length||item.gallery.length>40||item.gallery[0].type!=='image')throw Error('Galería inválida');
   ids.add(item.id);
   for(const g of item.gallery){
    if(!['image','video'].includes(g.type))throw Error('Archivo inválido');
    validURL(g.url,g.type);
   }
  }
 }
 function dot(type,i){
  const b=document.createElement('button');b.type='button';b.dataset.wdot=String(i);
  b.setAttribute('aria-label',(type==='video'?'Video ':en?'Photo ':'Foto ')+(i+1));b.setAttribute('aria-current',String(i===0));return b;
 }
 function fillGallery(root,item){
  const old=root.querySelector('.wedding-carousel');
  const original=old?[...old.querySelectorAll('.wedding-slide img')]:[];
  const media=item.gallery;
  if(old&&original.length===media.length&&media.every((g,i)=>g.type==='image'&&new URL(original[i].getAttribute('src'),BASE).href===validURL(g.url,g.type)))return;
  const byURL=new Map(original.map(img=>[new URL(img.getAttribute('src'),BASE).href,img]));
  const carousel=old?old.cloneNode(false):document.createElement('div');
  if(!old){carousel.className='wedding-carousel';carousel.setAttribute('aria-label',en?'Wedding gallery':'Galería de boda');}
  carousel.dataset.livePortfolio='true';
  const slides=document.createElement('div');slides.className='wedding-slides';
  const controls=old?old.querySelector('.wedding-controls').cloneNode(true):document.createElement('div');
  controls.className='wedding-controls';let dots=controls.querySelector('.wedding-dots');
  if(!dots){dots=document.createElement('div');dots.className='wedding-dots';controls.append(dots)}
  dots.replaceChildren();
  const elements=media.map((g,i)=>{
   const slide=document.createElement('div');slide.className='wedding-slide';const video=g.type==='video';const url=validURL(g.url,g.type);
   const el=video?document.createElement('video'):(byURL.get(url)?.cloneNode(true)||document.createElement('img'));
   if(video){el.controls=true;el.playsInline=true;el.preload='none';el.setAttribute('aria-label',en?'Wedding video':'Video de boda');}
   else {el.loading=i===0?'eager':'lazy';el.decoding='async';if(!el.hasAttribute('alt'))el.alt='';}
   el.src=url;slide.append(el);slides.append(slide);dots.append(dot(g.type,i));return slide;
  });
  carousel.append(slides,controls);
  if(old)old.replaceWith(carousel);else root.append(carousel);
  const images=elements.map(s=>s.querySelector('img')).filter(Boolean);
  const expand=document.createElement('button');expand.type='button';expand.className='carousel-expand';
  expand.setAttribute('aria-label',en?'Enlarge photograph':'Ampliar fotografía');
  expand.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 4H4v5m0-5 7 7m4 9h5v-5m0 5-7-7"/></svg>';
  slides.append(expand);
  const open=typeof window.createRosaledaViewer==='function'&&images.length?window.createRosaledaViewer(images):null;
  let index=0,start=0;
  const dotButtons=[...dots.children];
  function show(n){
   index=(n+elements.length)%elements.length;
   elements.forEach((s,i)=>{
    const offset=(i-index+elements.length)%elements.length;
    s.hidden=false;s.dataset.position=offset===0?'center':offset===1?'next':offset===elements.length-1?'previous':'far';
    s.setAttribute('aria-hidden',String(i!==index));
    const video=s.querySelector('video');
    if(video){video.controls=i===index;video.tabIndex=i===index?0:-1;video.preload=i===index?'metadata':'none';if(i!==index&&!video.paused)video.pause();}
   });
   dotButtons.forEach((d,i)=>d.setAttribute('aria-current',String(i===index)));
   expand.hidden=!open||!elements[index].querySelector('img');
  }
  expand.onclick=()=>{const i=images.indexOf(elements[index].querySelector('img'));if(i>=0&&open)open(i,expand)};
  const prev=controls.querySelector('[data-wprev]'),next=controls.querySelector('[data-wnext]');
  if(prev)prev.onclick=()=>show(index-1);if(next)next.onclick=()=>show(index+1);
  dotButtons.forEach((d,i)=>d.onclick=()=>show(i));
  carousel.addEventListener('keydown',e=>{if(e.target.closest('video'))return;if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();show(index+(e.key==='ArrowRight'?1:-1))}});
  carousel.addEventListener('touchstart',e=>{start=e.target.closest('video')?null:e.changedTouches[0].clientX},{passive:true});
  carousel.addEventListener('touchend',e=>{if(start===null)return;const dx=e.changedTouches[0].clientX-start;if(Math.abs(dx)>45)show(index+(dx<0?1:-1))},{passive:true});
  show(0);
 }
 function newStory(item){
  const card=document.createElement('article');card.className='portfolio-story';card.dataset.project=item.id;
  const caption=document.createElement('div');caption.className='project-caption';
  const h=document.createElement('h2');h.className='project-name';const p=document.createElement('p');p.className='project-description';caption.append(h,p);card.append(caption);return card;
 }
 function updateStory(card,item,home=false){
  const t=item[lang]||{};write(card,'.project-name',t.name,home);write(card,'.project-description',t.description,home);
  if(home){const name=card.querySelector('.project-name')?.textContent;card.querySelector('.story-link')?.setAttribute('aria-label',(en?'View ':'Ver ')+name);}
  fillGallery(card,item);
 }
 function apply(c){
  validate(c);
  if(main.classList.contains('editorial-home')){
   const grid=main.querySelector('.project-grid--preview');if(!grid)return;
   const visible=new Map(c.items.map(x=>[x.id,x]));
   for(const card of grid.querySelectorAll(':scope > .portfolio-story')){
    const item=visible.get(card.dataset.project);if(!item)card.remove();else updateStory(card,item,true);
   }
   const count=grid.querySelectorAll(':scope > .portfolio-story').length;
   if(!count)grid.remove();else grid.classList.toggle('home-single-project',count===1);
   return;
  }
  if(main.classList.contains('project-gallery')){
   const item=c.items.find(x=>x.id===main.dataset.portfolioProject);
   if(!item){location.replace(listing);return;}
   const t=item[lang]||{};write(main,'.gallery-heading h1',t.name);write(main,'.gallery-description',t.description);
   if(typeof t.name==='string')document.title=t.name+' · Rosaleda Studio';
   fillGallery(main,item);
   const nav=main.querySelector('.gallery-links'),next=nav?.querySelector('a:nth-child(2)');
   const other=c.items.find(x=>x.id!==item.id&&existingIds.has(x.id));
   // Keep the original next-link destination if it is still visible.
   if(next&&!c.items.some(x=>existingIds.has(x.id)&&next.href===listing+x.id+'/')){
    if(other)next.href=listing+other.id+'/';else next.remove();
   }
   return;
  }
  write(main,'#portfolio-title',c[lang]?.title);write(main,'.portfolio-introduction > p',c[lang]?.description);
  const grid=main.querySelector('.project-grid'),originals=new Map([...grid.querySelectorAll(':scope > .portfolio-story')].map(el=>[el.dataset.project,el]));
  for(const item of c.items){
   const card=originals.get(item.id)||newStory(item);updateStory(card,item);grid.append(card);originals.delete(item.id);
  }
  for(const card of originals.values())card.remove();
 }
 async function connect(){
  try{
   const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),6500);let data;
   try{const r=await fetch(API,{credentials:'omit',cache:'no-store',signal:controller.signal});if(!r.ok)return;data=await r.json()}finally{clearTimeout(timeout)}
   if(!Number.isSafeInteger(data.revision)||data.revision<0)return;
   if(main.classList.contains('editorial-home'))await window.rosaledaHomeReady;
   if(data.revision>0&&data.content)apply(data.content);
   main.dataset.portfolioRevision=String(data.revision);
  }catch{/* Preserve the approved fallback during temporary API errors. */}
 }
 connect();
 addEventListener('pageshow',e=>{if(e.persisted&&!main.classList.contains('editorial-home'))location.reload()});
})();
