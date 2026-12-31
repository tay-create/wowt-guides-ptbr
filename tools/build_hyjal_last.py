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

build('stillwind',
 {"name":"Rastreador Ventofirme","tab":"Ventofirme","order":"Tiros, armadilhas e vento","face":"img/stillwind/boss-face.png","subtitle":"Cume Hyjal, Picos do Sul","gate_line":"Multi-Shot, armadilhas, sangramentos e o vento, passo a passo","end_title":"Esse é o Rastreador Ventofirme","end_line":"Fique longe do tank; cure os sangramentos e o tank a cada troca para fogo. Saia do Multi-Shot; saia da sua armadilha; enfrente o vento em uma poça de gelo. Troque no Pierce Armor ou em 2 stacks; mate antes do berserk.","foot":"","biome":["Nevado","Montanha"]},
 [
  {"t":"Rastreador Ventofirme","sub":"Cume Hyjal, Picos do Sul","short":"Multi-Shot, armadilhas, sangramentos e vento","li":["Um cume e um <b>vento</b> que pode te soprar para fora","Saia do <b>Multi-Shot</b>; saia das <b>armadilhas</b>; cure os sangramentos","Quando vier o Vento: fique em uma <b>poça de gelo</b>"]},
  {"t":"Posições","sub":"O pull","short":"Melee atrás dele, nunca na frente","li":["Dois tanks; o tank vira ele para longe da raid","Melee <b>atrás dele, nunca na frente</b>","Ranged 12–18 yd a sudeste, um pouco separados; healers entre eles","Fora da borda do cume: um vento forte pode te jogar para fora"]},
  {"t":"Lâmina Ardente","sub":"Enquanto as armas dele queimam","short":"Nunca fique na frente","li":["Acerta o tank <b>e todos a 5 yd do tank</b>: ~3.000","O tank dele fica na frente: <b>nunca fique na frente</b>","Melee <b>atrás dele</b>, longe do tank"]},
  {"t":"Farpas Serrilhadas","sub":"Em 0:16, 1:02, 1:23, 1:48","short":"Cure os sangramentos","li":["Sangramento em 5: ~2.100, depois ~840 a cada 3 s por 15 s","Healers: mantenham os sangrando cheios"]},
  {"t":"Tiro Múltiplo","sub":"0:11, 0:32, duas vezes em cada metade de fogo","short":"Saia do cone para o lado","li":["Mira no ponto de um jogador","Depois um cone por 4 s: ~850 por segundo","Dentro dele: <b>saia para o lado</b>"]},
  {"t":"Metade de gelo","sub":"A partir de 0:46","short":"Troque no Pierce Armor ou 2 stacks","li":["<b>Lâmina Gélida</b> acumula no tank, cada stack ticando mais forte","<b>Perfurar Armadura</b> em ~1:02 e 23 s depois: o outro tank provoca","Sem Pierce Armor ativo: <b>troque em 2 stacks</b>"]},
  {"t":"Flecha Congelante","sub":"A partir de 0:55, cerca de a cada 17 s no gelo","short":"Saia da armadilha em 3 s","li":["Uma armadilha sob alguns jogadores, arma em 3 s","<b>Saia da sua</b> ou congela você por 6 s","Uma armadilha dispara uma vez e deixa uma poça de gelo; armadilhas não ativadas ficam"]},
  {"t":"Vento Uivante","sub":"Em 1:00 e 1:29","short":"Ande contra ele, em uma poça de gelo","li":["Um <b>Vento</b> do norte, leste ou oeste: lado aleatório cada vez","Empurrão leve: <b>ande contra ele</b>; cerca de 7 s depois, empurrão forte para longe dele","Um jogador designado dispara uma armadilha no meio: <b>fique na poça de gelo dela</b>"]},
  {"t":"Fogo de novo","sub":"Em 1:32 e 3:04","short":"Encha o tank antes","li":["A troca acerta mais forte no tank","Stacks de gelo ainda ticando quando a <b>Lâmina Ardente</b> começa","<b>Multi-Shot</b> duas vezes: saia dos cones"]},
  {"t":"Enrage","sub":"Aos 15% de vida; berserk ~4:30","short":"Cooldowns; mate antes de 4:30","li":["Enfurece aos 15% de vida: <b>guarde cooldowns</b> para isso","Berserk por volta de 4:30: a raid não sobrevive","Mate ele antes disso"]},
  {"t":"Resumo da luta","sub":"Resumo","short":"Tank, sangramentos, cones, armadilhas, vento","li":["Fique longe do tank; cure os sangramentos e o tank a cada troca para fogo","Saia do Multi-Shot; saia da sua armadilha; enfrente o vento em uma poça de gelo","Troque no Pierce Armor ou em 2 stacks; mate antes do berserk"]}
 ],
 {
  "intro":["Rastreador Ventofirme luta em um cume com um vento que pode te soprar para fora.","Saia do Multi-Shot, saia das armadilhas, cure os sangramentos e, quando o vento vier, fique em uma poça de gelo."],
  "pos":["Dois tanks; o tank vira ele para longe da raid.","Melee atrás dele, nunca na frente. Ranged 12–18 jardas a sudeste, um pouco separados; healers entre eles.","Fora da borda do cume um vento forte pode te jogar para fora."],
  "blade":["Enquanto as armas dele queimam, Lâmina Ardente acerta o tank e todos a 5 jardas do tank por ~3.000.","O tank dele fica na frente: nunca fique na frente. Melee atrás dele, longe do tank."],
  "barb":["Farpas Serrilhadas aplicam sangramento em 5: ~2.100 e depois ~840 a cada 3 segundos por 15 segundos.","Healers, mantenham os sangrando cheios."],
  "multi":["Multi-Shot mira no ponto de um jogador e depois cria um cone por 4 segundos, causando ~850 por segundo.","Se estiver dentro, saia para o lado."],
  "frost":["Na metade de gelo, Lâmina Gélida acumula no tank e cada stack tica mais forte.","Perfurar Armadura acontece em ~1:02 e 23 segundos depois: o outro tank provoca. Sem Pierce Armor ativo, troque em 2 stacks."],
  "arrow":["Flecha Congelante coloca uma armadilha sob alguns jogadores; arma em 3 segundos.","Saia da sua ou congela você por 6 segundos. Uma armadilha dispara uma vez e deixa uma poça de gelo; as não ativadas ficam."],
  "howl":["Vento Uivante vem do norte, leste ou oeste: lado aleatório cada vez.","Empurrão leve: ande contra ele; cerca de 7 segundos depois vem um empurrão forte para longe dele.","Um jogador designado dispara uma armadilha no meio: fique na poça de gelo dela."],
  "fire":["A troca para fogo acerta mais forte no tank.","Os stacks de gelo ainda podem estar ticando quando a Lâmina Ardente começa. Multi-Shot duas vezes: saia dos cones."],
  "enrage":["Enfurece aos 15% de vida: guarde cooldowns para isso.","Berserk por volta de 4:30: a raid não sobrevive. Mate antes disso."],
  "recap":["Fique longe do tank; cure os sangramentos e o tank a cada troca para fogo.","Saia do Multi-Shot; saia da sua armadilha; enfrente o vento em uma poça de gelo.","Troque no Pierce Armor ou em 2 stacks; mate antes do berserk."]
 },
 {
  "intro":["Rastreador Ventofirme luta em um cume com um vento que pode te soprar para fora.","Saia do Multi-Shot, saia das armadilhas, cure os sangramentos e, quando o vento vier, fique em uma poça de gelo."],
  "pos":["Dois tanks; o tank vira ele para longe da raid.","Melee atrás dele, nunca na frente. Ranged 12–18 jardas a sudeste, um pouco separados; healers entre eles.","Fora da borda do cume um vento forte pode te jogar para fora."],
  "blade":["Enquanto as armas dele queimam, Lâmina Ardente acerta o tank e todos a 5 jardas do tank por ~3.000.","O tank dele fica na frente: nunca fique na frente. Melee atrás dele, longe do tank."],
  "barb":["Farpas Serrilhadas aplicam sangramento em 5: ~2.100 e depois ~840 a cada 3 segundos por 15 segundos.","Healers, mantenham os sangrando cheios."],
  "multi":["Multi-Shot mira no ponto de um jogador e depois cria um cone por 4 segundos, causando ~850 por segundo.","Se estiver dentro, saia para o lado."],
  "frost":["Na metade de gelo, Lâmina Gélida acumula no tank e cada stack tica mais forte.","Perfurar Armadura acontece em ~1:02 e 23 segundos depois: o outro tank provoca. Sem Pierce Armor ativo, troque em 2 stacks."],
  "arrow":["Flecha Congelante coloca uma armadilha sob alguns jogadores; arma em 3 segundos.","Saia da sua ou congela você por 6 segundos. Uma armadilha dispara uma vez e deixa uma poça de gelo; as não ativadas ficam."],
  "howl":["Vento Uivante vem do norte, leste ou oeste: lado aleatório cada vez.","Empurrão leve: ande contra ele; cerca de 7 segundos depois vem um empurrão forte para longe dele.","Um jogador designado dispara uma armadilha no meio: fique na poça de gelo dela."],
  "fire":["A troca para fogo acerta mais forte no tank.","Os stacks de gelo ainda podem estar ticando quando a Lâmina Ardente começa. Multi-Shot duas vezes: saia dos cones."],
  "enrage":["Enfurece aos 15% de vida: guarde cooldowns para isso.","Berserk por volta de 4:30: a raid não sobrevive. Mate antes disso."],
  "recap":["Fique longe do tank; cure os sangramentos e o tank a cada troca para fogo.","Saia do Multi-Shot; saia da sua armadilha; enfrente o vento em uma poça de gelo.","Troque no Pierce Armor ou em 2 stacks; mate antes do berserk."]
 })
