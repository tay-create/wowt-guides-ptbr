import json, os, sys

ROOT = r"D:\wowfguides-ptbr"
SITE = os.path.join(ROOT, "site")
SCRIPTS_PT = os.path.join(ROOT, "scripts_pt")

RAIDS = {
    "hyjal-summit": ["bandalar","ancientofdecay","gloomlurker","gharalis","haunted","battalion","sylvestris","anara","minderel","stillwind","council","nythus","wildking"],
    "barrow-deeps": ["chillhowl","tangleclaw","amethrax","khalith","well","dellynar","ravus","sonya","umbrinoth"],
    "onyxias-lair": ["onyxia"],
}

def load_i18n(raid):
    p=os.path.join(SITE,raid,'i18n.js')
    raw=open(p,'r',encoding='utf-8').read()
    prefix='window.__WF_I18N__ = Object.assign(window.__WF_I18N__||{}, '
    s=raw[len(prefix):].rstrip()
    if s.endswith(';'): s=s[:-1].rstrip()
    if s.endswith(')'): s=s[:-1].rstrip()
    return json.loads(s)

def main():
    problems=[]
    for raid,gids in RAIDS.items():
        bundle=load_i18n(raid)
        for gid in gids:
            g=bundle.get(gid,{})
            for lang in ('pt',):
                d=g.get(lang)
                if not d:
                    problems.append((gid,lang,'MISSING_LANG')); continue
                tim=d.get('tim',[])
                if not tim: problems.append((gid,lang,'EMPTY_TIM'))
                for step in tim:
                    if len(step.get('se',[]))==0: problems.append((gid,lang,f"EMPTY_SE {step.get('id')}"))
                    if len(step.get('ph',[]))==0: problems.append((gid,lang,f"EMPTY_PH {step.get('id')}"))
                # audio file
                audio=d.get('audio')
                if not audio:
                    problems.append((gid,lang,'MISSING_AUDIO_FIELD'))
                else:
                    ap=os.path.join(SITE,raid,audio.replace('/','\\'))
                    if not os.path.exists(ap):
                        problems.append((gid,lang,f'MISSING_AUDIO_FILE {audio}'))
                    else:
                        sz=os.path.getsize(ap)
                        if sz < 10000: problems.append((gid,lang,f'AUDIO_TOO_SMALL {sz}'))
                # duration
                dur=d.get('dur')
                if not dur or dur <= 0:
                    problems.append((gid,lang,'BAD_DUR'))
            # sanity: no EN bundle expected in PT-only mode
            if 'en' in g:
                print(f'WARN {gid} EN bundle still present (PT-only mode)')

    print(f'PROBLEMS: {len(problems)}')
    for p in problems[:120]:
        print('-',*p)
    return 1 if problems else 0

if __name__=='__main__':
    sys.exit(main())
