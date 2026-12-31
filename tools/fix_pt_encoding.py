import os
import json, os, copy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "scripts"
OUT = ROOT / "scripts_pt"
os.makedirs(OUT, exist_ok=True)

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
    open(os.path.join(str(OUT),f'{gid}.pt.json'),'w',encoding='utf-8').write(json.dumps(out,ensure_ascii=False,indent=2))
    print('ok',gid)

# AMETHRAX
build('amethrax',
 {"name":"Amethrax","tab":"","order":"Ciclo de cristais","face":"img/amethrax/boss-face.png","subtitle":"Profundezas do Barrow","gate_line":"Cristais, Breakers e a caminhada pela parede, passo a passo","end_title":"Esse é o Amethrax","end_line":"Atrás dele, cure os Pulsos, troque em todo Breaker, afaste-o de cada cristal.","foot":"","biome":["Nevado","Subterrâneo"]},
 [
  {"t":"Amethrax","sub":"Profundezas do Barrow","short":"Um ciclo de cristais de 61 segundos","li":["Um ciclo de 61 s, repetindo sem parar","Cada ciclo deixa <b>cristais</b> para trás","A raid vai andando com ele pela parede"]},
  {"t":"Posições","sub":"O pull","short":"Tank A na frente, todo mundo atrás","li":["Dois tanks: <b>A</b> segura ele, de costas para a parede","Todo o resto <b>atrás</b> dele","Ranged e healers 25–40 yd atrás","Com dano suficiente, um paladino pode tankar sozinho"]},
  {"t":"Pulso de Geodo","sub":"0:06 e 0:18, em todos","short":"O teste de cura","li":["~900 de dano Arcano em todos, depois ~120 por segundo","Duas vezes por ciclo, com 12 s de diferença","49% de todo o dano: o teste de cura"]},
  {"t":"Sintonização de Ametista","sub":"0:30, cast de 3 s","short":"Um cristal cresce: ande com ele","li":["Um cristal grande cresce ao lado dele","<b>Ametista Instável</b>: ~500 por segundo perto dele","Mova ele ~25 yd ao longo da parede; todos acompanham"]},
  {"t":"Quebrador de Cristal","sub":"0:40, 0:50 e 1:00, no tank da frente","short":"Tanks A, B, A: provoque toda vez","li":["~3.900 físico e um empurrão, só quem está na frente","Tanks se revezam: <b>A, B, A</b>; provoque depois de cada um","Sacerdotes: <b>escudo</b> no tank antes de cada um","Melee: fique atrás dele"]},
  {"t":"Expulsão de Ametista","sub":"1:01, cast de 3 s","short":"Outro cristal: ande com ele de novo","li":["Um segundo cristal onde ele está","Mova ele mais 30–40 yd","Na mesma direção de antes"]},
  {"t":"O ciclo","sub":"A cada 61 s","short":"Cristais ficam: a sala enche","li":["Dois Pulsos de Geodo, um cristal, Breakers em A, B, A, depois outro cristal","Cristais antigos <b>ficam</b>","Nunca fique perto de um"]},
  {"t":"Resumo da luta","sub":"Antes que os cristais encham a sala","short":"Atrás, cure, troque, ande","li":["Atrás dele, tank A de costas para a parede","Cure os Pulsos; troque a provocação em todo Breaker","Afaste-o de cada cristal"]}
 ],
 {
  "intro":["Amethrax repete um ciclo de 61 segundos a luta inteira:","pulsos de dano em área, um cristal, três batidas no tank, depois outro cristal.","Os cristais ficam no chão, então a raid vai andando com ele pela parede."],
  "pos":["Dois tanks: o tank A segura o Amethrax com as costas para a parede.","Todo o resto fica atrás dele.","Ranged e healers ficam 25 a 40 jardas atrás — longe o suficiente para reagir aos cristais.","Com dano suficiente, um paladino pode tankar sozinho; se fizer isso, só enfrente os Breakers com escudo ativo."],
  "geode":["Aos 0:06 e de novo aos 0:18, o Pulso de Geodo acerta todos por cerca de 900 de dano Arcano,","e depois cerca de 120 por segundo por 5 segundos.","Acontece duas vezes por ciclo, com 12 segundos de diferença.","É 49% de todo o dano da luta, então mantenha o grupo com vida."],
  "attune":["Aos 0:30 ele conjura Sintonização de Ametista por 3 segundos, e um grande cristal cresce ao lado dele.","A Ametista Instável fica pulsando por cerca de 500 de dano Arcano por segundo em quem estiver perto.","Assim que ele terminar o cast, mova o boss cerca de 25 jardas ao longo da parede,","e todo mundo acompanha. Comece a andar cedo — o cristal começa a pulsar logo."],
  "breaker":["Aos 0:40, 0:50 e 1:00, o Quebrador de Cristal acerta quem estiver na frente por cerca de 3.900 de dano físico e empurra para trás.","Só quem está na frente é atingido, então o melee fica atrás dele.","Dois tanks se revezam: tank A pega o primeiro, tank B provoca logo depois da batida para pegar o segundo, tank A provoca de volta para o terceiro.","A provocação tem que vir logo após cada Breaker — esse intervalo é curto.","Sacerdotes: coloquem escudo no tank antes de cada um."],
  "expulsion":["À 1:01 ele conjura Expulsão de Ametista por 3 segundos, fazendo crescer um segundo cristal onde ele está.","Mova ele mais 30 a 40 jardas na mesma direção de antes, ao longo da parede."],
  "loop":["Depois disso o ciclo de 61 segundos recomeça: dois Pulsos de Geodo, um cristal, três Breakers nos tanks A, B, A, e outro cristal.","Os cristais antigos não desaparecem.","Toda volta encurta a sala, então nunca fique perto de um."],
  "recap":["Fique atrás dele, com o tank A de costas para a parede.","Cure o grupo durante os Pulsos de Geodo.","Troque a provocação em todo Quebrador de Cristal: A, B, A.","E afaste ele de cada cristal."]
 },
 {
  "intro":["Amethrax repete um ciclo de 61 segundos a luta inteira:","pulsos de dano em área, um cristal, três batidas no tank, depois outro cristal.","Os cristais ficam no chão, então a raid vai andando com ele pela parede."],
  "pos":["Dois tanks: o tank A segura o Amethrax com as costas para a parede.","Todo o resto fica atrás dele.","Ranged e healers ficam 25 a 40 jardas atrás — longe o suficiente para reagir aos cristais.","Com dano suficiente, um paladino pode tankar sozinho; se fizer isso, só enfrente os Breakers com escudo ativo."],
  "geode":["Aos 0:06 e de novo aos 0:18, o Pulso de Geodo acerta todos por cerca de 900 de dano Arcano,","e depois cerca de 120 por segundo por 5 segundos.","Acontece duas vezes por ciclo, com 12 segundos de diferença.","É 49% de todo o dano da luta, então mantenha o grupo com vida."],
  "attune":["Aos 0:30 ele conjura Sintonização de Ametista por 3 segundos, e um grande cristal cresce ao lado dele.","A Ametista Instável fica pulsando por cerca de 500 de dano Arcano por segundo em quem estiver perto.","Assim que ele terminar o cast, mova o boss cerca de 25 jardas ao longo da parede,","e todo mundo acompanha. Comece a andar cedo — o cristal começa a pulsar logo."],
  "breaker":["Aos 0:40, 0:50 e 1:00, o Quebrador de Cristal acerta quem estiver na frente por cerca de 3.900 de dano físico e empurra para trás.","Só quem está na frente é atingido, então o melee fica atrás dele.","Dois tanks se revezam: tank A pega o primeiro, tank B provoca logo depois da batida para pegar o segundo, tank A provoca de volta para o terceiro.","A provocação tem que vir logo após cada Breaker — esse intervalo é curto.","Sacerdotes: coloquem escudo no tank antes de cada um."],
  "expulsion":["À 1:01 ele conjura Expulsão de Ametista por 3 segundos, fazendo crescer um segundo cristal onde ele está.","Mova ele mais 30 a 40 jardas na mesma direção de antes, ao longo da parede."],
  "loop":["Depois disso o ciclo de 61 segundos recomeça: dois Pulsos de Geodo, um cristal, três Breakers nos tanks A, B, A, e outro cristal.","Os cristais antigos não desaparecem.","Toda volta encurta a sala, então nunca fique perto de um."],
  "recap":["Fique atrás dele, com o tank A de costas para a parede.","Cure o grupo durante os Pulsos de Geodo.","Troque a provocação em todo Quebrador de Cristal: A, B, A.","E afaste ele de cada cristal."]
 })

