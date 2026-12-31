import os
import json, os, copy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
SITE = ROOT / "site"
gid="onyxia"
meta = json.load(open(os.path.join(str(SCRIPTS),f"{gid}.meta.json"),'r',encoding='utf-8'))
tips = json.load(open(os.path.join(str(SCRIPTS),f"{gid}.tips.json"),'r',encoding='utf-8'))
tim_en = json.load(open(os.path.join(str(SCRIPTS),f"{gid}.en.tim.json"),'r',encoding='utf-8'))['tim']
meta_pt = {"name":"Onyxia","tab":"","order":"Três fases","face":meta["face"],"subtitle":"Covil da Onyxia","gate_line":"As três fases, passo a passo","end_title":"Essa é a Onyxia","end_line":"Focinho na parede, raid no lado esquerdo dela, e todo medo no tank quebrado.","foot":"","biome":["Vulcânico","Subterrâneo"],"av":meta.get("av","")}
steps_pt = [
  {"t":"Onyxia","sub":"Covil da Onyxia","short":"Três fases; fique no lado esquerdo dela","li":["No chão até 65%, no ar até 40%, depois no chão de novo","A <b>frente</b> e a <b>cauda</b> dela causam a maior parte do dano","A fase 3 adiciona um medo em toda a raid"]},
  {"t":"Posições","sub":"O pull","short":"Focinho na parede, raid no lado esquerdo","li":["A raid inteira entra colada na parede <b>esquerda</b>","O tank puxa ela até a parede de trás: ela fica virada para a parede","Melee no lado esquerdo dela; ranged e healers mais para fora, no mesmo lado"]},
  {"t":"Sopro de Fogo","sub":"Cast de 2 s, cone na frente dela","short":"O tank leva; escudo no cast","li":["Até cerca de 7.000 de dano de Fogo no tank","Dê escudo no tank <b>quando o cast começar</b>","Bufar de Asa: cone frontal, joga o tank para trás contra a parede"]},
  {"t":"Varrida de Cauda","sub":"Cone atrás dela","short":"Nunca fique atrás dela; cuidado com os ovos","li":["Acerta todos atrás dela e joga para o outro lado da sala","Perto demais das cavernas laterais? Os <b>ovos eclodem</b>: 10 a 20 dragonetes","Deixe um off-tank e AoE prontos para eles"]},
  {"t":"Fase dois","sub":"Aos 65% de vida","short":"Ela voa; dragonetes das duas cavernas","li":["Ela fica pairando sobre o meio da sala","Dragonetes saem das duas cavernas: um tank junta eles e o grupo cleava"]},
  {"t":"Guardas do Covil","sub":"Aos 40 whelps mortos","short":"Um off-tank segura cada um; não tanque junto dos dragonetes","li":["Cada guarda aplica em quem estiver perto: <b>+10% de dano recebido</b>, até 10 stacks","Um off-tank pega cada um e os leva para longe dos dragonetes"]},
  {"t":"Bola de Fogo","sub":"Durante o voo","short":"O grupo se espalha","li":["Atinge 10 jogadores por cerca de 2.700 de dano de Fogo cada","Fiquem espalhados para não ser pego em grupo"]},
  {"t":"Respiração Profunda","sub":"Ela pousa com aviso","short":"Fuja para o lado dela, nunca para frente ou para trás","li":["Ela grita “Isso me dá um ódio enorme!” e se posiciona","Um raio de Fogo cruza a sala inteira — é fatal para qualquer um no caminho","Quando ela se posicionar: corra para o <b>lado</b> dela (norte ou sul), nunca fique na linha dela"]},
  {"t":"Aterrissagem","sub":"Aos 40%","short":"Volte para a posição da fase um","li":["Ela pousa e o medo da fase 3 começa","Leve-a de volta ao canto, focinho na parede, raid no lado esquerdo"]},
  {"t":"Rugido Aterrorizante","sub":"A cada 25–35 s na fase 3","short":"Fique na posição e quebre o medo do tank primeiro","li":["Medo em toda a raid por 3 s","Tremor Totêmico, Fear Ward no tank, ou Berserker Rage","O mais importante: quebrar o medo do <b>tank</b>","Erupção de Fogo: 2.100–2.900 de Fogo em toda a raid. Cure o grupo"]},
  {"t":"Resumo da luta","sub":"Fique do lado, sem ficar atrás","short":"Lado esquerdo; corra lateral no sopro; quebre o medo","li":["Fase 1: raid no lado esquerdo dela. A frente e a cauda matam","Fase 2: espalhem-se, matem dragonetes, off-tanks nos guardas, corra para o lado no sopro","Fase 3: volte para a posição da fase 1 e quebre todo medo no tank"]}
]
se_pt = {
  "intro":["A Onyxia tem três fases: no chão até 65%,","no ar até 40%, depois no chão de novo, com medos.","O sopro frontal e a cauda dela causam a maior parte do dano."],
  "pos":["A raid inteira entra colada na parede esquerda.","O tank puxa ela até a parede de trás, virando o focinho dela para a parede.","Melee fica no lado esquerdo dela; ranged e healers ficam mais para fora, no mesmo lado.","Ficar no lado evita o sopro e a varrida de cauda.","Nunca fique na frente ou atrás dela."],
  "breath":["Sopro de Fogo é um cast de 2 segundos, um cone na frente dela.","Causa até cerca de 7.000 de dano de Fogo no tank.","Dê escudo no tank quando o cast começar.","Bufar de Asa acerta todos na frente dela e joga o tank para trás contra a parede."],
  "tail":["Varrida de Cauda acerta todos atrás dela e joga para o outro lado da sala.","Nunca fique atrás dela.","Fique perto o suficiente para que a cauda passe por cima, mas fora da frente.","Se a cauda te jogar para perto das cavernas laterais, os ovos eclodem: 10 a 20 dragonetes.","Mantenha a raid no centro e longe das cavernas.","Tenha um off-tank e dano em área prontos para os dragonetes que nascerem."],
  "air":["Aos 65% de vida, a Onyxia levanta voo e paira sobre o meio da sala.","Ela não pode ser tankada aqui. A raid se espalha pelo meio.","Dragonetes começam a sair das duas cavernas laterais.","Um tank junta eles e o grupo limpa com dano em área."],
  "guards":["A cada 40 dragonetes mortos, um Guarda do Covil aparece de cada caverna lateral.","Cada guarda aplica Chama Irresistível em quem estiver perto: +10% de dano de Fogo recebido, acumulando até 10 vezes.","Não tanque os guardas junto dos dragonetes.","Um off-tank pega cada um e os leva para longe, virados para a parede.","Mate os guardas enquanto continuam limpando os dragonetes."],
  "fireball":["Durante o voo, a Onyxia joga Bola de Fogo em 10 jogadores, causando cerca de 2.700 de dano de Fogo em cada um.","Fiquem espalhados pelo meio para não levar várias bolas ao mesmo tempo.","Curem o dano enquanto continuam limpando adds."],
  "deep":["Várias vezes durante o voo, a Onyxia grita: “Isso me dá um ódio enorme!”","Isso significa que a Respiração Profunda está chegando.","Ela escolhe uma direção, se posiciona e então cospe um raio de Fogo por toda a sala.","O raio é fatal para qualquer um no caminho.","Quando ela se posicionar e você vir a direção dela, corra para o lado dela, norte ou sul.","Nunca fique na linha à frente ou atrás dela.","Siga para o lado onde os outros jogadores estão indo.","A área segura é grande quando você reage cedo.","Depois que o raio passar, volte para o meio e continue limpando adds.","Ela pousa quando chega a 40% de vida."],
  "land":["Aos 40% ela pousa e a fase 3 começa.","O tank a pega imediatamente e a leva de volta ao canto.","Vire o focinho dela para a parede e coloque a raid de volta no lado esquerdo.","Mesmas regras de posicionamento da fase 1, com um perigo a mais."],
  "roar":["Na fase 3, a Onyxia usa Rugido Aterrorizante a cada 25 a 35 segundos.","Ele causa medo em toda a raid por 3 segundos.","Durante o medo, o tank pode sair da posição e ela pode virar para a raid.","Quebre o medo do tank primeiro: Tremor Totêmico, Fear Ward no tank antes do pull, ou Berserker Rage.","Se ela virar, afaste-se da frente até o tank recuperá-la.","O off-tank pode provocar por um momento se o tank principal estiver com medo.","Na fase 3 ela também usa Erupção de Fogo, causando 2.100 a 2.900 de dano de Fogo em toda a raid.","Cure o grupo depois de cada Erupção de Fogo e de cada medo."],
  "recap":["Fase 1: tank com ela virada para a parede, raid no lado esquerdo. Nunca fique na frente ou atrás.","Fase 2: espalhem-se pelo meio, matem dragonetes e guardas, corra para o lado no sopro.","Fase 3: volte para a posição da fase 1 e quebre o medo do tank em todo rugido.","Mantenha o tank vivo nos sopros e cure o grupo na Erupção de Fogo.","Isso é a Onyxia."]
}
new_tim=[]
for step in tim_en:
    ns=copy.deepcopy(step); sid=step['id']
    if sid in se_pt:
        for i,se in enumerate(ns.get('se',[])):
            if i < len(se_pt[sid]): se[2]=se_pt[sid][i]
        for i,ph in enumerate(ns.get('ph',[])):
            if i < len(se_pt[sid]): ph[2]=se_pt[sid][i]
    new_tim.append(ns)
bundle_path = os.path.join(str(SITE),'onyxias-lair','i18n.js')
raw = open(bundle_path,'r',encoding='utf-8').read()
prefix = 'window.__WF_I18N__ = Object.assign(window.__WF_I18N__||{}, '
s = raw[len(prefix):].rstrip()
if s.endswith(';'): s=s[:-1].rstrip()
if s.endswith(')'): s=s[:-1].rstrip()
bundle = json.loads(s)
en_audio_tim = json.load(open(os.path.join(str(SITE),'onyxias-lair','audio','onyxia.en.tim.json'),'r',encoding='utf-8'))
bundle[gid]['pt'] = {'meta':meta_pt,'steps':steps_pt,'tips':tips,'tim':new_tim,'dur':en_audio_tim['dur'],'audio':f'audio/{gid}.en.mp3','av':'pt1'}
with open(bundle_path,'w',encoding='utf-8') as f:
    f.write(prefix); json.dump(bundle,f,ensure_ascii=False); f.write(');\n')
print('ok')
