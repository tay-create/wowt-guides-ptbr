const $=id=>document.getElementById(id);
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const lerp=(a,b,k)=>a+(b-a)*k;
const sm=x=>{x=clamp(x);return x*x*(3-2*x);};
const eio=x=>{x=clamp(x);return x<.5?2*x*x:1-2*(1-x)*(1-x);};
const eout=x=>1-Math.pow(1-clamp(x),3);
const ramp=(x,d)=>d<=0?(x>=0?1:0):clamp(x/d);
const env=(t,a,b,fi=.35,fo=.35)=>(t<a-1e-6||t>b+1e-6)?0:ramp(t-a,fi)*ramp(b-t,fo);
const mmss=s=>{s=Math.max(0,Math.floor(s+1e-6));return Math.floor(s/60)+':'+String(s%60).padStart(2,'0');};
const reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
const hexRGB=(()=>{const c={};return h=>c[h]||(c[h]=[parseInt(h.slice(1,3),16)/255,parseInt(h.slice(3,5),16)/255,parseInt(h.slice(5,7),16)/255]);})();
function rng(seed){let s=seed>>>0||1;return()=>{s^=s<<13;s>>>=0;s^=s>>17;s^=s<<5;s>>>=0;return s/4294967296;};}

// ---------- narration timing
const SIX={}; TIM.forEach((s,i)=>SIX[s.id]=i);
const S=id=>TIM[SIX[id]].t0;                                       // step start
const E=id=>{ const i=SIX[id]; return i+1<TIM.length?TIM[i+1].t0:DUR; };   // step end
const P=(id,i)=>TIM[SIX[id]].ph[i][0];                              // phrase i starts
const PE=(id,i)=>TIM[SIX[id]].ph[i][1];                             // phrase i ends
const PF=(id,x)=>{ const ph=TIM[SIX[id]].ph, i=Math.min(ph.length-1,Math.floor(x)), f=x-i; return ph[i][0]+f*(ph[i][1]-ph[i][0]); };   // x = phrase index plus fraction through it
// WD(step, word, n): when the narrator starts the nth (0-based) spoken word that begins with `word` (word times in timing.json as steps[].w; falls back to the step start)
const WD=(id,word,n=0)=>{ const w=TIM[SIX[id]].w||[], k=String(word).toLowerCase().replace(/[^a-z0-9']/g,''); let c=0;
  for(const x of w){ if(String(x[2]).toLowerCase().replace(/[^a-z0-9']/g,'').startsWith(k)){ if(c===n) return x[0]; c++; } } return S(id); };
// rw(step, t): flash the step's name at t (when the narrator says it); default is the step start
const RWT={}; function rw(id,t){ RWT[id]=t; }
const stepAt=t=>{ let i=0; while(i+1<TIM.length&&TIM[i+1].t0<=t) i++; return i; };

// ---------- who is on the field
const ROLE=BOSS.raid;                       // raid token id -> tank | healer | melee | ranged
const IDS=Object.keys(ROLE);
const ACTORS=BOSS.actors.map(a=>a.id);      // the boss and any adds drawn as 3D models
const ORIGIN=BOSS.D3.origin;
const W=p=>[ORIGIN[0]+p[0],ORIGIN[1]+p[1]];
const F=BOSS.formations||{};

// ---------- movement tracks
const TR={};
function track(id,p){ TR[id]={p0:p.slice(), segs:[], last:p.slice()}; }
function mv(id,t0,t1,to,via,o){                         // walk id to `to` over [t0,t1], optionally through via points; o.lin: constant speed (no easing), for chained moves
  const tr=TR[id], pts=[tr.last.slice()].concat(via||[],[to.slice()]), cum=[0];
  for(let i=1;i<pts.length;i++) cum.push(cum[i-1]+Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]));
  tr.segs.push({t0,t1,pts,cum,L:cum[cum.length-1],lin:!!(o&&o.lin)}); tr.last=to.slice();
}
function form(name,t0,t1,ids,stagger=0.12){ (ids||IDS).forEach((id,k)=>{ const to=F[name][id]; if(to) mv(id,t0+k*stagger,t1+k*stagger,to); }); }
// riders and fliers: ride(id,host,t0,t1) puts id on host's back (same spot, facing and height); alt(id,t,y,d) flies id to height y over d s from t
const RIDE=[], ALT={};
const ride=(id,host,t0,t1=1e9)=>RIDE.push({id,host,t0,t1});
const rideOf=(id,t)=>{ for(const r of RIDE) if(r.id===id&&t>=r.t0&&t<r.t1) return r.host; return null; };
const alt=(id,t,y,d=1.5)=>{ const L=ALT[id]=ALT[id]||[]; L.push([t,y,d]); L.sort((a,b)=>a[0]-b[0]); };
function altAt(id,t){ const L=ALT[id]; if(!L) return 0; let y=0; for(const [kt,ky,kd] of L){ if(t<kt) break; y=t>=kt+kd?ky:lerp(y,ky,eio((t-kt)/kd)); } return y; }
function posAt(id,t){
  const rh=RIDE.length?rideOf(id,t):null; if(rh) return posAt(rh,t);
  const tr=TR[id]; if(!tr) return [0,0,0]; let p=tr.p0, moving=0;
  for(const s of tr.segs){
    if(t<s.t0) break;
    if(t>=s.t1){ p=s.pts[s.pts.length-1]; continue; }
    const u=(t-s.t0)/(s.t1-s.t0), d=(s.lin?u:eio(u))*s.L; let i=1; while(i<s.cum.length-1&&s.cum[i]<d) i++;
    const a=s.pts[i-1], b=s.pts[i], f=(d-s.cum[i-1])/((s.cum[i]-s.cum[i-1])||1);
    p=[lerp(a[0],b[0],f),lerp(a[1],b[1],f)]; moving=s.L>0.3?1:0; break;
  }
  return [p[0],p[1],moving];
}
const posOf=(id,t)=>{ const p=posAt(id,t); return [p[0],p[1]]; };
const toward=(from,to,d)=>{ const dx=to[0]-from[0], dz=to[1]-from[1], L=Math.hypot(dx,dz)||1; return [from[0]+dx/L*d, from[1]+dz/L*d]; };

// ---------- events
const VIS={};            // id -> [[t,alpha],...]   (raid tokens and actors)
const FACE={};           // actor id -> [[t,target]]  target: token/actor id or [e,s]
const BA=[];             // actor animations {id,k,t,d}
const FL=[];             // floating text {t,id,txt,cls}
const HIT=[];            // ring flashes {t,id,col,s}
const STK={};            // id -> [[t,n]]  stack counter badge
const SPK=[];            // ground spikes {t,id|at}
const PROJ=[];           // projectiles {t0,t1,from,to,r,col}
const BUR=[];            // particle bursts {t,at,col,up,spread}
const SHK=[];            // camera shakes {t,a,d}
const ORB=[];            // see-through spheres round a token or point {t0,t1,at,r,col,op}: bubbles, shields, cocoons
const LB=[];             // labels {t0,t1,txt,at,dx,dy,col}
const CAMK=[];           // camera keys {t,d,az,el,zoom,tx,tz}
const CK={};             // fight clock keys per step id
const CKON=[];           // fight clock shown [t0,t1]
const CARD=[];           // card windows {id,t0,t1,...}
const CHAN=[];           // channel bars {t0,t1,label,icon,secs}
const FLAP={};           // actor id -> [[t,rate]]  speed of a model's baked loop (1 = as made), from t on
const DRAWS=[];          // ground drawing functions f(t)
const WEATHER=[];        // weather intensity functions f(t) -> 0..1
let TITLE=null;          // title card {t0,t1,kicker,name,chips:[[html,at]]}

const show=(id,t,a=1)=>{ (VIS[id]=VIS[id]||[]).push([t,a]); };
const face=(id,t,tgt)=>{ (FACE[id]=FACE[id]||[]).push([t,tgt]); };
const anim=(id,k,t,d)=>BA.push({id,k,t,d});
const lab=(t0,t1,txt,at,dx=0,dy=-24,col)=>LB.push({t0,t1,txt,at,dx,dy,col});
// dark(t0,t1,{at,r,a,fi,fo,soft}): black out the whole view except a circle of r yards round `at` (a token or actor id, [east,south],
// or a function of t). a = how dark outside (0..1). at, r and a may each be functions of t, so one entry can move and change.
// Tokens and the 3D scene go under it; labels, floating numbers and the HUD stay on top. Only the darkest active entry is drawn.
// pads(t0,t1,list,{r,col,a,fi,fo}): flat soft discs at each [east,south] in list, sitting on the floor (needs BOSS.padMax, the pool size).
const PADS=[];
const pads=(t0,t1,list,o={})=>PADS.push(Object.assign({r:1.5,col:'#c06cff',a:0.85,fi:0.5,fo:0.5},o,{t0,t1,list}));
const DK=[];
const dark=(t0,t1,o={})=>DK.push(Object.assign({at:[0,0],r:7,a:0.96,fi:0.8,fo:0.8,soft:0.3},o,{t0,t1}));
const cam=(t,d,az,el,zoom,tx,tz)=>CAMK.push({t,d,az,el,zoom,tx,tz});
const hit=(t,id,col='#66b3ff',s=1)=>HIT.push({t,id,col,s});
const flt=(t,id,txt,cls='')=>FL.push({t,id,txt,cls});
const stk=(id,t,n)=>{ (STK[id]=STK[id]||[[0,0]]).push([t,n]); };
const ck=(id,keys)=>{ CK[id]=keys.sort((a,b)=>a[0]-b[0]); };
const clockOn=(t0,t1)=>CKON.push([t0,t1]);
const card=(id,t0,t1,o={})=>CARD.push(Object.assign({id,t0,t1},o));
const channel=(t0,t1,label,icon,secs,o={})=>CHAN.push({t0,t1,label,icon,secs,k0:o.k0??0,k1:o.k1??1});   // k0/k1: show only part of the bar (a channel split over two moments)
const flap=(id,t,rate)=>{ const l=FLAP[id]=FLAP[id]||[]; l.push([t,rate]); l.sort((a,b)=>a[0]-b[0]); };
// how far a model's baked loop has played by t (seconds at rate 1): the rate keys integrated, so a speed change never jumps
function flapAt(id,t){ let ph=0, t0=0, r=1; for(const [kt,kr] of (FLAP[id]||[])){ if(kt>t) break; ph+=(kt-t0)*r; t0=kt; r=kr; } return ph+(t-t0)*r; }
const draw=f=>DRAWS.push(f);
const weather=f=>WEATHER.push(f);
const spikes=(t,idOrPos)=>SPK.push(typeof idOrPos==='string'?{t,id:idOrPos}:{t,at:idOrPos});
const proj=(t0,t1,from,to,o={})=>PROJ.push(Object.assign({t0,t1,from,to},o));
const burst=(t,at,col=0xffffff,up=1.4,spread)=>BUR.push({t,at,col,up,spread});
const shake=(t,a,d)=>SHK.push({t,a,d});
const orb=(t0,t1,at,o={})=>ORB.push(Object.assign({t0,t1,at},o));
const titleCard=o=>{ TITLE=o; };
let SLATE=null;          // recap slate {t0,titleAt,title (default 'Summary', a small label over the list),items:[[icon or [icons], text, at]]}: black screen, key points tick off
const recapSlate=o=>{ SLATE=o; };
// ground shapes, called from inside draw(t=>...) only
const ring=(p,r,col,a,o={})=>W3.G.c.push(Object.assign({p,r,col,a,kind:0},o));     // o: w, fill, dash, sp, a0, a1, glow
const vort=(p,r,col,a,sp=3)=>W3.G.c.push({p,r,col,a,sp,kind:1,w:0});
const patch=(p,r,col,a)=>W3.G.c.push({p,r,col,a,kind:2});
const wave=(p,r,w,col,a,fill=0)=>W3.G.c.push({p,r,w,col,a,fill,kind:3});
const arrow=(a,b,col,al,o={})=>W3.G.s.push(Object.assign({a,b,col,al},o));          // o: w, dash, head, prog
// a jagged bolt from a to b (lightning, chains); flickers with t; 5 short segments, no head
const bolt=(a,b,col,al,t,seed=1,w=0.32)=>{ const n=5, dx=b[0]-a[0], dz=b[1]-a[1], L=Math.hypot(dx,dz)||1, nx=-dz/L, nz=dx/L, fl=Math.floor(t*14);
  let p=a; for(let i=1;i<=n;i++){ const f=i/n, j=i===n?0:(Math.sin((seed*7.1+i*3.3+fl*1.7))*0.9)*Math.min(2.2,L*0.12), q=[a[0]+dx*f+nx*j, a[1]+dz*f+nz*j];
    arrow(p,q,col,al,{w,head:0}); p=q; } };

// close the tracks once choreo() has run
function finishChoreo(){
  Object.values(FACE).forEach(l=>l.sort((a,b)=>a[0]-b[0]));
  Object.values(STK).forEach(l=>l.sort((a,b)=>a[0]-b[0]));
  Object.values(VIS).forEach(l=>l.sort((a,b)=>a[0]-b[0]));
  CAMK.sort((a,b)=>a.t-b.t);
  CAMK.forEach((k,i)=>{ if(i===0){ k.from={...k}; return; } const p=CAMK[i-1], e=eio((k.t-p.t)/(p.d||1e-6));
    k.from={az:lerp(p.from.az,p.az,e),el:lerp(p.from.el,p.el,e),zoom:lerp(p.from.zoom,p.zoom,e),tx:lerp(p.from.tx,p.tx,e),tz:lerp(p.from.tz,p.tz,e)}; });
  SPK.forEach(s=>{ if(s.id) s.at=posOf(s.id,s.t-0.6); });
  BUR.forEach(b=>{ if(typeof b.at==='string'){ b.id=b.at; b.at=posOf(b.at,b.t); } });
  PROJ.forEach(p=>{ if(typeof p.to==='string') p.to=posOf(p.to,p.t0); });
}

// ---------- readers (per frame)
function camAt(t){
  let i=0; while(i+1<CAMK.length&&CAMK[i+1].t<=t) i++;
  const k=CAMK[i], f=k.from, e=eio((t-k.t)/(k.d||1e-6));
  const c={az:lerp(f.az,k.az,e), el:lerp(f.el,k.el,e), zoom:lerp(f.zoom,k.zoom,e), tx:lerp(f.tx,k.tx,e), tz:lerp(f.tz,k.tz,e)};
  if(!reduce) SHK.forEach(s=>{ const u=t-s.t; if(u>=0&&u<s.d){ const d=(1-u/s.d)*s.a; c.tx+=Math.sin(u*47)*d; c.tz+=Math.cos(u*39)*d*0.8; } });
  return c;
}
function visAt(id,t){ const l=VIS[id]; if(!l||!l.length) return 1; let a=l[0][1]; for(let i=0;i<l.length;i++){ if(t<l[i][0]){ if(i>0){ const p=l[i-1], n=l[i]; a=lerp(p[1],n[1],(t-p[0])/(n[0]-p[0])); } return a; } a=l[i][1]; } return a; }
function yawTo(id,tgt,t){ const b=posOf(id,t), q=typeof tgt==='string'?posOf(tgt,t):tgt; return Math.atan2(-(q[1]-b[1]), q[0]-b[0]); }
function yawAt(id,t,dflt=0){
  const rh=RIDE.length?rideOf(id,t):null; if(rh) return yawAt(rh,t,dflt);
  const L=FACE[id]; if(!L||!L.length) return dflt;
  let j=0; while(j+1<L.length&&L[j+1][0]<=t) j++;
  const y=yawTo(id,L[j][1],t); if(j===0) return y;
  const u=(t-L[j][0])/0.5; if(u>=1) return y;
  const y0=yawTo(id,L[j-1][1],t); let d=y-y0; d=Math.atan2(Math.sin(d),Math.cos(d)); return y0+d*eio(u);
}
function stackAt(id,t){ let n=0; for(const s of (STK[id]||[])){ if(s[0]<=t) n=s[1]; else break; } return n; }
function clockAt(t){ if(!CKON.some(w=>t>=w[0]&&t<w[1])) return null; const K=CK[TIM[stepAt(t)].id]; if(!K) return null;
  let i=0; while(i+1<K.length&&K[i+1][0]<=t) i++; const a=K[i], b=K[i+1]; if(!b||t<a[0]) return a[1]; return lerp(a[1],b[1],clamp((t-a[0])/(b[0]-a[0]))); }
// procedural animation for a static model: lean (+ back, − forward), lift, step forward, scale, roll
function poseAt(id,t){
  let lean=0, dy=0, fwd=0, sc=1, roll=0, sink=0, shake=0, spin=0;
  for(const a of BA){ if(a.id!==id) continue; const u=t-a.t; if(u<0||u>a.d) continue;
    if(a.k==='lunge'){ const k=u<0.22?eout(u/0.22):1-eio((u-0.22)/(a.d-0.22)); lean-=0.34*k; fwd+=1.5*k; }
    else if(a.k==='roar'){ const k=Math.sin(Math.PI*clamp(u/a.d)); lean+=0.3*k; sc+=0.06*k; shake+=k; }
    else if(a.k==='throw'){ const k=u<0.5?eio(u/0.5)*0.32:u<0.66?lerp(0.32,-0.34,eio((u-0.5)/0.16)):lerp(-0.34,0,eio((u-0.66)/0.34)); lean+=k; }
    else if(a.k==='chan'){ shake+=0.35; sc+=0.02*Math.sin(u*9); }
    else if(a.k==='leap'){ if(u<0.2){ const k=sm(u/0.2); dy-=0.6*k; lean-=0.12*k; } else if(u<0.75){ const k=(u-0.2)/0.55; dy+=Math.sin(Math.PI*k)*4.6-0.6*(1-k); lean+=0.18*Math.sin(Math.PI*k); } else { const k=clamp((u-0.75)/0.25); dy-=0.45*(1-k); lean-=0.22*(1-k); } }
    else if(a.k==='spin'){ spin+=Math.PI*2*eio(u/a.d); dy+=0.3*Math.sin(Math.PI*clamp(u/a.d)); }      // a whirl, e.g. a cleave
    else if(a.k==='rise'){ const k=eout(u/Math.min(a.d,1.2)); sink+=(1-k)*3; }                  // comes up out of the ground
    else if(a.k==='death'){ const k=eio(u/1.5); roll+=1.4*k; sink+=0.9*k; lean-=0.15*k; }
  }
  dy+=altAt(id,t);
  const rh=RIDE.length?rideOf(id,t):null; if(rh){ const h=poseAt(rh,t); dy+=h.dy-h.sink; lean+=h.lean; }
  return {lean, dy, fwd, sc, roll, sink, shake, spin};
}

/* =====================================================================
   3D engine. Reads BOSS.D3, which has the same shape as the D3 block of a boss
   module in the 3D raid-plans pages (dir, drape, walk, tint, origin, floor,
   markY, mk, R, north, base, edgeTop, water, cover, boss, add, models, cam),
   so a boss is ported by copying that block. Handles a terrain disc, a slice of
   a world model, a platform model, water, props, and any number of models.
   ===================================================================== */
const W3=(()=>{
  if(typeof MAPMODE!=='undefined'&&MAPMODE) return null;     // the Map view draws its own scene (map.js)
  const D=BOSS.D3, stageEl=$('stage'), canvas=$('gl'), loadT=$('loadt'), loadB=$('loadb');
  if(!window.THREE){ loadT.textContent='The 3D library did not load. Check your connection and reload.'; return null; }
  let R=null;
  try{ R=new THREE.WebGLRenderer({canvas, antialias:true, alpha:true}); }catch(e){ R=null; }
  if(!R||!R.getContext()){ $('load').innerHTML='<span>This 3D view needs WebGL, which this browser has turned off.</span>'; return null; }
  R.setPixelRatio(Math.min(devicePixelRatio||1,2)); R.outputEncoding=THREE.sRGBEncoding;
  R.shadowMap.enabled=true; R.shadowMap.type=THREE.PCFSoftShadowMap; R.setClearColor(0x000000,0);
  const scene=new THREE.Scene();
  const cam=new THREE.OrthographicCamera(-1,1,1,-1,1,2000);
  const RR=D.R||58;
  scene.add(new THREE.HemisphereLight(0xeef3ff,0x4a3e30,0.78));
  const sun=new THREE.DirectionalLight(0xfff0d8,1.12); sun.position.set(-38,70,46); sun.castShadow=true;
  sun.shadow.mapSize.set(2048,2048); Object.assign(sun.shadow.camera,{left:-RR-12,right:RR+12,top:RR+12,bottom:-RR-12,near:1,far:260}); sun.shadow.bias=-0.0006; sun.shadow.normalBias=0.04;
  scene.add(sun); scene.add(sun.target);
  const aniso=Math.min(8,R.capabilities.getMaxAnisotropy());

  // ---------- decoding the packed files (format of the 3D raid-plans pages)
  const dec=(s,T)=>{ const b=atob(s), u=new Uint8Array(b.length); for(let i=0;i<b.length;i++) u[i]=b.charCodeAt(i); return new T(u.buffer); };
  function attrs(js){
    const q=js.q, p=dec(js.p,Int16Array), P=new Float32Array(p.length);
    for(let i=0;i<p.length;i++){ const k=i%3; P[i]=p[i]*q[k]+q[3+k]; }
    const a={position:new THREE.BufferAttribute(P,3)};
    if(js.n){ const n=dec(js.n,Int8Array), N=new Float32Array(n.length); for(let i=0;i<n.length;i++) N[i]=n[i]/127; a.normal=new THREE.BufferAttribute(N,3); }
    if(js.u){ const u=dec(js.u,Int16Array), U=new Float32Array(u.length); for(let i=0;i<u.length;i++) U[i]=u[i]/1024; a.uv=new THREE.BufferAttribute(U,2); }
    return a;
  }
  const TXD={};      // small textures shipped inside a JSON file ("tx": name -> data URI)
  function regTx(url, js){ if(js&&js.tx){ const d=url.slice(0,url.lastIndexOf('/')+1); for(const n in js.tx) TXD[d+n]=js.tx[n]; delete js.tx; } return js; }
  const texCache={}, texLoader=new THREE.TextureLoader(); let onTex=()=>{};
  function tex(url){
    if(texCache[url]) return texCache[url];
    const t=texLoader.load(TXD[url]||url, ()=>onTex()); t.flipY=false; t.encoding=THREE.sRGBEncoding; t.anisotropy=aniso; t.wrapS=t.wrapT=THREE.RepeatWrapping;
    return texCache[url]=t;
  }
  function meshSet(js, dir, opt={}){
    const a=attrs(js), g=new THREE.Group(), swap=opt.tex||{};
    // baked animation: vertex frames of one looping animation ("f" Int16 xyz per frame, "fn" Int8 normals, "fd" loop seconds)
    if(js.f){ const q=js.q, F=js.f.map(s=>{ const p=dec(s,Int16Array), P=new Float32Array(p.length); for(let i=0;i<p.length;i++){ const k=i%3; P[i]=p[i]*q[k]+q[3+k]; } return P; });
      const FN=js.fn?js.fn.map(s=>{ const n=dec(s,Int8Array), N=new Float32Array(n.length); for(let i=0;i<n.length;i++) N[i]=n[i]/127; return N; }):null;
      g.morph={F, FN, pos:a.position, nrm:a.normal||null, dur:js.fd||1}; }
    if(js.u2){ const u=dec(js.u2,Int16Array), U=new Float32Array(u.length); for(let i=0;i<u.length;i++) U[i]=u[i]/1024; a.uv2b=new THREE.BufferAttribute(U,2); }
    if(js.w){ const w=dec(js.w,Uint8Array), W2=new Float32Array(w.length); for(let i=0;i<w.length;i++) W2[i]=w[i]/255; a.blendw=new THREE.BufferAttribute(W2,1); }
    if(js.c){ const c=dec(js.c,Uint8Array), C=new Float32Array(c.length); for(let i=0;i<c.length;i++) C[i]=0.5+0.5*c[i]/255; a.color=new THREE.BufferAttribute(C,3); }
    js.m.forEach(m=>{
      const geo=new THREE.BufferGeometry(); for(const k in a) geo.setAttribute(k,a[k]);
      geo.setIndex(new THREE.BufferAttribute(dec(m.i,Uint16Array),1));
      if(!a.normal) geo.computeVertexNormals();
      const t=swap[m.t]||m.t, mat=opt.ghost?new THREE.MeshLambertMaterial({color:new THREE.Color(opt.ghost).convertSRGBToLinear(), emissive:new THREE.Color(0x3d7aa8).convertSRGBToLinear(), transparent:true, opacity:.62, depthWrite:false, side:THREE.DoubleSide})
        :new THREE.MeshLambertMaterial({map:tex(dir+t), side:THREE.DoubleSide, vertexColors:!!a.color, color:opt.tint?new THREE.Color(opt.tint).convertSRGBToLinear():0xffffff});
      if(m.t2&&a.uv2b&&a.blendw){ const t2=tex(dir+m.t2);
        mat.onBeforeCompile=sh=>{ sh.uniforms.map2={value:t2};
          sh.vertexShader='attribute vec2 uv2b;\nattribute float blendw;\nvarying vec2 vUv2b;\nvarying float vBlend;\n'+sh.vertexShader.replace('#include <uv_vertex>','#include <uv_vertex>\n vUv2b=uv2b; vBlend=blendw;');
          sh.fragmentShader='uniform sampler2D map2;\nvarying vec2 vUv2b;\nvarying float vBlend;\n'+sh.fragmentShader.replace('#include <map_fragment>','#ifdef USE_MAP\n vec4 texelColor=texture2D(map,vUv);\n texelColor=mix(texelColor,texture2D(map2,vUv2b),vBlend);\n texelColor=mapTexelToLinear(texelColor);\n diffuseColor*=texelColor;\n#endif'); };
        mat.customProgramCacheKey=()=>'twolayer'; }
      if(m.b===1){ mat.alphaTest=0.5; } else if(m.b===2){ mat.transparent=true; mat.depthWrite=false; }
      const me=new THREE.Mesh(geo,mat); me.castShadow=opt.cast!==false; me.receiveShadow=opt.receive!==false; if(m.b===2) me.renderOrder=2;
      if(js.f) me.frustumCulled=false;
      g.add(me);
    });
    return g;
  }
  function cloneSet(g){ const c=g.clone(true); c.traverse(o=>{ if(o.isMesh){ o.material=o.material.clone(); } }); return c; }
  async function getJSON(url, prog){
    const r=await fetch(url); if(!r.ok) throw new Error(url+' '+r.status);
    if(!r.body||!r.body.getReader){ const t=await r.text(); prog(t.length); return regTx(url,JSON.parse(t)); }
    const rd=r.body.getReader(), parts=[]; let n=0;
    for(;;){ const {done,value}=await rd.read(); if(done) break; parts.push(value); n+=value.length; prog(value.length); }
    const all=new Uint8Array(n); let o=0; parts.forEach(p=>{ all.set(p,o); o+=p.length; });
    return regTx(url,JSON.parse(new TextDecoder().decode(all)));
  }

  // ---------- the room: terrain disc and/or a world-model slice, platform, water, a cut edge, props
  function buildArena(A){
    const g=new THREE.Group(), T=A.terrain, Rr=T?T.R:RR, wat=D.water, dir=D.dir;
    if(T){
      const ta=attrs(T), Pp=ta.position.array, U=new Float32Array(Pp.length/3*2);
      for(let i=0,j=0;i<Pp.length;i+=3,j+=2){ U[j]=(Pp[i]+Rr)/(2*Rr); U[j+1]=(Pp[i+2]+Rr)/(2*Rr); }
      const tg=new THREE.BufferGeometry(); tg.setAttribute('position',ta.position); tg.setAttribute('uv',new THREE.BufferAttribute(U,2));
      tg.setIndex(new THREE.BufferAttribute(dec(T.i,Uint16Array),1)); tg.computeVertexNormals();
      const gt=tex(dir+T.tex); gt.wrapS=gt.wrapT=THREE.ClampToEdgeWrapping;
      const terr=new THREE.Mesh(tg,new THREE.MeshLambertMaterial({map:gt, color:D.tint?new THREE.Color(D.tint).convertSRGBToLinear():0xffffff})); terr.receiveShadow=true; g.add(terr); g.userData.terr=tg;
    }
    if(A.wmo) g.add(meshSet(A.wmo, dir, {cast:false, tint:D.tint}));
    if(A.platform) g.add(meshSet(A.platform, dir, {cast:false}));
    const n=360, ring=T?dec(T.ring,Float32Array):new Float32Array(n).fill(wat?wat.y:0), base=D.base!=null?D.base:-7, sv=[], sc=[], si=[];
    const top=new THREE.Color(D.edgeTop||0x4a3a2a).convertSRGBToLinear(), bot=new THREE.Color(0x0e1415).convertSRGBToLinear();
    const rh=k=>Math.max(ring[k%n], wat?wat.y:-1e9);
    for(let k=0;k<=n;k++){ const a=k/n*Math.PI*2, h=rh(k)+0.04, x=Math.cos(a)*(Rr+0.03), z=Math.sin(a)*(Rr+0.03);
      sv.push(x,h,z, x,base,z); sc.push(top.r,top.g,top.b, bot.r,bot.g,bot.b);
      if(k<n){ const b=k*2; si.push(b,b+1,b+2, b+1,b+3,b+2); } }
    const sg=new THREE.BufferGeometry(); sg.setAttribute('position',new THREE.Float32BufferAttribute(sv,3)); sg.setAttribute('color',new THREE.Float32BufferAttribute(sc,3)); sg.setIndex(si); sg.computeVertexNormals();
    g.add(new THREE.Mesh(sg,new THREE.MeshLambertMaterial({vertexColors:true, side:THREE.DoubleSide})));
    if(!T){ const fl=new THREE.Mesh(new THREE.CircleGeometry(Rr,96), new THREE.MeshLambertMaterial({color:new THREE.Color(0x101718).convertSRGBToLinear()})); fl.rotation.x=-Math.PI/2; fl.position.y=base+0.02; g.add(fl); }
    if(wat){ const w=new THREE.Mesh(new THREE.CircleGeometry(Rr+0.02,120), new THREE.MeshPhongMaterial({color:new THREE.Color(wat.color).convertSRGBToLinear(), transparent:true, opacity:wat.opacity||.62, shininess:40, specular:0x223030, depthWrite:false}));
      w.rotation.x=-Math.PI/2; w.position.y=wat.y; w.renderOrder=1; w.receiveShadow=true; g.add(w); }
    const sh=document.createElement('canvas'); sh.width=sh.height=128; const sx=sh.getContext('2d'), gr=sx.createRadialGradient(64,64,10,64,64,64);
    gr.addColorStop(0,'rgba(0,0,0,.6)'); gr.addColorStop(.7,'rgba(0,0,0,.35)'); gr.addColorStop(1,'rgba(0,0,0,0)'); sx.fillStyle=gr; sx.fillRect(0,0,128,128);
    const shm=new THREE.Mesh(new THREE.PlaneGeometry(Rr*2.5,Rr*2.5),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(sh), transparent:true, depthWrite:false}));
    shm.rotation.x=-Math.PI/2; shm.position.y=base-0.3; g.add(shm);
    const cover=D.cover;
    if(cover){ const cg=new THREE.CircleGeometry(cover.r,72), cu=cg.attributes.uv, cp=cg.attributes.position;
      for(let i=0;i<cu.count;i++) cu.setXY(i, cp.getX(i)/cover.yd, cp.getY(i)/cover.yd);
      const cm=new THREE.Mesh(cg,new THREE.MeshLambertMaterial({map:tex(dir+cover.tex), polygonOffset:true, polygonOffsetFactor:-1, polygonOffsetUnits:-2}));
      cm.rotation.x=-Math.PI/2; cm.position.y=cover.y; cm.receiveShadow=true; g.add(cm); }
    return g;
  }
  const propCache={};
  function prop(k, prog){ if(!propCache[k]) propCache[k]=getJSON('3d/props/'+k+'.json', prog).then(js=>meshSet(js,'3d/props/')); return propCache[k]; }
  function placeProp(src, p){ const o=src.clone(true), d=Math.PI/180; o.position.set(p.p[0],p.p[1],p.p[2]); o.rotation.set(-p.r[2]*d, (p.r[1]-90)*d, p.r[0]*d, 'YZX'); o.scale.setScalar(p.s); return o; }

  // floor heights on a 1 yd grid (terrain, or a world model's walkable tops under D.walk) and a sheet over them for the ground diagrams
  function buildFloor(A, arena){
    const tg=arena.userData.terr, T=A.terrain, Rr=T?T.R:RR, N=Math.ceil(Rr*2)+1, hg=new Float32Array(N*N).fill(NaN);
    if(!D.drape||(!tg&&!(A.wmo&&D.walk!=null))) return {hAt:()=>D.floor||0, drape:null, onFloor:(x,z)=>Math.hypot(x,z)<RR*0.8};
    const raster=(ax,ay,az,bx,by,bz,cx,cy,cz,keepMax)=>{ ax+=Rr; az+=Rr; bx+=Rr; bz+=Rr; cx+=Rr; cz+=Rr;
      const det=(bz-cz)*(ax-cx)+(cx-bx)*(az-cz); if(Math.abs(det)<1e-9) return;
      for(let i=Math.max(0,Math.floor(Math.min(ax,bx,cx)));i<=Math.min(N-1,Math.ceil(Math.max(ax,bx,cx)));i++) for(let j=Math.max(0,Math.floor(Math.min(az,bz,cz)));j<=Math.min(N-1,Math.ceil(Math.max(az,bz,cz)));j++){
        const l1=((bz-cz)*(i-cx)+(cx-bx)*(j-cz))/det, l2=((cz-az)*(i-cx)+(ax-cx)*(j-cz))/det, l3=1-l1-l2;
        if(l1>=-0.02&&l2>=-0.02&&l3>=-0.02){ const h=l1*ay+l2*by+l3*cy; if(!keepMax||isNaN(hg[j*N+i])||h>hg[j*N+i]) hg[j*N+i]=h; } } };
    if(tg){ const Pp=tg.attributes.position.array, I=tg.index.array; for(let t=0;t<I.length;t+=3){ const a=I[t]*3, b=I[t+1]*3, c=I[t+2]*3; raster(Pp[a],Pp[a+1],Pp[a+2],Pp[b],Pp[b+1],Pp[b+2],Pp[c],Pp[c+1],Pp[c+2],false); } }
    if(D.walk!=null&&A.wmo){ const wa=attrs(A.wmo).position.array;
      A.wmo.m.forEach(m=>{ const I2=dec(m.i,Uint16Array);
        for(let t=0;t<I2.length;t+=3){ const a=I2[t]*3, b=I2[t+1]*3, c=I2[t+2]*3, ay=wa[a+1], by=wa[b+1], cy=wa[c+1];
          if(Math.max(ay,by,cy)>D.walk) continue;
          const ux=wa[b]-wa[a], uy=by-ay, uz=wa[b+2]-wa[a+2], vx=wa[c]-wa[a], vy=cy-ay, vz=wa[c+2]-wa[a+2], ny=uz*vx-ux*vz;
          if(Math.abs(ny)/(Math.hypot(uy*vz-uz*vy, ny, ux*vy-uy*vx)||1)<0.6) continue;
          raster(wa[a],ay,wa[a+2],wa[b],by,wa[b+2],wa[c],cy,wa[c+2],true); } }); }
    const has=hg.map(v=>isNaN(v)?0:1);
    for(let k=0;k<hg.length;k++) if(isNaN(hg[k])) hg[k]=0;
    const hAt=(x,z)=>{ const fx=Math.max(0,Math.min(N-1.001,x+Rr)), fz=Math.max(0,Math.min(N-1.001,z+Rr)), i=Math.floor(fx), j=Math.floor(fz), u=fx-i, v=fz-j;
      return (hg[j*N+i]*(1-u)+hg[j*N+i+1]*u)*(1-v)+(hg[(j+1)*N+i]*(1-u)+hg[(j+1)*N+i+1]*u)*v; };
    let drape;
    if(tg){ const Pp=tg.attributes.position.array, dp=new Float32Array(Pp.length);
      for(let i=0;i<Pp.length;i+=3){ dp[i]=Pp[i]; dp[i+1]=(D.walk!=null?Math.max(Pp[i+1],hAt(Pp[i],Pp[i+2])):Pp[i+1])+0.12; dp[i+2]=Pp[i+2]; }
      drape=new THREE.BufferGeometry(); drape.setAttribute('position',new THREE.BufferAttribute(dp,3)); drape.setIndex(tg.index); }
    else { const dp=[], di=[], id=new Int32Array(N*N).fill(-1);
      for(let j=0;j<N;j++) for(let i=0;i<N;i++){ const x=i-Rr, z=j-Rr; if(!has[j*N+i]||Math.hypot(x,z)>Rr) continue; id[j*N+i]=dp.length/3; dp.push(x,hg[j*N+i]+0.12,z); }
      for(let j=0;j<N-1;j++) for(let i=0;i<N-1;i++){ const a0=id[j*N+i], a1=id[j*N+i+1], a2=id[(j+1)*N+i], a3=id[(j+1)*N+i+1];
        if(a0<0||a1<0||a2<0||a3<0) continue; const h=[hg[j*N+i],hg[j*N+i+1],hg[(j+1)*N+i],hg[(j+1)*N+i+1]]; if(Math.max(...h)-Math.min(...h)>2.5) continue;
        di.push(a0,a2,a1, a1,a2,a3); }
      drape=new THREE.BufferGeometry(); drape.setAttribute('position',new THREE.Float32BufferAttribute(dp,3)); drape.setIndex(di); }
    const onFloor=(x,z)=>{ if(tg) return Math.hypot(x,z)<Rr*0.85; const i=Math.round(x+Rr), j=Math.round(z+Rr); return i>=0&&j>=0&&i<N&&j<N&&!!has[j*N+i]; };
    return {hAt, drape, onFloor};
  }

  // ---------- ground diagrams: one shader over the floor sheet draws rings, discs, arcs, arrows,
  // a vortex, an ice/poison patch and a shockwave from a few uniforms per frame. Every stroke gets a dark halo.
  const MAXC=26, MAXS=22;
  const v4=n=>Array.from({length:n},()=>new THREE.Vector4());
  const fxU={uT:{value:0}, uNC:{value:0}, uNS:{value:0}, uC:{value:v4(MAXC)}, uCc:{value:v4(MAXC)}, uCp:{value:v4(MAXC)}, uCa:{value:v4(MAXC)}, uS:{value:v4(MAXS)}, uSc:{value:v4(MAXS)}, uSp:{value:v4(MAXS)}};
  const fxMat=new THREE.ShaderMaterial({uniforms:fxU, transparent:true, depthWrite:false, polygonOffset:true, polygonOffsetFactor:-2, polygonOffsetUnits:-4, extensions:{derivatives:true},
    vertexShader:`varying vec2 vW; void main(){ vec4 w=modelMatrix*vec4(position,1.0); vW=w.xz; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader:`
#define MAXC ${MAXC}
#define MAXS ${MAXS}
uniform float uT; uniform int uNC; uniform int uNS;
uniform vec4 uC[MAXC]; uniform vec4 uCc[MAXC]; uniform vec4 uCp[MAXC]; uniform vec4 uCa[MAXC];
uniform vec4 uS[MAXS]; uniform vec4 uSc[MAXS]; uniform vec4 uSp[MAXS];
varying vec2 vW;
vec4 acc;
void over(vec3 c, float a){ a=clamp(a,0.0,1.0); acc.rgb=c*a+acc.rgb*(1.0-a); acc.a=a+acc.a*(1.0-a); }
float hash(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float noise(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(hash(i),hash(i+vec2(1.0,0.0)),f.x), mix(hash(i+vec2(0.0,1.0)),hash(i+vec2(1.0,1.0)),f.x), f.y); }
void main(){
  acc=vec4(0.0);
  vec2 p=vW; float px=max((fwidth(p.x)+fwidth(p.y))*0.6, 0.015);
  for(int i=0;i<MAXC;i++){ if(i>=uNC) break;
    vec4 C=uC[i]; vec4 col=uCc[i]; vec4 P=uCp[i]; vec4 A=uCa[i];
    vec2 d=p-C.xy; float r=length(d); float ang=atan(d.y,d.x);
    float amask=1.0;
    if(abs(A.y-A.x)>0.0001){ float a=mod(ang-A.x,6.2831853); float span=mod(A.y-A.x,6.2831853); if(span<0.001) span=6.2831853; amask=1.0-smoothstep(span, span+px/max(r,0.2)+0.002, a); }
    float kind=P.w;
    if(kind<0.5){
      float fill=P.x*(1.0-smoothstep(C.z-px, C.z+px, r));
      float ring=1.0-smoothstep(C.w*0.5-px, C.w*0.5+px, abs(r-C.z));
      float dm=1.0;
      if(P.y>0.0){ float ph=fract(ang*C.z/P.y - uT*P.z); dm=smoothstep(0.0,0.06,ph)*(1.0-smoothstep(0.5,0.56,ph)); ring*=dm; }
      float halo=(1.0-smoothstep(C.w*0.5+0.12, C.w*0.5+0.42+px, abs(r-C.z)))*dm;
      over(vec3(0.03,0.07,0.11), halo*col.a*amask*0.5);
      if(A.z>0.0){ float g=exp(-pow((r-C.z)/(C.w*1.6+0.7),2.0))*A.z; over(col.rgb, g*col.a*amask*0.55); }
      over(col.rgb, (fill+ring*(1.0-fill))*col.a*amask);
    } else if(kind<1.5){
      float inside=1.0-smoothstep(C.z*0.82, C.z, r);
      float sp=sin(ang*3.0 + log(r+0.8)*6.0 + uT*P.z);
      float band=smoothstep(0.25,0.95,sp);
      over(col.rgb, band*inside*smoothstep(0.6,3.0,r)*col.a*0.75);
      over(col.rgb, (1.0-smoothstep(0.0,C.z*0.45,r))*col.a*0.22);
    } else if(kind<2.5){
      float n=noise(p*0.55)*0.6+noise(p*1.7)*0.4;
      float edge=C.z*(0.88+0.16*noise(vec2(ang*2.2+3.0, 3.1)));
      float inside=1.0-smoothstep(edge-0.6, edge+0.2, r);
      float cr=smoothstep(0.6,0.66,noise(p*1.25+7.0));
      vec3 c=mix(col.rgb, vec3(1.0), 0.3*n + 0.45*cr);
      over(c, inside*col.a*(0.5+0.4*n));
      over(mix(col.rgb,vec3(1.0),0.6), (1.0-smoothstep(0.0,0.45+px,abs(r-edge)))*col.a*0.85);
    } else {
      float w=max(C.w,0.1);
      float band=exp(-pow((r-C.z)/w,2.0));
      float tail=(1.0-smoothstep(C.z-px,C.z+px,r))*P.x;
      over(col.rgb, (band+tail*(1.0-band))*col.a);
    }
  }
  for(int i=0;i<MAXS;i++){ if(i>=uNS) break;
    vec4 S=uS[i]; vec4 col=uSc[i]; vec4 P=uSp[i];
    vec2 a=S.xy; vec2 b=S.zw; vec2 ab=b-a; float L=length(ab);
    if(L>0.01){
      vec2 u=ab/L; vec2 n=vec2(-u.y,u.x);
      float Lp=L*P.w; vec2 q=p-a; float x=dot(q,u); float y=dot(q,n);
      float hl=P.z; float bodyEnd=hl>0.0? Lp-hl*0.85 : Lp;
      float bx=clamp(x,0.0,max(bodyEnd,0.0)); float db=length(vec2(x-bx,y));
      float dm=P.y>0.0? smoothstep(0.0,0.08,fract(x/P.y-uT*1.3))*(1.0-smoothstep(0.5,0.58,fract(x/P.y-uT*1.3))) : 1.0;
      float body=(1.0-smoothstep(P.x*0.5-px,P.x*0.5+px,db))*dm;
      float hd=0.0, hh=0.0;
      if(hl>0.0){ float hx=Lp-x; float lim=hl*0.6*clamp(hx/hl,0.0,1.0); if(hx>=-px && hx<=hl) hd=(1.0-smoothstep(lim-px,lim+px,abs(y)))*(1.0-smoothstep(-px,px,-hx));
        float hx2=Lp-x+0.3; float lim2=hl*0.6*clamp(hx2/(hl+0.3),0.0,1.0)+0.3; if(hx2>=-px && hx2<=hl+0.6) hh=1.0-smoothstep(lim2-px,lim2+px,abs(y)); }
      float bh=(1.0-smoothstep(P.x*0.5+0.1,P.x*0.5+0.42+px,db))*dm*(x<=bodyEnd+0.2?1.0:0.0);
      over(vec3(0.03,0.07,0.11), max(bh,hh)*col.a*0.5);
      over(col.rgb, max(body,hd)*col.a);
    }
  }
  if(acc.a<0.004) discard;
  gl_FragColor=vec4(acc.rgb/acc.a, acc.a);
}`});
  const G={c:[], s:[]};
  function uploadGround(t){
    fxU.uT.value=t;
    const nc=Math.min(G.c.length,MAXC), ns=Math.min(G.s.length,MAXS);
    for(let i=0;i<nc;i++){ const o=G.c[i], w=W(o.p), c=hexRGB(o.col);
      fxU.uC.value[i].set(w[0],w[1],o.r,o.w||0.3); fxU.uCc.value[i].set(c[0],c[1],c[2],clamp(o.a));
      fxU.uCp.value[i].set(o.fill||0,o.dash||0,o.sp||0,o.kind||0); fxU.uCa.value[i].set(o.a0||0,o.a1||0,o.glow||0,0); }
    for(let i=0;i<ns;i++){ const o=G.s[i], a=W(o.a), b=W(o.b), c=hexRGB(o.col);
      fxU.uS.value[i].set(a[0],a[1],b[0],b[1]); fxU.uSc.value[i].set(c[0],c[1],c[2],clamp(o.al));
      fxU.uSp.value[i].set(o.w||0.45,o.dash||0,o.head==null?2.2:o.head,o.prog==null?1:clamp(o.prog)); }
    fxU.uNC.value=nc; fxU.uNS.value=ns;
    G.c.length=0; G.s.length=0;
  }

  // ---------- 3D effects: spikes from the ground, projectiles, weather, bursts
  const FX=BOSS.fx||{};
  const spikeMat=new THREE.MeshLambertMaterial({color:new THREE.Color(FX.spike||0x7cc4ff).convertSRGBToLinear(), emissive:new THREE.Color(FX.spikeGlow||0x174f86).convertSRGBToLinear(), transparent:true, opacity:.93});
  const spikeGeo=new THREE.ConeGeometry(0.55,1,6); spikeGeo.translate(0,0.5,0);
  const spikes=[0,1,2].map(k=>{ const g=new THREE.Group(), r=rng(91+k);
    for(let i=0;i<9;i++){ const m=new THREE.Mesh(spikeGeo, spikeMat); const a=r()*Math.PI*2, d=i===0?0:0.9+r()*2.1, h=i===0?4.6:1.6+r()*2.4;
      m.position.set(Math.cos(a)*d,0,Math.sin(a)*d); m.userData.h=h; m.scale.set(0.8+r()*0.9,h,0.8+r()*0.9); m.rotation.set((r()-.5)*0.5,r()*3,(r()-.5)*0.5); m.castShadow=true; g.add(m); }
    g.visible=false; scene.add(g); return g; });
  const projGeo=new THREE.IcosahedronGeometry(1,2);
  { const p=projGeo.attributes.position, r=rng(7); for(let i=0;i<p.count;i++){ const k=0.86+r()*0.24; p.setXYZ(i,p.getX(i)*k,p.getY(i)*k,p.getZ(i)*k); } projGeo.computeVertexNormals(); }
  const projs=[0,1,2].map(()=>{ const m=new THREE.Mesh(projGeo, new THREE.MeshLambertMaterial({color:0xffffff, emissive:new THREE.Color(0x203445).convertSRGBToLinear()})); m.castShadow=true; m.visible=false; scene.add(m); return m; });
  // pads(): flat soft discs on the floor (Trap of Night and the like). Not limited like the ground shader's 26 circles.
  const padTex=(()=>{ const c=document.createElement('canvas'); c.width=c.height=64; const x=c.getContext('2d'), g=x.createRadialGradient(32,32,2,32,32,31);
    g.addColorStop(0,'rgba(255,255,255,.95)'); g.addColorStop(.55,'rgba(255,255,255,.75)'); g.addColorStop(.8,'rgba(255,255,255,.95)'); g.addColorStop(.9,'rgba(255,255,255,.5)'); g.addColorStop(1,'rgba(255,255,255,0)');
    x.fillStyle=g; x.fillRect(0,0,64,64); const t=new THREE.CanvasTexture(c); t.colorSpace=THREE.SRGBColorSpace; return t; })();
  const padGeo=new THREE.PlaneGeometry(1,1); padGeo.rotateX(-Math.PI/2);
  const padPool=Array.from({length:BOSS.padMax||0},()=>{ const m=new THREE.Mesh(padGeo,new THREE.MeshBasicMaterial({map:padTex,color:0xc06cff,transparent:true,opacity:0,depthWrite:false})); m.renderOrder=2; m.visible=false; scene.add(m); return m; });
  const orbs=[0,1,2].map(()=>{ const m=new THREE.Mesh(new THREE.SphereGeometry(1,32,20), new THREE.MeshPhongMaterial({color:0x5aa8ff, emissive:new THREE.Color(0x0b2a55).convertSRGBToLinear(), shininess:90, specular:0xffffff, transparent:true, opacity:.4, depthWrite:false, side:THREE.DoubleSide})); m.renderOrder=8; m.visible=false; scene.add(m); return m; });
  const dot=(()=>{ const c=document.createElement('canvas'); c.width=c.height=32; const x=c.getContext('2d'), g=x.createRadialGradient(16,16,1,16,16,15); g.addColorStop(0,'rgba(255,255,255,1)'); g.addColorStop(.45,'rgba(255,255,255,.8)'); g.addColorStop(1,'rgba(255,255,255,0)'); x.fillStyle=g; x.fillRect(0,0,32,32); return new THREE.CanvasTexture(c); })();
  const WX=BOSS.weather||null, WXN=WX?1100:0, wxPos=new Float32Array(Math.max(1,WXN)*3), wxSeed=[];
  { const r=rng(3); for(let i=0;i<WXN;i++) wxSeed.push([r()*Math.PI*2, 3+Math.sqrt(r())*(RR-6), r()*22, 0.6+r()*0.8]); }
  const wxGeo=new THREE.BufferGeometry(); wxGeo.setAttribute('position',new THREE.BufferAttribute(wxPos,3));
  const wxMat=new THREE.PointsMaterial({map:dot, color:WX?WX.color:0xffffff, size:3.2, sizeAttenuation:false, transparent:true, opacity:.35, depthWrite:false});
  const wx=new THREE.Points(wxGeo,wxMat); wx.frustumCulled=false; wx.renderOrder=6; wx.visible=!!WX; scene.add(wx);
  const BURN=56;
  const bursts=[0,1,2,3].map(k=>{ const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(BURN*3),3));
    const m=new THREE.PointsMaterial({map:dot, color:0xffffff, size:6, sizeAttenuation:false, transparent:true, opacity:1, depthWrite:false});
    const p=new THREE.Points(g,m); p.frustumCulled=false; p.visible=false; p.renderOrder=7; scene.add(p);
    const r=rng(200+k), v=[]; for(let i=0;i<BURN;i++){ const a=r()*Math.PI*2, s=0.4+r(); v.push([Math.cos(a)*s, 0.6+r()*1.4, Math.sin(a)*s]); } p.userData.v=v; return p; });

  // ---------- models and token rings
  let world=null;
  const toks={}, actors={};
  const ringCol={tank:0x66b3ff, healer:0x66ffb2, melee:0xffb366, ranged:0xb366ff, boss:0xe6c069, add:0xcdaa72};
  function ringFor(id, kind, r0){
    const r1=r0+(kind==='boss'?0.28:0.2);
    const ring=new THREE.Mesh(new THREE.RingGeometry(r0,r1,48), new THREE.MeshBasicMaterial({color:ringCol[kind]||0xffffff, transparent:true, opacity:.75, depthWrite:false}));
    ring.rotation.x=-Math.PI/2; ring.renderOrder=4; scene.add(ring);
    const disc=new THREE.Mesh(new THREE.CircleGeometry(r0,32), new THREE.MeshBasicMaterial({color:0x000000, transparent:true, opacity:(kind==='boss'||kind==='add')?0:.32, depthWrite:false}));
    disc.rotation.x=-Math.PI/2; disc.renderOrder=3; scene.add(disc);
    return toks[id]={ring, disc, kind, col:new THREE.Color(ringCol[kind]||0xffffff)};
  }
  const specOf=k=>k==='boss'?D.boss:k==='add'?D.add:(D.models||{})[k];

  async function load(){
    let got=0; const total=D.bytes||300000; const prog=n=>{ got+=n; if(window.LOADPROG) return window.LOADPROG('room',got,total); loadB.style.width=(Math.min(1,got/total)*100).toFixed(0)+'%'; loadT.textContent=`Loading the room, ${Math.round(got/1024)} KB`; };
    const keys=[...new Set(BOSS.actors.map(a=>a.model||'boss'))], files=[...new Set(keys.map(k=>specOf(k).file))];
    const [A, ...jss]=await Promise.all([getJSON(D.dir+'arena.json',prog), ...files.map(f=>getJSON(D.dir+f,prog))]);
    const byFile={}; files.forEach((f,i)=>byFile[f]=jss[i]);
    const arena=buildArena(A); scene.add(arena);
    const kinds=[...new Set((A.props||[]).map(p=>p.k))], srcs={};
    await Promise.all(kinds.map(async k=>{ srcs[k]=await prop(k,prog); }));
    (A.props||[]).forEach(p=>scene.add(placeProp(srcs[p.k],p)));
    world=buildFloor(A, arena);
    let fx;
    if(world.drape) fx=new THREE.Mesh(world.drape, fxMat);
    else { const mk=D.mk||100; fx=new THREE.Mesh(new THREE.PlaneGeometry(mk,mk), fxMat); fx.rotation.x=-Math.PI/2; fx.position.y=(D.markY!=null?D.markY:0.45); }
    fx.renderOrder=3; fx.frustumCulled=false; scene.add(fx);
    // north: a small dart just outside the room's rim, pointing away from the room (no HUD compass)
    { const nr=(D.north||0)*Math.PI/180, sh=new THREE.Shape();
      sh.moveTo(0,1.7); sh.lineTo(2.1,-1.3); sh.lineTo(0,-0.4); sh.lineTo(-2.1,-1.3); sh.lineTo(0,1.7);
      const dm=new THREE.Mesh(new THREE.ShapeGeometry(sh), new THREE.MeshBasicMaterial({color:0xece4d3, transparent:true, opacity:.6, depthWrite:false, side:THREE.DoubleSide}));
      dm.rotation.x=-Math.PI/2; const dg=new THREE.Group(); dg.add(dm); dg.rotation.y=-nr;
      dg.position.set(Math.sin(nr)*(RR+3.4), 0.3, -Math.cos(nr)*(RR+3.4)); dg.renderOrder=4; scene.add(dg); }
    const src={}; keys.forEach(k=>{ const sp=specOf(k); src[k]=meshSet(byFile[sp.file],D.dir,{tex:sp.tex, ghost:sp.ghost, tint:sp.tint}); });
    BOSS.actors.forEach(a=>{ const k=a.model||'boss', sp=specOf(k), root=new THREE.Group(), lean=new THREE.Group(), m=cloneSet(src[k]);
      m.scale.setScalar(sp.scale); lean.add(m); root.add(lean); scene.add(root);
      let gl=null;
      if(sp.glow){ gl=new THREE.Mesh(new THREE.CircleGeometry(1.5,32), new THREE.MeshBasicMaterial({color:sp.glow, transparent:true, opacity:.6, blending:THREE.AdditiveBlending, depthWrite:false})); gl.rotation.x=-Math.PI/2; gl.position.y=0.08; gl.renderOrder=3; root.add(gl); }
      actors[a.id]={root, lean, model:m, glow:gl, sp, kind:a.kind||(k==='boss'?'boss':'add'), turn:sp.turn!==false||a.kind==='add', morph:src[k].morph||null};
      ringFor(a.id, actors[a.id].kind, sp.r); });
    sun.position.set(ORIGIN[0]-38,70,ORIGIN[1]+46); sun.target.position.set(ORIGIN[0],0,ORIGIN[1]);
    return world;
  }
  function setAlpha(model,a){
    model.visible=a>0.01;
    model.traverse(o=>{ if(!o.isMesh) return; const m=o.material; if(m.userData.o==null){ m.userData.o=m.opacity; m.userData.t=m.transparent; }
      const t=a<0.999||m.userData.t; if(m.transparent!==t){ m.transparent=t; m.needsUpdate=true; } m.opacity=a*m.userData.o; o.castShadow=a>0.5; });
  }

  // ---------- camera (orthographic; zoom = half the stage height in yards on a wide stage)
  let Wd=1, Hd=1;
  function applyCam(c){
    const az=c.az*Math.PI/180, el=c.el*Math.PI/180, d=400, w=W([c.tx,c.tz]);
    cam.position.set(w[0]+Math.sin(az)*Math.cos(el)*d, Math.sin(el)*d, w[1]+Math.cos(az)*Math.cos(el)*d);
    cam.up.set(0,1,0); cam.lookAt(w[0],0,w[1]);
    const a=Wd/Hd, z=Math.max(c.zoom, c.zoom*1.62/a);
    cam.left=-z*a; cam.right=z*a; cam.top=z; cam.bottom=-z; cam.near=1; cam.far=1200; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    return z;
  }
  const V=new THREE.Vector3();
  const scr=(x,y,z)=>{ V.set(x,y,z).project(cam); return [(V.x+1)/2*Wd, (1-V.y)/2*Hd]; };
  function resize(){ const r=stageEl.getBoundingClientRect(); Wd=Math.max(1,r.width); Hd=Math.max(1,r.height); R.setSize(Wd,Hd,false); }
  // quality: 0 = full (sharp, shadows), 1 = Lite (draws at a lower resolution without shadows, for slower computers)
  let Q=0;
  function setQuality(q){ q=q?1:0; if(q===Q) return; Q=q;
    R.setPixelRatio(q?Math.min(devicePixelRatio||1,1)*0.75:Math.min(devicePixelRatio||1,2));
    R.shadowMap.enabled=!q; sun.castShadow=!q;
    scene.traverse(o=>{ const m=o.material; if(m) (Array.isArray(m)?m:[m]).forEach(x=>{ x.needsUpdate=true; }); });
    resize(); }

  return {load, applyCam, scr, resize, setQuality, pr:()=>R.getPixelRatio(), get quality(){ return Q; }, G, uploadGround, spikes, projs, orbs, padPool, wx, wxSeed, wxPos, wxGeo, wxMat, bursts, toks, ringFor, actors, setAlpha,
    get world(){ return world; }, size:()=>[Wd,Hd], onTex:f=>{ onTex=f; }, render:()=>R.render(scene,cam)};
})();

/* =====================================================================
   The player: steps list, controls, audio, cards, and one render(t) per frame.
   Everything on screen is a function of t, so seeking shows any moment exactly.
   ===================================================================== */
(function main(){
  if(!W3) return;
  choreo(); finishChoreo();
  const stageEl=$('stage'), ov=$('ov'), STEPS=BOSS.steps;
  const DURL=mmss(DUR); if($('durl')) $('durl').textContent=DURL;
  // ---------- this boss's text, and the boss switcher when the page holds several guides
  const txt=(id,v)=>{ if(v!=null&&$(id)) $(id).textContent=v; };
  ['hface','gface','eface'].forEach(id=>$(id).src=META.face);
  txt('hname',META.name); if(META.biome){ $('hsub').innerHTML='Biome: '+[].concat(META.biome).map(b=>`<b>${String(b).replace(/[&<>"']/g,'')}</b>`).join(', '); $('hsub').classList.add('bio'); } else txt('hsub',META.subtitle); txt('gname',META.name); txt('gline',META.gate_line); txt('gsteps',STEPS.length);
  txt('etitle',META.end_title); txt('eline',META.end_line); txt('foot',META.foot||'');
  const swap=gid=>{ if(gid===GID) return; if(ROUTE){ goURL(gid==='map'?ROUTE+'#map':ROUTE+gid+'/'); return; } try{ history.replaceState(null,'','#'+gid); }catch(e){ location.hash=gid; } location.reload(); };   // a site with boss addresses (ROUTE) opens /raid/boss/, so Back works
  if(GUIDES.length>1||ROSTER.length){
    const nav=$('gsw'); nav.hidden=false;
    // ROSTER (collection json "roster"): every boss of the raid in order; those without a guide yet show as locked tiles
    const LOCKSVG='<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4.5 7V5a3.5 3.5 0 0 1 7 0v2" fill="none" stroke="currentColor" stroke-width="1.6"/><rect x="2.5" y="7" width="11" height="7.5" rx="1" fill="currentColor"/></svg>';
    const ec=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    const tiles=ROSTER.length?ROSTER.map(r=>GUIDES.find(g=>g.id===r.id)||{id:r.id,soon:true,meta:r}):GUIDES;
    const MAPT=MAP?(ROUTE?`<a class="mapt" href="${ROUTE}#map" data-g="map">`:'<button type="button" class="mapt" data-g="map" aria-pressed="false">')+'<span class="mi"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6.2 8.6 4l6.8 2.4L21 4.2v13.6L15.4 20l-6.8-2.4L3 19.8z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M8.6 4v13.6M15.4 6.4V20" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></span><span><b>Map</b><small>The whole raid</small></span>'+(ROUTE?'</a>':'</button>'):'';
    // site builds bake this row into each boss page (data-gid); reuse it rather than redraw it
    if(nav.dataset.gid!==GID) nav.innerHTML=MAPT+tiles.map(g=>g.soon
      ?`<button type="button" class="soon" disabled aria-disabled="true" title="${ec(g.meta.name)}: coming soon"><span class="fc"><img src="${g.meta.face}" alt="">${LOCKSVG}</span><span><b>${ec(g.meta.tab||g.meta.name)}</b><small>Coming soon</small></span></button>`
      :ROUTE   // site builds: real links to /raid/boss/, so search engines can follow them and ctrl-click opens a tab
        ?`<a href="${ROUTE}${g.id}/" data-g="${g.id}"${g.id===GID?' aria-current="page"':''}><img src="${g.meta.face}" alt=""><span><b>${g.meta.tab||g.meta.name}</b><small>${g.meta.order||''}</small></span></a>`
        :`<button type="button" data-g="${g.id}" aria-pressed="${g.id===GID}"><img src="${g.meta.face}" alt=""><span><b>${g.meta.tab||g.meta.name}</b><small>${g.meta.order||''}</small></span></button>`).join('');
    // a mouse wheel scrolls the row sideways when it overflows
    nav.addEventListener('wheel',e=>{ if(nav.scrollWidth>nav.clientWidth&&Math.abs(e.deltaY)>Math.abs(e.deltaX)){ nav.scrollLeft+=e.deltaY; e.preventDefault(); } },{passive:false});
    nav.addEventListener('click',e=>{ const b=e.target.closest('[data-g]'); if(!b) return;
      if(b.tagName==='A'){ if(b.dataset.g===GID&&!(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)) e.preventDefault(); return; }   // links: the browser opens them
      swap(b.dataset.g); });
    const on=nav.querySelector('[aria-pressed="true"],[aria-current="page"]'); if(on) requestAnimationFrame(()=>{ nav.scrollLeft=on.offsetLeft-nav.offsetLeft-40; });
    const nx=GUIDES[(GUIDES.findIndex(g=>g.id===GID)+1)%GUIDES.length];
    if(nx.id!==GID){ ['enext','snext'].forEach(id=>{ $(id).hidden=false; $(id).textContent=`Next boss: ${nx.meta.name}`; $(id).addEventListener('click',()=>swap(nx.id)); }); }
  }
  window.addEventListener('hashchange',()=>{ if(ROUTE){ const g=hashGid(); if(g&&g!==GID) goURL(ROUTE+g+'/'); else if(/^#map\b/.test(location.hash)&&!MAPMODE) goURL(ROUTE+'#map'); return; }
    const g=guideFromHash(); if(g!==GID||(/^#map\b/.test(location.hash)&&!MAPMODE)) location.reload(); });
  const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

  // ---------- steps list and scrubber
  const rwEl=$('rw'), RM=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  const chaps=$('chaps'); let curStepA=-1;
  if(chaps.dataset.gid!==GID||!chaps.children.length) chaps.innerHTML=STEPS.map((s,i)=>`<li data-i="${i}" style="--c:${s.c||'var(--frost)'}"><button class="cb" type="button" data-i="${i}"><span class="n">${i+1}</span><img${s.rnd?' class="rnd"':''} src="${s.img}" alt=""><span><b>${s.t}</b><small>${s.short}</small></span><span class="ts num">${mmss(TIM[i].t0)}</span></button><div class="pg"><i></i></div><ul style="--c:${s.c||'var(--gold)'}">${s.li.map(x=>`<li>${x}</li>`).join('')}</ul></li>`).join('');
  const chapEls=[...chaps.children].map(li=>({li, pg:li.querySelector('.pg i')}));
  // the whole narration as text, step by step, for anyone who'd rather read it
  { const tb=$('txb'); if(tb&&tb.dataset.gid!==GID) tb.innerHTML=STEPS.map((s,i)=>`<h3>${i+1}. ${s.t}</h3><p>${(TIM[i].se||[]).map(x=>esc(x[2])).join(' ')}</p>`).join(''); }
  $('scrub').setAttribute('aria-valuemax',String(Math.round(DUR)));
  const segs=$('segs');
  segs.innerHTML=TIM.map((s,i)=>`<i style="flex:${(i+1<TIM.length?TIM[i+1].t0:DUR)-s.t0} 1 0"><b></b></i>`).join('');
  const segEls=[...segs.children].map(i=>i.firstElementChild);

  // ---------- raid tokens, labels, floating text on the HTML layer
  const TOK={}, ST=BOSS.stacks||{ids:[]};
  IDS.forEach(id=>{
    const el=document.createElement('div'); el.className='tok k-'+ROLE[id];
    const no=(BOSS.tankNo||{})[id];
    el.innerHTML=`<img class="rol" src="img/role-${ROLE[id]}.png" alt="">`+(no?`<span class="tn">${no}</span>`:'')+(ST.ids.includes(id)?`<span class="stk"><img src="${ST.icon}" alt=""><b>0</b></span>`:'');
    ov.appendChild(el);
    TOK[id]={el, stk:el.querySelector('.stk'), stkB:el.querySelector('.stk b'), n:-1};
  });
  const DKE=document.createElement('div'); DKE.className='dk'; ov.appendChild(DKE);   // dark(): over the tokens, under labels and numbers
  const LBE=LB.map(l=>{ const s=document.createElement('span'); s.className='lab'; s.textContent=l.txt; if(l.col) s.style.color=l.col; s.style.opacity=0; ov.appendChild(s); return s; });
  const FLE=Array.from({length:28},()=>{ const s=document.createElement('span'); s.className='flt'; s.style.opacity=0; ov.appendChild(s); return s; });
  const ACTS={}; ACTORS.forEach(id=>ACTS[id]={_s:[0,0]});

  // ---------- title card
  if(TITLE){ $('ti0').textContent=TITLE.kicker||''; $('ti1').textContent=TITLE.name||BOSS.name; $('ti1').classList.toggle('long',(TITLE.name||BOSS.name).length>12);
    if(META.biome) $('tbio').innerHTML='Biome: '+[].concat(META.biome).map(b=>`<b>${esc(b)}</b>`).join(', ');
    $('tchips').innerHTML=(TITLE.chips||[]).map((c,i)=>`<span id="tc${i}">${c[0]}</span>`).join(''); }
  if(SLATE){ $('slt').textContent=SLATE.title||'Summary';
    $('sli').innerHTML=SLATE.items.map((it,i)=>`<li id="sl${i}"><i class="bx"></i><span class="ic">${[].concat(it[0]).map(s=>`<img src="${s}" alt="">`).join('')}</span><b>${it[1]}</b></li>`).join(''); }
  // ---------- cards, built from BOSS.cards
  const cardEls={};
  (BOSS.cards||[]).forEach(cd=>{
    const el=document.createElement('div'); el.className='card c-'+cd.type; el.id='card-'+cd.id; el.setAttribute('aria-hidden','true'); let h=`<h4>${esc(cd.title)}${cd.note?`<em>${esc(cd.note)}</em>`:''}</h4>`;
    if(cd.type==='bars'){ const mx=Math.max(...cd.rows.map(r=>r[2]));
      h+=`<div class="dmg">${cd.rows.map(r=>`<div class="r" data-k="${r[0]}"${r[3]?` style="--hc:${r[3]}"`:''}><span>${esc(r[1])}</span><span class="b"><i style="--w:${Math.max(1.5,r[2]/mx*100)}%"></i></span><em>${r[2]}${cd.unit==null?'%':cd.unit}</em></div>`).join('')}</div>${cd.source?`<div class="src">${esc(cd.source)}</div>`:''}`; }
    if(cd.type==='timeline'){ const pc=s=>(s/cd.max*100).toFixed(2)+'%';
      h+=`<div class="tr">${cd.window?`<span class="k" style="left:${pc(cd.window[0])};width:${pc(cd.window[1]-cd.window[0])}"></span>`:''}${cd.median!=null?`<span class="md" style="left:${pc(cd.median)}"></span>`:''}${cd.bars.map((b,i)=>`<span class="sq" style="left:${pc(b[0])};width:${pc(b[1])}${b[3]?`;background:${b[3]}`:''}">${esc(b[2]||i+1)}</span>`).join('')}</div>`
        +`<div class="ax">${(cd.ticks||[]).length&&cd.ticks[0][0]<cd.max*0.14?'':'<span style="left:0;transform:none">0:00</span>'}${(cd.ticks||[]).map(a=>`<span class="b" style="left:${pc(a[0])}">${esc(a[1])}</span>`).join('')}</div>`; }
    if(cd.type==='meter'){ const pc=v=>(v/cd.max*100).toFixed(2)+'%';
      h+=`<div class="tr">${cd.band?`<span class="iqr" style="left:${pc(cd.band[0])};width:${pc(cd.band[1]-cd.band[0])}"></span>`:''}<span class="fill"></span>${(cd.marks||[]).map(m=>`<span class="mk${m[2]?' c':''}" style="left:${pc(m[0])}"></span>`).join('')}</div>`
        +`<div class="ax"><span style="left:0;transform:none">0</span>${(cd.marks||[]).map(m=>`<span class="${m[2]?'c':'g'}" style="left:${pc(m[0])}">${m[1]}</span>`).join('')}<span style="left:100%;transform:translateX(-100%)">${cd.max}</span></div>`
        +`<div class="lg"><span>${esc(cd.legend||'')}</span><span>${esc(cd.valueLabel||'Value')} <b class="mv">0</b></span></div>`; }
    if(cd.type==='checklist') h+=`<ul>${cd.items.map(it=>`<li><img src="${it[0]}" alt="">${esc(it[1])}<i>✓</i></li>`).join('')}</ul>`;
    el.innerHTML=h; $('hud').insertBefore(el,$('cap'));
    cardEls[cd.id]={el, def:cd, sq:[...el.querySelectorAll('.sq')], li:[...el.querySelectorAll('li')], fill:el.querySelector('.fill'), mv:el.querySelector('.mv')};
  });

  // ---------- state, audio
  let rate=1, t=0, playing=false, started=false, raf=0, last=0, cc=true, userCam={az:0,el:0,zoom:1,tx:0,tz:0}, ready=false, audioOK=true;
  // the narration is fetched whole when Play is first pressed, then played from memory, so jumping to any step works on any server
  const audio=new Audio(); audio.preload='none';
  const goBtn=$('go'), goLabel=goBtn.lastChild, GOTXT=goLabel.textContent;
  let audioReady=false, audioWanted=false, wantPlay=false, srcSet=false;
  // the loader covers the room only; the narration's progress shows on the Play button once it is pressed
  const LP={room:[0,(BOSS.D3&&BOSS.D3.bytes)||300000], audio:[0,0]};
  window.LOADPROG=(k,got,total)=>{ LP[k]=[got,Math.max(total||0,got)];
    if(k==='audio'){ if(audioWanted&&!audioReady){ const pc=LP.audio[1]?Math.min(99,Math.round(100*got/LP.audio[1])):0; goLabel.textContent=pc?`Loading the narration, ${pc}%`:'Loading the narration…'; } return; }
    $('loadb').style.width=(Math.min(1,LP.room[0]/LP.room[1])*100).toFixed(0)+'%';
    $('loadt').textContent=`Loading the room, ${Math.round(LP.room[0]/1024)} KB`; };
  const allReady=()=>{ if(!ready) return; goBtn.disabled=false; $('pp').disabled=false; $('gate').classList.remove('wait'); stageEl.classList.add('loaded'); setTimeout(()=>{ $('load').style.display='none'; },500); };
  const narrationReady=()=>{ if(audioReady) return; audioReady=true; goBtn.removeAttribute('aria-busy'); goLabel.textContent=GOTXT; if(wantPlay){ wantPlay=false; play(); } };
  goBtn.disabled=true; $('pp').disabled=true;
  const AURL=`audio/${GID}.mp3`+(META.av?`?v=${META.av}`:'');
  const setSrc=u=>{ if(srcSet) return; srcSet=true; audio.preload='auto'; audio.src=u; audio.addEventListener('loadedmetadata',narrationReady,{once:true}); audio.load(); };
  const streamIt=()=>setSrc(AURL);          // a stalled or refused download: play the file straight from the server instead
  // a tenth of a second of silence, played inside the click, so phones allow the narration to start once it has loaded
  const SILENT='data:audio/wav;base64,UklGRkQDAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YSADAACAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgA==';
  function loadNarration(){
    if(audioWanted) return; audioWanted=true;
    goBtn.setAttribute('aria-busy','true'); goLabel.textContent='Loading the narration…';
    try{ audio.src=SILENT; const p=audio.play(); if(p&&p.catch) p.catch(()=>{}); }catch(e){}
    fetch(AURL).then(async r=>{ if(!r.ok) throw new Error(r.status);
        const total=+r.headers.get('content-length')||0; if(total) LP.audio[1]=total;
        if(!r.body||!r.body.getReader) return r.blob();
        const rd=r.body.getReader(), parts=[]; let got=0;
        for(;;){ const {done,value}=await rd.read(); if(done) break; parts.push(value); got+=value.length; window.LOADPROG('audio',got,total||LP.audio[1]); }
        return new Blob(parts,{type:'audio/mpeg'}); })
      .then(bl=>setSrc(URL.createObjectURL(bl)))
      .catch(streamIt);
    setTimeout(streamIt,45000);
    setTimeout(narrationReady,75000);       // never leave Play waiting for good
  }
  audio.addEventListener('error',()=>{ if(!srcSet) return; audioOK=false; narrationReady(); });
  // the narration has run out: finish the guide there and show the end screen
  audio.addEventListener('ended',()=>{ if(!playing) return; t=DUR; pause(); $('endg').hidden=false; render(t); });
  const dirty=()=>{ if(!raf) raf=requestAnimationFrame(loop); };
  const ungate=()=>{ started=true; $('gate').hidden=true; stageEl.classList.remove('gated'); };

  function setT(x, fromUser){ t=clamp(x,0,DUR); if(fromUser&&audioOK){ try{ audio.currentTime=t; }catch(e){} } $('endg').hidden=true; closeSum(false); dirty(); }
  function play(){
    if(!ready) return;                         // nothing starts before the room is in
    if(!audioReady){ wantPlay=true; loadNarration(); return; }   // the first press fetches the narration, then plays
    if(t>=DUR-0.05) setT(0,true);
    const ae=document.activeElement, fromGate=!!(ae&&ae.closest&&ae.closest('.gate'));
    playing=true; ungate(); $('endg').hidden=true; $('sumg').hidden=true;
    if(fromGate) $('pp').focus({preventScroll:true});
    $('pp').setAttribute('aria-label','Pause'); $('ppi').innerHTML='<path d="M6 4.5h3v11H6zM11 4.5h3v11h-3z"/>';
    if(audioOK){ try{ if(Math.abs(audio.currentTime-t)>0.05) audio.currentTime=t; }catch(e){}
      const p=audio.play(); if(p&&p.catch) p.catch(()=>{ audioOK=false; }); }
    last=performance.now(); dirty();
  }
  function pause(){ playing=false; audio.pause(); $('pp').setAttribute('aria-label','Play'); $('ppi').innerHTML='<path d="M7 4.5v11l9-5.5z"/>'; dirty(); }
  const toggle=()=>{ if(playing) pause(); else if(wantPlay&&!audioReady) wantPlay=false; else play(); };   // a second press while it loads cancels the start
  function gotoStep(i){ i=clamp(i,0,TIM.length-1); setT(TIM[i].t0+(i?0.02:0),true); }
  function loop(now){
    raf=0;
    if(playing){
      const raw=(now-last)/1000; fpsWatch(raw);
      const dt=Math.min(0.25,raw); last=now; t+=dt*rate;
      if(audioOK&&!audio.paused&&!audio.seeking&&audio.readyState>=2){ const d=audio.currentTime-t; if(Math.abs(d)>0.3) t=audio.currentTime; else t+=d*0.2; }
      if(t>=DUR){ t=DUR; pause(); $('endg').hidden=false; }
    }
    render(t);
    if(playing) raf=requestAnimationFrame(loop);
  }

  // ---------- one frame
  let lastStep=-1, lastCap='', curZoom=20;
  function render(t){
    if(!ready) return;
    const [Wd,Hd]=W3.size(), world=W3.world;
    const c=camAt(t); c.az+=userCam.az+1.5*Math.sin(t*0.09); c.el=clamp(c.el+userCam.el,12,89.5); c.zoom*=userCam.zoom; c.tx+=userCam.tx; c.tz+=userCam.tz;
    curZoom=W3.applyCam(c);
    const ppy=Hd/(2*curZoom), isz=clamp(2.6*ppy,18,34);
    // the boss and adds
    ACTORS.forEach(id=>{
      const A=W3.actors[id], p=posAt(id,t), w=W(p), gy=world.hAt(w[0],w[1]), pose=poseAt(id,t), a=visAt(id,t), sp=A.sp;
      const yaw=A.turn?yawAt(id,t,sp.yaw||0):(sp.yaw||0), fx=Math.cos(yaw), fz=-Math.sin(yaw);
      A.root.position.set(w[0]+fx*pose.fwd+(pose.shake?Math.sin(t*61)*0.08*pose.shake:0), gy+(sp.lift||0)+pose.dy-pose.sink+(p[2]?Math.abs(Math.sin(t*7))*0.35:0), w[1]+fz*pose.fwd);
      A.root.rotation.y=yaw+pose.spin; A.lean.rotation.set(pose.roll,0,pose.lean); A.lean.scale.setScalar(pose.sc); W3.setAlpha(A.model,a); if(A.glow){ A.glow.visible=a>0.01; A.glow.material.opacity=0.6*a; }
      if(A.morph&&a>0.01){ const M=A.morph, n=M.F.length, x=((flapAt(id,t)/M.dur)%1+1)%1*n, i=Math.floor(x)%n, j=(i+1)%n, f=x-Math.floor(x);   // baked loop (wing beats)
        const P=M.pos.array, P0=M.F[i], P1=M.F[j]; for(let k=0;k<P.length;k++) P[k]=P0[k]+(P1[k]-P0[k])*f; M.pos.needsUpdate=true;
        if(M.FN&&M.nrm){ const N=M.nrm.array, N0=M.FN[i], N1=M.FN[j]; for(let k=0;k<N.length;k++) N[k]=N0[k]+(N1[k]-N0[k])*f; M.nrm.needsUpdate=true; } }
      const tk=W3.toks[id], dead=BA.find(b=>b.id===id&&b.k==='death'&&t>=b.t);
      tk.ring.position.set(w[0],gy+0.2,w[1]); tk.disc.position.set(w[0],gy+0.19,w[1]); tk.ring.material.opacity=a*(dead?Math.max(0,0.5-(t-dead.t)):0.5);
      ACTS[id]._s=W3.scr(w[0],gy+sp.h*0.6,w[1]); ACTS[id]._top=W3.scr(w[0],gy+sp.h+1.2,w[1]);
    });
    // raid tokens
    IDS.forEach(id=>{
      const p=posAt(id,t), w=W(p), y=world.hAt(w[0],w[1]), a=visAt(id,t), tk=W3.toks[id]||W3.ringFor(id,ROLE[id],0.62), T2=TOK[id];
      let h=0, hc='#fff'; for(const e of HIT){ if(e.id!==id) continue; const u=t-e.t; if(u>=0&&u<0.75){ const k=(1-u/0.75)*e.s; if(k>h){ h=k; hc=e.col; } } }
      tk.ring.position.set(w[0],y+0.2,w[1]); tk.disc.position.set(w[0],y+0.19,w[1]);
      tk.ring.material.opacity=0.75*a; tk.disc.material.opacity=0.32*a;
      if(h>0) tk.ring.material.color.set(hc).lerp(tk.col,1-Math.min(1,h)); else tk.ring.material.color.copy(tk.col);
      tk.ring.scale.setScalar(1+h*0.6);
      const bob=p[2]?Math.abs(Math.sin(t*13+id.length))*4:0;
      const s=W3.scr(w[0],y+1.1,w[1]); T2.el.style.setProperty('--s',isz.toFixed(0)+'px'); T2.el.style.transform=`translate(${s[0].toFixed(1)}px,${(s[1]-bob).toFixed(1)}px)`;
      T2.el.style.opacity=a.toFixed(3); T2.el.style.setProperty('--hit',Math.min(1,h).toFixed(3)); T2.el.style.setProperty('--hc',hc); T2._s=s;
      if(T2.stk){ const n=stackAt(id,t); if(n!==T2.n){ T2.stkB.textContent=n; T2.stk.classList.toggle('on',n>0); T2.stk.classList.toggle('hot',ST.hot!=null&&n>=ST.hot);
          if(playing&&n>T2.n&&T2.n>=0){ T2.stk.classList.remove('pop'); void T2.stk.offsetWidth; T2.stk.classList.add('pop'); } T2.n=n; } }
    });
    // floor pads (pads())
    if(W3.padPool.length){ let pi2=0; for(const P2 of PADS){ const a=env(t,P2.t0,P2.t1,P2.fi,P2.fo)*P2.a; if(a<=0.004) continue;
        for(const q of P2.list){ if(pi2>=W3.padPool.length) break; const m=W3.padPool[pi2++], w=W(q); m.visible=true; m.position.set(w[0],world.hAt(w[0],w[1])+0.08,w[1]);
          m.scale.set(P2.r*2,1,P2.r*2); m.material.color.set(P2.col); m.material.opacity=a*(0.9+0.1*Math.sin(t*2.2+q[0]*0.7+q[1]*1.3)); } }
      for(;pi2<W3.padPool.length;pi2++) if(W3.padPool[pi2].visible) W3.padPool[pi2].visible=false; }
    // darkness with a hole round one spot (dark())
    if(DK.length){ let best=null, ba=0; const fv=(v,tt)=>typeof v==='function'?v(tt):v;
      for(const d of DK){ const a=env(t,d.t0,d.t1,d.fi,d.fo)*fv(d.a,t); if(a>ba){ ba=a; best=d; } }
      if(best&&ba>0.004){ const at=fv(best.at,t), q=typeof at==='string'?posOf(at,t):at, w=W(q), s=W3.scr(w[0],world.hAt(w[0],w[1])+0.5,w[1]);
        const r=fv(best.r,t), rx=r*ppy, ry=rx*Math.max(0.3,Math.sin(c.el*Math.PI/180)), in0=(100*(1-best.soft)).toFixed(0);
        DKE.style.background=`radial-gradient(ellipse ${rx.toFixed(1)}px ${ry.toFixed(1)}px at ${s[0].toFixed(1)}px ${s[1].toFixed(1)}px, rgba(0,0,0,0) 0%, rgba(0,0,0,0) ${in0}%, rgba(3,2,9,${ba.toFixed(3)}) 100%)`;
        if(DKE.style.opacity!=='1') DKE.style.opacity=1; }
      else if(DKE.style.opacity!=='0') DKE.style.opacity=0; }
    // ground diagrams, projectiles (with their shadows), spikes, bursts, weather
    DRAWS.forEach(f=>f(t));
    W3.projs.forEach(m=>m.visible=false); let pi=0;
    for(const b of PROJ){ if(t<b.t0||t>b.t1||pi>=W3.projs.length) continue; const m=W3.projs[pi++], k=(t-b.t0)/(b.t1-b.t0);
      const f0=typeof b.from==='string'?posOf(b.from,b.t0):b.from, from=W(f0), to=W(b.to), y0=world.hAt(from[0],from[1])+(b.h0||8.5), y1=world.hAt(to[0],to[1])+1.2;
      m.visible=true; m.scale.setScalar(b.r||1.5); m.material.color.set(b.col||'#f4f8ff'); m.position.set(lerp(from[0],to[0],k), lerp(y0,y1,k)+Math.sin(Math.PI*k)*(b.arc==null?7:b.arc), lerp(from[1],to[1],k)); m.rotation.set(k*6,k*4,0);
      W3.G.c.push({p:[lerp(f0[0],b.to[0],k),lerp(f0[1],b.to[1],k)],r:lerp(0.5,(b.r||1.5)*1.05,k),col:'#000000',a:0.35,kind:0,fill:1,w:0.01}); }
    W3.uploadGround(t);
    let oi=0; W3.orbs.forEach(m=>m.visible=false);
    for(const o of ORB){ if(t<o.t0||t>o.t1+0.35||oi>=W3.orbs.length) continue; const m=W3.orbs[oi++], q=typeof o.at==='string'?posOf(o.at,t):o.at, w=W(q), r=o.r||1.6;
      const k=t<=o.t1?eout((t-o.t0)/0.3):1+((t-o.t1)/0.35)*0.5, a=t<=o.t1?1:1-(t-o.t1)/0.35;
      m.visible=true; m.scale.setScalar(r*Math.max(0.01,k)*(1+0.03*Math.sin(t*5))); m.position.set(w[0],world.hAt(w[0],w[1])+r*0.85,w[1]);
      m.material.color.set(o.col||'#5aa8ff'); m.material.opacity=(o.op||0.42)*a; }
    let si=0; W3.spikes.forEach(g=>g.visible=false);
    for(const s of SPK){ const u=t-s.t; if(u<-0.05||u>1.7||si>=W3.spikes.length) continue; const g=W3.spikes[si++], w=W(s.at);
      const k=u<0.16?eout(u/0.16)*1.18:u<0.3?lerp(1.18,1,(u-0.16)/0.14):u<1.1?1:1-eio((u-1.1)/0.6);
      g.visible=k>0.01; g.position.set(w[0],world.hAt(w[0],w[1])-0.2,w[1]); g.children.forEach(m=>{ m.scale.y=m.userData.h*Math.max(0.001,k); }); }
    let bi=0; W3.bursts.forEach(p=>p.visible=false);
    for(const b of BUR){ const u=t-b.t; if(u<0||u>1.1||bi>=W3.bursts.length) continue; const P2=W3.bursts[bi++], w=W(b.at), y=world.hAt(w[0],w[1]), arr=P2.geometry.attributes.position.array, sp=b.spread||1.6;
      P2.userData.v.forEach((v,i)=>{ arr[i*3]=w[0]+v[0]*sp*u*3; arr[i*3+1]=y+0.4+v[1]*b.up*u*4-9*u*u; arr[i*3+2]=w[1]+v[2]*sp*u*3; });
      P2.geometry.attributes.position.needsUpdate=true; P2.material.color.setHex(b.col); P2.material.opacity=1-u/1.1; P2.visible=true; }
    if(BOSS.weather){ const WXc=BOSS.weather, vz=WEATHER.reduce((m,f)=>Math.max(m,f(t)||0),0), arr=W3.wxPos, c0=W(posOf(WXc.center||ACTORS[0],t)), up=WXc.rise?-1:1;
      W3.wxSeed.forEach((s,i)=>{ const a=s[0]+t*(0.03+0.5*vz)*s[3], r=s[1]*(1-0.18*vz), h=((s[2]+t*(2.2+3*vz)*s[3]*(WXc.speed||1))%24);
        arr[i*3]=c0[0]+Math.cos(a)*r; arr[i*3+1]=(up>0?22-h:h)-2; arr[i*3+2]=c0[1]+Math.sin(a)*r; });
      W3.wxGeo.attributes.position.needsUpdate=true; W3.wxMat.opacity=(WXc.base!=null?WXc.base:0.28)+(0.9-(WXc.base!=null?WXc.base:0.28))*vz; W3.wxMat.size=(2.6+1.4*vz)*W3.pr(); }
    // labels
    const scrOf=(at,lift)=>{ if(typeof at==='string'){ if(ACTS[at]) return ACTS[at]._top; const w=W(posAt(at,t)); return W3.scr(w[0],world.hAt(w[0],w[1])+1.1,w[1]); } const w=W(at); return W3.scr(w[0],world.hAt(w[0],w[1])+0.3,w[1]); };
    LB.forEach((l,i)=>{ const a=env(t,l.t0,l.t1,0.3,0.3), el=LBE[i]; if(a<=0){ if(el.style.opacity!=='0') el.style.opacity=0; return; }
      const s=scrOf(l.at), lw=el._w||(el._w=el.offsetWidth||80);
      const px=clamp(s[0]+l.dx,lw/2+6,Wd-lw/2-6), py=clamp(s[1]+l.dy,14,Hd-14);
      el.style.opacity=a.toFixed(3); el.style.transform=`translate(${px.toFixed(1)}px,${py.toFixed(1)}px) translate(-50%,-50%)`; });
    // floating text
    let fi=0;
    for(const f of FL){ const u=t-f.t; if(u<0||u>1.35||fi>=FLE.length) continue; const el=FLE[fi++], p=(TOK[f.id]||ACTS[f.id]||{})._s||[0,0], k=u/1.35;
      if(el.textContent!==f.txt) el.textContent=f.txt; el.className='flt '+f.cls;
      el.style.opacity=(Math.min(1,u/0.08)*(1-k*k)).toFixed(3); el.style.transform=`translate(${p[0].toFixed(1)}px,${(p[1]-isz*0.7-10-46*eout(k)).toFixed(1)}px) translate(-50%,-50%) scale(${(1+0.25*(1-Math.min(1,u/0.15))).toFixed(3)})`; }
    for(;fi<FLE.length;fi++) if(FLE[fi].style.opacity!=='0') FLE[fi].style.opacity=0;
    // HUD: step, progress
    const si2=stepAt(t), st=STEPS[si2];
    if(si2!==lastStep){ lastStep=si2;
      $('sci').src=st.img; $('sci').className=st.rnd?'rnd':''; $('scn').textContent=`Step ${si2+1} of ${STEPS.length}`; $('sct').textContent=st.t; $('scs').textContent=st.sub;
      chapEls.forEach((c,i)=>{ c.li.classList.toggle('on',i===si2); c.li.classList.toggle('done',i<si2); });
      if(si2!==curStepA){ curStepA=si2; chapEls.forEach((c,i)=>{ const b=c.li.firstElementChild; if(i===si2) b.setAttribute('aria-current','step'); else b.removeAttribute('aria-current'); }); }
      const on=chapEls[si2].li, box=chaps.getBoundingClientRect(), r=on.getBoundingClientRect();
      if(chaps.scrollHeight>chaps.clientHeight&&(r.top<box.top||r.bottom>box.bottom)) chaps.scrollTop+=r.top-box.top-8;
      try{ history.replaceState(null,'',ROUTE?location.pathname+(si2?'#step-'+st.id:''):'#'+GID+'-step-'+st.id); }catch(e){} }   // boss addresses: the first step keeps the plain /raid/boss/ address
    const s0=TIM[si2].t0, s1=si2+1<TIM.length?TIM[si2+1].t0:DUR;
    chapEls[si2].li.style.setProperty('--p',(clamp((t-s0)/(s1-s0))*100).toFixed(1)+'%');
    // raid warning: the step's name flashes big as the narrator says it (not on the intro, which has its own title)
    const r0=RWT[st.id]!=null?RWT[st.id]-0.05:s0+0.12, rwa=(si2===0||(TITLE&&t<TITLE.t1)||(SLATE&&t>=SLATE.t0-0.2))?0:env(t,r0,Math.min(s1,r0+2.1),0.18,0.55);
    if(rwEl.textContent!==st.t){ rwEl.textContent=st.t; rwEl.style.setProperty('--c',st.c||'#e7d1a6'); }
    rwEl.style.opacity=rwa.toFixed(3); rwEl.style.transform=`translateX(-50%) scale(${(RM?1:1+0.07*(1-clamp((t-r0)/0.4))).toFixed(3)})`;
    segEls.forEach((b,i)=>{ const a=TIM[i].t0, e=i+1<TIM.length?TIM[i+1].t0:DUR; b.style.width=(clamp((t-a)/(e-a))*100).toFixed(1)+'%'; });
    $('knob').style.left=(t/DUR*100).toFixed(2)+'%';
    $('tm').innerHTML=`<b>${mmss(t)}</b> / ${DURL}`; $('scrub').setAttribute('aria-valuenow',Math.round(t)); $('scrub').setAttribute('aria-valuetext',`${mmss(t)}, step ${si2+1}: ${st.t}`);
    // title card
    if(TITLE){ const ti=env(t,TITLE.t0,TITLE.t1,0.4,0.6); $('title').classList.toggle('on',ti>0); $('stepchip').style.opacity=(1-ti).toFixed(2);
      $('ti1').classList.toggle('on',t>=TITLE.nameAt); $('tbio').classList.toggle('on',t>=TITLE.nameAt+0.5); $('ti0').classList.toggle('on',t>=TITLE.kickerAt); (TITLE.chips||[]).forEach((c,i)=>$('tc'+i).classList.toggle('on',t>=c[1])); }
    // fight clock, channel bar
    const ckv=clockAt(t); $('clock').classList.toggle('on',ckv!=null); if(ckv!=null) $('clockv').textContent=mmss(ckv);
    const ch=CHAN.find(c=>t>=c.t0&&t<=c.t1+0.4);
    $('chan').classList.toggle('on',!!ch);
    if(ch){ const k=lerp(ch.k0??0,ch.k1??1,clamp((t-ch.t0)/(ch.t1-ch.t0))); if($('chanl').textContent!==ch.label){ $('chanl').textContent=ch.label; $('chani').src=ch.icon; }
      $('chanb').style.width=(k*100).toFixed(1)+'%'; $('chant').textContent=(ch.secs*(1-k)).toFixed(1)+' s'; }
    // cards
    const want={}; CARD.forEach(cd=>{ if(t>=cd.t0&&t<cd.t1) want[cd.id]=cd; });
    Object.entries(cardEls).forEach(([id,C])=>{ const cd=want[id], el=C.el; el.classList.toggle('on',!!cd); if(!cd) return;
      el.classList.toggle('lo',!!cd.lo);
      if(C.def.type==='bars'&&el.dataset.hl!==(cd.hl||'')){ el.dataset.hl=cd.hl||''; el.querySelectorAll('.r').forEach(r=>r.classList.toggle('hl',r.dataset.k===cd.hl)); }
      if(C.def.type==='timeline') C.sq.forEach((q,i)=>q.classList.toggle('on',t>=((cd.marks||[])[i]??Infinity)));
      if(C.def.type==='meter'){ const v=C.def.value(t); C.fill.style.width=(clamp(v/C.def.max)*100).toFixed(1)+'%'; C.mv.textContent=C.def.label?C.def.label(t,v):Math.round(v); }
      if(C.def.type==='checklist') C.li.forEach((k,i)=>k.classList.toggle('on',t>=((cd.ticks||[])[i]??Infinity))); });
    // captions
    let cap=''; const se=TIM[si2].se; for(let i=0;i<se.length;i++){ const nx=i+1<se.length?se[i+1][0]:s1; if(t>=se[i][0]-0.1&&t<Math.min(se[i][1]+0.9,nx-0.05)){ cap=se[i][2]; break; } }
    if(cap!==lastCap){ lastCap=cap; $('capt').textContent=cap; $('cap').classList.toggle('on',!!cap); }
    // recap slate
    let sla=0;
    if(SLATE){ sla=t<SLATE.t0?0:clamp((t-SLATE.t0)/0.9); const sl=$('slate'); sl.style.opacity=sla.toFixed(3); sl.classList.toggle('on',sla>0); sl.classList.toggle('done',!$('endg').hidden);
      $('slt').classList.toggle('on',t>=(SLATE.titleAt??SLATE.t0+1)); SLATE.items.forEach((it,i)=>{ const el=$('sl'+i); el.classList.toggle('on',t>=it[2]); el.classList.toggle('ok',t>=it[2]+0.4); }); }
    if(sla<1) W3.render();
  }

  // ---------- summary view: from the intro or end card, the summary list alone, with Watch and Next boss
  let sumFrom=null;
  function closeSum(back){ if($('sumg').hidden) return; $('sumg').hidden=true; if(back){ $(sumFrom==='end'?'endg':'gate').hidden=false; const fb=$(sumFrom==='end'?'esum':'gsum'); if(fb&&!fb.hidden) fb.focus({preventScroll:true}); } else if(!started) $('gate').hidden=false; sumFrom=null; }
  if(SLATE&&SLATE.items&&SLATE.items.length){
    $('sumt').textContent=SLATE.title||'Summary';
    $('suml').innerHTML=SLATE.items.map(it=>`<li><i class="bx" aria-hidden="true"></i><span class="ic">${[].concat(it[0]).map(s=>`<img src="${s}" alt="">`).join('')}</span><b>${it[1]}</b></li>`).join('');
    const openSum=from=>{ sumFrom=from; $('gate').hidden=true; $('endg').hidden=true; $('sumg').hidden=false; $('sumg').scrollTop=0; $('swatch').focus({preventScroll:true}); };
    $('gsum').hidden=false; $('esum').hidden=false;
    $('gsum').addEventListener('click',()=>openSum('gate')); $('esum').addEventListener('click',()=>openSum('end'));
    $('swatch').addEventListener('click',()=>{ const fromEnd=sumFrom==='end'; $('sumg').hidden=true; sumFrom=null; if(fromEnd) setT(0,true); play(); });
    document.addEventListener('keydown',e=>{ if(e.key==='Escape'&&!$('sumg').hidden){ e.preventDefault(); closeSum(true); } });
  }

  // ---------- Share feedback (site builds only): the end card's text button opens a dialog; the message is posted to the site's own endpoint
  const fbd=$('fbd');
  if(fbd&&$('efbk')&&fbd.showModal){
    const fbm=$('fbm'), fbe=$('fbe'), fbgo=$('fbgo'), MAXC=fbm.maxLength>0?fbm.maxLength:1000, nf=x=>x.toLocaleString('en-US');
    const count=()=>{ $('fbn').textContent=`${nf(fbm.value.length)} / ${nf(MAXC)}`; };
    let busy=false;
    $('fbs').textContent=`Guide: ${META.name}`;
    $('efbk').hidden=false;
    $('efbk').addEventListener('click',()=>{ if(playing) pause(); fbe.textContent=''; fbe.className='fbe'; count(); fbd.showModal(); fbm.focus(); });
    $('fbx').addEventListener('click',()=>fbd.close());
    fbm.addEventListener('input',()=>{ count(); if(!busy&&!fbe.classList.contains('ok')) fbe.textContent=''; });
    fbd.addEventListener('click',e=>{ if(e.target===fbd) fbd.close(); });   // a click outside the panel closes it
    fbd.addEventListener('close',()=>{ if(!$('endg').hidden) $('efbk').focus({preventScroll:true}); });
    $('fbf').addEventListener('submit',async e=>{ e.preventDefault(); if(busy) return;
      const msg=fbm.value.trim();
      if(msg.length<2){ fbe.className='fbe'; fbe.textContent='Write a few words first.'; fbm.focus(); return; }
      busy=true; fbgo.disabled=true; fbgo.textContent='Sending…'; fbe.textContent=''; fbe.className='fbe';
      try{
        const r=await fetch(fbd.dataset.ep,{method:'POST',headers:{'content-type':'application/json'},
          body:JSON.stringify({guide:GID,page:location.pathname,device:innerWidth<=700?'phone':'desktop',message:msg,website:$('fbh').value})});
        if(r.ok){ fbm.value=''; count(); fbe.className='fbe ok'; fbe.textContent="Thanks, it's sent."; setTimeout(()=>{ if(fbd.open) fbd.close(); },4000); }
        else fbe.textContent=r.status===429?'Too many messages right now. Try again in a minute.':[404,405,501,503].includes(r.status)?"Feedback isn't switched on yet.":"That didn't send. Try again in a minute.";
      }catch(err){ fbe.textContent="That didn't send. Check your connection and try again."; }
      busy=false; fbgo.disabled=false; fbgo.textContent='Send';
    });
  }

  // ---------- controls
  $('go').addEventListener('click',play); $('again').addEventListener('click',()=>{ setT(0,true); play(); });
  $('pp').addEventListener('click',toggle);
  $('prev').addEventListener('click',()=>{ const i=stepAt(t); gotoStep(t-TIM[i].t0>2.5?i:i-1); });
  $('next').addEventListener('click',()=>gotoStep(stepAt(t)+1));
  $('cc').addEventListener('click',()=>{ cc=!cc; $('cc').setAttribute('aria-pressed',String(cc)); document.body.classList.toggle('hidecc',!cc); });
  // volume: the slider sets it (kept between visits where storage works), the button mutes; M toggles mute
  const volEl=$('vol'); let vol=1; try{ const v=parseFloat(localStorage.getItem('guide-volume')); if(v>=0&&v<=1) vol=v; }catch(e){}
  const showVol=()=>{ const off=audio.muted||vol===0; volEl.value=String(audio.muted?0:vol); volEl.style.setProperty('--v',(audio.muted?0:vol*100)+'%');
    $('mw1').style.display=off?'none':''; $('mw2').style.display=off||vol<0.5?'none':''; $('mute').setAttribute('aria-pressed',String(off)); $('mute').setAttribute('aria-label',off?'Unmute':'Mute'); };
  const setVol=(v,save)=>{ vol=clamp(v); audio.volume=vol; if(save){ try{ localStorage.setItem('guide-volume',String(vol)); }catch(e){} } showVol(); };
  volEl.addEventListener('input',()=>{ const v=+volEl.value; audio.muted=v===0; setVol(v>0?v:vol,v>0); });
  $('mute').addEventListener('click',()=>{ if(audio.muted||vol===0){ audio.muted=false; if(vol===0) vol=0.6; } else audio.muted=true; setVol(vol,false); });
  setVol(vol,false);
  // quality: HD or Lite (lower resolution, no shadows). A choice made with the button is kept between visits where storage works.
  // With no choice made, the first few seconds of playing are timed, and a slow computer (under 40 frames a second) is switched to Lite.
  let qUser=null, lite=false, fN=0, fT=0, fSkip=0, fDone=false;
  try{ const v=localStorage.getItem('guide-quality'); if(v==='lite'||v==='hd') qUser=v; }catch(e){}
  const setLite=(on,save)=>{ lite=!!on; if(W3&&W3.setQuality) W3.setQuality(lite?1:0);
    $('qualt').textContent=lite?'Lite':'HD'; $('qual').setAttribute('aria-pressed',String(lite)); $('qual').setAttribute('aria-label',lite?'Lite mode on':'Lite mode off');
    if(save){ qUser=lite?'lite':'hd'; try{ localStorage.setItem('guide-quality',qUser); }catch(e){} } dirty(); };
  function fpsWatch(raw){ if(fDone||qUser||lite) return; if(raw>0.5){ fN=0; fT=0; fSkip=0; return; }   // a hidden tab or a stall: start again
    if(fSkip<30){ fSkip++; return; } fN++; fT+=raw; if(fT<2.5) return; fDone=true; if(fN/fT<40) setLite(true,false); }
  $('qual').addEventListener('click',()=>setLite(!lite,true));
  if(qUser==='lite') setLite(true,false);
  // speed: the button switches between normal and double speed (kept between visits where storage works); the voice keeps its pitch
  try{ if(localStorage.getItem('guide-rate')==='2') rate=2; }catch(e){}
  const setRate=(r,save)=>{ rate=r; audio.defaultPlaybackRate=r; audio.playbackRate=r; try{ audio.preservesPitch=true; }catch(e){}
    $('spdt').textContent=r===2?'2×':'1×'; $('spd').setAttribute('aria-label',`Speed ${r}×`); last=performance.now();
    if(save){ try{ localStorage.setItem('guide-rate',String(r)); }catch(e){} } };
  $('spd').addEventListener('click',()=>setRate(rate===2?1:2,true));
  setRate(rate,false);
  chaps.addEventListener('click',e=>{ const b=e.target.closest('.cb'); if(!b) return; gotoStep(+b.dataset.i); if(!started) play(); });
  const scrub=$('scrub'), tip=$('tip');
  const tAtX=x=>{ const r=scrub.getBoundingClientRect(); return clamp((x-r.left)/r.width)*DUR; };
  let scrubbing=false, wasPlaying=false;
  scrub.addEventListener('pointerdown',e=>{ scrubbing=true; wasPlaying=playing; if(playing) pause(); scrub.setPointerCapture(e.pointerId); setT(tAtX(e.clientX),true); if(!started) ungate(); });
  scrub.addEventListener('pointermove',e=>{ const tt=tAtX(e.clientX), r=scrub.getBoundingClientRect(); tip.style.left=(e.clientX-r.left)+'px'; tip.textContent=`${STEPS[stepAt(tt)].t}, ${mmss(tt)}`; if(scrubbing) setT(tt,true); });
  const endScrub=()=>{ if(!scrubbing) return; scrubbing=false; if(wasPlaying) play(); };
  scrub.addEventListener('pointerup',endScrub); scrub.addEventListener('pointercancel',endScrub);
  scrub.addEventListener('keydown',e=>{ const k=e.key, J={ArrowRight:5,ArrowUp:5,ArrowLeft:-5,ArrowDown:-5,PageUp:30,PageDown:-30}[k];
    if(J!=null){ setT(t+J,true); e.preventDefault(); } else if(k==='Home'){ setT(0,true); e.preventDefault(); } else if(k==='End'){ setT(DUR-0.1,true); e.preventDefault(); } });
  document.addEventListener('keydown',e=>{
    const tg=e.target; if(!tg.closest||tg.closest('input,textarea,select,[contenteditable],dialog')||e.ctrlKey||e.metaKey||e.altKey) return;
    const ctl=tg.closest('button,a,summary'), inPlayer=!!tg.closest('.player');
    if(e.key===' '){ if(ctl) return; e.preventDefault(); toggle(); }          // a focused button or link keeps its own Space
    else if(tg===scrub) return;
    else if(e.key==='ArrowRight'||e.key==='ArrowLeft'){ if(ctl&&!inPlayer) return; e.preventDefault();
      if(e.key==='ArrowRight') gotoStep(stepAt(t)+1); else { const i=stepAt(t); gotoStep(t-TIM[i].t0>2.5?i:i-1); } }
    else if(inPlayer&&e.key==='k') toggle();                                   // letter shortcuts only while the player has focus (WCAG 2.1.4)
    else if(inPlayer&&e.key==='c') $('cc').click(); else if(inPlayer&&e.key==='m') $('mute').click();
  });
  // looking around: drag turns, right-drag or shift-drag moves, wheel zooms; the guide's camera keeps running underneath
  const canvas=$('gl'), camreset=$('camreset'); let drag=null;
  const camChanged=()=>{ camreset.classList.toggle('on',Math.abs(userCam.az)>1||Math.abs(userCam.el)>1||Math.abs(userCam.zoom-1)>0.02||Math.hypot(userCam.tx,userCam.tz)>0.5); dirty(); };
  canvas.addEventListener('contextmenu',e=>e.preventDefault());
  canvas.addEventListener('pointerdown',e=>{ drag={x:e.clientX,y:e.clientY,az:userCam.az,el:userCam.el,tx:userCam.tx,tz:userCam.tz,moved:false,id:e.pointerId,touch:e.pointerType==='touch',pan:e.button===2||e.shiftKey}; });
  window.addEventListener('pointermove',e=>{ if(!drag||e.pointerId!==drag.id) return; const dx=e.clientX-drag.x, dy=e.clientY-drag.y;
    if(!drag.moved){ if(Math.hypot(dx,dy)<5) return; if(drag.touch&&Math.abs(dy)>Math.abs(dx)){ drag=null; return; } drag.moved=true; stageEl.classList.add('drag'); try{ canvas.setPointerCapture(drag.id); }catch(_){} }
    if(drag.pan){ const c=camAt(t), az=(c.az+userCam.az)*Math.PI/180, k=2*curZoom/W3.size()[1]; userCam.tx=drag.tx-(Math.cos(az)*dx+Math.sin(az)*dy)*k; userCam.tz=drag.tz-(-Math.sin(az)*dx+Math.cos(az)*dy)*k; }
    else { userCam.az=drag.az-dx*0.35; if(!drag.touch) userCam.el=clamp(drag.el+dy*0.25,-50,50); }
    camChanged(); });
  const up=e=>{ if(!drag||e.pointerId!==drag.id) return; const d=drag; drag=null; stageEl.classList.remove('drag'); if(!d.moved&&e.type==='pointerup'&&started) toggle(); };
  window.addEventListener('pointerup',up); window.addEventListener('pointercancel',up);
  stageEl.addEventListener('wheel',e=>{ if(!started) return; e.preventDefault(); userCam.zoom=clamp(userCam.zoom*Math.exp(e.deltaY*0.0012),0.35,2.5); camChanged(); },{passive:false});
  camreset.addEventListener('click',e=>{ e.stopPropagation(); userCam={az:0,el:0,zoom:1,tx:0,tz:0}; camChanged(); });

  new ResizeObserver(()=>{ W3.resize(); LBE.forEach(l=>l._w=0); dirty(); }).observe(stageEl); W3.resize();
  W3.onTex(dirty);
  const m=/(?:^#|-)step-(\w+)$/.exec(location.hash||''); if(m&&SIX[m[1]]!=null) t=TIM[SIX[m[1]]].t0+(SIX[m[1]]?0.02:0);
  W3.load().then(()=>{ ready=true; stageEl.classList.add('ready'); window.LOADPROG('room',LP.room[1],LP.room[1]); allReady(); dirty(); })
    .catch(err=>{ $('loadt').textContent='The room did not load. Reload to try again.'; console.error(err); });
  // spell tooltips, desktop only: hover an ability icon (Steps list, cast bar, summary) to see the spell as the game words it,
  // with the guide's numbers; the arrow line is the guide's advice. Esc or moving away closes it; the pointer can rest on it.
  if(window.matchMedia&&matchMedia('(hover:hover) and (pointer:fine)').matches&&TIPS&&Object.keys(TIPS).length){
    const SEL='#chaps .cb img, #chani, #suml .ic img';
    const te=x=>String(x).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])), tb=x=>te(x).replace(/\n/g,'<br>');
    const AR='<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M1 5h7M5 1.5 8.5 5 5 8.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>';
    let tipEl=null, tipImg=null, tipT=0;
    const hideTip=()=>{ clearTimeout(tipT); if(tipEl){ tipEl.remove(); tipEl=null; } if(tipImg){ tipImg.classList.remove('hovtip'); tipImg=null; } };
    const showTip=img=>{
      const s=TIPS[img.getAttribute('src')]; if(!s) return; hideTip();
      const el=document.createElement('div'); el.className='stip'; el.id='stip'; el.setAttribute('role','tooltip');
      el.innerHTML=`<div class="tt-bx"><p class="tt-nm">${te(s.n)}</p>${(s.rows||[]).map(r=>`<div class="tt-rw"><span>${te(r[0])}</span><span>${te(r[1]||'')}</span></div>`).join('')}${s.d?`<p class="tt-ds">${tb(s.d)}</p>`:''}${s.g?`<p class="tt-gd">${AR}<span>${te(s.g)}</span></p>`:''}</div>`
        +(s.au||[]).map(a=>`<div class="tt-bx"><p class="tt-lb">${te(a.lb||'Debuff')}</p><p class="tt-nm">${te(a.n)}${a.ty?`<i>${te(a.ty)}</i>`:''}</p>${a.d?`<p class="tt-au">${tb(a.d)}</p>`:''}${a.rm?`<p class="tt-rm">${te(a.rm)}</p>`:''}</div>`).join('');
      el.addEventListener('mouseenter',()=>clearTimeout(tipT)); el.addEventListener('mouseleave',()=>{ tipT=setTimeout(hideTip,120); });
      document.body.appendChild(el); tipEl=el; tipImg=img; img.classList.add('hovtip');
      const r=img.getBoundingClientRect(), w=el.offsetWidth, h=el.offsetHeight, gap=12;
      let x=r.right+gap+w>innerWidth-8?r.left-gap-w:r.right+gap, y=Math.min(innerHeight-h-8,Math.max(8,r.top-6));
      if(img.id==='chani'){ x=Math.max(8,Math.min(innerWidth-w-8,r.left-4)); y=r.bottom+gap; }   // under the cast bar, so the bar stays readable
      el.style.left=Math.max(8,x)+'px'; el.style.top=y+'px';
    };
    document.addEventListener('mouseover',e=>{ const img=e.target.closest&&e.target.closest(SEL);
      if(img){ clearTimeout(tipT); if(img!==tipImg) showTip(img); } });
    document.addEventListener('mouseout',e=>{ const img=e.target.closest&&e.target.closest(SEL);
      if(img&&img===tipImg&&!(e.relatedTarget&&tipEl&&tipEl.contains(e.relatedTarget))) tipT=setTimeout(hideTip,120); });
    document.addEventListener('keydown',e=>{ if(e.key==='Escape'&&tipEl) hideTip(); });
    window.addEventListener('scroll',hideTip,true); window.addEventListener('blur',hideTip); document.addEventListener('pointerdown',e=>{ if(!(tipEl&&tipEl.contains(e.target))) hideTip(); },true);
  }
  // test hooks: show any moment without the clock running
  window.__cw={guide:GID, guides:GUIDES.map(g=>g.id), seek:x=>{ t=x; render(t); }, get t(){ return t; }, get at(){ return audio.currentTime; }, get aok(){ return audioOK; }, get rate(){ return rate; }, speed:r=>setRate(r,false), get lite(){ return lite; }, get pr(){ return W3?W3.pr():0; }, setLite:on=>setLite(on,false), steps:TIM.map(s=>[s.id,s.t0]), dur:DUR, P, S, get ready(){ return ready; }, origin:ORIGIN, peek:c=>{ W3.applyCam(c); W3.render(); }};
})();

/* =====================================================================
   Map view (collection json "map"; the page with #map). The whole raid as one
   low-texture model, roofs cut away, with each boss's portrait pinned where it
   is fought. Drag to turn, scroll or pinch to zoom, right-drag or two fingers
   to pan; a pin opens that boss's guide.
   ===================================================================== */
(function mapView(){
  if(typeof MAPMODE==='undefined'||!MAPMODE) return;
  const ec=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const MAPSVG='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6.2 8.6 4l6.8 2.4L21 4.2v13.6L15.4 20l-6.8-2.4L3 19.8z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M8.6 4v13.6M15.4 6.4V20" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>';
  const go=gid=>{ if(ROUTE){ goURL(ROUTE+gid+'/'); return; } try{ history.replaceState(null,'','#'+gid); }catch(e){ location.hash=gid; } location.reload(); };
  document.body.classList.add('mapmode');
  document.title=(MAP.title||'Raid')+' map | '+document.title.replace(/^[^|:]*[|:]\s*/,'');

  // ---------- header and boss switcher (Map pressed)
  const LOCKSVG='<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4.5 7V5a3.5 3.5 0 0 1 7 0v2" fill="none" stroke="currentColor" stroke-width="1.6"/><rect x="2.5" y="7" width="11" height="7.5" rx="1" fill="currentColor"/></svg>';
  $('hface').replaceWith(Object.assign(document.createElement('span'),{className:'face mapface',innerHTML:MAPSVG}));
  $('hname').textContent=(MAP.title||'Raid')+' map';
  $('hsub').textContent='Pick a boss to open its guide'; $('hsub').classList.remove('bio');
  const nav=$('gsw'); nav.hidden=false;
  const tiles=ROSTER.length?ROSTER.map(r=>GUIDES.find(g=>g.id===r.id)||{id:r.id,soon:true,meta:r}):GUIDES;
  nav.innerHTML=(ROUTE?`<a class="mapt" href="${ROUTE}#map" data-g="map" aria-current="page"><span class="mi">${MAPSVG}</span><span><b>Map</b><small>The whole raid</small></span></a>`
      :`<button type="button" class="mapt" data-g="map" aria-pressed="true"><span class="mi">${MAPSVG}</span><span><b>Map</b><small>The whole raid</small></span></button>`)+tiles.map(g=>g.soon
    ?`<button type="button" class="soon" disabled aria-disabled="true" title="${ec(g.meta.name)}: coming soon"><span class="fc"><img src="${g.meta.face}" alt="">${LOCKSVG}</span><span><b>${ec(g.meta.tab||g.meta.name)}</b><small>Coming soon</small></span></button>`
    :ROUTE   // site builds: real links to /raid/boss/
      ?`<a href="${ROUTE}${g.id}/" data-g="${g.id}"><img src="${g.meta.face}" alt=""><span><b>${ec(g.meta.tab||g.meta.name)}</b><small>${ec(g.meta.order||'')}</small></span></a>`
      :`<button type="button" data-g="${g.id}" aria-pressed="false"><img src="${g.meta.face}" alt=""><span><b>${ec(g.meta.tab||g.meta.name)}</b><small>${ec(g.meta.order||'')}</small></span></button>`).join('');
  nav.addEventListener('wheel',e=>{ if(nav.scrollWidth>nav.clientWidth&&Math.abs(e.deltaY)>Math.abs(e.deltaX)){ nav.scrollLeft+=e.deltaY; e.preventDefault(); } },{passive:false});
  nav.addEventListener('click',e=>{ const b=e.target.closest('[data-g]'); if(!b) return;
    if(b.tagName==='A'){ if(b.dataset.g==='map'&&!(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)) e.preventDefault(); return; }   // links: the browser opens them
    if(b.dataset.g!=='map') go(b.dataset.g); });
  window.addEventListener('hashchange',()=>{ if(/^#map\b/.test(location.hash)) return; if(ROUTE){ const g=hashGid(); if(g){ goURL(ROUTE+g+'/'); return; } } location.reload(); });

  // ---------- side panel: the bosses, in raid order
  const PINS=(MAP.pins||[]).map(p=>{ const g=GUIDES.find(g=>g.id===p.id); return g?{...p, meta:g.meta}:null; }).filter(Boolean);
  const RT=MAP.route||null;
  const order=RT&&RT.order?RT.order:tiles.filter(t=>!t.soon).map(t=>t.id);
  PINS.sort((a,b)=>order.indexOf(a.id)-order.indexOf(b.id));
  const side=document.querySelector('.side');
  const touch=matchMedia('(pointer:coarse)').matches;
  side.querySelector('.hd').innerHTML='<b>Bosses</b><span>'+(RT?'In the order most fast clears kill them. The yellow light walks their route. ':'')+'Pick one on the map or in the list. '+(touch?'Drag to turn the map, pinch to zoom, two fingers to pan.':'Drag to turn the map, scroll to zoom, right-drag to pan.')+'</span>';
  const list=$('chaps'); list.classList.add('maplist');
  list.innerHTML=PINS.map((p,i)=>`<li><button type="button" class="cb" data-g="${p.id}" data-i="${i}"><span class="n">${i+1}</span><img src="${p.meta.face}" alt=""><span><b>${ec(p.meta.name)}</b><small>${ec(p.note||p.meta.order||'')}</small></span><span class="ts">Open</span></button></li>`).join('');
  list.addEventListener('click',e=>{ const b=e.target.closest('[data-g]'); if(b) go(b.dataset.g); });
  if($('foot')) $('foot').textContent='';

  // ---------- renderer
  const stageEl=$('stage'), canvas=$('gl'), ov=$('ov'), loadT=$('loadt'), loadB=$('loadb'), rb=$('camreset');
  stageEl.classList.remove('gated'); loadT.textContent='Loading the map';
  if(!window.THREE){ loadT.textContent='The 3D library did not load. Check your connection and reload.'; return; }
  let R=null; try{ R=new THREE.WebGLRenderer({canvas, antialias:true, alpha:true}); }catch(e){}
  if(!R||!R.getContext()){ $('load').innerHTML='<span>This 3D view needs WebGL, which this browser has turned off.</span>'; return; }
  R.setPixelRatio(Math.min(devicePixelRatio||1,2)); R.outputEncoding=THREE.sRGBEncoding; R.setClearColor(0x000000,0);
  const scene=new THREE.Scene(), cam=new THREE.PerspectiveCamera(34,1,2,6000);
  const dec=(s,T)=>{ const b=atob(s), u=new Uint8Array(b.length); for(let i=0;i<b.length;i++) u[i]=b.charCodeAt(i); return new T(u.buffer); };
  const loader=new THREE.TextureLoader(), texC={}; let dirty=true;
  const tex=u=>texC[u]||(texC[u]=loader.load(u,()=>{ dirty=true; },undefined,()=>{}));
  const DIR=MAP.file.slice(0,MAP.file.lastIndexOf('/')+1);
  let Wd=1, Hd=1, C0=null;
  function resize(){ const r=stageEl.getBoundingClientRect(); Wd=Math.max(1,r.width); Hd=Math.max(1,r.height); R.setSize(Wd,Hd,false); cam.aspect=Wd/Hd; cam.updateProjectionMatrix(); dirty=true; }
  window.addEventListener('resize',resize); resize();

  // the camera orbits a target point: azimuth (0 = from the south), elevation, distance
  const V0=MAP.view||{};
  const view={az:V0.az??25, el:V0.el??58, d:V0.d??1250, tx:V0.tx??0, ty:V0.ty??0, tz:V0.tz??0};
  // fit the whole raid on narrow screens: the view was framed for a stage about 1.35 wide per 1 tall
  const fit=()=>Math.max(1,(V0.aspect||1.35)/Math.max(.3,cam.aspect));
  if(cam.aspect<1){ view.el=Math.max(view.el,74); view.d*=V0.pad||1; }   // portrait phones: look more from above so the raid fills the height; pad leaves room for edge pins
  view.d*=fit();
  const home={...view};
  function place(){ const az=view.az*Math.PI/180, el=view.el*Math.PI/180;
    cam.position.set(view.tx+Math.sin(az)*Math.cos(el)*view.d, view.ty+Math.sin(el)*view.d, view.tz+Math.cos(az)*Math.cos(el)*view.d);
    cam.lookAt(view.tx,view.ty,view.tz); cam.updateMatrixWorld(); dirty=true; }
  place();

  // ---------- pins: a pulsing portrait over the boss's floor spot, a short stalk, a ring on the floor
  const pinEls=[], rings=[];
  const toScene=p=>[p.at[0]-C0.east, p.at[2]-C0.up, -(p.at[1]-C0.north)];
  function addPins(){
    PINS.forEach((p,i)=>{
      const el=document.createElement('button'); el.type='button'; el.className='pin'; el.dataset.g=p.id;
      el.setAttribute('aria-label',`${RT?(i+1)+' ':''}${p.meta.tab||p.meta.name}${p.tag?` (${p.tag})`:''}: open guide`);   // starts with the text the pin shows
      el.innerHTML=`<span class="pf"><i class="pulse"></i><img src="${p.meta.face}" alt="">${RT?`<b class="no">${i+1}</b>`:''}</span> <span class="pn">${ec(p.meta.tab||p.meta.name)}${p.tag?` <i class="pt">(${ec(p.tag)})</i>`:''}</span><i class="stalk"></i>`;
      el.addEventListener('click',()=>go(p.id));
      el.addEventListener('pointerenter',()=>{ hover=i; dirty=true; }); el.addEventListener('pointerleave',()=>{ hover=-1; dirty=true; });
      ov.appendChild(el); pinEls.push({el, pos:toScene(p)});
      const q=toScene(p), g=new THREE.Mesh(new THREE.RingGeometry(9,12.5,48), new THREE.MeshBasicMaterial({color:0xe0c28a, transparent:true, opacity:.85, depthTest:false, side:THREE.DoubleSide}));
      g.rotation.x=-Math.PI/2; g.position.set(q[0],q[1]+0.6,q[2]); g.renderOrder=5; scene.add(g); rings.push(g);
    });
    list.querySelectorAll('[data-g]').forEach((b,i)=>{ b.addEventListener('pointerenter',()=>{ hover=i; dirty=true; }); b.addEventListener('pointerleave',()=>{ hover=-1; dirty=true; }); });
  }
  let hover=-1;
  const PV=new THREE.Vector3();

  // ---------- the route most fast clears walk: a faint ghost line, with a pulsing yellow light travelling along it
  let glow=null, trail=[], legs=[], routeLen=0, glowOn=!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches);
  function addRoute(){
    const P=RT.pts.map(p=>({v:new THREE.Vector3(p[0]-C0.east, p[2]-C0.up, -(p[1]-C0.north)), hop:!!p[3]}));
    const box=new THREE.Box3(); P.forEach(p=>box.expandByPoint(p.v)); const span=box.getSize(new THREE.Vector3()).length();
    const r=RT.r||Math.max(1.6, span/900);
    const ghost=new THREE.MeshBasicMaterial({color:0xfff0c2, transparent:true, opacity:.5, depthWrite:false});
    const ghostX=new THREE.MeshBasicMaterial({color:0xfff0c2, transparent:true, opacity:.14, depthWrite:false, depthTest:false});   // the parts behind walls and ground, fainter
    const dash=new THREE.LineDashedMaterial({color:0xfff0c2, transparent:true, opacity:.55, dashSize:r*5, gapSize:r*4, depthTest:false});
    let run=[P[0].v];
    const flush=()=>{ if(run.length<2) return; const c=new THREE.CatmullRomCurve3(run,false,'centripetal',.5);
      const g=new THREE.TubeGeometry(c, Math.min(4000,run.length*6), r, 5, false);
      const m1=new THREE.Mesh(g,ghost), m2=new THREE.Mesh(g,ghostX); m1.renderOrder=6; m2.renderOrder=7; scene.add(m1,m2);
      legs.push({c, len:c.getLength(), hop:false}); };
    for(let i=1;i<P.length;i++){
      if(P[i].hop){ flush(); const a=P[i-1].v, b=P[i].v; const lg=new THREE.BufferGeometry().setFromPoints([a,b]); const ln=new THREE.Line(lg,dash); ln.computeLineDistances(); ln.renderOrder=7; scene.add(ln);
        legs.push({c:new THREE.LineCurve3(a,b), len:a.distanceTo(b), hop:true}); run=[b]; }
      else run.push(P[i].v);
    }
    flush();
    routeLen=legs.reduce((t,l)=>t+(l.hop?l.len*.25:l.len),0);
    const cv=document.createElement('canvas'); cv.width=cv.height=64; const g2=cv.getContext('2d'), gr=g2.createRadialGradient(32,32,0,32,32,32);
    gr.addColorStop(0,'rgba(255,252,220,1)'); gr.addColorStop(.25,'rgba(255,214,74,.95)'); gr.addColorStop(.6,'rgba(255,190,40,.35)'); gr.addColorStop(1,'rgba(255,170,0,0)');
    g2.fillStyle=gr; g2.fillRect(0,0,64,64); const tx=new THREE.CanvasTexture(cv);
    const mk=o=>{ const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:tx, transparent:true, opacity:o, depthTest:false, depthWrite:false, blending:THREE.AdditiveBlending})); sp.renderOrder=10; scene.add(sp); return sp; };
    glow=mk(1); for(let k=0;k<7;k++) trail.push(mk(.5*(1-k/7)));
    const mv=document.createElement('button'); mv.type='button'; mv.className='camreset mvbtn on';
    const setMv=on=>{ glowOn=on; mv.textContent=on?'Stop route light':'Show route light'; [glow,...trail].forEach(sp=>{ sp.visible=on; }); dirty=true; };
    mv.addEventListener('click',()=>setMv(!glowOn)); rb.parentNode.appendChild(mv); setMv(glowOn);
  }
  const RV=new THREE.Vector3(), RS=new THREE.Vector3();
  function routeAt(u){ let d=((u%1)+1)%1*routeLen;
    for(const l of legs){ const w=l.hop?l.len*.25:l.len; if(d<=w){ return l.c.getPointAt(Math.min(1,d/w), RV); } d-=w; }
    return legs[legs.length-1].c.getPointAt(1,RV); }
  function moveGlow(t){ if(!glow||!glowOn) return;
    const loop=RT.loop||5, u=t/loop, base=view.d*.032;      // one pass along the whole route every 5 s
    glow.position.copy(routeAt(u)); const s=base*(1+.35*Math.sin(t*6.5)); glow.scale.set(s,s,1);
    trail.forEach((sp,k)=>{ sp.position.copy(routeAt(u-(k+1)*.004)); const q=base*.5*(1-k/9); sp.scale.set(q,q,1); }); }
  // names that would sit on top of a nearer pin's name are hidden (the portrait stays); the pin under the pointer always shows its name
  const placed=[];
  function placePins(){
    const t=performance.now()/1000, small=Wd<700, fh=small?30:42, st=small?10:16;
    placed.length=0;
    const at=pinEls.map((p,i)=>{ PV.set(p.pos[0],p.pos[1]+1,p.pos[2]).project(cam); return {i, x:(PV.x+1)/2*Wd, y:(1-PV.y)/2*Hd, z:PV.z, vis:PV.z<1&&Math.abs(PV.x)<1.2&&Math.abs(PV.y)<1.2}; });
    at.slice().sort((a,b)=>(a.i===hover?-1:b.i===hover?1:a.z-b.z)).forEach(a=>{
      const p=pinEls[a.i]; p.el.style.display=a.vis?'':'none'; if(!a.vis) return;
      p.el.style.transform=`translate(${a.x.toFixed(1)}px,${a.y.toFixed(1)}px)`;
      p.el.style.zIndex=String(a.i===hover?2000:1000-Math.round(a.z*900));
      const lw=(p.lw||(p.lw=p.el.querySelector('.pn').offsetWidth||90)), ly=a.y-st-18, box=[a.x-lw/2,ly,a.x+lw/2,ly+18];
      const face=[a.x-fh/2,ly-fh,a.x+fh/2,ly];
      const hit=placed.some(b=>box[0]<b[2]&&box[2]>b[0]&&box[1]<b[3]&&box[3]>b[1]);
      p.el.classList.toggle('nolab',hit&&a.i!==hover); if(!hit||a.i===hover) placed.push(box); placed.push(face);
      p.el.classList.toggle('on',hover===a.i);
    });
    pinEls.forEach((p,i)=>{ const s=hover===i?1.5+0.18*Math.sin(t*3):1; rings[i].scale.set(s,s,s); rings[i].material.opacity=hover===i?1:0.75; });   // the ping only pulses under the pointer
    if(rb) rb.classList.toggle('on',Math.abs(view.az-home.az)>1||Math.abs(view.el-home.el)>1||Math.abs(view.d/home.d-1)>0.03||Math.hypot(view.tx-home.tx,view.tz-home.tz)>8);
  }

  // ---------- load the model
  fetch(MAP.file).then(r=>{ if(!r.ok) throw new Error(r.status); return r.json(); }).then(js=>{
    loadB.style.width='60%';
    C0=js.centre; const q=js.q;
    const mats={}, top=[], under=[];
    js.chunks.forEach(ch=>{ const layer=ch.layer==='under'?under:top;
      const p=dec(ch.p,Int16Array), P=new Float32Array(p.length);
      for(let i=0;i<p.length;i++){ const k=i%3; P[i]=p[i]*q[k]+q[3+k]; }
      const u=dec(ch.u,Int16Array), U=new Float32Array(u.length); for(let i=0;i<u.length;i++) U[i]=u[i]*ch.us;
      const c=dec(ch.c,Uint8Array), Cc=new Float32Array(c.length); for(let i=0;i<c.length;i++) Cc[i]=c[i]/255;
      const A={position:new THREE.BufferAttribute(P,3), uv:new THREE.BufferAttribute(U,2), color:new THREE.BufferAttribute(Cc,3)};
      ch.m.forEach(m=>{
        const geo=new THREE.BufferGeometry(); for(const k in A) geo.setAttribute(k,A[k]);
        geo.setIndex(new THREE.BufferAttribute(dec(m.i,Uint16Array),1));
        const key=(ch.layer||'top')+m.t;
        if(!mats[key]){ const t=tex(DIR+m.t); t.flipY=false; t.encoding=THREE.sRGBEncoding; t.wrapS=t.wrapT=THREE.RepeatWrapping;
          mats[key]=new THREE.MeshBasicMaterial({map:t, vertexColors:true, side:THREE.FrontSide}); }
        const mesh=new THREE.Mesh(geo,mats[key]); scene.add(mesh); layer.push(mesh);
      });
    });
    // terrain maps (Hyjal): a height grid draped with the stitched minimap, holes left open, lit so slopes read
    if(js.terrain){ const t=js.terrain, nr=t.nr, nc=t.nc, hq=dec(t.h,Int16Array), hb=dec(t.hole,Uint8Array);
      const P=new Float32Array(nr*nc*3), U=new Float32Array(nr*nc*2);
      for(let i=0;i<nr;i++) for(let j=0;j<nc;j++){ const k=i*nc+j; P[k*3]=t.x0+j*t.s; P[k*3+1]=hq[k]*t.hq[0]+t.hq[1]; P[k*3+2]=t.z0+i*t.s; U[k*2]=j/(nc-1); U[k*2+1]=i/(nr-1); }
      const I=[]; for(let i=0;i<nr-1;i++) for(let j=0;j<nc-1;j++){ const q=i*(nc-1)+j; if(hb[q>>3]&(128>>(q&7))) continue; const a=i*nc+j, b=a+1, c=a+nc, d=c+1; I.push(a,c,b, b,c,d); }
      const geo=new THREE.BufferGeometry(); geo.setAttribute('position',new THREE.BufferAttribute(P,3)); geo.setAttribute('uv',new THREE.BufferAttribute(U,2));
      geo.setIndex(I); geo.computeVertexNormals();
      const gt=tex(DIR+t.tex); gt.flipY=false; gt.encoding=THREE.sRGBEncoding; gt.anisotropy=Math.min(8,R.capabilities.getMaxAnisotropy());
      const tm=new THREE.Mesh(geo,new THREE.MeshLambertMaterial({map:gt})); scene.add(tm); top.push(tm);
      scene.add(new THREE.AmbientLight(0xffffff,.72)); const sun=new THREE.DirectionalLight(0xffffff,.42); sun.position.set(-.5,1,-.35); scene.add(sun);
    }
    // underground rooms (Hyjal's Undergrove and the Rootspire's lower floors): always drawn, hidden by the ground until this is on
    if(under.length){ const ub=document.createElement('button'); ub.type='button'; ub.className='camreset ugbtn on'; ub.setAttribute('aria-pressed','false'); ub.textContent='Show underground';
      const mm=[...new Set(top.map(m=>m.material))];
      ub.addEventListener('click',()=>{ const on=ub.getAttribute('aria-pressed')!=='true'; ub.setAttribute('aria-pressed',String(on)); ub.textContent=on?'Hide underground':'Show underground';
        mm.forEach(mt=>{ mt.transparent=on; mt.opacity=on?(mt.isMeshLambertMaterial?.16:.22):1; mt.depthWrite=!on; mt.needsUpdate=true; });
        top.forEach(m=>{ m.renderOrder=on?2:0; }); dirty=true; });
      rb.parentNode.appendChild(ub); }
    addPins();
    if(RT) addRoute();
    $('load').style.display='none'; stageEl.classList.add('ready','loaded');
    dirty=true;
  }).catch(()=>{ loadT.textContent='The map did not load. Check your connection and reload.'; });

  // ---------- drag to turn, right-drag / two fingers to pan, wheel / pinch to zoom
  const ptrs=new Map(); let mode=null, last=null, pinch0=0;
  const clampV=()=>{ view.el=Math.max(12,Math.min(89,view.el)); view.d=Math.max(160,Math.min(Math.max(2600,home.d*1.4),view.d)); };
  function pan(dx,dy){ const az=view.az*Math.PI/180, k=view.d/Hd*0.62;
    view.tx+=(-Math.cos(az)*dx - Math.sin(az)*dy)*k; view.tz+=(Math.sin(az)*dx - Math.cos(az)*dy)*k; }
  stageEl.addEventListener('contextmenu',e=>e.preventDefault());
  stageEl.addEventListener('pointerdown',e=>{ if(e.target.closest('.pin,.camreset')) return; stageEl.setPointerCapture(e.pointerId); ptrs.set(e.pointerId,[e.clientX,e.clientY]);
    mode=ptrs.size>1?'two':(e.button===2||e.shiftKey?'pan':'turn'); last=[e.clientX,e.clientY];
    if(ptrs.size===2){ const [a,b]=[...ptrs.values()]; pinch0=Math.hypot(a[0]-b[0],a[1]-b[1]); last=[(a[0]+b[0])/2,(a[1]+b[1])/2]; } stageEl.classList.add('dragging'); });
  stageEl.addEventListener('pointermove',e=>{ if(!ptrs.has(e.pointerId)) return; ptrs.set(e.pointerId,[e.clientX,e.clientY]);
    if(mode==='two'&&ptrs.size===2){ const [a,b]=[...ptrs.values()], m=[(a[0]+b[0])/2,(a[1]+b[1])/2], d=Math.hypot(a[0]-b[0],a[1]-b[1]);
      pan(m[0]-last[0],m[1]-last[1]); if(pinch0>0){ view.d*=pinch0/Math.max(20,d); pinch0=d; } last=m; }
    else if(mode==='pan'){ pan(e.clientX-last[0],e.clientY-last[1]); last=[e.clientX,e.clientY]; }
    else if(mode==='turn'){ view.az-=(e.clientX-last[0])*0.3; view.el+=(e.clientY-last[1])*0.25; last=[e.clientX,e.clientY]; }
    clampV(); place(); });
  const up=e=>{ ptrs.delete(e.pointerId); if(!ptrs.size){ mode=null; stageEl.classList.remove('dragging'); } else if(ptrs.size===1){ mode='turn'; last=[...ptrs.values()][0]; } };
  stageEl.addEventListener('pointerup',up); stageEl.addEventListener('pointercancel',up);
  stageEl.addEventListener('wheel',e=>{ e.preventDefault(); view.d*=Math.exp(e.deltaY*0.0012); clampV(); place(); },{passive:false});
  if(rb){ rb.hidden=false; rb.addEventListener('click',()=>{ Object.assign(view,home); place(); }); }
  stageEl.addEventListener('keydown',e=>{ const k=e.key; if(k==='ArrowLeft') view.az+=6; else if(k==='ArrowRight') view.az-=6; else if(k==='ArrowUp') view.el+=4; else if(k==='ArrowDown') view.el-=4; else if(k==='+'||k==='=') view.d*=0.85; else if(k==='-') view.d/=0.85; else return; e.preventDefault(); clampV(); place(); });
  stageEl.tabIndex=0; stageEl.setAttribute('role','group'); stageEl.setAttribute('aria-label','Map of the raid. Arrow keys turn it, plus and minus zoom.'); ov.removeAttribute('aria-hidden');   // the pins live on this layer

  window.__map={ready:()=>!!C0, view, place, pins:()=>pinEls.length, glowAt:t=>{ moveGlow(t); R.render(scene,cam); }};
  // draw when something moved, else about 20 times a second for the pulsing floor rings (saves battery on phones)
  let lastR=0;
  (function frame(now){ if(C0&&(dirty||(glow&&glowOn)||now-lastR>50)){ placePins(); moveGlow(now/1000); R.render(scene,cam); dirty=false; lastR=now; } requestAnimationFrame(frame); })(0);
})();

}
