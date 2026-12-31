import json, os, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

base = ROOT / "scripts_pt"
# These replacements handle broken encoding (? or replacement chars)
REPLACEMENTS = [
    # specific broken words/phrases
    ("Posi\u00e7\u00f5es", "Posições"),  # just in case
    # broken -> correct (broken char often becomes ? or \ufffd)
    ("Posi??es", "Posições"),
    ("Posi\u00e7?es", "Posições"),
    ("Sintoniza??o", "Sintonização"),
    ("Expuls?o", "Expulsão"),
    ("Ametista Inst?vel", "Ametista Instável"),
    ("f?sico", "físico"),
    ("at\u00e9", "até"),
    ("Atr?s", "Atrás"),
    ("atr?s", "atrás"),
    ("N?o", "Não"),
    ("n?o", "não"),
    ("S? d?", "Só dê"),
    ("s? ", "só "),
    ("est?", "está"),
    ("voc?", "você"),
    ("tamb?m", "também"),
    ("?rea", "área"),
    ("n?vel", "nível"),
    ("ningu?m", "ninguém"),
    ("j? ", "já "),
    ("pr?ximo", "próximo"),
    ("vis?o", "visão"),
    ("po?a", "poça"),
    ("po?as", "poças"),
    ("ch?o", "chão"),
    ("B?n??o", "Bênção"),
    ("B?ns?o", "Bênção"),
    ("ac?mulos", "acúmulos"),
    ("ac?mulo", "acúmulo"),
    ("Respira??o", "Respiração"),
    ("posi??o", "posição"),
    ("Erup??o", "Erupção"),
    ("Perfur??o", "Perfuração"),
    ("dire??o", "direção"),
    ("L?grimas", "Lágrimas"),
    ("L?grima", "Lágrima"),
    ("come?ar", "começar"),
    ("come?a", "começa"),
    ("recome?a", "recomeça"),
    ("Provoca??o", "Provocação"),
    ("provoca??o", "provocação"),
    ("al?m", "além"),
    ("f?cil", "fácil"),
    ("F?cil", "Fácil"),
    ("defini??o", "definição"),
    ("sele??o", "seleção"),
    ("configura??o", "configuração"),
    ("execu??o", "execução"),
    ("op??o", "opção"),
    ("Op??o", "Opção"),
    ("padr?o", "padrão"),
    ("aten??o", "atenção"),
    ("Invoca??o", "Invocação"),
    ("Prote??o", "Proteção"),
    ("a??o", "ação"),
    ("Hidr?ulica", "Hidráulica"),
    ("sequ?ncia", "sequência"),
    ("per?odo", "período"),
    ("m?ltiplos", "múltiplos"),
    ("pr?prio", "próprio"),
    ("r?pido", "rápido"),
    ("r?pida", "rápida"),
    ("d? ", "dá "),
    ("d?o", "dão"),
    ("m?ximo", "máximo"),
    ("m?nimo", "mínimo"),
    ("dispon?vel", "disponível"),
    ("poss?vel", "possível"),
    ("in?cio", "início"),
    ("In?cio", "Início"),
    ("ap?s", "após"),
    ("at? ", "até "),
    ("sa?da", "saída"),
    ("p?blico", "público"),
    ("cr?tico", "crítico"),
    ("autom?tico", "automático"),
    ("est? ", "está "),
    ("her?i", "herói"),
    ("?ltimo", "último"),
    ("?nica", "única"),
    ("?nico", "único"),
    ("m?dio", "médio"),
    ("m?dia", "média"),
    ("p?gina", "página"),
    ("?ndices", "índices"),
    ("?ndice", "índice"),
    ("v?o", "vão"),
    ("ent?o", "então"),
    ("s?o", "são"),
    ("dist?ncia", "distância"),
    ("corr? ", "corrê "),
    ("? ", "é "),
]

def repair_str(s):
    if not isinstance(s, str):
        return s
    for a, b in REPLACEMENTS:
        s = s.replace(a, b)
    # generic: letter + ? + letter where ? is likely a broken accented char
    # handle common patterns
    s = s.replace("S\u00e3o", "São")  # already ok but keep
    # Try to fix remaining ? that are clearly broken (between lowercase letters)
    # but avoid legit question marks
    def fix_question(m):
        before = m.group(1)
        after = m.group(2)
        # common mappings based on context heuristics
        pair = before + '?' + after
        # can't guess perfectly, but handle frequent cases
        return m.group(0)
    # Leave remaining ? alone - better than guessing wrong
    return s

def walk(obj):
    if isinstance(obj, str):
        return repair_str(obj)
    if isinstance(obj, list):
        return [walk(x) for x in obj]
    if isinstance(obj, dict):
        return {k: walk(v) for k, v in obj.items()}
    return obj

for fn in sorted(os.listdir(base)):
    if not fn.endswith('.pt.json'):
        continue
    p = os.path.join(base, fn)
    d = json.load(open(p, 'r', encoding='utf-8'))
    d2 = walk(d)
    s = json.dumps(d2, ensure_ascii=False, indent=2)
    # report remaining suspicious ?
    remaining = []
    for i, c in enumerate(s):
        if c == '?':
            ctx = s[max(0,i-20):i+25]
            if not any(x in ctx for x in ['"?', '?"', ')?', 's ?']): # rough filter
                pass
    open(p, 'w', encoding='utf-8').write(s)
    print('repaired', fn)

# also repair onyxia in i18n
i18n = r"site\onyxias-lair\i18n.js"
if os.path.exists(i18n):
    raw = open(i18n, 'r', encoding='utf-8').read()
    for a,b in REPLACEMENTS:
        raw = raw.replace(a,b)
    open(i18n, 'w', encoding='utf-8').write(raw)
    print('repaired onyxia i18n')
