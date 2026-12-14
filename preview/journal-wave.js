/* Ambient point field. Spatial phase, not a translated background image.
   One clock, capped at 30 fps; no scroll listeners or external dependencies. */
(() => {
 'use strict';
 if(document.documentElement.dataset.surface!=='journal') return;
 const body=document.body, meta=document.querySelector('.article-header .story-meta');
 if(!body||!meta) return;
 const reduce=matchMedia('(prefers-reduced-motion: reduce)');
 const narrow=matchMedia('(max-width:767px)');
 const canvas=document.createElement('canvas');
 canvas.className='nh-journal-wave';
 canvas.setAttribute('aria-hidden','true');
 const ctx=canvas.getContext('2d',{alpha:true});
 if(!ctx)return;
 const toggle=document.createElement('button');
 toggle.type='button';toggle.className='nh-wave-toggle';toggle.hidden=true;
 toggle.textContent='Jeda gelombang';
 meta.append(toggle);
 body.prepend(canvas);
 let W=0,H=0,scale=1,points=[],frame=0,last=0,time=0,paused=false;
 const tau=Math.PI*2;
 function resize(){
  if(reduce.matches)return;
  const box=canvas.getBoundingClientRect();
  W=box.width;H=box.height;if(!W||!H)return;
  scale=Math.min(devicePixelRatio||1,1.5);
  canvas.width=Math.round(W*scale);canvas.height=Math.round(H*scale);
  ctx.setTransform(scale,0,0,scale,0,0);
  const nx=Math.max(8,Math.min(narrow.matches?12:25,Math.round(W/15)));
  const ny=Math.max(17,Math.min(narrow.matches?37:46,Math.round(H/20)));
  points=[];
  for(let row=0;row<ny;row++)for(let col=0;col<nx;col++){
   points.push({u:col/(nx-1),v:row/(ny-1)});
  }
  paint();
  body.setAttribute('data-wave-ready','');
 }
 function paint(){
  if(!W||!H)return;
  ctx.clearRect(0,0,W,H);
  const mobile=narrow.matches;
  const a=time*.39,b=time*.23;
  for(const p of points){
   const {u,v}=p;
   const phase=v*tau*1.65+u*3.9-a;
   const cross=v*tau*.92-u*4.2+b;
   const crest=Math.sin(phase),ripple=Math.sin(cross);
   const depth=.5+.5*(.72*crest+.28*ripple);
   // Independent transverse and vertical displacement produces a soft folded sheet.
   const x=W*(.075+u*.85+(.078*crest+.023*ripple)*(.35+.65*u));
   const y=H*(.025+v*.95)+Math.min(25,H*.035)*Math.sin(u*4.8+v*5.1-b);
   const radius=(mobile?.57:.73)+depth*(mobile?.60:1.02);
   const alpha=.16+.49*depth;
   const red=Math.round(169+67*depth),green=Math.round(68+53*depth),blue=Math.round(56+51*depth);
   ctx.fillStyle='rgba('+red+','+green+','+blue+','+alpha.toFixed(3)+')';
   ctx.beginPath();ctx.arc(x,y,radius,0,tau);ctx.fill();
  }
 }
 function tick(now){
  frame=0;
  if(paused||reduce.matches||document.hidden)return;
  if(!last||now-last>=33){
   time+=last?Math.min((now-last)/1000,.10):0;
   last=now;paint();
  }
  frame=requestAnimationFrame(tick);
 }
 function sync(){
  if(frame)cancelAnimationFrame(frame);
  frame=0;last=0;
  if(reduce.matches){
   body.removeAttribute('data-wave-ready');toggle.hidden=true;return;
  }
  toggle.hidden=false;
  toggle.textContent=paused?'Gerakkan gelombang':'Jeda gelombang';
  canvas.dataset.waveState=paused?'paused':'running';
  resize();
  if(!paused&&!document.hidden)frame=requestAnimationFrame(tick);
 }
 toggle.addEventListener('click',()=>{paused=!paused;sync()});
 reduce.addEventListener('change',sync);
 narrow.addEventListener('change',sync);
 window.addEventListener('resize',resize,{passive:true});
 document.addEventListener('visibilitychange',sync);
 window.addEventListener('pageshow',sync);
 window.addEventListener('pagehide',()=>{if(frame)cancelAnimationFrame(frame);frame=0;last=0});
 sync();
})();
