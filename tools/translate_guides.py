import os
import json, os, re, time, glob, copy, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
from deep_translator import GoogleTranslator

SCRIPTS = ROOT / "scripts"
OUT = ROOT / "scripts_pt"
os.makedirs(OUT, exist_ok=True)
CACHE_PATH = os.path.join(str(OUT), "_tr_cache.json")
cache = json.load(open(CACHE_PATH,'r',encoding='utf-8')) if os.path.exists(CACHE_PATH) else {}

tr = GoogleTranslator(source='en', target='pt')

# Glossary (post-processing fixes)
GLOSS = [
    (r"\bTanque\b", "Tank"),
    (r"\bTanques\b", "Tanks"),
    (r"\bcurandeiros?\b", "healers", 0),
    (r"\bCurandeiros?\b", "Healers", 0),
    (r"\bCorpo a corpo\b", "Melee"),
    (r"\bcorpo a corpo\b", "melee"),
    (r"\bÀ distância\b", "Ranged"),
    (r"\bà distância\b", "ranged"),
    (r"\bempilhar\b", "stackar"),
    (r"\bEmpilhar\b", "Stackar"),
    (r"\bespalhar\b", "espalhar"),
    (r"\bEspalhar\b", "Espalhar"),
]
# Better: targeted WoW term normalizations
TERM_FIXES = {
    "Tanque": "Tank",
    "tanque": "tank",
    "Curandeiro": "Healer",
    "curandeiro": "healer",
    "Curandeiros": "Healers",
    "curandeiros": "healers",
    "DPS corpo a corpo": "Melee",
    "corpo a corpo": "melee",
    "Corpo a corpo": "Melee",
    "de longe": "ranged",
    "De longe": "Ranged",
    "à distância": "ranged",
    "À distância": "Ranged",
    "jardas": "jardas",
    "pátios": "jardas",
}

def apply_terms(s):
    if not s: return s
    for k,v in TERM_FIXES.items():
        s = s.replace(k,v)
    # fix common bad translations
    s = s.replace("Covil da Onyxia", "Covil da Onyxia")
    s = s.replace("Onyxia's Lair", "Covil da Onyxia")
    return s

def translate_one(s):
    if s is None: return s
    if not isinstance(s, str): return s
    if not s.strip(): return s
    key = s.strip()
    if key in cache:
        return cache[key]
    # keep very short tokens or pure numbers/symbols
    if re.fullmatch(r'[\d\s\.\:\-/%~<>+=,()]+', key):
        cache[key] = s
        return s
    for attempt in range(5):
        try:
            out = tr.translate(s)
            if not out:
                out = s
            out = apply_terms(out)
            cache[key] = out
            # save cache periodically
            return out
        except Exception as e:
            msg = str(e)
            if 'TooManyRequests' in msg or '429' in msg or 'too many' in msg.lower():
                wait = 5 + attempt * 5
                print(f"  rate limited, waiting {wait}s...", flush=True)
                time.sleep(wait)
            else:
                print(f"  err: {msg[:80]} | {s[:50]}", flush=True)
                time.sleep(2)
    cache[key] = s
    return s

def translate_list_html(items):
    # items can contain html like <b>..</b> <span class="t">..</span>
    out = []
    for it in items:
        if not isinstance(it, str):
            out.append(it); continue
        # protect tags by splitting
        parts = re.split(r'(<[^>]+>)', it)
        new_parts = []
        text_buf = ''
        def flush():
            nonlocal text_buf
            if text_buf:
                # translate the text buffer as a whole
                new_parts.append(translate_one(text_buf))
                text_buf = ''
        # translate whole string to preserve context, but it's easier to just translate the whole thing
        # Google often preserves simple tags badly; better translate text-only version
        # Simpler: translate the whole string
        translated = translate_one(it)
        out.append(translated)
    return out

def save_cache():
    open(CACHE_PATH,'w',encoding='utf-8').write(json.dumps(cache, ensure_ascii=False))

def translate_guide(gid, data):
    out_path = os.path.join(str(OUT), f"{gid}.pt.json")
    if os.path.exists(out_path):
        print("SKIP", gid)
        return json.load(open(out_path,'r',encoding='utf-8'))

    print("TRANSLATE", gid, flush=True)
    tim = data['tim']
    # Translate tim sentences and phrases
    new_tim = []
    for step in tim:
        ns = copy.deepcopy(step)
        # phrases
        new_ph = []
        for ph in step.get('ph',[]):
            # [start,end,text]
            txt = translate_one(ph[2])
            new_ph.append([ph[0], ph[1], txt])
            time.sleep(0.2)
        ns['ph'] = new_ph
        # sentences
        new_se = []
        for se in step.get('se',[]):
            txt = translate_one(se[2])
            new_se.append([se[0], se[1], txt])
            time.sleep(0.2)
        ns['se'] = new_se
        # words: keep structure but translate token text is pointless; keep original tokens
        # (PT audio will get its own w timings from TTS)
        new_tim.append(ns)
        if len(new_tim) % 3 == 0:
            save_cache()

    result = {
        'gid': gid,
        'tim': new_tim,
        # meta/steps/tips will be added separately
    }
    open(out_path,'w',encoding='utf-8').write(json.dumps(result, ensure_ascii=False, indent=2))
    save_cache()
    print("  done", gid, flush=True)
    return result

def main():
    files = sorted(glob.glob(os.path.join(str(SCRIPTS), "*.en.tim.json")))
    seen=set()
    for f in files:
        gid = os.path.basename(f).replace('.en.tim.json','')
        if gid in seen: continue
        seen.add(gid)
        data = json.load(open(f,'r',encoding='utf-8'))
        translate_guide(gid, data)
    save_cache()
    print("ALL DONE")

if __name__ == '__main__':
    main()