# CHILLHOWL
build('chillhowl',
 {"name":"Chillhowl","tab":"","order":"Um ciclo de Squall","face":"img/chillhowl/boss-face.png","subtitle":"Profundezas do Barrow","gate_line":"A luta inteira em um ciclo de 51 segundos, passo a passo","end_title":"Esse é o Chillhowl","end_line":"Espalhe, desvie, corra para fora, saia do Smash, tire-o do gelo.","foot":"","biome":["Nevado","Subterrâneo"]},
 [
  {"t":"Chillhowl","sub":"Profundezas do Barrow","short":"A luta em um ciclo","li":["Um ciclo de 51 s em torno do <b>Frigid Squall</b> em ~0:40, 1:30, 2:20","O mesmo ciclo a cada Squall, até ele morrer","1 ou 2 tanks; com dois, troque uma vez"]},
  {"t":"Posições","sub":"O pull","short":"Tank, melee atrás, ranged recuado","li":["O tank vira ele <b>para longe da raid</b>","Melee: um semicírculo <b>atrás</b> dele","Ranged e healers mais atrás, todos a 5 yd de distância"]},
  {"t":"Rime Slam","sub":"0:08, depois a cada ~10 s, no tank","short":"Pancada no tank; melee acumula Bitter Cold","li":["2.187 de Gelo no tank; 17% de todo o dano","Cada golpe melee adiciona <b>Bitter Cold</b>: +2% de dano do Rime Slam recebido","Bitter Cold <b>nunca cai</b>"]},
  {"t":"Stalagmite Upheaval","sub":"0:12, depois a cada ~10 s, em um jogador aleatório","short":"Gelo sob um jogador, splash de 5 yd","li":["~1.300 de Gelo nele e em quem estiver a 5 yd","Empilhados: dois jogadores atingidos. Espalhados: um","36% de todo o dano: mantenham 5 yd de distância"]},
  {"t":"Arremesso de Snowlder","sub":"0:16, depois a cada ~25 s, cast de 1,5 s","short":"Uma bola de neve: desvie","li":["Ele vira para um jogador: cast de 1,5 s no local dele","3.535 de Gelo em 5 yd","<b>Mova-se</b> 6 yd e não acerta ninguém"]},
  {"t":"Frigid Squall","sub":"~0:40, 1:30 e 2:20, canalização de 10 s","short":"Puxão: corra para 20+ yd","li":["Puxa todos em direção a ele por 10 s","<b>Blizzard</b>: 525 a cada 2 s em todos, 17% de todo o dano","<b>Corra contra o puxão</b>, tanks também: 20 yd+"]},
  {"t":"Furious Smash","sub":"Quando o Squall termina","short":"Pancada de 20 yd; deixa uma poça de gelo","li":["2.499 de Gelo em todos dentro de 20 yd","Fora do anel, não acerta <b>ninguém</b>","Deixa um <b>Snowdrift</b>: 1.250 a cada 2 s em cima dele"]},
  {"t":"Mova ele","sub":"Depois de cada Smash","short":"Tire-o da poça","li":["O tank arrasta ele 30–55 yd para fora da poça, em direção à raid","Todos se reposicionam em volta do novo local","Contorne a sala sempre no <b>mesmo sentido</b>"]},
  {"t":"Troca de tank","sub":"Em ~10 stacks, por volta de 0:59","short":"Troque uma vez em ~10 stacks","li":["Dois tanks: troquem <b>uma vez</b> em ~10 stacks","O off-tank provoca e segura até o fim","Um tank: guarde um cooldown grande para 15+ stacks"]},
  {"t":"Resumo da luta","sub":"O mesmo ciclo a cada Squall","short":"Espalhe, desvie, corra, mova","li":["Espalhem 5 yd; desvie da bola de neve","Corra contra o Squall; saia dos 20 yd do Smash","Tire-o do gelo; repita a cada Squall até ele morrer"]}
 ],
 {
  "intro":["O Chillhowl luta em um ciclo de 51 segundos construído em torno do Frigid Squall.","A luta inteira é esse mesmo ciclo, repetido a cada Squall.","Você pode usar 1 ou 2 tanks. Com dois, eles trocam uma vez."],
  "pos":["O tank vira ele para longe da raid.","Melee fica em semicírculo atrás dele.","Ranged e healers ficam mais atrás, com todos a 5 jardas de distância."],
  "rime":["Rime Slam acerta o tank por 2.187 de dano de Gelo cerca de 8 segundos após o pull, e depois a cada 10 segundos.","É 17% de todo o dano da luta, então mantenha o tank curado.","Cada golpe melee no Chillhowl aplica Frio Amargo: +2% de dano recebido do Rime Slam, e nunca cai."],
  "stalag":["Erupção de Estalagmite atinge um jogador aleatório e qualquer um a 5 jardas por cerca de 1.300 de dano de Gelo.","Acontece cerca de 12 segundos após o pull e depois a cada 10 segundos.","Se a raid estiver empilhada, dois jogadores são atingidos. Se estiver espalhada, só um.","Isso é 36% de todo o dano da luta, então mantenham 5 jardas de distância."],
  "toss":["Arremesso de Snowlder é um cast de 1,5 segundo em um jogador aleatório.","O Chillhowl vira para esse jogador e arremessa uma bola de neve no local onde ele estava.","Ela acerta por 3.535 de dano de Gelo em 5 jardas.","Saia do local quando ele virar para você e não acerta ninguém."],
  "squall":["Frigid Squall é uma canalização de 10 segundos que puxa todos em direção a ele.","Cerca de 40 segundos após o pull, e depois a cada 50 segundos.","Durante o puxão, uma nevasca acerta todos por 525 de dano de Gelo a cada 2 segundos — 17% de todo o dano da luta.","Corra contra o puxão, inclusive os tanks, e fique a 20 jardas ou mais."],
  "smash":["Quando o Squall termina, ele usa Golpe Furioso.","Atinge todos dentro de 20 jardas por 2.499 de dano de Gelo.","Fora desse anel, não acerta ninguém — então fique a 20 jardas.","Ele também deixa uma mancha de Snowdrift no chão, causando 1.250 de dano de Gelo a cada 2 segundos em quem pisar nela."],
  "move":["Depois de cada Smash, o tank arrasta ele 30 a 55 jardas para fora da poça, em direção à raid.","Todos se reposicionam em volta do novo local dele.","Contorne a sala sempre no mesmo sentido a cada vez."],
  "swap":["Com dois tanks, troquem uma vez em cerca de 10 acúmulos de Frio Amargo, por volta de 59 segundos.","O off-tank provoca e segura até o fim; o dano do Rime Slam não sobe mais nele.","Com um tank só, guarde um cooldown grande de mitigação para 15 acúmulos ou mais."],
  "recap":["Espalhem-se 5 jardas. Desvie da bola de neve.","Corra contra o Squall e saia dos 20 jardas do Smash.","Tire ele do gelo e repita a cada Squall até ele morrer."]
 },
 {
  "intro":["O Chillhowl luta em um ciclo de 51 segundos construído em torno do Frigid Squall.","A luta inteira é esse mesmo ciclo, repetido a cada Squall.","Você pode usar 1 ou 2 tanks. Com dois, eles trocam uma vez."],
  "pos":["O tank vira ele para longe da raid.","Melee fica em semicírculo atrás dele.","Ranged e healers ficam mais atrás, com todos a 5 jardas de distância."],
  "rime":["Rime Slam acerta o tank por 2.187 de dano de Gelo cerca de 8 segundos após o pull, e depois a cada 10 segundos.","É 17% de todo o dano da luta, então mantenha o tank curado.","Cada golpe melee no Chillhowl aplica Frio Amargo: +2% de dano recebido do Rime Slam, e nunca cai."],
  "stalag":["Erupção de Estalagmite atinge um jogador aleatório e qualquer um a 5 jardas por cerca de 1.300 de dano de Gelo.","Acontece cerca de 12 segundos após o pull e depois a cada 10 segundos.","Se a raid estiver empilhada, dois jogadores são atingidos. Se estiver espalhada, só um.","Isso é 36% de todo o dano da luta, então mantenham 5 jardas de distância."],
  "toss":["Arremesso de Snowlder é um cast de 1,5 segundo em um jogador aleatório.","O Chillhowl vira para esse jogador e arremessa uma bola de neve no local onde ele estava.","Ela acerta por 3.535 de dano de Gelo em 5 jardas.","Saia do local quando ele virar para você e não acerta ninguém."],
  "squall":["Frigid Squall é uma canalização de 10 segundos que puxa todos em direção a ele.","Cerca de 40 segundos após o pull, e depois a cada 50 segundos.","Durante o puxão, uma nevasca acerta todos por 525 de dano de Gelo a cada 2 segundos — 17% de todo o dano da luta.","Corra contra o puxão, inclusive os tanks, e fique a 20 jardas ou mais."],
  "smash":["Quando o Squall termina, ele usa Golpe Furioso.","Atinge todos dentro de 20 jardas por 2.499 de dano de Gelo.","Fora desse anel, não acerta ninguém — então fique a 20 jardas.","Ele também deixa uma mancha de Snowdrift no chão, causando 1.250 de dano de Gelo a cada 2 segundos em quem pisar nela."],
  "move":["Depois de cada Smash, o tank arrasta ele 30 a 55 jardas para fora da poça, em direção à raid.","Todos se reposicionam em volta do novo local dele.","Contorne a sala sempre no mesmo sentido a cada vez."],
  "swap":["Com dois tanks, troquem uma vez em cerca de 10 acúmulos de Frio Amargo, por volta de 59 segundos.","O off-tank provoca e segura até o fim; o dano do Rime Slam não sobe mais nele.","Com um tank só, guarde um cooldown grande de mitigação para 15 acúmulos ou mais."],
  "recap":["Espalhem-se 5 jardas. Desvie da bola de neve.","Corra contra o Squall e saia dos 20 jardas do Smash.","Tire ele do gelo e repita a cada Squall até ele morrer."]
 })

