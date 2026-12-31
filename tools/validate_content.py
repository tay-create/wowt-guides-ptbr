import json, os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_PT = ROOT / "scripts_pt"
SITE = ROOT / "site"

BAD_WORD_PATTERNS = [
    r'Ra\?zes', r'Posi\?\?es', r'canaliza\?\?o', r'Guardi\?o', r'Anci\?o',
    r'Prote\?\?o', r'Sintoniza\?\?o', r'Perfur\?\?o', r'\ufffd',
]
ALLOWED = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,;:!?()[]{}<>/\\'\"+-_=*@#%&|~`^\n\r\t")
ALLOWED.update("\u00e1\u00e0\u00e2\u00e3\u00e9\u00ea\u00ed\u00f3\u00f4\u00f5\u00fa\u00e7")
ALLOWED.update("\u00c1\u00c0\u00c2\u00c3\u00c9\u00ca\u00cd\u00d3\u00d4\u00d5\u00da\u00c7")
ALLOWED.update("\u00f1\u00d1\u00fc\u00dc")
ALLOWED.update("\u00b7")
ALLOWED.update("\u2013\u2014\u201c\u201d\u2018\u2019\u2026\u00b0\u00ba\u00aa\u2192\u2022\u203a\u00d7\u00ae\u2122")


def scan_text(s, ctx, problems):
    # replacement char
    if '\ufffd' in s:
        problems.append((ctx, 'REPLACEMENT_CHAR'))
    # suspicious ? inside words
    for m in re.finditer(r'[A-Za-z?-?]\?[A-Za-z?-?]', s):
        problems.append((ctx, f'BROKEN_QUESTION_MARK: {s[max(0,m.start()-20):m.end()+20]!r}'))
    # odd chars (likely mojibake)
    for i,c in enumerate(s):
        if ord(c) > 127 and c not in ALLOWED:
            problems.append((ctx, f'ODD_CHAR U+{ord(c):04X}: {s[max(0,i-15):i+15]!r}'))
            break
    # known bad patterns
    for pat in BAD_WORD_PATTERNS:
        if re.search(pat, s):
            problems.append((ctx, f'BAD_PATTERN {pat}'))


def walk(obj, ctx, problems):
    if isinstance(obj, str):
        scan_text(obj, ctx, problems)
    elif isinstance(obj, list):
        for i,v in enumerate(obj): walk(v, f'{ctx}[{i}]', problems)
    elif isinstance(obj, dict):
        for k,v in obj.items(): walk(v, f'{ctx}.{k}', problems)


def main():
    problems = []
    # scripts_pt
    scripts_pt = sorted(os.listdir(SCRIPTS_PT)) if SCRIPTS_PT.exists() else []
    for fn in scripts_pt:
        if not fn.endswith('.pt.json'): continue
        p = SCRIPTS_PT / fn
        raw = p.read_bytes()
        try:
            raw.decode('utf-8')
        except UnicodeDecodeError as e:
            problems.append((fn, f'NOT_UTF8: {e}'))
            continue
        d = json.loads(raw)
        walk(d, fn, problems)
        # structure checks
        tim = d.get('tim', [])
        for step in tim:
            if not step.get('se'):
                problems.append((fn, f'EMPTY_SE: {step.get("id")}'))
            if not step.get('ph'):
                problems.append((fn, f'EMPTY_PH: {step.get("id")}'))

    # bundles
    for raid in ['hyjal-summit','barrow-deeps','onyxias-lair']:
        p = os.path.join(SITE, raid, 'i18n.js')
        if not os.path.exists(p):
            problems.append((raid, 'MISSING_I18N'))
            continue
        raw = Path(p).read_bytes()
        try:
            txt = raw.decode('utf-8')
        except UnicodeDecodeError as e:
            problems.append((raid, f'I18N_NOT_UTF8: {e}'))
            continue
        prefix='window.__WF_I18N__ = Object.assign(window.__WF_I18N__||{}, '
        s=txt[len(prefix):].rstrip()
        if s.endswith(';'): s=s[:-1].rstrip()
        if s.endswith(')'): s=s[:-1].rstrip()
        try:
            b=json.loads(s)
        except Exception as e:
            problems.append((raid, f'I18N_JSON_INVALID: {e}'))
            continue
        walk(b, raid, problems)

    # dedupe
    seen=set(); uniq=[]
    for p in problems:
        k=str(p)
        if k in seen: continue
        seen.add(k); uniq.append(p)

    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    print(f'PROBLEMS: {len(uniq)}')
    for ctx,msg in uniq[:120]:
        print('-', ctx, '::', msg)
    return 1 if uniq else 0

if __name__ == '__main__':
    sys.exit(main())

