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

build('ancientofdecay',
 {"name":"Ancião da Decomposição","tab":"Ancião da Decomposição","order":"Esporos e doença","face":"img/ancientofdecay/boss-face.png","subtitle":"Cume Hyjal, Entrada","gate_line":"Micose, Sopro Podre e cogumelos, passo a passo","end_title":"Esse é o Ancião da Decomposição","end_line":"Tanke na borda; dissipe atrás dele; troque a cada sopro; mova em sentido horário.","foot":"","biome":["Floresta","Montanha"]},
 [
  {"t":"Ancião da Decomposição","sub":"Cume Hyjal, Entrada","short":"Doença, sopro, cogumelos","li":["<b>Micose</b> na raid, <b>Sopro Podre</b> nos tanks","<b>Putrefação</b>: cogumelos a cada 51 s","Dois tanks"]},
  {"t":"Posições","sub":"O pull","short":"Na borda; 4 pontos, sentido horário","li":["Tankeie na <b>borda</b> da sala, nunca no meio","Tank principal vira ele para longe da raid; off-tank ao lado","Melee atrás dele; ranged e healers ~20 yd atrás","Ele se move muito: <b>sentido horário</b>, pelo menos 4 pontos pela sala"]},
  {"t":"Golpe Pútrido","sub":"0:08, depois a cada ~13 s","short":"Pancada forte no tank principal","li":["Uma pancada forte no tank principal, ~3.300","A cada ~13 s","Mantenha o tank cheio"]},
  {"t":"Micose","sub":"A cada ~12 s, em 3 jogadores","short":"Saia por trás, avise e dissipe","li":["Doença: ~180 por segundo até ser limpa","Limpar deixa uma mancha de pequenos cogumelos <b>laranja</b>: difícil de ver, fica a luta inteira","Pisar na mancha e você pega também","Portadores saem <b>por trás dele</b>, evitando manchas antigas, e então <b>pedem para dissipar</b>","Cada dispel deixa <b>Marcado por Esporos</b>: +20% de dano de Natureza recebido por stack","<b>Nunca</b> use Totem de Limpeza de Doenças ou Abolish Disease"]},
  {"t":"Sopro Podre","sub":"A cada ~18 s","short":"Troca de tank a cada sopro","li":["Mecânica de <b>troca de tank</b>: cone frontal no tank","25% menos cura recebida por stack","<b>Troque a provocação após cada sopro</b>","Ninguém mais na frente"]},
  {"t":"Putrefação","sub":"~0:29, canalização de 8 s","short":"Mãos para cima: ande no sentido horário","li":["As <b>mãos dele sobem</b>: canalização de 8 s","Cogumelos crescem sob todos; cada um estoura 5 s depois: ~2.000 perto dele","<b>A raid anda no sentido horário pela borda</b>, sem parar até limpar","Depois ele corre de volta para o tank, em chão limpo","Espalhem-se um pouco: deixa área limpa para os próximos portadores"]},
  {"t":"O ciclo","sub":"A cada 51 s","short":"De novo por volta de 1:20","li":["Putrefação de novo por volta de 1:20","Cada vez: siga no sentido horário, o boss pela borda","Manchas ficam <b>atrás de você</b>; chão limpo à frente"]},
  {"t":"Resumo da luta","sub":"Resumo","short":"Borda, atrás, troque, horário","li":["Tankeie na borda, virado para longe","Micose: saia por trás dele, contorne manchas antigas e dissipe","Troque após cada sopro","Continue andando no sentido horário até o último cogumelo estourar, depois espalhe um pouco","Nunca pise em uma mancha"]}
 ],
 {
  "intro":["O Ancião da Decomposição coloca uma doença na raid e um sopro com acúmulos nos tanks,","e a cada 51 segundos faz crescer cogumelos sob seus pés."],
  "pos":["Tankeie na borda da sala, nunca no meio.","O tank principal vira ele para longe da raid; o off-tank fica ao lado.","Melee atrás dele; ranged e healers cerca de 20 jardas atrás.","Ele se move muito: sentido horário, pelo menos 4 pontos pela sala."],
  "strike":["Golpe Pútrido é uma pancada forte no tank principal, cerca de 3.300.","Acontece a cada 13 segundos. Mantenha o tank cheio."],
  "mycosis":["Micose é uma doença: cerca de 180 por segundo até ser limpa.","Limpar deixa uma mancha de pequenos cogumelos laranja, difícil de ver, que fica a luta inteira. Pisar na mancha faz você pegar também.","Os portadores saem por trás dele, evitando manchas antigas, e então pedem para dissipar.","Cada dispel deixa Marcado por Esporos: +20% de dano de Natureza recebido por stack. Nunca use Totem de Limpeza de Doenças ou Abolish Disease."],
  "breath":["Sopro Podre é a mecânica de troca de tank: um cone frontal no tank que aplica 25% menos cura recebida por stack.","Troque a provocação após cada sopro. Ninguém mais fica na frente."],
  "putre":["Quando as mãos dele sobem, ele canaliza Putrefação por 8 segundos.","Cogumelos crescem sob todos; cada um estoura 5 segundos depois por cerca de 2.000 perto dele.","A raid anda no sentido horário pela borda, sem parar até limpar. Depois ele corre de volta para o tank, em chão limpo.","Espalhem-se um pouco para deixar área limpa para os próximos portadores."],
  "loop":["Putrefação acontece de novo por volta de 1:20.","Cada vez siga no sentido horário, com o boss pela borda. As manchas ficam atrás de você e o chão limpo à frente."],
  "recap":["Tankeie na borda, virado para longe.","Micose: saia por trás dele, contorne manchas antigas e dissipe.","Troque após cada sopro.","Continue andando no sentido horário até o último cogumelo estourar, depois espalhe um pouco. Nunca pise em uma mancha."]
 },
 {
  "intro":["O Ancião da Decomposição coloca uma doença na raid e um sopro com acúmulos nos tanks,","e a cada 51 segundos faz crescer cogumelos sob seus pés."],
  "pos":["Tankeie na borda da sala, nunca no meio.","O tank principal vira ele para longe da raid; o off-tank fica ao lado.","Melee atrás dele; ranged e healers cerca de 20 jardas atrás.","Ele se move muito: sentido horário, pelo menos 4 pontos pela sala."],
  "strike":["Golpe Pútrido é uma pancada forte no tank principal, cerca de 3.300.","Acontece a cada 13 segundos. Mantenha o tank cheio."],
  "mycosis":["Micose é uma doença: cerca de 180 por segundo até ser limpa.","Limpar deixa uma mancha de pequenos cogumelos laranja, difícil de ver, que fica a luta inteira. Pisar na mancha faz você pegar também.","Os portadores saem por trás dele, evitando manchas antigas, e então pedem para dissipar.","Cada dispel deixa Marcado por Esporos: +20% de dano de Natureza recebido por stack. Nunca use Totem de Limpeza de Doenças ou Abolish Disease."],
  "breath":["Sopro Podre é a mecânica de troca de tank: um cone frontal no tank que aplica 25% menos cura recebida por stack.","Troque a provocação após cada sopro. Ninguém mais fica na frente."],
  "putre":["Quando as mãos dele sobem, ele canaliza Putrefação por 8 segundos.","Cogumelos crescem sob todos; cada um estoura 5 segundos depois por cerca de 2.000 perto dele.","A raid anda no sentido horário pela borda, sem parar até limpar. Depois ele corre de volta para o tank, em chão limpo.","Espalhem-se um pouco para deixar área limpa para os próximos portadores."],
  "loop":["Putrefação acontece de novo por volta de 1:20.","Cada vez siga no sentido horário, com o boss pela borda. As manchas ficam atrás de você e o chão limpo à frente."],
  "recap":["Tankeie na borda, virado para longe.","Micose: saia por trás dele, contorne manchas antigas e dissipe.","Troque após cada sopro.","Continue andando no sentido horário até o último cogumelo estourar, depois espalhe um pouco. Nunca pise em uma mancha."]
 })

