import re, json, os, sys, shutil

def patch_html(html, gid=None):
    """Patch a single guide HTML to support bilingual audio+captions."""
    orig = html

    # 1) Make the make() destructure mutable and capture guide ref
    html = html.replace(
        "const {TIM,DUR,BOSS,choreo,TIPS}=GUIDES.find(g=>g.id===GID).make();",
        """const ACTIVE_GUIDE=GUIDES.find(g=>g.id===GID);
let _pack=ACTIVE_GUIDE.make();
let {TIM,DUR,BOSS,choreo,TIPS}=_pack;"""
    )

    # 2) Make TIM/SIX rebuildable
    html = html.replace(
        "const SIX={}; TIM.forEach((s,i)=>SIX[s.id]=i);",
        "let SIX={}; function buildSIX(){ SIX={}; TIM.forEach((s,i)=>SIX[s.id]=i); } buildSIX();"
    )

    # 3) Make event state resettable (const -> let for mutable containers)
    replacements = [
        ("const TR={};", "let TR={};"),
        ("const RIDE=[], ALT={};", "let RIDE=[], ALT={};"),
        ("const VIS={};            // id -> [[t,alpha],...]   (raid tokens and actors)", "let VIS={};            // id -> [[t,alpha],...]   (raid tokens and actors)"),
        ("const FACE={};           // actor id -> [[t,target]]  target: token/actor id or [e,s]", "let FACE={};           // actor id -> [[t,target]]  target: token/actor id or [e,s]"),
        ("const BA=[];             // actor animations {id,k,t,d}", "let BA=[];             // actor animations {id,k,t,d}"),
        ("const FL=[];             // floating text {t,id,txt,cls}", "let FL=[];             // floating text {t,id,txt,cls}"),
        ("const HIT=[];            // ring flashes {t,id,col,s}", "let HIT=[];            // ring flashes {t,id,col,s}"),
        ("const STK={};            // id -> [[t,n]]  stack counter badge", "let STK={};            // id -> [[t,n]]  stack counter badge"),
        ("const SPK=[];            // ground spikes {t,id|at}", "let SPK=[];            // ground spikes {t,id|at}"),
        ("const PROJ=[];           // projectiles {t0,t1,from,to,r,col}", "let PROJ=[];           // projectiles {t0,t1,from,to,r,col}"),
        ("const BUR=[];            // particle bursts {t,at,col,up,spread}", "let BUR=[];            // particle bursts {t,at,col,up,spread}"),
        ("const SHK=[];            // camera shakes {t,a,d}", "let SHK=[];            // camera shakes {t,a,d}"),
        ("const ORB=[];            // see-through spheres round a token or point {t0,t1,at,r,col,op}: bubbles, shields, cocoons", "let ORB=[];            // see-through spheres round a token or point {t0,t1,at,r,col,op}: bubbles, shields, cocoons"),
        ("const LB=[];             // labels {t0,t1,txt,at,dx,dy,col}", "let LB=[];             // labels {t0,t1,txt,at,dx,dy,col}"),
        ("const CAMK=[];           // camera keys {t,d,az,el,zoom,tx,tz}", "let CAMK=[];           // camera keys {t,d,az,el,zoom,tx,tz}"),
        ("const CK={};             // fight clock keys per step id", "let CK={};             // fight clock keys per step id"),
        ("const RWT={}; function rw(id,t){ RWT[id]=t; }", "let RWT={}; function rw(id,t){ RWT[id]=t; }"),
        ("const PADS=[];", "let PADS=[];"),
        ("const DRAWS=[];", "let DRAWS=[];"),
        ("const WEATHER=[];", "let WEATHER=[];"),
        ("const DK=[];", "let DK=[];"),
        ("const CHAN=[];", "let CHAN=[];"),
        ("const CARD=[];", "let CARD=[];"),
        ("const castLayer=(t0,t1,cd)=>{ CARD.push(Object.assign({t0,t1},cd)); };", "let castLayer=(t0,t1,cd)=>{ CARD.push(Object.assign({t0,t1},cd)); };"),
    ]
    for a,b in replacements:
        if a in html:
            html = html.replace(a,b)

    # 4) Add reset function after stepAt
    old = "const stepAt=t=>{ let i=0; while(i+1<TIM.length&&TIM[i+1].t0<=t) i++; return i; };"
    new = """const stepAt=t=>{ let i=0; while(i+1<TIM.length&&TIM[i+1].t0<=t) i++; return i; };
function resetChoreoState(){
  TR={}; RIDE.length=0; for(const k in ALT) delete ALT[k];
  VIS={}; FACE={}; BA.length=0; FL.length=0; HIT.length=0;
  for(const k in STK) delete STK[k];
  SPK.length=0; PROJ.length=0; BUR.length=0; SHK.length=0; ORB.length=0; LB.length=0;
  CAMK.length=0; for(const k in CK) delete CK[k]; for(const k in RWT) delete RWT[k];
  if(typeof PADS!=='undefined') PADS.length=0;
  if(typeof DRAWS!=='undefined') DRAWS.length=0;
  if(typeof WEATHER!=='undefined') WEATHER.length=0;
  if(typeof DK!=='undefined') DK.length=0;
  if(typeof CHAN!=='undefined') CHAN.length=0;
  if(typeof CARD!=='undefined') CARD.length=0;
}"""
    if old in html:
        html = html.replace(old, new)
    else:
        print("WARN: stepAt not found")

    # 5) Add i18n runtime near start of engine
    old = "const $=id=>document.getElementById(id);"
    new = r"""const $=id=>document.getElementById(id);
let LANG_AUDIO = (()=>{ try{ return localStorage.getItem('wf_audio_lang')||'pt'; }catch(e){ return 'pt'; } })();
let LANG_CAP = (()=>{ try{ return localStorage.getItem('wf_cap_lang')||'pt'; }catch(e){ return 'pt'; } })();
const WF_I18N = window.__WF_I18N__ || {};
function getI18n(gid, lang){ return (WF_I18N[gid]&&WF_I18N[gid][lang]) || null; }
function capLang(){ return (getI18n(GID, LANG_CAP) ? LANG_CAP : (getI18n(GID,'en')?'en':'pt')); }
function audioLang(){ return (getI18n(GID, LANG_AUDIO) ? LANG_AUDIO : (getI18n(GID,'en')?'en':'pt')); }
"""
    if old in html:
        html = html.replace(old, new, 1)

    # 6) Make AURL dynamic
    old = "  const AURL=`audio/${GID}.mp3`+(META.av?`?v=${META.av}`:'');"
    new = """  function getAudioUrl(){
    const L = audioLang();
    const d = getI18n(GID, L);
    if(d && d.audio) return d.audio + (d.av ? '?v='+d.av : '');
    // default naming convention
    if(d) return `audio/${GID}.${L}.mp3` + (d.av ? '?v='+d.av : '');
    // fallback original
    return `audio/${GID}.mp3`+(META.av?`?v=${META.av}`:'');
  }
  let AURL=getAudioUrl();"""
    if old not in html:
        print("WARN: AURL not found")
    else:
        html = html.replace(old, new)

    # 7) streamIt should use dynamic AURL with fallback
    html = html.replace("  const streamIt=()=>setSrc(AURL);          // a stalled or refused download: play the file straight from the server instead",
                        """  const streamIt=()=>{ setSrc(AURL, true); };""")

    # 8) allow re-setting src on language switch by making setSrc resettable
    old = """  const setSrc=u=>{ if(srcSet) return; srcSet=true; audio.preload='auto'; audio.src=u; audio.addEventListener('loadedmetadata',narrationReady,{once:true}); audio.load(); };"""
    new = """  const setSrc=(u,force=false)=>{ if(srcSet && !force) return; srcSet=true; audio.preload='auto'; audio.src=u; audio.addEventListener('loadedmetadata',narrationReady,{once:true}); audio.load(); };"""
    if old in html:
        html = html.replace(old, new)
    else:
        print("WARN: setSrc not found")

    # 9) make audioReady resettable and reload function
    old = """  let audioReady=false, audioWanted=false, wantPlay=false, srcSet=false;"""
    new = """  let audioReady=false, audioWanted=false, wantPlay=false, srcSet=false;
  function resetAudioForLang(){
    const wasPlaying = playing;
    if(playing) pause();
    audioReady=false; audioWanted=false; wantPlay=wasPlaying; srcSet=false;
    AURL = getAudioUrl();
    // keep time (will be remapped by caller)
  }"""
    if old in html:
        html = html.replace(old, new)
    else:
        print("WARN: audioReady state not found")

    # 10) Caption rendering: use caption-lang text mapped by (step, sentence index)
    old = """    // captions
    let cap=''; const se=TIM[si2].se; for(let i=0;i<se.length;i++){ const nx=i+1<se.length?se[i+1][0]:s1; if(t>=se[i][0]-0.1&&t<Math.min(se[i][1]+0.9,nx-0.05)){ cap=se[i][2]; break; } }
    if(cap!==lastCap){ lastCap=cap; $('capt').textContent=cap; $('cap').classList.toggle('on',!!cap); }"""
    new = """    // captions
    let cap=''; const se=TIM[si2].se; for(let i=0;i<se.length;i++){ const nx=i+1<se.length?se[i+1][0]:s1; if(t>=se[i][0]-0.1&&t<Math.min(se[i][1]+0.9,nx-0.05)){ 
        const capData = getI18n(GID, capLang());
        const capTim = (capData && capData.tim) ? capData.tim : null;
        const capStep = (capTim && capTim[si2]) ? capTim[si2] : null;
        const capSe = (capStep && capStep.se && capStep.se[i]) ? capStep.se[i][2] : se[i][2];
        cap=capSe; break; } }
    if(cap!==lastCap){ lastCap=cap; $('capt').textContent=cap; $('cap').classList.toggle('on',!!cap); }"""
    if old in html:
        html = html.replace(old, new)
    else:
        print("WARN: caption block not found")

    # 11) Script ("Read the script") rendering - use capLang text
    old = """  // the whole narration as text, step by step, for anyone who'd rather read it
  { const tb=$('txb'); if(tb&&tb.dataset.gid!==GID) tb.innerHTML=STEPS.map((s,i)=>`<h3>${i+1}. ${s.t}</h3><p>${(TIM[i].se||[]).map(x=>esc(x[2])).join(' ')}</p>`).join(''); }"""
    new = """  // the whole narration as text, step by step, for anyone who'd rather read it
  function renderScript(){
    const tb=$('txb'); if(!tb) return;
    const capData = getI18n(GID, capLang());
    const capTim = (capData && capData.tim) ? capData.tim : TIM;
    const stepsForText = (capData && capData.steps) ? capData.steps : STEPS;
    tb.innerHTML=stepsForText.map((s,i)=>`<h3>${i+1}. ${esc(s.t||STEPS[i].t)}</h3><p>${((capTim[i]&&capTim[i].se)||[]).map(x=>esc(x[2])).join(' ')}</p>`).join('');
  }
  renderScript();"""
    if old in html:
        html = html.replace(old, new)
    else:
        print("WARN: script block not found")

    # 12) Chapter list - use cap lang for text but audio lang for times
    old = """  if(chaps.dataset.gid!==GID||!chaps.children.length) chaps.innerHTML=STEPS.map((s,i)=>`<li data-i="${i}" style="--c:${s.c||'var(--frost)'}"><button class="cb" type="button" data-i="${i}"><span class="n">${i+1}</span><img${s.rnd?' class="rnd"':''} src="${s.img}" alt=""><span><b>${s.t}</b><small>${s.short}</small></span><span class="ts num">${mmss(TIM[i].t0)}</span></button><div class="pg"><i></i></div><ul style="--c:${s.c||'var(--gold)'}">${s.li.map(x=>`<li>${x}</li>`).join('')}</ul></li>`).join('');"""
    new = """  function renderChapters(){
    const capData = getI18n(GID, capLang());
    const stepsText = (capData && capData.steps) ? capData.steps : STEPS;
    chaps.innerHTML=STEPS.map((s,i)=>{
      const st = stepsText[i] || s;
      return `<li data-i="${i}" style="--c:${s.c||'var(--frost)'}"><button class="cb" type="button" data-i="${i}"><span class="n">${i+1}</span><img${s.rnd?' class="rnd"':''} src="${s.img}" alt=""><span><b>${esc(st.t||s.t)}</b><small>${esc(st.short||s.short||'')}</small></span><span class="ts num">${mmss(TIM[i].t0)}</span></button><div class="pg"><i></i></div><ul style="--c:${s.c||'var(--gold)'}">${(st.li||s.li||[]).map(x=>`<li>${x}</li>`).join('')}</ul></li>`;
    }).join('');
  }
  renderChapters();"""
    if old in html:
        html = html.replace(old, new)
    else:
        print("WARN: chapters block not found")

    # 13) Make chapEls refreshable
    old = "  const chapEls=[...chaps.children].map(li=>({li, pg:li.querySelector('.pg i')}));"
    new = """  let chapEls=[...chaps.children].map(li=>({li, pg:li.querySelector('.pg i')}));
  function refreshChapEls(){ chapEls=[...chaps.children].map(li=>({li, pg:li.querySelector('.pg i')})); }"""
    if old in html:
        html = html.replace(old, new)
    else:
        print("WARN: chapEls not found")

    # 14) Step chip/title must use caption-language text
    old = """      $('sci').src=st.img; $('sci').className=st.rnd?'rnd':''; $('scn').textContent=`Step ${si2+1} of ${STEPS.length}`; $('sct').textContent=st.t; $('scs').textContent=st.sub;"""
    new = """      const _capData = getI18n(GID, capLang());
      const _stepsText = (_capData && _capData.steps) ? _capData.steps : STEPS;
      const stText = _stepsText[si2] || st;
      $('sci').src=st.img; $('sci').className=st.rnd?'rnd':''; $('scn').textContent=`${UI_STR[capLang()].step} ${si2+1} ${UI_STR[capLang()].of} ${STEPS.length}`; $('sct').textContent=stText.t||st.t; $('scs').textContent=stText.sub||st.sub;"""
    if old in html:
        html = html.replace(old, new)
    else:
        print("WARN: step chip not found")

    # 15) The "DURL" and scrub max need to refresh
    old = "  const DURL=mmss(DUR); if($('durl')) $('durl').textContent=DURL;"
    new = "  let DURL=mmss(DUR); if($('durl')) $('durl').textContent=DURL;"
    if old in html:
        html = html.replace(old, new)

    # 16) CC button already exists. Add language selectors next to CC.
    old = """    <button class="ib" id="cc" type="button" aria-label="Captions" aria-pressed="true"><svg viewBox="0 0 20 20"><rect x="2.5" y="4.5" width="15" height="11" rx="2"/><path d="M9 8.6a2 2 0 1 0 0 2.8M14.5 8.6a2 2 0 1 0 0 2.8"/></svg></button>"""
    new = """    <button class="ib" id="cc" type="button" aria-label="Legendas" aria-pressed="true" title="Legendas"><svg viewBox="0 0 20 20"><rect x="2.5" y="4.5" width="15" height="11" rx="2"/><path d="M9 8.6a2 2 0 1 0 0 2.8M14.5 8.6a2 2 0 1 0 0 2.8"/></svg></button>
    <button class="ib sp" id="caplang" type="button" aria-label="Idioma da legenda: PT-BR" title="Idioma da legenda"><span id="caplangt">PT</span></button>
    <button class="ib sp" id="audiolang" type="button" aria-label="Idioma do áudio: PT-BR" title="Idioma do áudio"><span id="audiolangt">🔊 PT</span></button>"""
    if old in html:
        html = html.replace(old, new)
    else:
        print("WARN: CC button not found")

    # 17) Add UI strings and lang toggle handlers in JS (before controls section)
    old = """  // ---------- controls"""
    new = r"""  // ---------- i18n UI strings + selectors
  const UI_STR = {
    pt: { step:'Passo', of:'de', capLabel:'Idioma da legenda: PT-BR', capLabelEn:'Idioma da legenda: EN', audioLabel:'Idioma do áudio: PT-BR', audioLabelEn:'Idioma do áudio: EN', loading:'Carregando a narração…', loadingRoom:'Carregando a sala', play:'Reproduzir', pause:'Pausar', captions:'Legendas' },
    en: { step:'Step', of:'of', capLabel:'Caption language: PT-BR', capLabelEn:'Caption language: EN', audioLabel:'Audio language: PT-BR', audioLabelEn:'Audio language: EN', loading:'Loading the narration…', loadingRoom:'Loading the room', play:'Play', pause:'Pause', captions:'Captions' }
  };
  function syncLangButtons(){
    const cl = capLang(); const al = audioLang();
    $('caplangt').textContent = cl==='pt' ? 'PT' : 'EN';
    $('caplang').setAttribute('aria-label', cl==='pt' ? UI_STR[capLang()].capLabel : UI_STR[capLang()].capLabelEn);
    $('audiolangt').textContent = al==='pt' ? '🔊 PT' : '🔊 EN';
    $('audiolang').setAttribute('aria-label', al==='pt' ? UI_STR[capLang()].audioLabel : UI_STR[capLang()].audioLabelEn);
  }
  function remapTimeToNewTimeline(oldTim, newTim, oldT){
    // find step + relative progress in old timeline, map to new
    let si = 0; while(si+1<oldTim.length && oldTim[si+1].t0<=oldT) si++;
    const s0 = oldTim[si].t0;
    const s1 = si+1<oldTim.length ? oldTim[si+1].t0 : (DUR_OLD_FOR_MAP||oldT+1);
    const rel = (s1-s0)>0 ? clamp((oldT-s0)/(s1-s0),0,1) : 0;
    const ns0 = newTim[si]?newTim[si].t0:0;
    const ns1 = (si+1<newTim.length)?newTim[si+1].t0:(DUR_NEW_FOR_MAP||ns0+1);
    return ns0 + rel*(ns1-ns0);
  }
  let DUR_OLD_FOR_MAP = DUR;
  let DUR_NEW_FOR_MAP = DUR;
  function applyAudioLang(newLang){
    if(newLang===LANG_AUDIO) return;
    const oldLang = LANG_AUDIO;
    const oldTim = TIM;
    const oldDur = DUR;
    DUR_OLD_FOR_MAP = oldDur;
    LANG_AUDIO = newLang;
    try{ localStorage.setItem('wf_audio_lang', LANG_AUDIO); }catch(e){}
    const d = getI18n(GID, LANG_AUDIO) || getI18n(GID,'en');
    if(!d || !d.tim){ LANG_AUDIO = oldLang; return; }
    // remap time
    const newTim = d.tim;
    const newDur = d.dur || DUR;
    DUR_NEW_FOR_MAP = newDur;
    const newT = remapTimeToNewTimeline(oldTim, newTim, t);
    // reset choreo state and rebake
    TIM = newTim;
    DUR = newDur;
    DURL = mmss(DUR);
    buildSIX();
    resetChoreoState();
    // rebuild choreo by re-running make with override
    try {
      const ov = {tim:TIM, dur:DUR};
      const _d = getI18n(GID, LANG_AUDIO) || {};
      if(_d.tips) ov.tips = _d.tips;
      if(_d.steps) ov.steps = _d.steps;
      const pk = ACTIVE_GUIDE.make(ov);
      choreo = pk.choreo; BOSS = pk.BOSS || BOSS; STEPS = BOSS.steps; TIPS = pk.TIPS||TIPS;
      choreo(); finishChoreo();
    } catch(e) {
      console.error('Rebake failed, falling back', e);
      // fallback: keep old timeline
      TIM = oldTim; DUR = oldDur; DURL=mmss(DUR); buildSIX(); LANG_AUDIO = oldLang; return;
    }
    // update time-dependent UI
    if($('durl')) $('durl').textContent=DURL;
    $('scrub').setAttribute('aria-valuemax',String(Math.round(DUR)));
    // rebuild chapters (timestamps follow audio)
    renderChapters(); refreshChapEls();
    // rebuild script
    renderScript();
    // remap current time
    t = clamp(newT, 0, DUR);
    // reset audio
    resetAudioForLang();
    // also reset chapEls progress
    lastStep = -1; lastCap='';
    syncLangButtons();
    // if was playing, reload
    if(wantPlay) { loadNarration(); }
    dirty();
  }
  function applyCapLang(newLang){
    if(newLang===LANG_CAP) return;
    LANG_CAP = newLang;
    try{ localStorage.setItem('wf_cap_lang', LANG_CAP); }catch(e){}
    renderChapters(); refreshChapEls();
    renderScript();
    lastStep = -1; lastCap='';
    syncLangButtons();
    dirty();
  }
  $('caplang').addEventListener('click', ()=>{ applyCapLang(capLang()==='pt' ? 'en' : 'pt'); });
  $('audiolang').addEventListener('click', ()=>{ applyAudioLang(audioLang()==='pt' ? 'en' : 'pt'); });
  syncLangButtons();

  // ---------- controls"""
    if old in html:
        html = html.replace(old, new)
    else:
        print("WARN: controls anchor not found")

    # 18) Update gototStep/controls to use DURL (DURL is now let) - already handled

    # 19) Make initial load respect default PT if PT data exists
    # After choreo(); finishChoreo(); we need to maybe switch to PT
    old = """  choreo(); finishChoreo();"""
    new = """  choreo(); finishChoreo();
  // Apply default audio language if PT data exists
  if(LANG_AUDIO==='pt' && getI18n(GID,'pt') && getI18n(GID,'pt').tim){
    // will rebake below after init is ready
    _needsPtInit = true;
  } else {
    _needsPtInit = false;
  }
  if(LANG_CAP!=='pt' && LANG_CAP!=='en') LANG_CAP='pt';"""
    # only replace first occurrence
    if old in html:
        html = html.replace(old, "let _needsPtInit=false;\n  " + new, 1)
    else:
        print("WARN: choreo finish not found")

    # 20) We need to do PT init after all state is set up (after W3 setup etc) - safer to do it after allReady
    # Easier: do it just before "new ResizeObserver" near end
    old = """  new ResizeObserver(()=>{ W3.resize(); LBE.forEach(l=>l._w=0); dirty(); }).observe(stageEl); W3.resize();"""
    new = """  new ResizeObserver(()=>{ W3.resize(); LBE.forEach(l=>l._w=0); dirty(); }).observe(stageEl); W3.resize();
  // Apply default PT language if available
  if(_needsPtInit){
    const _pt = getI18n(GID,'pt');
    if(_pt && _pt.tim){
      const oldTim = TIM; const oldDur = DUR; DUR_OLD_FOR_MAP=oldDur;
      TIM = _pt.tim; DUR = _pt.dur || DUR; DUR_NEW_FOR_MAP=DUR; DURL=mmss(DUR);
      buildSIX(); resetChoreoState();
      try {
        const ov = {tim:TIM, dur:DUR}; if(_pt.tips) ov.tips=_pt.tips; if(_pt.steps) ov.steps=_pt.steps;
      const pk = ACTIVE_GUIDE.make(ov);
        choreo = pk.choreo; BOSS = pk.BOSS || BOSS; STEPS = BOSS.steps; TIPS = pk.TIPS||TIPS;
        choreo(); finishChoreo();
      } catch(e) { console.error('PT init rebake failed', e); TIM=oldTim; DUR=oldDur; DURL=mmss(DUR); buildSIX(); resetChoreoState(); choreo=_pack.choreo; choreo(); finishChoreo(); }
      if($('durl')) $('durl').textContent=DURL;
      $('scrub').setAttribute('aria-valuemax',String(Math.round(DUR)));
      renderChapters(); refreshChapEls(); renderScript();
      AURL = getAudioUrl();
      syncLangButtons();
    }
  } else {
    // ensure captions show PT text when audio is EN but caption lang is PT
    if(LANG_CAP==='pt' && getI18n(GID,'pt')){ renderChapters(); refreshChapEls(); renderScript(); syncLangButtons(); }
  }"""
    if old in html:
        html = html.replace(old, new)
    else:
        print("WARN: resize observer anchor not found")

    # 21) Also need to patch the "steps" for the active caption lang in META text
    # Patch META usage for gate/summary to be lang-aware
    old = """  const txt=(id,v)=>{ if(v!=null&&$(id)) $(id).textContent=v; };
  ['hface','gface','eface'].forEach(id=>$(id).src=META.face);
  txt('hname',META.name); if(META.biome){ $('hsub').innerHTML='Biome: '+[].concat(META.biome).map(b=>`<b>${String(b).replace(/[&<>"']/g,'')}</b>`).join(', '); $('hsub').classList.add('bio'); } else txt('hsub',META.subtitle); txt('gname',META.name); txt('gline',META.gate_line);"""
    new = """  const txt=(id,v)=>{ if(v!=null&&$(id)) $(id).textContent=v; };
  function getMeta(){ const d=getI18n(GID, capLang()); return (d&&d.meta) ? Object.assign({}, META, d.meta) : META; }
  function applyMetaText(){
    const M = getMeta();
    ['hface','gface','eface'].forEach(id=>$(id).src=META.face);
    txt('hname',M.name); if(META.biome){ const bl = (M.biome||META.biome); $('hsub').innerHTML='Bioma: '+[].concat(bl).map(b=>`<b>${String(b).replace(/[&<>"']/g,'')}</b>`).join(', '); $('hsub').classList.add('bio'); } else txt('hsub',M.subtitle);
    txt('gname',M.name); txt('gline',M.gate_line);
    txt('etitle',M.end_title); txt('eline',M.end_line); txt('foot',M.foot||'');
    if($('gsum')) $('gsum').textContent = capLang()==='pt' ? 'Ver resumo' : 'View summary';
    if($('esum')) $('esum').textContent = capLang()==='pt' ? 'Ver resumo' : 'View summary';
    if($('again')) $('again').textContent = capLang()==='pt' ? 'Assistir de novo' : 'Watch again';
    if($('swatch')) $('swatch').textContent = capLang()==='pt' ? 'Assistir guia' : 'Watch guide';
  }
  applyMetaText();"""
    if old in html:
        html = html.replace(old, new)
    else:
        print("WARN: meta text block not found")

    # 22) Also update meta on cap lang change
    html = html.replace(
        """  function applyCapLang(newLang){
    if(newLang===LANG_CAP) return;
    LANG_CAP = newLang;
    try{ localStorage.setItem('wf_cap_lang', LANG_CAP); }catch(e){}
    renderChapters(); refreshChapEls();
    renderScript();
    lastStep = -1; lastCap='';
    syncLangButtons();
    dirty();
  }""",
        """  function applyCapLang(newLang){
    if(newLang===LANG_CAP) return;
    LANG_CAP = newLang;
    try{ localStorage.setItem('wf_cap_lang', LANG_CAP); }catch(e){}
    applyMetaText();
    renderChapters(); refreshChapEls();
    renderScript();
    lastStep = -1; lastCap='';
    syncLangButtons();
    dirty();
  }"""
    )

    # 23) patch end title/line original set (remove duplicate now handled by applyMetaText)
    old = """  txt('etitle',META.end_title); txt('eline',META.end_line); txt('foot',META.foot||'');"""
    if old in html:
        html = html.replace(old, "")

    # 24) make steps reference use let
    html = html.replace("  const stageEl=$('stage'), ov=$('ov'), STEPS=BOSS.steps;",
                        "  const stageEl=$('stage'), ov=$('ov'); let STEPS=BOSS.steps;")

    # 25) update DURL / scrub on audio lang change also update DURL var reference
    html = html.replace("    $('tm').innerHTML=`<b>${mmss(t)}</b> / ${DURL}`; $('scrub').setAttribute('aria-valuenow',Math.round(t)); $('scrub').setAttribute('aria-valuetext',`${mmss(t)}, step ${si2+1}: ${st.t}`);",
"""    const stTextForUi = ((getI18n(GID,capLang())||{}).steps||STEPS)[si2] || st;
    $('tm').innerHTML=`<b>${mmss(t)}</b> / ${DURL}`; $('scrub').setAttribute('aria-valuenow',Math.round(t)); $('scrub').setAttribute('aria-valuetext',`${mmss(t)}, step ${si2+1}: ${stTextForUi.t||st.t}`);""")

    # 26) keyboard shortcut for c toggles captions (keep) but labels
    # not critical

    # 27) scrub tip to use caption lang
    html = html.replace(
        "  scrub.addEventListener('pointermove',e=>{ const tt=tAtX(e.clientX), r=scrub.getBoundingClientRect(); tip.style.left=(e.clientX-r.left)+'px'; tip.textContent=`${STEPS[stepAt(tt)].t}, ${mmss(tt)}`; if(scrubbing) setT(tt,true); });",
        "  scrub.addEventListener('pointermove',e=>{ const tt=tAtX(e.clientX), r=scrub.getBoundingClientRect(); tip.style.left=(e.clientX-r.left)+'px'; const _st=((getI18n(GID,capLang())||{}).steps||STEPS)[stepAt(tt)]||STEPS[stepAt(tt)]; tip.textContent=`${_st.t}, ${mmss(tt)}`; if(scrubbing) setT(tt,true); });"
    )

    # 28) Fix "Loading the narration…" to be bilingual when loading
    html = html.replace(
        "goLabel.textContent=pc?`Loading the narration, ${pc}%`:'Loading the narration…';",
        "goLabel.textContent=pc?`${UI_STR[capLang()].loading.replace('…','')}, ${pc}%`:UI_STR[capLang()].loading;"
    )
    html = html.replace(
        "goBtn.setAttribute('aria-busy','true'); goLabel.textContent='Loading the narration…';",
        "goBtn.setAttribute('aria-busy','true'); goLabel.textContent=UI_STR[capLang()].loading;"
    )
    html = html.replace(
        "$('loadt').textContent=`Loading the room, ${Math.round(LP.room[0]/1024)} KB`;",
        "$('loadt').textContent=`${UI_STR[capLang()].loadingRoom}, ${Math.round(LP.room[0]/1024)} KB`;"
    )

    # 29) translate static visible strings in HTML
    html = html.replace('>Read the script<', '>Ler o roteiro<')
    html = html.replace('aria-label="Position in the walkthrough"', 'aria-label="Posição no guia"')
    html = html.replace('aria-label="Captions" aria-pressed="true"', 'aria-label="Legendas" aria-pressed="true"', 1)
    html = html.replace('aria-label="Speed 1×"', 'aria-label="Velocidade 1×"')
    html = html.replace('aria-label="Lite mode off"', 'aria-label="Modo leve desligado"')
    html = html.replace('title="Lite mode: smoother on slower computers"', 'title="Modo leve: mais fluido em PCs mais fracos"')
    html = html.replace('aria-label="Mute" aria-pressed="false"', 'aria-label="Silenciar" aria-pressed="false"')
    html = html.replace('aria-label="Volume"', 'aria-label="Volume"')
    html = html.replace('>Watch again<', '>Assistir de novo<')
    html = html.replace('>View summary<', '>Ver resumo<')
    html = html.replace('>Watch guide<', '>Assistir guia<')
    html = html.replace('aria-label="Summary"', 'aria-label="Resumo"')
    html = html.replace('aria-label="Loading the room"', 'aria-label="Carregando a sala"')
    html = html.replace('>Loading the room<', '>Carregando a sala<')
    html = html.replace('>Play the guide<', '>Reproduzir guia<')
    html = html.replace('aria-label="Play"', 'aria-label="Reproduzir"', 1)
    html = html.replace('aria-label="Previous step"', 'aria-label="Passo anterior"')
    html = html.replace('aria-label="Next step"', 'aria-label="Próximo passo"')
    html = html.replace('aria-label="Reset camera"', 'aria-label="Resetar câmera"')
    html = html.replace('aria-label="Close"', 'aria-label="Fechar"')
    html = html.replace('>Next boss:', '>Próximo boss:')
    html = html.replace('Share feedback', 'Enviar feedback')
    html = html.replace("id=\"fbm\" name=\"message\" maxlength=\"1000\" rows=\"6\" aria-describedby=\"fbe\" placeholder=\"What was unclear, wrong or missing?\"",
                        "id=\"fbm\" name=\"message\" maxlength=\"1000\" rows=\"6\" aria-describedby=\"fbe\" placeholder=\"O que ficou confuso, errado ou faltando?\"")
    html = html.replace("Sent to the WoWF Guides team. Please don&#x27;t include personal info.", "Enviado para a equipe WoWF Guides. Não inclua informações pessoais.")
    html = html.replace(">Send<", ">Enviar<")
    html = html.replace(">Cancel<", ">Cancelar<")


    # 31) Patch make() to accept OV overrides (for rebake on language switch)
    html = html.replace("make:()=>{", "make:(OV)=>{")
    # Patch TIM/DUR/TIPS/steps inside make() - be specific to avoid double-patching
    html = html.replace("const TIM=(OV&&OV.tim)||[", "const TIM=(OV&&OV.tim)||[")  # noop if already
    html = re.sub(r"(?<!\(OV&&OV\.tim\)\|\|)const TIM=\[", "const TIM=(OV&&OV.tim)||[", html)
    html = re.sub(r"(?<!\(OV&&OV\.dur\)\|\|)const DUR=(\d+(?:\.\d+)?)", r"const DUR=(OV&&OV.dur)||\1", html)
    html = re.sub(r"(?<!\(OV&&OV\.tips\)\|\|)const TIPS=\{", "const TIPS=(OV&&OV.tips)||{", html)
    # steps inside BOSS object: steps:[
    html = re.sub(r"(?<!\(OV&&OV\.steps\)\|\|)steps:\[", "steps:(OV&&OV.steps)||[", html)

    # 30) Patch the labels for rate/cc/mute to update dynamically? at least defaults in PT
    html = html.replace("$('pp').setAttribute('aria-label','Pause');", "$('pp').setAttribute('aria-label', UI_STR[capLang()].pause);")
    html = html.replace("$('pp').setAttribute('aria-label','Play');", "$('pp').setAttribute('aria-label', UI_STR[capLang()].play);")

    return html

if __name__ == '__main__':
    path = sys.argv[1]
    html = open(path, 'r', encoding='utf-8', errors='ignore').read()
    out = patch_html(html)
    if out == html:
        print('NO CHANGES', path)
    else:
        # backup
        bak = path + '.bak_i18n'
        if not os.path.exists(bak):
            shutil.copy2(path, bak)
        open(path, 'w', encoding='utf-8', newline='').write(out)
        print('PATCHED', path, 'delta=', len(out)-len(html))
