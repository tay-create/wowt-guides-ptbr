import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

base = ROOT / "scripts_pt"
targets = ["bandalar.pt.json","battalion.pt.json","dellynar.pt.json","gharalis.pt.json","haunted.pt.json","sylvestris.pt.json","umbrinoth.pt.json","wildking.pt.json"]

fixes = [
("Ap?s","Após"),("At?","Até"),("Ca?adores","Caçadores"),("D?","Dá"),("Doen?a","Doença"),("Ent?o","Então"),
("F?tido","Fétido"),("Fa?a","Faça"),("fa?a","faça"),("fa?am","façam"),("Gra?a","Graça"),("Inexor?vel","Inexorável"),
("Inst?vel","Instável"),("J?","Já"),("Legi?o","Legião"),("Maldi??o","Maldição"),("maldi??o","maldição"),("maldi??es","maldições"),
("Ningu?m","Ninguém"),("Op??o","Opção"),("Po?as","Poças"),("Resist?ncia","Resistência"),("Ru?na","Ruína"),
("Tr?s","Três"),("tr?s","três"),("Voc?","Você"),("alcan?a","alcança"),("alcan?ar","alcançar"),("algu?m","alguém"),
("amea?a","ameaça"),("avan?a","avança"),("come?o","começo"),("conjura??o","conjuração"),("dem?nios","demônios"),("des?a","desça"),
("hor?rio","horário"),("l?","lá"),("m?gica","mágica"),("mant?m","mantém"),("necess?rio","necessário"),
("posi??es","posições"),("Posi??es","Posições"),("pr?xima","próxima"),("resist?ncias","resistências"),
("ven?a","vença"),("vit?ria","vitória"),("v?nculo","vínculo"),("d?o","dão"),("d? ","dá "),
("n?o","não"),("N?o","Não"),("s?o","são"),("ent?o","então"),("est?o","estão"),("est?","está"),
("atr?s","atrás"),("atrav?s","através"),("tamb?m","também"),("voc?","você"),("ningu?m","ninguém"),
("j?","já"),("al?m","além"),("ch?o","chão"),("po?a","poça"),("po?as","poças"),("?rea","área"),
("pr?ximo","próximo"),("Pr?ximo","Próximo"),("vis?o","visão"),("sa?da","saída"),("f?sico","físico"),
("r?pido","rápido"),("R?pido","Rápido"),("m?ximo","máximo"),("m?dio","médio"),("dif?cil","difícil"),
("?ltimo","último"),("?ltima","última"),("?nico","único"),("?nica","única"),("in?cio","início"),
("come?ar","começar"),("come?a","começa"),("her?i","herói"),("n?vel","nível"),("for?a","força"),("For?a","Força"),
("Can??o","Canção"),("Crep?sculo","Crepúsculo"),("Esp?ritos","Espíritos"),("Esp?rito","Espírito"),
("rel?mpago","relâmpago"),("Rel?mpago","Relâmpago"),("Prism?tica","Prismática"),("?gide","Égide"),
("V?nculo","Vínculo"),("T?mulo","Túmulo"),("P?ntano","Pântano"),("Subterr?neo","Subterrâneo"),("Vulc?nico","Vulcânico"),
("b?nus","bônus"),("n?mero","número"),("ca?tico","caótico"),("Ca?tico","Caótico"),("Aben?oad","Abençoad"),
("M?e","Mãe"),("Guardi?o","Guardião"),("Anci?o","Ancião"),("n?voa","névoa"),("F?ria","Fúria"),
("P?trido","Pútrido"),("p?trido","pútrido"),("dist?ncia","distância"),("diferen?a","diferença"),
("Ra?zes","Raízes"),("ra?zes","raízes"),("enra?za","enraíza"),("enra?zados","enraizados"),("enraizado","enraizado"),
("canaliza??o","canalização"),("Sintoniza??o","Sintonização"),("Expuls?o","Expulsão"),("Invoca??o","Invocação"),
("Perfur??o","Perfuração"),("Erup??o","Erupção"),("Respira??o","Respiração"),("Provoca??o","Provocação"),("provoca??o","provocação"),
("B?n??o","Bênção"),("ac?mulos","acúmulos"),("ac?mulo","acúmulo"),("Hidr?ulica","Hidráulica"),("L?grimas","Lágrimas"),("L?grima","Lágrima"),
("C?us","Céus"),("c?us","céus"),("m?o","mão"),("m?os","mãos"),("p? ","pé "),("v?o","vão"),("p?de","pode"),
("at?","até"),("s?","só"),("h?","há"),("v?","vá"),("j?","já"),("l?","lá"),("d?","dá"),
]

for fn in targets:
    p = os.path.join(base, fn)
    s = open(p, 'r', encoding='utf-8').read()
    orig = s
    for a, b in fixes:
        s = s.replace(a, b)
    if s != orig:
        open(p, 'w', encoding='utf-8').write(s)
        bad = sum(1 for i,c in enumerate(s) if c=='?' and i>0 and s[i-1].isalpha())
        print('fixed', fn, 'remaining', bad)
    else:
        bad = sum(1 for i,c in enumerate(s) if c=='?' and i>0 and s[i-1].isalpha())
        print('nochange', fn, 'remaining', bad)
