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

build('council',
 {"name":"Conselho dos Espinhos","tab":"Conselho","order":"Quatro druidas, uma barra de vida","face":"img/sendariel-face.png","subtitle":"Cume Hyjal, Agulha-raiz","gate_line":"Sendariel oeste, chute Mave, cooldowns no Baelin, passo a passo","end_title":"Esse é o Conselho dos Espinhos","end_line":"Sendariel oeste com o tank, os healers e todos os Treants. Saia do Furacão; interrompa toda Tranquilidade. Cooldowns de tank na forma de urso; cure o Enxame.","foot":"","biome":["Floresta","Montanha"]},
 [
  {"t":"Conselho dos Espinhos","sub":"Cume Hyjal, Agulha-raiz","short":"Quatro druidas, uma barra de vida","li":["<b>Baelin</b>, <b>Mave</b>, <b>Lady Starsong</b> e <b>Ancião Sendariel</b>","Uma barra de vida compartilhada: dano em qualquer um conta","Cada um precisa do seu próprio tank"]},
  {"t":"Posições","sub":"O pull","short":"Sendariel oeste, resto leste","li":["Quatro tanks, um por druida","<b>Sendariel</b> fica na <b>plataforma oeste</b>, com o tank dele, 2 healers e 1–2 hunters ou magos de gelo","Baelin, Mave e Starsong são levados para <b>leste</b>, cerca de 60 yd; a raid fica entre eles"]},
  {"t":"Força da Natureza","sub":"A partir de 0:16, a cada ~35 s","short":"O tank dele anda com os Treants pela plataforma","li":["Sendariel traz um grupo de <b>Treants</b>","O tank dele pega todos e <b>continua andando</b> com eles pela plataforma; <b>Frost Trap</b> e <b>Frost Nova</b> desaceleram","Nunca mate: mais continuam vindo e acumulam"]},
  {"t":"Furacão","sub":"A partir de 0:33, a cada 49 s","short":"Saia na hora","li":["Tempestade em jogadores perto do Sendariel: ~1.050 a cada 3 s, 25% de lentidão, 30 s","<b>Saia na hora</b>","A raid fica bem a leste, fora do caminho"]},
  {"t":"Tranquilidade","sub":"A partir de 0:21, cerca de a cada 22 s","short":"Interrompa todas","li":["<b>Tranquilidade</b> da Mave: cast de 1,5 s","<b>Interrompa todas</b>: o tank dela, com rogues e shamans prontos","Uma que terminar cura os quatro em 18.000 a cada 2 s por 10 s: cerca de 350.000"]},
  {"t":"Baelin","sub":"Ciclo de 70 s","short":"Cooldowns na forma de urso","li":["<b>Forma de gato</b> 30 s: Rake, Rip e Ferocious Bite no tank","<b>Forma de urso</b> 30 s: <b>Maul</b> a cada 6 s, cerca de quatro vezes o golpe normal","Cooldowns de tank vão na forma de urso"]},
  {"t":"Rugido Fortalecedor","sub":"No fim da forma de urso","short":"+5% a cada vez; depois um stun","li":["Todos os quatro, e todo Treant, causam 5% a mais","Isso <b>acumula</b> pelo resto da luta","Depois Baelin fica <b>atordoado</b> por 10 s"]},
  {"t":"Lady Starsong","sub":"Mass Insect Swarm a partir de 0:47, a cada 47 s","short":"Starsurge: atrás do pilar; saia do círculo; cure","li":["Tankeada em melee ao lado do <b>pilar sudeste</b>","<b>Starsurge</b> (cast de 3 s): o tank passa <b>para trás do pilar</b>, fora da visão dela, para falhar","<b>Dissipe Moonfire</b>; o círculo roxo de 3 yd: o tank <b>sai</b>","<b>Mass Insect Swarm</b> em 5, ~1.100 a cada 3 s: <b>cure na hora</b>"]},
  {"t":"Resumo da luta","sub":"Resumo","short":"Oeste, saia, kick, cooldowns, cure","li":["Sendariel oeste com o tank, os healers e todos os Treants","Saia do Furacão; interrompa toda Tranquilidade","Cooldowns de tank na forma de urso; cure o Enxame"]}
 ],
 {
  "intro":["Conselho dos Espinhos reúne Baelin, Mave, Lady Starsong e Ancião Sendariel.","Uma barra de vida compartilhada: dano em qualquer um conta. Cada um precisa do seu próprio tank."],
  "pos":["Quatro tanks, um por druida.","Sendariel fica na plataforma oeste, com o tank dele, 2 healers e 1–2 hunters ou magos de gelo.","Baelin, Mave e Starsong são levados para leste, cerca de 60 jardas; a raid fica entre eles."],
  "treants":["Sendariel traz um grupo de Treants.","O tank dele pega todos e continua andando com eles pela plataforma; Frost Trap e Frost Nova desaceleram.","Nunca mate: mais continuam vindo e acumulam."],
  "hurricane":["Furacão cria uma tempestade em jogadores perto do Sendariel: ~1.050 a cada 3 segundos, 25% de lentidão, 30 segundos.","Saia na hora. A raid fica bem a leste, fora do caminho."],
  "tranq":["Tranquilidade da Mave é um cast de 1,5 segundo.","Interrompa todas: o tank dela, com rogues e shamans prontos.","Uma que terminar cura os quatro em 18.000 a cada 2 segundos por 10 segundos: cerca de 350.000."],
  "baelin":["Forma de gato 30 segundos: Rake, Rip e Ferocious Bite no tank.","Forma de urso 30 segundos: Maul a cada 6 segundos, cerca de quatro vezes o golpe normal. Cooldowns de tank vão na forma de urso."],
  "roar":["Rugido Fortalecedor faz todos os quatro, e todo Treant, causarem 5% a mais. Isso acumula pelo resto da luta.","Depois Baelin fica atordoado por 10 segundos."],
  "starsong":["Lady Starsong é tanqueada em melee ao lado do pilar sudeste.","Starsurge (cast de 3 segundos): o tank passa para trás do pilar, fora da visão dela, para falhar.","Dissipe Moonfire; no círculo roxo de 3 jardas o tank sai. Mass Insect Swarm em 5, ~1.100 a cada 3 segundos: cure na hora."],
  "recap":["Sendariel oeste com o tank, os healers e todos os Treants.","Saia do Furacão; interrompa toda Tranquilidade.","Cooldowns de tank na forma de urso; cure o Enxame."]
 },
 {
  "intro":["Conselho dos Espinhos reúne Baelin, Mave, Lady Starsong e Ancião Sendariel.","Uma barra de vida compartilhada: dano em qualquer um conta. Cada um precisa do seu próprio tank."],
  "pos":["Quatro tanks, um por druida.","Sendariel fica na plataforma oeste, com o tank dele, 2 healers e 1–2 hunters ou magos de gelo.","Baelin, Mave e Starsong são levados para leste, cerca de 60 jardas; a raid fica entre eles."],
  "treants":["Sendariel traz um grupo de Treants.","O tank dele pega todos e continua andando com eles pela plataforma; Frost Trap e Frost Nova desaceleram.","Nunca mate: mais continuam vindo e acumulam."],
  "hurricane":["Furacão cria uma tempestade em jogadores perto do Sendariel: ~1.050 a cada 3 segundos, 25% de lentidão, 30 segundos.","Saia na hora. A raid fica bem a leste, fora do caminho."],
  "tranq":["Tranquilidade da Mave é um cast de 1,5 segundo.","Interrompa todas: o tank dela, com rogues e shamans prontos.","Uma que terminar cura os quatro em 18.000 a cada 2 segundos por 10 segundos: cerca de 350.000."],
  "baelin":["Forma de gato 30 segundos: Rake, Rip e Ferocious Bite no tank.","Forma de urso 30 segundos: Maul a cada 6 segundos, cerca de quatro vezes o golpe normal. Cooldowns de tank vão na forma de urso."],
  "roar":["Rugido Fortalecedor faz todos os quatro, e todo Treant, causarem 5% a mais. Isso acumula pelo resto da luta.","Depois Baelin fica atordoado por 10 segundos."],
  "starsong":["Lady Starsong é tanqueada em melee ao lado do pilar sudeste.","Starsurge (cast de 3 segundos): o tank passa para trás do pilar, fora da visão dela, para falhar.","Dissipe Moonfire; no círculo roxo de 3 jardas o tank sai. Mass Insect Swarm em 5, ~1.100 a cada 3 segundos: cure na hora."],
  "recap":["Sendariel oeste com o tank, os healers e todos os Treants.","Saia do Furacão; interrompa toda Tranquilidade.","Cooldowns de tank na forma de urso; cure o Enxame."]
 })

