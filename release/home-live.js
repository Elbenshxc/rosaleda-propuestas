// Connect only the explicitly published home snapshot. All original HTML,
// spacing, animations and galleries remain the fallback and are unchanged.
(() => {
 const main=document.querySelector('main.editorial-home');
 if(!main)return;
 const API='https://rosaleda-panel.krevoaguascalientes.workers.dev/api/public/home';
 const BASE='/rosaleda-propuestas/propuesta-dos/';
 const lang=document.documentElement.lang==='en'?'en':'es', en=lang==='en';
 const motion=matchMedia('(prefers-reduced-motion: reduce)');
 const write=(root,selector,value)=>{const el=root.querySelector(selector);if(el&&typeof value==='string')el.textContent=value;};
 function mediaUrl(value,type){
  const u=new URL(value,location.href);
  if(u.origin==='https://elbenshxc.github.io'&&type==='image'&&/^\/rosaleda-propuestas\/propuesta-dos\/(fotos|team-photos)\/[\w-]+\.webp$/.test(u.pathname))return u.href;
  if(u.origin===new URL(API).origin&&new RegExp('^/api/public/home/'+(type==='video'?'video':'image')+'/[a-f0-9-]{36}$').test(u.pathname))return u.href;
  throw new Error('Archivo publicado inválido');
 }
 function showHero(entries){
  if(!Array.isArray(entries)||!entries.length)return;
  const old=main.querySelector('.opening-slides');if(!old)return;
  const next=old.cloneNode(false), controls=old.querySelector('.hero-controls').cloneNode(true);
  const slides=entries.map((entry,i)=>{
   const video=entry.type==='video',el=document.createElement(video?'video':'img');
   el.className='slide-image'+(i===0?' active':'');el.setAttribute('aria-hidden',String(i!==0));
   if(video){el.muted=true;el.defaultMuted=true;el.playsInline=true;el.preload='none';el.setAttribute('aria-label',en?'Cover video':'Video de portada');}
   else {el.alt='';el.decoding='async';el.loading=i===0?'eager':'lazy';}
   el.src=mediaUrl(entry.url,entry.type);next.append(el);return el;
  });
  const prev=controls.querySelector('[data-prev]'),following=controls.querySelector('[data-next]');
  if(slides.length===1){prev.hidden=following.hidden=true;controls.querySelector('span').hidden=true}
  const play=document.createElement('button');play.type='button';play.className='home-published-play';play.hidden=true;controls.append(play);next.append(controls);old.replaceWith(next);
  let index=0,timer,manualPause=false;
  const active=()=>slides[index];
  const activeVideo=()=>active().tagName==='VIDEO';
  function updatePlay(){play.hidden=!activeVideo();if(activeVideo()){play.textContent=active().paused?(en?'Play':'Reproducir'):(en?'Pause':'Pausar');play.setAttribute('aria-label',play.textContent);}}
  function schedule(){clearTimeout(timer);if(slides.length>1&&!motion.matches&&!document.hidden&&!manualPause&&!activeVideo())timer=setTimeout(()=>show(index+1),4000);}
  function tryPlay(){if(!activeVideo()||document.hidden||manualPause||motion.matches)return;active().play().catch(()=>{updatePlay();});}
  function show(n){clearTimeout(timer);slides.forEach((s,j)=>{if(s.tagName==='VIDEO'&&j!==((n+slides.length)%slides.length))s.pause()});
   index=(n+slides.length)%slides.length;manualPause=false;
   slides.forEach((s,j)=>{s.classList.toggle('active',j===index);s.setAttribute('aria-hidden',String(j!==index));if(j===index&&s.tagName==='IMG')s.loading='eager'});
   if(activeVideo()){active().loop=slides.length===1;active().preload='metadata';tryPlay();}
   updatePlay();schedule();
  }
  slides.filter(s=>s.tagName==='VIDEO').forEach(s=>{s.addEventListener('ended',()=>{if(s===active()&&slides.length>1&&!motion.matches)show(index+1)});s.addEventListener('play',updatePlay);s.addEventListener('pause',updatePlay);s.addEventListener('error',()=>{if(s===active()&&slides.length>1&&!motion.matches){clearTimeout(timer);timer=setTimeout(()=>show(index+1),4000)}})});
  prev.addEventListener('click',()=>show(index-1));following.addEventListener('click',()=>show(index+1));
  play.addEventListener('click',()=>{if(!activeVideo())return;if(active().paused){manualPause=false;active().play().catch(updatePlay)}else{manualPause=true;active().pause()}updatePlay()});
  controls.addEventListener('keydown',e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();show(index+(e.key==='ArrowRight'?1:-1))}});
  document.addEventListener('visibilitychange',()=>{if(document.hidden){clearTimeout(timer);if(activeVideo())active().pause()}else{tryPlay();schedule()}});
  motion.addEventListener('change',()=>{if(motion.matches&&activeVideo())active().pause();else tryPlay();schedule()});
  show(0);
 }
 function apply(content){
  // Prevalidate URLs before changing any layout.
  if(content.hero)content.hero.forEach(x=>mediaUrl(x.url,x.type));
  if(content.team?.url)mediaUrl(content.team.url,'image');
  if(content.hero)showHero(content.hero);
  const team=main.querySelector('.team-preview');
  if(team){
   if(!content.team)team.remove();
   else{const data=content.team[lang]||{};if(content.team.url){const img=team.querySelector('.team-photo');img.removeAttribute('srcset');img.removeAttribute('sizes');img.src=mediaUrl(content.team.url,'image');}
    write(team,'.team-kicker',data.kicker);write(team,'#team-preview-title',data.title);write(team,'.team-preview-copy > p:not(.team-kicker)',data.description);write(team,'.editorial-link',data.link);}
  }
  const portfolio=main.querySelector('.portfolio-preview');
  if(portfolio){
   if(!content.portfolio)portfolio.remove();
   else {const data=content.portfolio[lang]||{},grid=portfolio.querySelector('.project-grid--preview');
    write(portfolio,'#portfolio-preview-title',data.title);write(portfolio,'.section-ending .editorial-link',data.link);
    const cards=new Map([...grid.querySelectorAll(':scope > .portfolio-story')].map(el=>[el.dataset.project,el]));
    const items=content.portfolio.items;
    for(const item of items){const card=cards.get(item.id);if(!card)continue;const t=item[lang]||{};write(card,'.project-name',t.name);write(card,'.project-description',t.description);
      if(typeof t.name==='string'){card.querySelector('.project-name')?.setAttribute('data-home-override','');card.querySelector('.story-link')?.setAttribute('aria-label',(en?'View ':'Ver ')+t.name);}
      if(typeof t.description==='string')card.querySelector('.project-description')?.setAttribute('data-home-override','');
      grid.append(card);cards.delete(item.id);}
    for(const card of cards.values())card.remove();
    if(items.length===0)grid.remove();
    else if(items.length===1)grid.classList.add('home-single-project');
   }
  }
  const invitation=main.querySelector('.project-invitation');
  if(invitation){if(!content.invitation)invitation.remove();else {const t=content.invitation[lang]||{};write(invitation,'.eyebrow',t.kicker);write(invitation,'#invitation-title',t.title);write(invitation,'p:not(.eyebrow)',t.description);}}
 }
 async function connect(){
  try{
   const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),6500);
   let data;
   try{const r=await fetch(API,{credentials:'omit',cache:'no-store',signal:controller.signal});if(!r.ok)return;data=await r.json()}finally{clearTimeout(timeout)}
   if(!Number.isSafeInteger(data.revision)||data.revision<0)return;
   if(data.revision>0&&data.content)apply(data.content);
   main.dataset.publishedRevision=String(data.revision);
  }catch{/* A temporary API failure must never replace the approved static website. */}
 }
 window.rosaledaHomeReady=connect();
 addEventListener('pageshow',e=>{if(e.persisted)location.reload()});
})();
