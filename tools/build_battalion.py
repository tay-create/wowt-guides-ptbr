import os
import json, os, copy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "scripts"
OUT = ROOT / "scripts_pt"
def build(gid, meta_pt, steps_pt, se_pt, ph_pt):
    meta=json.load(open(os.path.join(S,f"{gid}.meta.json"),'r',encoding='utf-8'))
    tim=json.load(open(os.path.join(S,f"{gid}.en.tim.json"),'r',encoding='utf-8'))['tim']
    tips=json.load(open(os.path.join(S,f"{gid}.tips.json"),'r',encoding='utf-8'))
    meta_pt.setdefault('av', meta.get('av',''))
    meta_pt.setdefault('face', meta.get('face',''))
    new_tim=[]
    for step in tim:
        ns=copy.deepcopy(step); sid=step['id']
        if sid in se_pt:
            for i,se in enumerate(ns.get('se',[])):
                if i < len(se_pt[sid]): se[2]=se_pt[sid][i]
        if sid in ph_pt:
            for i,ph in enumerate(ns.get('ph',[])):
                if i < len(ph_pt[sid]): ph[2]=ph_pt[sid][i]
        elif sid in se_pt:
            pts=se_pt[sid]
            for i,ph in enumerate(ns.get('ph',[])):
                if i < len(pts): ph[2]=pts[i]
        new_tim.append(ns)
    out={'gid':gid,'meta':meta_pt,'steps':steps_pt,'tips':tips,'tim':new_tim}
    Path(OUT).mkdir(parents=True, exist_ok=True)
    open(os.path.join(str(OUT),f'{gid}.pt.json'),'w',encoding='utf-8').write(json.dumps(out,ensure_ascii=False,indent=2))
    print('ok',gid)