build('nythus',
 {"name":"Nythus, o Ligado ao Sonho","tab":"Nythus","order":"Empilhe, troque, quebre, burn","face":"img/nythus/boss-face.png","subtitle":"Cume Hyjal, Agulha-raiz","gate_line":"Troque nos Breaths, quebre os espinhos, burn no Waking, passo a passo","end_title":"Esse é Nythus, o Ligado ao Sonho","end_line":"Troque a provocação em cada Breath. Fique empilhado; um ou dois ranged bem longe. Quebre todo espinho rápido, inclusive os deles. Recupere mana no Sonho; burn no Despertar.","foot":"","biome":["Floresta","Montanha"]},
 [
  {"t":"Nythus, o Ligado ao Sonho","sub":"Cume Hyjal, Agulha-raiz","short":"Nunca se move; termina em 10%","li":["Ele nunca se move; a luta termina em 10%","<b>Agonia Enraizada</b>: ~140 em todos a cada 2 s, a luta inteira","Dois tanks"]},
  {"t":"Posições","sub":"O pull","short":"Empilhe a leste; um ou dois ranged bem longe","li":["Dois tanks ao sul dele, ~25 yd do meio: a hitbox dele é enorme","Todos os outros, <b>healers também</b>, em um grupo no lado leste, ~20 yd fora","Apenas <b>um ou dois ranged</b> bem longe, sozinhos"]},
  {"t":"Raio Esmeralda","sub":"Cerca de a cada 16 s","short":"Só os ranged longe recebem","li":["Cast de 2 s em um dos jogadores <b>mais distantes</b>; encadeia em quem estiver a 12 yd","Em grupo acerta 3–5 de uma vez","Ranged longe a 13 yd de qualquer um: só eles levam, ~1.500"]},
  {"t":"Sopro da Decadência","sub":"A cada 18 s, no tank","short":"Troca de taunt em todo Breath","li":["Cast de 3 s: ~3.700 de Natureza no tank","Depois 60% mais dano de Natureza recebido por 30 s","<b>Troque a provocação em todo Breath</b>; ninguém mais na frente dele"]},
  {"t":"Espinhos Esmagadores","sub":"0:30, depois a cada 51 s","short":"Quebre rápido, os deles também","li":["5 jogadores aleatórios enraizados, inclusive tanks: ~1.600 a cada 1,5 s","Após 25 s, <b>Abraço Esmagador</b> mata eles","Empilhados, ficam todos no mesmo lugar: <b>todos quebram</b>","Em um ranged longe: <b>ranged quebra na hora</b>"]},
  {"t":"Sonho Instável","sub":"Por volta de 0:51, uma vez","short":"Healers recuperam mana","li":["Cast de 5 s, depois 30 s para todos:","15% de aceleração e grande bônus de regeneração de mana","Mas 15% mais dano recebido; <b>healers, recuperem mana</b>"]},
  {"t":"Despertar sem Sonhos","sub":"Por volta de 1:26, uma vez","short":"Todos os cooldowns aqui","li":["Ele fica <b>atordoado 10 s</b> e recebe <b>dano dobrado</b>","<b>Todos os cooldowns e poções</b> vão aqui","Depois Breath, Raio e Espinhos até 10%"]},
  {"t":"Resumo da luta","sub":"Resumo","short":"Troque, empilhe, quebre, burn","li":["Troque a provocação em cada Breath","Fiquem empilhados; um ou dois ranged bem longe","Quebre todo espinho rápido, os deles também","Recupere mana no Sonho; burn no Despertar"]}
 ],
 {
  "intro":["Nythus, o Ligado ao Sonho, nunca se move; a luta termina em 10%.","Agonia Enraizada causa ~140 em todos a cada 2 segundos a luta inteira. Dois tanks."],
  "pos":["Dois tanks ao sul dele, ~25 jardas do meio: a hitbox dele é enorme.","Todos os outros, healers também, em um grupo no lado leste, ~20 jardas fora.","Apenas um ou dois ranged bem longe, sozinhos."],
  "lightning":["Raio Esmeralda é um cast de 2 segundos em um dos jogadores mais distantes; encadeia em quem estiver a 12 jardas.","Em grupo acerta 3–5 de uma vez. Ranged longe a 13 jardas de qualquer um: só eles levam, ~1.500."],
  "breath":["Sopro da Decadência é um cast de 3 segundos: ~3.700 de Natureza no tank.","Depois 60% mais dano de Natureza recebido por 30 segundos. Troque a provocação em todo Breath; ninguém mais na frente dele."],
  "bramble":["Espinhos Esmagadores enraíza 5 jogadores aleatórios, inclusive tanks: ~1.600 a cada 1,5 segundo.","Após 25 segundos, Abraço Esmagador mata eles. Empilhados, ficam todos no mesmo lugar: todos quebram. Em um ranged longe, ranged quebra na hora."],
  "dream":["Sonho Instável: cast de 5 segundos, depois 30 segundos para todos com 15% de aceleração e grande bônus de regeneração de mana.","Mas 15% mais dano recebido; healers, recuperem mana."],
  "waking":["Despertar sem Sonhos: ele fica atordoado 10 segundos e recebe dano dobrado.","Todos os cooldowns e poções vão aqui. Depois Breath, Raio e Espinhos até 10%."],
  "recap":["Troque a provocação em cada Breath.","Fiquem empilhados; um ou dois ranged bem longe.","Quebre todo espinho rápido, os deles também. Recupere mana no Sonho; burn no Despertar."]
 },
 {
  "intro":["Nythus, o Ligado ao Sonho, nunca se move; a luta termina em 10%.","Agonia Enraizada causa ~140 em todos a cada 2 segundos a luta inteira. Dois tanks."],
  "pos":["Dois tanks ao sul dele, ~25 jardas do meio: a hitbox dele é enorme.","Todos os outros, healers também, em um grupo no lado leste, ~20 jardas fora.","Apenas um ou dois ranged bem longe, sozinhos."],
  "lightning":["Raio Esmeralda é um cast de 2 segundos em um dos jogadores mais distantes; encadeia em quem estiver a 12 jardas.","Em grupo acerta 3–5 de uma vez. Ranged longe a 13 jardas de qualquer um: só eles levam, ~1.500."],
  "breath":["Sopro da Decadência é um cast de 3 segundos: ~3.700 de Natureza no tank.","Depois 60% mais dano de Natureza recebido por 30 segundos. Troque a provocação em todo Breath; ninguém mais na frente dele."],
  "bramble":["Espinhos Esmagadores enraíza 5 jogadores aleatórios, inclusive tanks: ~1.600 a cada 1,5 segundo.","Após 25 segundos, Abraço Esmagador mata eles. Empilhados, ficam todos no mesmo lugar: todos quebram. Em um ranged longe, ranged quebra na hora."],
  "dream":["Sonho Instável: cast de 5 segundos, depois 30 segundos para todos com 15% de aceleração e grande bônus de regeneração de mana.","Mas 15% mais dano recebido; healers, recuperem mana."],
  "waking":["Despertar sem Sonhos: ele fica atordoado 10 segundos e recebe dano dobrado.","Todos os cooldowns e poções vão aqui. Depois Breath, Raio e Espinhos até 10%."],
  "recap":["Troque a provocação em cada Breath.","Fiquem empilhados; um ou dois ranged bem longe.","Quebre todo espinho rápido, os deles também. Recupere mana no Sonho; burn no Despertar."]
 })

