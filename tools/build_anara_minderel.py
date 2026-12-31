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

build('anara',
 {"name":"Anara Ventofrio","tab":"Anara","order":"Ciclo lunar","face":"img/anara/boss-face.png","subtitle":"Cume Hyjal, Picos do Sul","gate_line":"Lunar, Umbral, Singularidade, passo a passo","end_title":"Essa é Anara Ventofrio","end_line":"Fique perto; continue girando no sentido horário pela plataforma. Marcas: perto uma da outra na borda, não em cima; dissipe lá, nunca cedo; Fogo para fora, troque, dissipe rápido. Mova quando Starfall terminar, todos no mesmo sentido. Cascade: empilhe no lado Umbral dela; buracos negros em linha. Singularidade: cooldowns, tank longe, fique fora.","foot":"","biome":["Nevado","Montanha"]},
 [
  {"t":"Anara Ventofrio","sub":"Cume Hyjal, Picos do Sul","short":"Lunar, Umbral, Singularidade","li":["Uma sacerdotisa da lua em uma plataforma congelada","Um ciclo lunar: <b>Lunar</b>, depois <b>Umbral</b>, depois <b>Singularidade</b>","Dois tanks"]},
  {"t":"Posições","sub":"O pull","short":"Perto dela; continue girando no sentido horário","li":["Dois tanks; todo o resto <b>perto ao redor dela</b>","A raid continua se movendo <b>no sentido horário</b> pela plataforma com ela","O que ela deixa para trás fica para trás"]},
  {"t":"Marca Lunar","sub":"0:14, 0:36, 1:00, em 3","short":"Direto para a borda; dissipe lá","li":["~700 por segundo até ser dissipada","Cada dispel deixa uma <b>Estrela Colapsando</b> que fica","Jogadores marcados vão para a borda <b>na hora</b> e ficam <b>perto uns dos outros, não em cima</b>","<b>Dispellers designados</b>: só quando estiverem na borda; nunca cedo","Depois saia; nunca toque em uma estrela"]},
  {"t":"Fogo Lunar","sub":"0:10, 0:42, no tank","short":"Saia, troque, dissipe","li":["A cada 4 s que fica: ~1.200 na raid","Dissipado: explode ~2.400 ao redor do tank","Tank <b>sai de perto da raid</b>, off-tank provoca; dissipe lá fora em ~4 s"]},
  {"t":"Chuva Estelar","sub":"Em 0:21, 0:40 e 0:58","short":"Mova no mesmo sentido quando o cast terminar","li":["Quando o cast termina, uma estrela trava no ponto de cada jogador","3 s depois cai ali: ~2.500","Não espere ver: quando o cast terminar, <b>todos se movem no mesmo sentido</b>, horário","Assim ninguém pisa na estrela de outro"]},
  {"t":"Cascata Lunar","sub":"Por volta de 1:03","short":"Empilhe no lado Umbral dela","li":["<b>Baluarte Astral</b> não a protege: <b>empilhe em um lado dela</b> e continue batendo","<b>Cascata Lunar</b>: 3 golpes na raid, cada um te empurra <b>para longe dela</b>","Fique no lado onde vai lutar no Umbral: a raid pousa junta lá, no alcance dos healers","Depois o tank traz ela"]},
  {"t":"Umbral","sub":"1:24, 1:55; Fogo 1:33, 2:05","short":"Mesmas funções, mais difícil","li":["<b>Marca Umbral</b> em 3: ~1.200 a cada 3 s; borda, depois dissipe","Um <b>buraco negro</b> se forma ali: <b>puxa você</b> e acerta ~3.000; fique bem longe","Buracos negros <b>em linha</b> pela borda, não em monte: empilhados, prendem você no lugar","<b>Fogo Umbral</b>: saia, troque, dissipe; explode ~2.200"]},
  {"t":"Singularidade","sub":"Por volta de 2:20","short":"Cooldowns; tank longe","li":["Ela pula para o meio: puxa todos por 15 s e acerta a raid inteira","<b>Healers: cooldowns agora</b>; tank leve ela para longe, todos fiquem fora","Fogo Lunar perto do fim: <b>dissipe depois do puxão</b>"]},
  {"t":"Resumo da luta","sub":"Resumo","short":"Borda, troque, mova, empilhe","li":["Fique perto; continue girando no sentido horário pela plataforma","Marcas: perto uma da outra na borda, não em cima; dissipe lá, nunca cedo; Fogo para fora, troque, dissipe rápido","Mova quando Starfall terminar, todos no mesmo sentido","Cascade: empilhe no lado Umbral dela; buracos negros em linha","Singularidade: cooldowns, tank longe, fique fora"]}
 ],
 {
  "intro":["Anara Ventofrio é uma sacerdotisa da lua em uma plataforma congelada.","Ela segue um ciclo lunar: Lunar, depois Umbral, depois Singularidade."],
  "pos":["Dois tanks; todo o resto fica perto ao redor dela.","A raid continua se movendo no sentido horário pela plataforma com ela. O que ela deixa para trás fica para trás."],
  "lmark":["Marca Lunar causa ~700 por segundo até ser dissipada. Cada dispel deixa uma Estrela Colapsando que fica.","Jogadores marcados vão para a borda na hora e ficam perto uns dos outros, não em cima.","Dispellers designados: só quando estiverem na borda; nunca cedo. Depois saia; nunca toque em uma estrela."],
  "lfire":["Fogo Lunar: a cada 4 segundos que fica, causa ~1.200 na raid.","Quando dissipado, explode ~2.400 ao redor do tank. O tank sai de perto da raid, off-tank provoca; dissipe lá fora em ~4 segundos."],
  "starfall":["Quando o cast termina, uma estrela trava no ponto de cada jogador. 3 segundos depois cai ali por ~2.500.","Não espere ver: quando o cast terminar, todos se movem no mesmo sentido, horário. Assim ninguém pisa na estrela de outro."],
  "cascade":["Baluarte Astral não a protege: empilhe em um lado dela e continue batendo.","Cascata Lunar: 3 golpes na raid, cada um te empurra para longe dela.","Fique no lado onde vai lutar no Umbral: a raid pousa junta lá, no alcance dos healers. Depois o tank traz ela."],
  "umbral":["Marca Umbral em 3: ~1.200 a cada 3 segundos; borda, depois dissipe.","Um buraco negro se forma ali: puxa você e acerta ~3.000; fique bem longe.","Buracos negros em linha pela borda, não em monte: empilhados, prendem você no lugar. Fogo Umbral: saia, troque, dissipe; explode ~2.200."],
  "sing":["Ela pula para o meio: puxa todos por 15 segundos e acerta a raid inteira.","Healers: cooldowns agora; tank leve ela para longe, todos fiquem fora. Fogo Lunar perto do fim: dissipe depois do puxão."],
  "recap":["Fique perto; continue girando no sentido horário pela plataforma.","Marcas: perto uma da outra na borda, não em cima; dissipe lá, nunca cedo; Fogo para fora, troque, dissipe rápido.","Mova quando Starfall terminar, todos no mesmo sentido. Cascade: empilhe no lado Umbral dela; buracos negros em linha.","Singularidade: cooldowns, tank longe, fique fora."]
 },
 {
  "intro":["Anara Ventofrio é uma sacerdotisa da lua em uma plataforma congelada.","Ela segue um ciclo lunar: Lunar, depois Umbral, depois Singularidade."],
  "pos":["Dois tanks; todo o resto fica perto ao redor dela.","A raid continua se movendo no sentido horário pela plataforma com ela. O que ela deixa para trás fica para trás."],
  "lmark":["Marca Lunar causa ~700 por segundo até ser dissipada. Cada dispel deixa uma Estrela Colapsando que fica.","Jogadores marcados vão para a borda na hora e ficam perto uns dos outros, não em cima.","Dispellers designados: só quando estiverem na borda; nunca cedo. Depois saia; nunca toque em uma estrela."],
  "lfire":["Fogo Lunar: a cada 4 segundos que fica, causa ~1.200 na raid.","Quando dissipado, explode ~2.400 ao redor do tank. O tank sai de perto da raid, off-tank provoca; dissipe lá fora em ~4 segundos."],
  "starfall":["Quando o cast termina, uma estrela trava no ponto de cada jogador. 3 segundos depois cai ali por ~2.500.","Não espere ver: quando o cast terminar, todos se movem no mesmo sentido, horário. Assim ninguém pisa na estrela de outro."],
  "cascade":["Baluarte Astral não a protege: empilhe em um lado dela e continue batendo.","Cascata Lunar: 3 golpes na raid, cada um te empurra para longe dela.","Fique no lado onde vai lutar no Umbral: a raid pousa junta lá, no alcance dos healers. Depois o tank traz ela."],
  "umbral":["Marca Umbral em 3: ~1.200 a cada 3 segundos; borda, depois dissipe.","Um buraco negro se forma ali: puxa você e acerta ~3.000; fique bem longe.","Buracos negros em linha pela borda, não em monte: empilhados, prendem você no lugar. Fogo Umbral: saia, troque, dissipe; explode ~2.200."],
  "sing":["Ela pula para o meio: puxa todos por 15 segundos e acerta a raid inteira.","Healers: cooldowns agora; tank leve ela para longe, todos fiquem fora. Fogo Lunar perto do fim: dissipe depois do puxão."],
  "recap":["Fique perto; continue girando no sentido horário pela plataforma.","Marcas: perto uma da outra na borda, não em cima; dissipe lá, nunca cedo; Fogo para fora, troque, dissipe rápido.","Mova quando Starfall terminar, todos no mesmo sentido. Cascade: empilhe no lado Umbral dela; buracos negros em linha.","Singularidade: cooldowns, tank longe, fique fora."]
 })