build('battalion',
 {"name":"Batalhão Perdido no Tempo","tab":"Batalhão","order":"Três bosses se revezam","face":"img/boss-face.png","subtitle":"Cume Hyjal, Labirinto Verdejante","gate_line":"Vaelorian, Basaltus e Astraea, passo a passo","end_title":"Esse é o Batalhão Perdido no Tempo","end_line":"Todos os três bosses onde os Arqueiros param. Troque no Chaos Brand; leve o fogo para o norte. Melee mata os Arqueiros; espalhe-se na Metamorfose. Veja para onde o Basaltus está virado. Dissipe a Flor; quebre o Aegis; finalize cada boss.","foot":"","biome":["Floresta","Montanha"]},
 [
  {"t":"Batalhão Perdido no Tempo","sub":"Cume Hyjal, Labirinto Verdejante","short":"Três bosses se revezam","li":["<b>Vaelorian</b>, <b>Basaltus</b>, depois <b>Astraea</b>, cada um com tropas","Depois os três voltam, um por vez","Cada um com a vida que tinha sobrando"]},
  {"t":"Posições","sub":"O pull","short":"Todos os três onde os Arqueiros param","li":["Dois tanks; os três bosses são tankados <b>onde os Arqueiros e a Caçadora param</b>, logo dentro da abertura oeste","Vaelorian virado para longe da raid, melee atrás dele","Ranged e healers ~25 yd a <b>leste</b> dele"]},
  {"t":"A troca","sub":"Em ~45%, depois ~12 s juntos","short":"Tank livre pega o novo boss","li":["O próximo boss entra em ~45% do atual","O <b>tank livre</b> pega ele na hora","O boss antigo sai ~12 s depois: continue batendo, ele volta com essa vida"]},
  {"t":"Vaelorian","sub":"Chaos Brand, Fel Kindling","short":"Troque no Brand; fogo para o norte","li":["<b>Chaos Brand</b>: o tank dele queima por 8 s e deixa <b>Fel Fire</b> onde andar","<b>Troque tanks</b>: o outro provoca e mantém ele no lugar","O tank marcado coloca o fogo em linha <b>para o norte</b>, longe da raid; fica ~30 s","<b>Fel Kindling</b>: magia em 5 jogadores, dissipe"]},
  {"t":"As tropas","sub":"A partir de ~0:20","short":"Arqueiros ao lado do boss: melee mata","li":["2 <b>Arqueiros</b> e uma <b>Caçadora</b> pela <b>abertura oeste</b>","Os Arqueiros param <b>bem ao lado do boss</b> e atiram; <b>Flecha Perdida no Tempo</b> acerta qualquer um","Eles nunca vêm até você: <b>melee mata primeiro</b>, sem sair do boss","O off-tank segura a Caçadora; a <b>Glaive</b> dela ricocheteia em até 5"]},
  {"t":"Metamorfose","sub":"~35 s na vez dele","short":"Normalmente breve; espalhe-se","li":["Cerca de 35 s depois: vira demônio, normalmente por poucos segundos","A cada 1–2 s acerta alguns jogadores, inclusive ranged, cerca de 1.300","Cada acerto respinga em quem estiver perto: <b>espalhem-se de leve</b>"]},
  {"t":"Basaltus","sub":"Maldição, Onda de Avalanche, tropas","short":"Mesmo lugar; decurse; cure","li":["Quando ele entra, o tank livre pega e tanka <b>no mesmo ponto</b>","<b>Maldição da Montanha</b>: decurse","<b>Onda de Avalanche</b>: cast de 4 s, todos, ~650, depois ~950","O <b>Druida da Garra</b> e os <b>Rebentos</b> vão para o off-tank"]},
  {"t":"Arremesso de Pedra","sub":"Uma linha saindo do Basaltus","short":"Rola para onde ele está virado","li":["Rola <b>reto na direção em que ele está virado</b>, rápido","~1.900 em todos no caminho","Rápido? Fique perto e <b>passe por dentro dele</b>. Se não, fique longe e espalhe","Nunca em linha ou agrupado"]},
  {"t":"Astraea","sub":"Rasgo Fásico, Flor Arcana, uma Dríade","short":"Dissipe a Flor; mate as tropas","li":["<b>Rasgo Fásico</b> no tank dela a cada 6–10 s, ~850","<b>Flor Arcana</b>: marca de 5 s, dissipe; se ficar, ~3.000 e uma flor por um minuto","Uma <b>Dríade</b>, um <b>Arqueiro</b> e um <b>Rebento</b>: um tank segura Dríade e Rebento perto dela; mate os três. <b>Lança Envenenada</b> desacelera: cure"]},
  {"t":"Égide Prismática","sub":"Um escudo de 60.000","short":"Todos quebram o escudo","li":["Um escudo de 60.000 na Astraea","A partir de 5 s, a cada 2 s: um jogador e quem estiver perto, ~2.200","<b>Fiquem a alguns metros</b> e todos continuem dando dano para quebrar"]},
  {"t":"Segundas rodadas","sub":"Astraea em ~45%","short":"Pegue o Vaelorian; finalize cada um","li":["Vaelorian volta com a vida que tinha: <b>pegue na hora</b>","<b>Chaos Brand</b> primeiro: se ninguém puder provocar, coloque o fogo em local seguro","Depois cada boss volta <b>só quando o anterior morrer</b>: finalize cada um","Tropas cerca de uma vez por minuto: um <b>terceiro tank</b> pode pegá-las"]},
  {"t":"Resumo da luta","sub":"Resumo","short":"Ponto dos Arqueiros, troque, fogo norte, desvie, finalize","li":["Os três bosses onde os Arqueiros param","Troque no Chaos Brand; leve o fogo para o norte","Melee mata os Arqueiros; espalhe-se de leve na Metamorfose","Veja para onde o Basaltus está virado","Dissipe a Flor; quebre o Aegis; finalize cada boss"]}
 ],
 {
  "intro":["Batalhão Perdido no Tempo traz Vaelorian, Basaltus e depois Astraea, cada um com tropas.","Depois os três voltam, um por vez, cada um com a vida que tinha sobrando."],
  "pos":["Dois tanks; os três bosses são tankados onde os Arqueiros e a Caçadora param, logo dentro da abertura oeste.","Vaelorian virado para longe da raid, melee atrás dele.","Ranged e healers ~25 jardas a leste dele."],
  "relay":["O próximo boss entra em ~45% do atual. O tank livre pega ele na hora.","O boss antigo sai ~12 segundos depois: continue batendo, ele volta com essa vida."],
  "vael":["Chaos Brand faz o tank dele queimar por 8 segundos e deixar Fel Fire onde andar.","Troque tanks: o outro provoca e mantém ele no lugar. O tank marcado coloca o fogo em linha para o norte, longe da raid.","Fel Kindling é magia em 5 jogadores, dissipe."],
  "troops":["2 Arqueiros e uma Caçadora entram pela abertura oeste.","Os Arqueiros param bem ao lado do boss e atiram; Flecha Perdida no Tempo acerta qualquer um.","Eles nunca vêm até você: melee mata primeiro, sem sair do boss. O off-tank segura a Caçadora."],
  "meta":["Cerca de 35 segundos depois ele vira demônio, normalmente por poucos segundos.","A cada 1–2 segundos acerta alguns jogadores, inclusive ranged, cerca de 1.300. Cada acerto respinga em quem estiver perto: espalhem-se de leve."],
  "basal":["Quando ele entra, o tank livre pega e tanka no mesmo ponto.","Maldição da Montanha: decurse. Onda de Avalanche: cast de 4 segundos, acerta todos por ~650 e depois ~950.","O Druida da Garra e os Rebentos vão para o off-tank."],
  "boulder":["O pedregulho rola reto na direção em que ele está virado, rápido, causando ~1.900 em todos no caminho.","Se for rápido, fique perto e passe por dentro dele. Se não, fique longe e espalhe. Nunca em linha ou agrupado."],
  "astr":["Rasgo Fásico no tank dela a cada 6–10 segundos, ~850.","Flor Arcana: marca de 5 segundos, dissipe; se ficar, ~3.000 e uma flor por um minuto.","Uma Dríade, um Arqueiro e um Rebento: um tank segura Dríade e Rebento perto dela; mate os três."],
  "aegis":["Égide Prismática coloca um escudo de 60.000 na Astraea.","A partir de 5 segundos, a cada 2 segundos, acerta um jogador e quem estiver perto por ~2.200.","Fiquem a alguns metros e todos continuem dando dano para quebrar."],
  "round2":["Vaelorian volta com a vida que tinha: pegue na hora.","Chaos Brand primeiro: se ninguém puder provocar, coloque o fogo em local seguro.","Depois cada boss volta só quando o anterior morrer: finalize cada um. Tropas cerca de uma vez por minuto."],
  "recap":["Os três bosses onde os Arqueiros param.","Troque no Chaos Brand; leve o fogo para o norte.","Melee mata os Arqueiros; espalhe-se de leve na Metamorfose.","Veja para onde o Basaltus está virado. Dissipe a Flor; quebre o Aegis; finalize cada boss."]
 },
 {
  "intro":["Batalhão Perdido no Tempo traz Vaelorian, Basaltus e depois Astraea, cada um com tropas.","Depois os três voltam, um por vez, cada um com a vida que tinha sobrando."],
  "pos":["Dois tanks; os três bosses são tankados onde os Arqueiros e a Caçadora param, logo dentro da abertura oeste.","Vaelorian virado para longe da raid, melee atrás dele.","Ranged e healers ~25 jardas a leste dele."],
  "relay":["O próximo boss entra em ~45% do atual. O tank livre pega ele na hora.","O boss antigo sai ~12 segundos depois: continue batendo, ele volta com essa vida."],
  "vael":["Chaos Brand faz o tank dele queimar por 8 segundos e deixar Fel Fire onde andar.","Troque tanks: o outro provoca e mantém ele no lugar. O tank marcado coloca o fogo em linha para o norte, longe da raid.","Fel Kindling é magia em 5 jogadores, dissipe."],
  "troops":["2 Arqueiros e uma Caçadora entram pela abertura oeste.","Os Arqueiros param bem ao lado do boss e atiram; Flecha Perdida no Tempo acerta qualquer um.","Eles nunca vêm até você: melee mata primeiro, sem sair do boss. O off-tank segura a Caçadora."],
  "meta":["Cerca de 35 segundos depois ele vira demônio, normalmente por poucos segundos.","A cada 1–2 segundos acerta alguns jogadores, inclusive ranged, cerca de 1.300. Cada acerto respinga em quem estiver perto: espalhem-se de leve."],
  "basal":["Quando ele entra, o tank livre pega e tanka no mesmo ponto.","Maldição da Montanha: decurse. Onda de Avalanche: cast de 4 segundos, acerta todos por ~650 e depois ~950.","O Druida da Garra e os Rebentos vão para o off-tank."],
  "boulder":["O pedregulho rola reto na direção em que ele está virado, rápido, causando ~1.900 em todos no caminho.","Se for rápido, fique perto e passe por dentro dele. Se não, fique longe e espalhe. Nunca em linha ou agrupado."],
  "astr":["Rasgo Fásico no tank dela a cada 6–10 segundos, ~850.","Flor Arcana: marca de 5 segundos, dissipe; se ficar, ~3.000 e uma flor por um minuto.","Uma Dríade, um Arqueiro e um Rebento: um tank segura Dríade e Rebento perto dela; mate os três."],
  "aegis":["Égide Prismática coloca um escudo de 60.000 na Astraea.","A partir de 5 segundos, a cada 2 segundos, acerta um jogador e quem estiver perto por ~2.200.","Fiquem a alguns metros e todos continuem dando dano para quebrar."],
  "round2":["Vaelorian volta com a vida que tinha: pegue na hora.","Chaos Brand primeiro: se ninguém puder provocar, coloque o fogo em local seguro.","Depois cada boss volta só quando o anterior morrer: finalize cada um. Tropas cerca de uma vez por minuto."],
  "recap":["Os três bosses onde os Arqueiros param.","Troque no Chaos Brand; leve o fogo para o norte.","Melee mata os Arqueiros; espalhe-se de leve na Metamorfose.","Veja para onde o Basaltus está virado. Dissipe a Flor; quebre o Aegis; finalize cada boss."]
 })