build('gloomlurker',
 {"name":"Velho Espreita-sombras","tab":"Espreita-sombras","order":"Horrores da névoa","face":"img/gloomlurker/boss-face.png","subtitle":"Cume Hyjal, Sub-bosque","gate_line":"O Foglurker, lamentos, Horrores e pancada, passo a passo","end_title":"Esse é o Velho Espreita-sombras","end_line":"Tanke na parede, segure o Foglurker, cure os lamentos, mate cada Horror.","foot":"","biome":["Floresta","Montanha"]},
 [
  {"t":"Velho Espreita-sombras","sub":"Cume Hyjal, Sub-bosque","short":"Foglurker, lamentos, Horrores, pancada","li":["Um <b>Foglurker</b> aparece cedo na luta","<b>Lamento Horrível</b> na raid","Um <b>Horror</b> a cada 44 s","<b>Golpe Lamentoso</b> empurra o tank para trás"]},
  {"t":"Posições","sub":"O pull","short":"Tank principal na parede; raid empilhada atrás","li":["Tank principal: com uma parede ou encosta nas costas","Ele fica virado para longe da raid","Todo o resto empilha atrás dele: a névoa esconde quem não estiver perto"]},
  {"t":"O Foglurker","sub":"Cedo na luta","short":"Um off-tank segura a luta inteira","li":["Ele aparece cedo na luta","Um <b>off-tank</b> pega ele e tanka o resto da luta","O off-tank pode procurar os Horrores levando ele junto","<b>Não ataque ele</b>: guarde dano para os Horrores"]},
  {"t":"Lamento Horrível","sub":"~0:18, depois a cada ~18 s","short":"Acerta todos em 30 yd","li":["~1.000 em todos dentro de 30 yd","Acerta a raid inteira","Healers: mantenham todos cheios entre os lamentos"]},
  {"t":"Suplicar às Brumas","sub":"0:33, depois a cada 44 s","short":"Off-tank acha e marca; matem","li":["Um <b>Horror</b> em um ponto aleatório; ele não se move; <b>Agonia Retorcida</b> a cada 3 s","O <b>off-tank</b> vai procurar e <b>marca</b> (marcador ou ping): todos trocam","Mantenha o tank principal marcado também","<b>Dois healers</b> ficam com o tank principal; todos os outros matam"]},
  {"t":"Névoa Renovadora","sub":"Horror a 30 yd dele","short":"Arraste o boss para longe","li":["Cura o Horror ~5.600 por segundo","Um Horror tão perto demora muito mais para morrer","Tank arrasta o boss para fora do alcance primeiro"]},
  {"t":"Golpe Lamentoso","sub":"0:35, depois a cada 35 s","short":"Empurrão: tank numa parede","li":["Empurra o tank para trás, até 40 yd em área aberta","Parede nas costas: ele mal se move","Sem perda de ameaça por enquanto: <b>sem taunt</b>"]},
  {"t":"O ciclo","sub":"Sem enrage","short":"Horrores em 1:17, 2:01, 2:44","li":["Horrores em 1:17, 2:01, 2:44","Lamento a cada ~18 s, Golpe a cada 35 s","Sem enrage"]},
  {"t":"Resumo da luta","sub":"Resumo","short":"Parede, Foglurker, lamentos, marque, Horrores","li":["Tankeie contra uma parede","Um off-tank segura o Foglurker e procura cada Horror","Marque o tank principal e cada Horror","Dois healers ficam; o resto mata cada Horror","Tire o boss de perto de um Horror próximo"]}
 ],
 {
  "intro":["O Velho Espreita-sombras luta acompanhado de um Foglurker que aparece cedo na luta.","Ele causa Lamento Horrível na raid, invoca um Horror a cada 44 segundos e usa Golpe Lamentoso que empurra o tank."],
  "pos":["O tank principal fica com uma parede ou encosta nas costas.","O boss vira para longe da raid.","Todo o resto empilha atrás dele: a névoa esconde quem não estiver perto."],
  "fog_add":["O Foglurker aparece cedo na luta.","Um off-tank pega ele e tanka o resto da luta. O off-tank pode procurar os Horrores levando ele junto.","Não ataque o Foglurker: guarde dano para os Horrores."],
  "wail":["Lamento Horrível causa cerca de 1.000 de dano em todos dentro de 30 jardas.","Acerta a raid inteira. Healers, mantenham todos cheios entre os lamentos."],
  "horror":["Suplicar às Brumas cria um Horror em um ponto aleatório; ele não se move e usa Agonia Retorcida a cada 3 segundos.","O off-tank vai procurar e marca (marcador ou ping): todos trocam.","Mantenha o tank principal marcado também. Dois healers ficam com o tank principal; todos os outros matam o Horror."],
  "fog":["Névoa Renovadora cura o Horror em cerca de 5.600 por segundo se ele estiver perto do boss.","Um Horror tão perto demora muito mais para morrer. O tank arrasta o boss para fora do alcance primeiro."],
  "blow":["Golpe Lamentoso empurra o tank para trás, até 40 jardas em área aberta.","Com a parede nas costas ele mal se move. Sem perda de ameaça por enquanto: sem taunt."],
  "loop":["Horrores em 1:17, 2:01, 2:44.","Lamento a cada ~18 segundos, Golpe a cada 35 segundos. Sem enrage."],
  "recap":["Tankeie contra uma parede.","Um off-tank segura o Foglurker e procura cada Horror.","Marque o tank principal e cada Horror.","Dois healers ficam; o resto mata cada Horror. Tire o boss de perto de um Horror próximo."]
 },
 {
  "intro":["O Velho Espreita-sombras luta acompanhado de um Foglurker que aparece cedo na luta.","Ele causa Lamento Horrível na raid, invoca um Horror a cada 44 segundos e usa Golpe Lamentoso que empurra o tank."],
  "pos":["O tank principal fica com uma parede ou encosta nas costas.","O boss vira para longe da raid.","Todo o resto empilha atrás dele: a névoa esconde quem não estiver perto."],
  "fog_add":["O Foglurker aparece cedo na luta.","Um off-tank pega ele e tanka o resto da luta. O off-tank pode procurar os Horrores levando ele junto.","Não ataque o Foglurker: guarde dano para os Horrores."],
  "wail":["Lamento Horrível causa cerca de 1.000 de dano em todos dentro de 30 jardas.","Acerta a raid inteira. Healers, mantenham todos cheios entre os lamentos."],
  "horror":["Suplicar às Brumas cria um Horror em um ponto aleatório; ele não se move e usa Agonia Retorcida a cada 3 segundos.","O off-tank vai procurar e marca (marcador ou ping): todos trocam.","Mantenha o tank principal marcado também. Dois healers ficam com o tank principal; todos os outros matam o Horror."],
  "fog":["Névoa Renovadora cura o Horror em cerca de 5.600 por segundo se ele estiver perto do boss.","Um Horror tão perto demora muito mais para morrer. O tank arrasta o boss para fora do alcance primeiro."],
  "blow":["Golpe Lamentoso empurra o tank para trás, até 40 jardas em área aberta.","Com a parede nas costas ele mal se move. Sem perda de ameaça por enquanto: sem taunt."],
  "loop":["Horrores em 1:17, 2:01, 2:44.","Lamento a cada ~18 segundos, Golpe a cada 35 segundos. Sem enrage."],
  "recap":["Tankeie contra uma parede.","Um off-tank segura o Foglurker e procura cada Horror.","Marque o tank principal e cada Horror.","Dois healers ficam; o resto mata cada Horror. Tire o boss de perto de um Horror próximo."]
 })