# KHALITH
build('khalith',
 {"name":"Khalith, a Tecedora do Pavor","tab":"Khalith","order":"Duas aranhas","face":"img/khalith/khalith-face.png","subtitle":"Profundezas do Barrow","gate_line":"Duas aranhas, uma morte, passo a passo","end_title":"Essa é a Khalith","end_line":"Tanke o Arrax parado, puxe a Khalith passando pelo melee, mantenha-a lenta, dissipe o Blight.","foot":"","biome":["Pântano","Subterrâneo"]},
 [
  {"t":"Khalith, a Tecedora do Pavor","sub":"Profundezas do Barrow","short":"Duas aranhas, uma morte","li":["<b>Arrax, a Cria-teia</b>: a grande, tankada parada","<b>Khalith</b>: persegue um jogador por vez","Mate as duas <b>juntas</b>"]},
  {"t":"Posições","sub":"O pull","short":"Tank no Arrax, ranged ao sul","li":["Um tank segura o <b>Arrax</b> onde ela está","Melee no Arrax","Ranged e healers 25–35 yd ao sul"]},
  {"t":"Fixar","sub":"0:00, depois a cada 21 s, por 20 s","short":"Ela persegue um jogador: puxe pelo melee","li":["Cast de 1 s, depois ela persegue um jogador por 20 s","Pode ser qualquer um, até o tank; ela ignora ameaça","Fixado: <b>puxe ela passando pelo Arrax e pelo melee</b>","Fixado no melee? Só dê um passinho para o lado"]},
  {"t":"Mantenha ela lenta","sub":"A luta inteira, um jogador responsável","short":"Lenta, ela nunca te alcança","li":["Hamstring, Crippling Poison, Frost Shock, Wing Clip","<b>Um jogador</b> cuida disso: nunca deixe cair","Sem slow, ela alcança o alvo"]},
  {"t":"Forca Enrolada","sub":"Se ela te alcançar","short":"Uma teia: tirem a pessoa","li":["Alcançado: preso em uma teia, <b>não pode agir</b>","Todos perto quebram a teia juntos","Liberte primeiro, depois volte para o Arrax"]},
  {"t":"Perfuração Terrível","sub":"0:11, depois a cada ~15 s, cast de 2 s","short":"Pancada forte no tank","li":["~2.200 físico no tank","Cast de 2 s: escudo ou cooldown em cada uma","10% de todo o dano"]},
  {"t":"Praga Ruinosa","sub":"0:20, depois a cada 25,5 s, em todos","short":"Dano na raid, depois veneno: dissipe","li":["~1.700 de Natureza em todos, depois ~260 a cada 3 s","<b>Dissipe o veneno</b> rápido, ou use um antídoto barato","57% de todo o dano; pior em cima de um Pierce"]},
  {"t":"Mate as duas juntas","sub":"Com segundos de diferença, ou a outra enfurece","short":"As duas caem com poucos segundos de diferença","li":["Uma morre: a outra <b>enfurece</b> ~10 s depois","Arrax tem mais vida: a maior parte do dano nela","Melee cleave a Khalith quando ela passar","Derrube <b>as duas</b> com poucos segundos de diferença"]},
  {"t":"Resumo da luta","sub":"Duas aranhas, uma morte","short":"Kite, slow, teias, dissipe","li":["Tanke o Arrax parado; kite a Khalith passando pelo melee","Mantenha a Khalith lenta; quebre as teias","Dissipe a Praga; mate as duas juntas"]}
 ],
 {
  "intro":["Khalith, a Tecedora do Pavor, luta junto de Arrax, a Cria-teia.","O Arrax fica parado no lugar, tankado.","A Khalith persegue um jogador por vez — é ela que se move.","Matem as duas juntas."],
  "pos":["Um tank segura o Arrax onde ela está.","Melee fica no Arrax.","Ranged e healers ficam 25 a 35 jardas ao sul."],
  "fixate":["No pull, e depois a cada 21 segundos, a Khalith lança Fixar.","Depois de um cast de 1 segundo ela persegue um jogador por 20 segundos.","Pode ser qualquer um, até o tank, e ela ignora ameaça.","Se for fixado, puxe a Khalith passando pelo Arrax e pelo melee para ela levar cleave.","Se você for fixado no melee, só dê um passinho para o lado."],
  "slow":["Mantenha a Khalith lenta a luta inteira.","Hamstring, Crippling Poison, Frost Shock, Wing Clip — qualquer slow serve.","Um jogador fica responsável por isso. Nunca deixe cair.","Se ela não estiver lenta, alcança o alvo."],
  "gallows":["Se a Khalith alcança o alvo, ela usa Forca Enrolada.","O jogador fica preso em uma teia e não pode agir.","Todos que estiverem perto precisam quebrar a teia juntos.","Libertem a pessoa primeiro e depois voltem para o Arrax."],
  "pierce":["Aos 11 segundos, e depois a cada 15 segundos, o Arrax lança Perfuração Terrível, um cast de 2 segundos.","Causa cerca de 2.200 de dano físico no tank.","É 10% de todo o dano da luta, então use escudo ou cooldown em cada uma."],
  "blight":["Aos 20 segundos, e depois a cada 25,5 segundos, o Arrax lança Praga Ruinosa.","Causa cerca de 1.700 de dano de Natureza em todos, e depois um veneno que causa cerca de 260 a cada 3 segundos.","Dissipe o veneno rápido, ou use um antídoto barato.","É 57% de todo o dano da luta e é o pior momento em cima de um Pierce."],
  "together":["As duas precisam morrer com poucos segundos de diferença.","Se uma morrer, a outra enfurece cerca de 10 segundos depois.","O Arrax tem mais vida, então a maior parte do dano fica nela.","Melee dá cleave na Khalith quando ela passar.","Derrube as duas com poucos segundos de diferença."],
  "recap":["Tanke o Arrax parado. Puxe a Khalith passando pelo melee.","Mantenha a Khalith lenta. Quebre as teias.","Dissipe a Praga. Mate as duas juntas."]
 },
 {
  "intro":["Khalith, a Tecedora do Pavor, luta junto de Arrax, a Cria-teia.","O Arrax fica parado no lugar, tankado.","A Khalith persegue um jogador por vez — é ela que se move.","Matem as duas juntas."],
  "pos":["Um tank segura o Arrax onde ela está.","Melee fica no Arrax.","Ranged e healers ficam 25 a 35 jardas ao sul."],
  "fixate":["No pull, e depois a cada 21 segundos, a Khalith lança Fixar.","Depois de um cast de 1 segundo ela persegue um jogador por 20 segundos.","Pode ser qualquer um, até o tank, e ela ignora ameaça.","Se for fixado, puxe a Khalith passando pelo Arrax e pelo melee para ela levar cleave.","Se você for fixado no melee, só dê um passinho para o lado."],
  "slow":["Mantenha a Khalith lenta a luta inteira.","Hamstring, Crippling Poison, Frost Shock, Wing Clip — qualquer slow serve.","Um jogador fica responsável por isso. Nunca deixe cair.","Se ela não estiver lenta, alcança o alvo."],
  "gallows":["Se a Khalith alcança o alvo, ela usa Forca Enrolada.","O jogador fica preso em uma teia e não pode agir.","Todos que estiverem perto precisam quebrar a teia juntos.","Libertem a pessoa primeiro e depois voltem para o Arrax."],
  "pierce":["Aos 11 segundos, e depois a cada 15 segundos, o Arrax lança Perfuração Terrível, um cast de 2 segundos.","Causa cerca de 2.200 de dano físico no tank.","É 10% de todo o dano da luta, então use escudo ou cooldown em cada uma."],
  "blight":["Aos 20 segundos, e depois a cada 25,5 segundos, o Arrax lança Praga Ruinosa.","Causa cerca de 1.700 de dano de Natureza em todos, e depois um veneno que causa cerca de 260 a cada 3 segundos.","Dissipe o veneno rápido, ou use um antídoto barato.","É 57% de todo o dano da luta e é o pior momento em cima de um Pierce."],
  "together":["As duas precisam morrer com poucos segundos de diferença.","Se uma morrer, a outra enfurece cerca de 10 segundos depois.","O Arrax tem mais vida, então a maior parte do dano fica nela.","Melee dá cleave na Khalith quando ela passar.","Derrube as duas com poucos segundos de diferença."],
  "recap":["Tanke o Arrax parado. Puxe a Khalith passando pelo melee.","Mantenha a Khalith lenta. Quebre as teias.","Dissipe a Praga. Mate as duas juntas."]
 })