build('wildking',
 {"name":"O Rei Selvagem","tab":"Rei Selvagem","order":"Bestas, espíritos, Forma Selvagem","face":"img/wildking/boss-face.png","subtitle":"Cume Hyjal, Pináculo do Sonho","gate_line":"Feras, espíritos e Forma Selvagem, passo a passo","end_title":"Esse é o Rei Selvagem","end_line":"Um tank na frente, todos atrás. Aranha: empilhe, limpe, casulos. Lagarto: espalhe, 10 jardas do tank, corra do golpe. Corvo: troque tanks, remova o medo. Mate todo espírito; fique fora das poças.","foot":"","biome":["Floresta","Montanha"]},
 [
  {"t":"O Rei Selvagem","sub":"Bestas, espíritos, Forma Selvagem","short":"Bestas, espíritos, Forma Selvagem","li":["Uma forma de besta a cada <span class=\"t\">~40 s</span>, <span class=\"t\">30 s</span> cada, em ordem aleatória","<span class=\"t\">85%</span>: Queda do Sonho","<span class=\"t\">65%</span>: Espíritos Selvagens","<span class=\"t\">44%</span>: Forma Selvagem"]},
  {"t":"Posições","sub":"Um tank na frente, todos atrás","short":"Um tank na frente, todos atrás","li":["Puxe ele do spawn para o meio","Um tank segura, virado para longe da raid","O outro tank e melee nas costas","Healers <span class=\"t\">~12 yd</span> atrás, ranged <span class=\"t\">~18 yd</span>"]},
  {"t":"Ira Cósmica","sub":"Cure o tank; Grounding come um","short":"Cure o tank","li":["Casts de <span class=\"t\">2 s</span>, em sequência, entre as formas","<span class=\"t\">~6.400</span> de Natureza cada","Um Totem de Grounding no grupo do tank come um"]},
  {"t":"Forma de Aranha","sub":"Empilhe, limpe, quebre os casulos","short":"Stack, limpe, casulos","li":["Todos a <span class=\"t\">~10 yd</span> dele","Malignidade duas vezes: veneno em até <span class=\"t\">5</span>; limpe na hora","Tumba de Seda <span class=\"t\">~18 s</span> dentro: <span class=\"t\">5</span> casulos, <span class=\"t\">~11.000</span> de vida cada","Dinamite e cargas de sapador quebram mais rápido","Sapador: cooldown de <span class=\"t\">5 min</span>. Guarde para uma forma de aranha após <span class=\"t\">65%</span>"]},
  {"t":"Forma de Lagarto Trovão","sub":"Espalhe; 10 jardas do tank dele","short":"Espalhe e respeite 10 yd","li":["Ranged e healers <span class=\"t\">~22 yd</span> atrás, <span class=\"t\">5 yd</span> separados","Cadeia de Raios no tank dele, <span class=\"t\">3</span> vezes","Salta para quem estiver a <span class=\"t\">10 yd</span>, mais forte a cada salto","Melee e o outro tank: <span class=\"t\">10+ yd</span> do tank dele","Um <b>Totem de Grounding</b> come um: shamans no grupo do tank revezam"]},
  {"t":"Golpe Selvagem","sub":"Corra para fora de 15 jardas","short":"Saia das 15 jardas","li":["Ele salta em um jogador aleatório","Cast de <span class=\"t\">3 s</span>: <span class=\"t\">~3.350</span> e stun de <span class=\"t\">4 s</span> em 15 yd","Quem estiver perto do ponto corre para fora; melee, não persiga","Os tanks pegam ele de volta"]},
  {"t":"Forma de Corvo do Medo","sub":"Troque tanks; remova o medo","short":"Troque tanks e remova medo","li":["Laceração Cruel: sangramento de <span class=\"t\">30 s</span>, metade da cura recebida","Troque tanks após cada um","Guincho <span class=\"t\">~16 s</span> dentro: teme até <span class=\"t\">5</span>","Dissipe (Magia) ou Totem de Tremor","Um espírito te perseguindo? Fique longe dele: um medo pode te jogar nele"]},
  {"t":"Queda do Sonho","sub":"A luta inteira; resistência a Natureza","short":"Dano constante de Natureza","li":["De <span class=\"t\">85%</span> até o fim","<span class=\"t\">~110</span> de Natureza em todos a cada <span class=\"t\">2 s</span>","É o maior dano que você toma","Resistência a Natureza ajuda"]},
  {"t":"Espíritos Selvagens","sub":"Kite através do boss; continue andando","short":"Kite pelo boss e continue andando","li":["Um a cada <span class=\"t\">8 s</span> perto da borda; fixa em um jogador aleatório","<span class=\"t\">~14.000</span> de vida: ranged mata na hora","Seu? <b>Kite através do boss</b> para o melee dar cleave, e continue andando","Melee: kite passando por ele, depois bata em um espírito do outro lado","Se alcançar você: <span class=\"t\">~3.400</span> de Natureza em 10 yd"]},
  {"t":"Forma Selvagem","sub":"Tudo ao mesmo tempo; fora das poças","short":"Tudo junto; saia das poças","li":["Cast de <span class=\"t\">15 s</span>, depois até ele morrer:","Cadeia de Raios a cada <span class=\"t\">13 s</span>; Malignidade e Laceração cerca de a cada <span class=\"t\">20 s</span>","Poças de Assimilação a cada <span class=\"t\">10 s</span>: <span class=\"t\">~1.700</span> por golpe e cura ele","Espíritos e Queda do Sonho continuam"]},
  {"t":"Resumo da luta","sub":"Stack, espalhe, troque, mate espíritos","short":"Stack, spread, swap, espíritos","li":["Um tank na frente, todos atrás","Aranha: empilhe, limpe, casulos","Lagarto: espalhe, 10 jardas do tank, corra do golpe","Corvo: troque tanks, remova o medo","Mate todo espírito; fique fora das poças"]}
 ],
 {
  "intro":["O Rei Selvagem muda de forma de besta a cada ~40 segundos, por 30 segundos, em ordem aleatória.","Aos 85% começa Queda do Sonho, aos 65% Espíritos Selvagens e aos 44% Forma Selvagem."],
  "pos":["Puxe ele do spawn para o meio.","Um tank segura, virado para longe da raid. O outro tank e melee nas costas. Healers ~12 jardas atrás, ranged ~18 jardas."],
  "wrath":["Ira Cósmica: casts de 2 segundos, em sequência, entre as formas.","Cerca de 6.400 de Natureza cada. Um Totem de Grounding no grupo do tank come um."],
  "spider":["Forma de Aranha: todos a ~10 jardas dele.","Malignidade duas vezes: veneno em até 5; limpe na hora. Tumba de Seda ~18 segundos depois: 5 casulos com ~11.000 de vida cada.","Dinamite e cargas de sapador quebram mais rápido. Guarde sapador para uma forma de aranha após 65%."],
  "lizard":["Forma de Lagarto Trovão: ranged e healers ~22 jardas atrás, 5 jardas separados.","Cadeia de Raios no tank dele 3 vezes. Salta para quem estiver a 10 jardas, mais forte a cada salto.","Melee e o outro tank ficam 10+ jardas do tank dele. Um Totem de Grounding come um."],
  "slam":["Golpe Selvagem: ele salta em um jogador aleatório.","Cast de 3 segundos: ~3.350 e stun de 4 segundos em 15 jardas. Quem estiver perto corre para fora; melee não persiga. Os tanks pegam ele de volta."],
  "raven":["Forma de Corvo do Medo: Laceração Cruel aplica sangramento de 30 segundos e reduz metade da cura recebida. Troque tanks após cada um.","Guincho ~16 segundos depois teme até 5. Dissipe (Magia) ou Totem de Tremor. Se um espírito te perseguir, fique longe dele."],
  "dreamfall":["Queda do Sonho vai de 85% até o fim.","Causa ~110 de Natureza em todos a cada 2 segundos. É o maior dano que você toma. Resistência a Natureza ajuda."],
  "spirits":["Um espírito a cada 8 segundos perto da borda; fixa em um jogador aleatório. ~14.000 de vida: ranged mata na hora.","Se for seu, kite através do boss para o melee dar cleave e continue andando. Se alcançar você, explode por ~3.400 de Natureza em 10 jardas."],
  "wild":["Forma Selvagem: cast de 15 segundos, depois até ele morrer.","Cadeia de Raios a cada 13 segundos; Malignidade e Laceração cerca de a cada 20 segundos.","Poças de Assimilação a cada 10 segundos: ~1.700 por golpe e cura ele. Espíritos e Queda do Sonho continuam."],
  "recap":["Um tank na frente, todos atrás.","Aranha: empilhe, limpe, casulos. Lagarto: espalhe, 10 jardas do tank, corra do golpe.","Corvo: troque tanks, remova o medo. Mate todo espírito; fique fora das poças."]
 },
 {
  "intro":["O Rei Selvagem muda de forma de besta a cada ~40 segundos, por 30 segundos, em ordem aleatória.","Aos 85% começa Queda do Sonho, aos 65% Espíritos Selvagens e aos 44% Forma Selvagem."],
  "pos":["Puxe ele do spawn para o meio.","Um tank segura, virado para longe da raid. O outro tank e melee nas costas. Healers ~12 jardas atrás, ranged ~18 jardas."],
  "wrath":["Ira Cósmica: casts de 2 segundos, em sequência, entre as formas.","Cerca de 6.400 de Natureza cada. Um Totem de Grounding no grupo do tank come um."],
  "spider":["Forma de Aranha: todos a ~10 jardas dele.","Malignidade duas vezes: veneno em até 5; limpe na hora. Tumba de Seda ~18 segundos depois: 5 casulos com ~11.000 de vida cada.","Dinamite e cargas de sapador quebram mais rápido. Guarde sapador para uma forma de aranha após 65%."],
  "lizard":["Forma de Lagarto Trovão: ranged e healers ~22 jardas atrás, 5 jardas separados.","Cadeia de Raios no tank dele 3 vezes. Salta para quem estiver a 10 jardas, mais forte a cada salto.","Melee e o outro tank ficam 10+ jardas do tank dele. Um Totem de Grounding come um."],
  "slam":["Golpe Selvagem: ele salta em um jogador aleatório.","Cast de 3 segundos: ~3.350 e stun de 4 segundos em 15 jardas. Quem estiver perto corre para fora; melee não persiga. Os tanks pegam ele de volta."],
  "raven":["Forma de Corvo do Medo: Laceração Cruel aplica sangramento de 30 segundos e reduz metade da cura recebida. Troque tanks após cada um.","Guincho ~16 segundos depois teme até 5. Dissipe (Magia) ou Totem de Tremor. Se um espírito te perseguir, fique longe dele."],
  "dreamfall":["Queda do Sonho vai de 85% até o fim.","Causa ~110 de Natureza em todos a cada 2 segundos. É o maior dano que você toma. Resistência a Natureza ajuda."],
  "spirits":["Um espírito a cada 8 segundos perto da borda; fixa em um jogador aleatório. ~14.000 de vida: ranged mata na hora.","Se for seu, kite através do boss para o melee dar cleave e continue andando. Se alcançar você, explode por ~3.400 de Natureza em 10 jardas."],
  "wild":["Forma Selvagem: cast de 15 segundos, depois até ele morrer.","Cadeia de Raios a cada 13 segundos; Malignidade e Laceração cerca de a cada 20 segundos.","Poças de Assimilação a cada 10 segundos: ~1.700 por golpe e cura ele. Espíritos e Queda do Sonho continuam."],
  "recap":["Um tank na frente, todos atrás.","Aranha: empilhe, limpe, casulos. Lagarto: espalhe, 10 jardas do tank, corra do golpe.","Corvo: troque tanks, remova o medo. Mate todo espírito; fique fora das poças."]
 })