build('minderel',
 {"name":"Ancião Minderel","tab":"Minderel","order":"Caçadoras, adds, depois ele","face":"img/minderel/boss-face.png","subtitle":"Cume Hyjal, Picos do Sul","gate_line":"Caçadoras, adds e Ala'ro, passo a passo","end_title":"Esse é o Ancião Minderel","end_line":"Cure o Ala'ro; troque Caçadoras no Lunar Rage. Mate os Talons nos icebergs, junte Sentinelas, kite cada Garra. Burn nele enquanto congelado; troque tanks no Faerie Fire; cure no Moonfire.","foot":"","biome":["Nevado","Montanha"]},
 [
  {"t":"Ancião Minderel","sub":"Cume Hyjal, Picos do Sul","short":"Caçadoras, adds, depois ele","li":["Duas <b>Caçadoras</b> e ondas de elfos noturnos primeiro","<b>Ala'ro</b>, o urso amigo, precisa de cura a luta inteira","Depois o Ancião Minderel entra"]},
  {"t":"Posições","sub":"O pull","short":"Um tank em cada Caçadora","li":["Um tank em cada Caçadora, um pouco separadas","Melee na <b>Sylandris</b> primeiro; ranged e healers 15–20 yd ao norte","Healers: <b>curem o Ala'ro</b> desde o pull"]},
  {"t":"As Caçadoras","sub":"Sylandris, depois Aelandra","short":"Ordem de kill; espalhe para Glaives","li":["Mate <b>Sylandris</b> primeiro, depois <b>Aelandra</b>","<b>Glaives</b> ricocheteiam entre jogadores próximos: não empilhem","<b>Feixe Lucente</b>: ~900 em um jogador; 3 s depois o ponto explode, ~1.600","<b>Saia do ponto</b> e não fique do lado de quem foi atingido"]},
  {"t":"Fúria Lunar","sub":"Na metade da vida, uma vez cada","short":"Troque Caçadoras nisso","li":["Cada Caçadora conjura uma vez, na <b>metade da vida</b>; depois continua acertando todos perto dela","Sylandris na metade, então <b>troque para Aelandra</b>; volte quando Aelandra conjurar","Tanks também saem: com o melee, ou logo fora, pegando Sentinelas"]},
  {"t":"Os adds","sub":"A partir de 0:24","short":"Junte Sentinelas, mate Talons","li":["<b>Sentinelas</b> pelo leste: tank principal junta, melee dá cleave","De ~0:37, a cada 30 s: <b>dois Druidas da Garra (Talons)</b> nos <b>icebergs</b>, noroeste e nordeste","Eles <b>Debilitam o Ala'ro</b>: não deixe vivos","Ranged: dano ao longo do tempo nos dois, ou um por vez","Melee sem nada para bater: <b>Draught of Water Walking</b>, vá pela água"]},
  {"t":"Druidas da Garra","sub":"Um por minuto, a partir de ~1:07","short":"Kite, um slow em cada","li":["Um por vez, a cada minuto; <b>Berserk</b>, e alguns golpes matam qualquer um","Não dependa de stuns: um erro e ele solta","<b>Um hunter kita</b>, um jogador mantém <b>Hamstring</b> ou <b>Frost Trap</b>; a raid mata"]},
  {"t":"Ancião Minderel","sub":"Entra quando Ala'ro estiver cheio","short":"Burn enquanto congelado","li":["Cure o Ala'ro <b>até encher</b> e ele entra","<b>Cristalizar</b>: congelado 10 s, ao entrar e a cada 45 s","Congelado: +25% de dano de Fogo recebido. <b>Burn nele</b>"]},
  {"t":"Fogo Lunar e Ciclone","sub":"E Fogo Feérico no tank dele","short":"Cure, desvie, troque tanks","li":["<b>Fogo Lunar</b> em 7, depois 12 s de queimadura: <b>cure-os</b>","<b>Ciclone</b> vai e volta: desvie, ou 6 s atordoado","<b>Fogo Feérico</b> corta a armadura do tank por 25 s: <b>o outro tank provoca</b>"]},
  {"t":"Aflição Prismática","sub":"A partir de ~3:40, a cada 47 s","short":"Cure, decurse, empurre","li":["Três debuffs em 4–5 jogadores cada","<b>Bloom</b>: veneno, cure. <b>Enfraquecer</b>: maldição, remova em 10 s ou ~3.700","<b>Murchar</b>: 30% mais lento"]},
  {"t":"Resumo da luta","sub":"Resumo","short":"Cure Ala'ro, troque, kite, burn","li":["Cure o Ala'ro; troque Caçadoras no Lunar Rage","Mate os Talons nos icebergs, junte Sentinelas, kite cada Garra","Burn nele enquanto congelado; troque tanks no Faerie Fire; cure no Moonfire"]}
 ],
 {
  "intro":["Duas Caçadoras e ondas de elfos noturnos vêm primeiro.","Ala'ro, o urso amigo, precisa de cura a luta inteira. Depois o Ancião Minderel entra."],
  "pos":["Um tank em cada Caçadora, um pouco separadas.","Melee na Sylandris primeiro; ranged e healers 15–20 jardas ao norte.","Healers: curem o Ala'ro desde o pull."],
  "hunt":["Mate Sylandris primeiro, depois Aelandra.","Glaives ricocheteiam entre jogadores próximos: não empilhem.","Feixe Lucente acerta ~900 em um jogador; 3 segundos depois o ponto explode por ~1.600. Saia do ponto e não fique do lado de quem foi atingido."],
  "rage":["Cada Caçadora conjura Lunar Rage uma vez, na metade da vida; depois continua acertando todos perto dela.","Sylandris na metade, então troque para Aelandra; volte quando Aelandra conjurar. Tanks também saem."],
  "adds":["Sentinelas pelo leste: tank principal junta, melee dá cleave.","A partir de ~0:37, a cada 30 segundos, dois Druidas da Garra (Talons) nos icebergs noroeste e nordeste. Eles Debilitam o Ala'ro: não deixe vivos.","Ranged: dano ao longo do tempo nos dois, ou um por vez. Melee sem nada para bater: use Draught of Water Walking e vá pela água."],
  "claws":["Um por vez, a cada minuto; entra em Berserk e alguns golpes matam qualquer um.","Não dependa de stuns. Um hunter kita, um jogador mantém Hamstring ou Frost Trap; a raid mata."],
  "elder":["Cure o Ala'ro até encher e ele entra.","Cristalizar: congelado 10 segundos ao entrar e a cada 45 segundos. Congelado recebe +25% de dano de Fogo. Burn nele."],
  "moon":["Fogo Lunar em 7, depois 12 segundos de queimadura: cure-os.","Ciclone vai e volta: desvie, ou 6 segundos atordoado. Fogo Feérico corta a armadura do tank por 25 segundos: o outro tank provoca."],
  "prism":["Três debuffs em 4–5 jogadores cada.","Bloom: veneno, cure. Enfraquecer: maldição, remova em 10 segundos ou ~3.700. Murchar: 30% mais lento."],
  "recap":["Cure o Ala'ro; troque Caçadoras no Lunar Rage.","Mate os Talons nos icebergs, junte Sentinelas, kite cada Garra.","Burn nele enquanto congelado; troque tanks no Faerie Fire; cure no Moonfire."]
 },
 {
  "intro":["Duas Caçadoras e ondas de elfos noturnos vêm primeiro.","Ala'ro, o urso amigo, precisa de cura a luta inteira. Depois o Ancião Minderel entra."],
  "pos":["Um tank em cada Caçadora, um pouco separadas.","Melee na Sylandris primeiro; ranged e healers 15–20 jardas ao norte.","Healers: curem o Ala'ro desde o pull."],
  "hunt":["Mate Sylandris primeiro, depois Aelandra.","Glaives ricocheteiam entre jogadores próximos: não empilhem.","Feixe Lucente acerta ~900 em um jogador; 3 segundos depois o ponto explode por ~1.600. Saia do ponto e não fique do lado de quem foi atingido."],
  "rage":["Cada Caçadora conjura Lunar Rage uma vez, na metade da vida; depois continua acertando todos perto dela.","Sylandris na metade, então troque para Aelandra; volte quando Aelandra conjurar. Tanks também saem."],
  "adds":["Sentinelas pelo leste: tank principal junta, melee dá cleave.","A partir de ~0:37, a cada 30 segundos, dois Druidas da Garra (Talons) nos icebergs noroeste e nordeste. Eles Debilitam o Ala'ro: não deixe vivos.","Ranged: dano ao longo do tempo nos dois, ou um por vez. Melee sem nada para bater: use Draught of Water Walking e vá pela água."],
  "claws":["Um por vez, a cada minuto; entra em Berserk e alguns golpes matam qualquer um.","Não dependa de stuns. Um hunter kita, um jogador mantém Hamstring ou Frost Trap; a raid mata."],
  "elder":["Cure o Ala'ro até encher e ele entra.","Cristalizar: congelado 10 segundos ao entrar e a cada 45 segundos. Congelado recebe +25% de dano de Fogo. Burn nele."],
  "moon":["Fogo Lunar em 7, depois 12 segundos de queimadura: cure-os.","Ciclone vai e volta: desvie, ou 6 segundos atordoado. Fogo Feérico corta a armadura do tank por 25 segundos: o outro tank provoca."],
  "prism":["Três debuffs em 4–5 jogadores cada.","Bloom: veneno, cure. Enfraquecer: maldição, remova em 10 segundos ou ~3.700. Murchar: 30% mais lento."],
  "recap":["Cure o Ala'ro; troque Caçadoras no Lunar Rage.","Mate os Talons nos icebergs, junte Sentinelas, kite cada Garra.","Burn nele enquanto congelado; troque tanks no Faerie Fire; cure no Moonfire."]
 })