# TANGLECLAW
build('tangleclaw',
 {"name":"Ancião Garracardada","tab":"Garracardada","order":"Totens na ordem","face":"img/tangleclaw/boss-face.png","subtitle":"Profundezas do Barrow","gate_line":"Cadeia de Raios e quatro totens, passo a passo","end_title":"Esse é o Ancião Garracardada","end_line":"Espalhe, mate os totens na ordem, quebre toda bolha, todos os quatro de novo aos 30%.","foot":"","biome":["Floresta","Pântano","Subterrâneo"]},
 [
  {"t":"Ancião Garracardada","sub":"Profundezas do Barrow","short":"Um tank; mate os totens","li":["<b>Um tank</b> segura ele a luta inteira","Todo o resto mata os totens, na ordem","Dois totens por volta de 15 s, depois a cada 45 s; os quatro aos 30%"]},
  {"t":"Posições","sub":"O pull","short":"Tank nele, melee junto, ranged espalhado","li":["Um tank segura ele onde ele está","Melee empilhado nele","Ranged e healers atrás, 5 yd de distância"]},
  {"t":"Cadeia de Raios","sub":"0:06, depois a cada 14,5 s, cast de 3 s","short":"Salta entre jogadores próximos","li":["~1.700 de Natureza, salta para jogadores próximos (até 5)","Espalhem-se e acerta só 1","19% de todo o dano: fiquem 5 yd separados"]},
  {"t":"Invocar Totem","sub":"Por volta de 0:15, depois a cada 45 s","short":"Dois totens aleatórios","li":["Dois totens aleatórios a 8 yd dele (quaisquer dois dos quatro)","<b>Só dano de alvo único</b>","Ordem: <b>Fogo → Água → Vento → Terra</b>"]},
  {"t":"Totem de Fogo","sub":"Mate primeiro","short":"Nova de Chamas em todos","li":["Nova de Chamas: ~460 de Fogo em todos, +20% a cada pulso","35% de todo o dano","Mate <b>primeiro</b>: cada pulso bate mais forte"]},
  {"t":"Totem de Água","sub":"Segundo","short":"Um jogador em uma bolha","li":["Águas Esmagadoras: não pode agir, ~500 a cada 1,5 s","Healer preso na bolha: ranged quebra, melee continua no totem","A bolha <b>fica</b> quando o totem morre; <b>Bênção de Proteção</b> libera"]},
  {"t":"Totem de Vento","sub":"Terceiro","short":"Ele bate mais rápido","li":["Assalto Furioso: velocidade dos golpes dele +10% por acúmulo","Tank: cooldowns enquanto estiver ativo","Mate o totem e os acúmulos resetam"]},
  {"t":"Totem de Terra","sub":"Quarto","short":"Rumblers no tank","li":["Chamado da Terra: 4 Rumblers, depois 1 a cada 5 s","O tank segura eles","Mate o totem: todo Rumbler some"]},
  {"t":"Ressurgência Totêmica","sub":"Por volta de 30% de vida","short":"Todos os quatro totens de uma vez","li":["Todo totem que faltava volta; qualquer um ainda vivo cura para 100%","Perto de 30% com totens vivos: deixe-os, empurre o boss","Mesma ordem: Fogo → Água → Vento → Terra; cooldowns aqui"]},
  {"t":"Resumo da luta","sub":"Totens até o fim","short":"Espalhe, ordem, bolhas, 30%","li":["Espalhe para a Cadeia de Raios","Fogo → Água → Vento → Terra, alvo único","Quebre toda bolha; os quatro de novo aos 30%"]}
 ],
 {
  "intro":["O Ancião Garracardada é segurado por um único tank a luta inteira.","Todo o resto foca em matar os totens que ele invoca.","Dois totens aparecem por volta de 15 segundos, depois a cada 45 segundos, e todos os quatro voltam aos 30%."],
  "pos":["Um tank segura ele onde ele está.","Melee fica empilhado nele.","Ranged e healers ficam atrás, a 5 jardas de distância para evitar que a Cadeia de Raios salte."],
  "chain":["Cadeia de Raios começa por volta de 6 segundos e depois a cada 14,5 segundos.","É um cast de 3 segundos que causa cerca de 1.700 de dano de Natureza e salta para jogadores próximos, até 5 alvos.","Se a raid estiver espalhada, acerta só uma pessoa. São 19% de todo o dano da luta, então fiquem 5 jardas separados."],
  "totems":["Por volta de 15 segundos ele invoca dois totens aleatórios a 8 jardas dele — quaisquer dois dos quatro.","Eles só levam dano de alvo único.","A ordem de morte é sempre: Fogo, Água, Vento, depois Terra."],
  "fire":["O Totem de Fogo conjura Nova de Chamas: cerca de 460 de dano de Fogo em todos, e cada pulso aumenta 20%.","São 35% de todo o dano da luta.","Mate ele primeiro — cada pulso bate mais forte que o anterior."],
  "water":["O Totem de Água prende um jogador em Águas Esmagadoras: a pessoa não pode agir e leva cerca de 500 de dano a cada 1,5 segundo.","Se o healer for preso, ranged quebra a bolha enquanto melee continua no totem.","A bolha fica mesmo quando o totem morre. Bênção de Proteção também libera."],
  "wind":["O Totem de Vento dá Assalto Furioso: cada acúmulo aumenta a velocidade dos golpes do Garracardada em 10%.","Tank, use cooldowns enquanto ele estiver ativo.","Matar o totem reseta os acúmulos."],
  "earth":["O Totem de Terra conjura Chamado da Terra: 4 Rumblers no tank, depois mais 1 a cada 5 segundos.","O tank segura eles.","Quando o totem morre, todos os Rumblers somem."],
  "resurgence":["Por volta de 30% de vida ele usa Ressurgência Totêmica.","Todo totem que faltava volta, e qualquer um que ainda esteja vivo cura para 100%.","Perto de 30%, se ainda houver totens vivos, deixe-os e empurre o boss.","Depois mate na mesma ordem: Fogo, Água, Vento, Terra. Guarde cooldowns para isso."],
  "recap":["Espalhem-se para a Cadeia de Raios.","Mate os totens em alvo único na ordem: Fogo, Água, Vento, Terra.","Quebre toda bolha. Aos 30% os quatro voltam — repita a ordem."]
 },
 {
  "intro":["O Ancião Garracardada é segurado por um único tank a luta inteira.","Todo o resto foca em matar os totens que ele invoca.","Dois totens aparecem por volta de 15 segundos, depois a cada 45 segundos, e todos os quatro voltam aos 30%."],
  "pos":["Um tank segura ele onde ele está.","Melee fica empilhado nele.","Ranged e healers ficam atrás, a 5 jardas de distância para evitar que a Cadeia de Raios salte."],
  "chain":["Cadeia de Raios começa por volta de 6 segundos e depois a cada 14,5 segundos.","É um cast de 3 segundos que causa cerca de 1.700 de dano de Natureza e salta para jogadores próximos, até 5 alvos.","Se a raid estiver espalhada, acerta só uma pessoa. São 19% de todo o dano da luta, então fiquem 5 jardas separados."],
  "totems":["Por volta de 15 segundos ele invoca dois totens aleatórios a 8 jardas dele — quaisquer dois dos quatro.","Eles só levam dano de alvo único.","A ordem de morte é sempre: Fogo, Água, Vento, depois Terra."],
  "fire":["O Totem de Fogo conjura Nova de Chamas: cerca de 460 de dano de Fogo em todos, e cada pulso aumenta 20%.","São 35% de todo o dano da luta.","Mate ele primeiro — cada pulso bate mais forte que o anterior."],
  "water":["O Totem de Água prende um jogador em Águas Esmagadoras: a pessoa não pode agir e leva cerca de 500 de dano a cada 1,5 segundo.","Se o healer for preso, ranged quebra a bolha enquanto melee continua no totem.","A bolha fica mesmo quando o totem morre. Bênção de Proteção também libera."],
  "wind":["O Totem de Vento dá Assalto Furioso: cada acúmulo aumenta a velocidade dos golpes do Garracardada em 10%.","Tank, use cooldowns enquanto ele estiver ativo.","Matar o totem reseta os acúmulos."],
  "earth":["O Totem de Terra conjura Chamado da Terra: 4 Rumblers no tank, depois mais 1 a cada 5 segundos.","O tank segura eles.","Quando o totem morre, todos os Rumblers somem."],
  "resurgence":["Por volta de 30% de vida ele usa Ressurgência Totêmica.","Todo totem que faltava volta, e qualquer um que ainda esteja vivo cura para 100%.","Perto de 30%, se ainda houver totens vivos, deixe-os e empurre o boss.","Depois mate na mesma ordem: Fogo, Água, Vento, Terra. Guarde cooldowns para isso."],
  "recap":["Espalhem-se para a Cadeia de Raios.","Mate os totens em alvo único na ordem: Fogo, Água, Vento, Terra.","Quebre toda bolha. Aos 30% os quatro voltam — repita a ordem."]
 })

