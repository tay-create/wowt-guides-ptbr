import os
# post-plug script for hyjal
import json, os, copy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
SCRIPTS_PT = ROOT / "scripts_pt"
raid="hyjal-summit"
gids=["bandalar","ancientofdecay","gloomlurker","gharalis","haunted","battalion","sylvestris","anara","minderel","stillwind","council","nythus","wildking"]
bundle_path=os.path.join(str(SITE),raid,'i18n.js')
raw=open(bundle_path,'r',encoding='utf-8').read()
prefix='window.__WF_I18N__ = Object.assign(window.__WF_I18N__||{}, '
s=raw[len(prefix):].rstrip()
if s.endswith(';'): s=s[:-1].rstrip()
if s.endswith(')'): s=s[:-1].rstrip()
bundle=json.loads(s)
for gid in gids:
    tim_path=str(Path(SCRIPTS) /_PT,f"{gid}.pt.tim.json")
    if not os.path.exists(tim_path):
        print('NO TIM', gid); continue
    pt_tim=json.load(open(tim_path,'r',encoding='utf-8'))
    pt=bundle.get(gid,{}).get('pt')
    if not pt:
        print('NO PT ENTRY', gid); continue
    txt_tim = pt.get('tim',[])
    new_tim = copy.deepcopy(pt_tim['tim'])
    for step in new_tim:
        sid=step['id']
        src=None
        for ts in txt_tim:
            if ts['id']==sid: src=ts; break
        if not src: continue
        for i,se in enumerate(step.get('se',[])):
            if i < len(src.get('se',[])): se[2]=src['se'][i][2]
        for i,ph in enumerate(step.get('ph',[])):
            if i < len(src.get('ph',[])): ph[2]=src['ph'][i][2]
    pt['tim']=new_tim
    pt['dur']=pt_tim['dur']
    pt['audio']=f'audio/{gid}.pt.mp3'
    pt['av']='ptm3'
    bundle[gid]['pt']=pt
    print('ok',gid,pt['dur'])
open(bundle_path,'w',encoding='utf-8').write(prefix+json.dumps(bundle,ensure_ascii=False)+');\n')
print('done')