# WELL
build('well',
 {"name":"Poço da Amargura","tab":"","order":"Acúmulos de Poder","face":"img/well/boss-face.png","subtitle":"Profundezas do Barrow","gate_line":"Poder Avassalador, Lágrimas e poças, passo a passo","end_title":"Esse é o Poço da Amargura","end_line":"Espalhem-se, carregue o Poder enquanto os healers aguentam, mate as Lágrimas separadas, limpe em uma poça.","foot":"","biome":["Floresta","Pântano","Subterrâneo"]},
 [
  {"t":"Poço da Amargura","sub":"Profundezas do Barrow","short":"Um tank, um buff, enrage em 5:00","li":["Ele <b>nunca se move</b>; um tank segura","<b>Enrage em 5:00</b>: mate antes disso","A luta gira em torno de <b>Poder Avassalador</b>","Entrando por Hyjal, é o primeiro boss, logo na porta"]},
  {"t":"Posições","sub":"O pull","short":"Melee em volta, ranged a oeste, espalhados","li":["Melee solto ao redor do poço","Ranged e healers 20–35 yd a oeste","Todos a 5 yd+ de distância","Melee: não fique muito atrás dele ou dos pilares da poça, senão os healers perdem visão"]},
  {"t":"Poder Avassalador","sub":"0:11, depois a cada 30 s, em 3 jogadores","short":"Magias grátis, mas pulsa Gelo","li":["Como Burning Adrenaline em Vaelastrasz: magias grátis, mais rápido a cada stack","Um stack a cada 3 s: dano de Gelo em você <b>e em quem estiver perto</b>","Portadores: fiquem separados"]},
  {"t":"Segure, depois limpe","sub":"Cerca de 18 stacks","short":"Carregue enquanto os healers aguentam","li":["49% de todo o dano: carregue enquanto os healers dão conta","Limpe em cerca de 18 stacks, antes se estiver difícil","Abaixo de 20%: warriors mantêm stacks e encadeiam Execute"]},
  {"t":"Lágrimas Corrompidas","sub":"0:30, depois a cada 40 s, 3 de uma vez","short":"Tank pega as três Lágrimas","li":["Três surgem a oeste do poço","O tank pega <b>as três</b>","A raid mata elas"]},
  {"t":"Poças de Fel","sub":"Onde cada Lágrima morre","short":"Pise em uma: o Poder limpa","li":["Pise em uma: seus stacks de Poder somem","<b>Um portador por poça</b>: ela é consumida","Mate as Lágrimas separadas: poças que se tocam somem juntas"]},
  {"t":"Enchente Impiedosa","sub":"0:23, depois a cada ~28 s, cast de 2 s","short":"Gelo na raid toda: deixe todos cheios","li":["~1.300 de Gelo em todos","Cast de 2 s: deixe todo mundo com vida cheia antes","20% de todo o dano"]},
  {"t":"Prensa Hidráulica","sub":"A cada ~18 s, no tank","short":"Grande pancada de Gelo no tank","li":["2.652 de Gelo no tank","Mantenha o tank cheio","Mantenha os pulsos do Poder longe do tank"]},
  {"t":"Resumo da luta","sub":"Queime o poço","short":"Espalhe, carregue, Lágrimas, poças","li":["Espalhem-se; carregue o Poder enquanto os healers aguentam","Tanke as Lágrimas, mate-as separadas","Limpe seus stacks em uma poça; mate antes de 5:00"]}
 ],
 {
  "intro":["O Poço da Amargura nunca se move. Um tank segura ele.","Enrage em 5:00 — mate antes disso.","A luta gira em torno de Poder Avassalador.","Entrando por Hyjal, ele é o primeiro boss, logo na porta."],
  "pos":["Melee fica solto ao redor do poço.","Ranged e healers ficam 20 a 35 jardas a oeste.","Todos a 5 jardas ou mais de distância.","Melee: não fique muito atrás dele ou dos pilares da poça, senão os healers perdem a linha de visão."],
  "power":["Aos 11 segundos, e depois a cada 30 segundos, Poder Avassalador cai em 3 jogadores.","É como Burning Adrenaline na Vaelastrasz: magias grátis e cada vez mais rápido a cada stack.","Um stack a cada 3 segundos: dano de Gelo em você e em quem estiver perto.","Portadores, fiquem separados."],
  "hold":["É 49% de todo o dano da luta: carregue enquanto os healers conseguem dar conta.","Limpe por volta de 18 stacks, ou antes se estiver difícil.","Abaixo de 20%, warriors podem manter os stacks e encadear Execute."],
  "tears":["Aos 30 segundos, e depois a cada 40 segundos, três Lágrimas Corrompidas surgem a oeste do poço.","O tank pega as três.","A raid mata elas."],
  "puddles":["Onde cada Lágrima morre fica uma poça de Fel.","Pise em uma: seus stacks de Poder somem.","Um portador por poça — ela é consumida.","Mate as Lágrimas separadas, porque poças que se encostam somem juntas."],
  "flood":["Aos 23 segundos, e depois a cada 28 segundos, ele conjura Enchente Impiedosa, um cast de 2 segundos.","Causa cerca de 1.300 de dano de Gelo em todos.","São 20% de todo o dano, então deixe todo mundo com vida cheia antes de bater."],
  "press":["A cada 18 segundos ele usa Prensa Hidráulica no tank.","Causa 2.652 de dano de Gelo.","Mantenha o tank cheio e mantenha os pulsos do Poder longe do tank."],
  "recap":["Espalhem-se. Carregue o Poder enquanto os healers aguentam.","Tanke as Lágrimas e mate-as separadas.","Limpe seus stacks em uma poça. Mate antes de 5:00."]
 },
 {
  "intro":["O Poço da Amargura nunca se move. Um tank segura ele.","Enrage em 5:00 — mate antes disso.","A luta gira em torno de Poder Avassalador.","Entrando por Hyjal, ele é o primeiro boss, logo na porta."],
  "pos":["Melee fica solto ao redor do poço.","Ranged e healers ficam 20 a 35 jardas a oeste.","Todos a 5 jardas ou mais de distância.","Melee: não fique muito atrás dele ou dos pilares da poça, senão os healers perdem a linha de visão."],
  "power":["Aos 11 segundos, e depois a cada 30 segundos, Poder Avassalador cai em 3 jogadores.","É como Burning Adrenaline na Vaelastrasz: magias grátis e cada vez mais rápido a cada stack.","Um stack a cada 3 segundos: dano de Gelo em você e em quem estiver perto.","Portadores, fiquem separados."],
  "hold":["É 49% de todo o dano da luta: carregue enquanto os healers conseguem dar conta.","Limpe por volta de 18 stacks, ou antes se estiver difícil.","Abaixo de 20%, warriors podem manter os stacks e encadear Execute."],
  "tears":["Aos 30 segundos, e depois a cada 40 segundos, três Lágrimas Corrompidas surgem a oeste do poço.","O tank pega as três.","A raid mata elas."],
  "puddles":["Onde cada Lágrima morre fica uma poça de Fel.","Pise em uma: seus stacks de Poder somem.","Um portador por poça — ela é consumida.","Mate as Lágrimas separadas, porque poças que se encostam somem juntas."],
  "flood":["Aos 23 segundos, e depois a cada 28 segundos, ele conjura Enchente Impiedosa, um cast de 2 segundos.","Causa cerca de 1.300 de dano de Gelo em todos.","São 20% de todo o dano, então deixe todo mundo com vida cheia antes de bater."],
  "press":["A cada 18 segundos ele usa Prensa Hidráulica no tank.","Causa 2.652 de dano de Gelo.","Mantenha o tank cheio e mantenha os pulsos do Poder longe do tank."],
  "recap":["Espalhem-se. Carregue o Poder enquanto os healers aguentam.","Tanke as Lágrimas e mate-as separadas.","Limpe seus stacks em uma poça. Mate antes de 5:00."]
 })
