import os
import json, os, copy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "scripts"
OUT = ROOT / "scripts_pt"
gid="bandalar"
meta=json.load(open(os.path.join(S,f"{gid}.meta.json"),'r',encoding='utf-8'))
tim=json.load(open(os.path.join(S,f"{gid}.en.tim.json"),'r',encoding='utf-8'))['tim']
tips=json.load(open(os.path.join(S,f"{gid}.tips.json"),'r',encoding='utf-8'))
meta_pt={"name":"Bandalar","tab":"","order":"Guardião do Cume","face":meta["face"],"subtitle":"Cume Hyjal, Entrada","gate_line":"Treants, raízes e Ira dos Céus, passo a passo","end_title":"Esse é o Bandalar","end_line":"Só o tank na frente, Treants no melee, jogadores marcados para fora.","foot":"","biome":["Floresta","Montanha"],"av":meta.get("av","")}
steps_pt=[
 {"t":"Bandalar","sub":"Guardião do Cume","short":"Um ciclo de um minuto","li":["Um ciclo de um minuto: <b>adds</b>, depois <b>raízes</b>, depois <b>Ira dos Céus</b>","Dissipe as raízes dos jogadores marcados para eles poderem correr","Sem enrage"]},
 {"t":"Posições","sub":"O pull","short":"Tank a leste; melee e healers empilhados","li":["Tank principal no lado leste, virado para longe da raid","Melee <b>e healers</b> empilham atrás dele, junto com o off-tank","Ranged: empilha atrás dele ou espalha 10 yd","Espalhe desde o início e os ranged nunca precisam se mover"]},
 {"t":"Raízes Enredantes","sub":"0:49, em 5 jogadores","short":"5 jogadores presos por 9 s","li":["5 jogadores enraizados por 9 s","Sozinhas não são perigosas","Enraizado, você não consegue sair da Ira dos Céus"]},
 {"t":"Ira dos Céus","sub":"3 s após as raízes","short":"3 marcados: 10 yd para fora","li":["3 marcados, ~3 s após as raízes","6 s até a explosão: ~2.200 em 10 yd","Mais de uma explosão pode matar","Marcados: 10 yd de todos e uns dos outros","Healers: dissipe primeiro os marcados que estão enraizados"]},
 {"t":"Força da Natureza","sub":"0:20, canalização de 10 s","short":"7 Treants: junte e cleave","li":["7 Treants crescem na raid, um por vez","Off-tank puxa eles para o melee; todos dão cleave","Healers no stack: os Treants andam até os cleaves","Se um Treant vier em você, leve até o off-tank"]},
 {"t":"Aura de Espinhos","sub":"A luta inteira","short":"Cada golpe melee machuca o melee","li":["~70 de Natureza de volta para cada golpe melee","É o maior dano recebido da luta, todo no melee","Healers: curas em grupo no stack melee"]},
 {"t":"Corte Selvagem","sub":"0:14, depois a cada ~20 s","short":"Cone na frente: só o tank","li":["Cast de 1 s, cone de 15 yd na frente dele","~4.000: ok para o tank, pode matar qualquer outro","<b>Só o tank</b> na frente"]},
 {"t":"O ciclo","sub":"A cada 61 s","short":"De novo em 1:21","li":["Treants 1:21, raízes 1:50, Ira logo depois","Sem enrage"]},
 {"t":"Resumo da luta","sub":"Resumo","short":"Frente, Treants, raízes, Ira","li":["Só o tank na frente","Treants no melee, cleave neles","Dissipe os marcados que estiverem enraizados","Marcados: 10 yd para fora","Mantenha o melee curado"]}
]
se_pt={
 "intro":["Bandalar, Guardião do Cume, repete um ciclo de um minuto a luta inteira:","invoca adds, depois enraíza alguns jogadores e depois coloca um debuff chamado Ira dos Céus, fazendo-os explodir.","O truque é dissipar as raízes dos jogadores marcados para eles poderem correr para longe da raid se levarem a Ira dos Céus."],
 "pos":["O tank principal segura ele no lado leste, virado para longe da raid.","Melee e healers empilham atrás dele, junto com o off-tank, que vai pegar os adds.","Ranged pode empilhar atrás do boss ou espalhar a pelo menos 10 jardas de distância.","Se quiser maximizar o DPS, comece espalhado para nunca precisar se mover."],
 "roots":["Por volta de 49 segundos, Raízes Enredantes prendem 5 jogadores por 9 segundos.","Raízes sozinhas não são perigosas.","Elas importam porque jogadores enraizados não conseguem correr se levarem a Ira dos Céus."],
 "wrath":["Cerca de 3 segundos após as Raízes, a Ira dos Céus marca 3 jogadores.","Você tem seis segundos antes de cada um explodir por cerca de 2.200 em todos dentro de 10 jardas.","Levar mais de uma explosão pode matar, então os marcados correm 10 jardas para longe de todos e uns dos outros.","Um marcado enraizado não consegue correr, então healers devem priorizar dissipar os marcados que estiverem enraizados."],
 "treants":["Aos 20 segundos, ele canaliza Força da Natureza por 10 segundos: sete Treants crescem na raid, um por vez.","O off-tank pega eles e arrasta para o melee, e a raid dá cleave junto.","Se os healers estiverem empilhados com o melee, os Treants vão direto para os cleaves.","Se um Treant vier em você, leve até o off-tank."],
 "thorns":["Aura de Espinhos fica ativa a luta inteira: cada golpe melee devolve cerca de 70 de dano de Natureza.","É o maior dano recebido da luta e cai todo no melee, então healers mantenham curas em grupo no stack melee."],
 "slash":["A cada 20 segundos, Corte Selvagem acerta tudo na frente dele por cerca de 4.000.","Não é problema para o tank, mas qualquer outro pode morrer, então só o tank fica na frente."],
 "loop":["Depois o ciclo se repete: Treants em 1:21, raízes em 1:50 e Ira logo depois.","Não há enrage."],
 "recap":["Só o tank na frente.","Junte os Treants no melee e dê cleave.","Dissipe os marcados que estiverem enraizados.","Marcados correm 10 jardas para fora.","Mantenha o melee curado contra os Espinhos."]
}
ph_pt=se_pt
new_tim=[]
for step in tim:
    ns=copy.deepcopy(step); sid=step['id']
    if sid in se_pt:
        for i,se in enumerate(ns.get('se',[])):
            if i < len(se_pt[sid]): se[2]=se_pt[sid][i]
    if sid in ph_pt:
        for i,ph in enumerate(ns.get('ph',[])):
            if i < len(ph_pt[sid]): ph[2]=ph_pt[sid][i]
    new_tim.append(ns)
out={'gid':gid,'meta':meta_pt,'steps':steps_pt,'tips':tips,'tim':new_tim}
Path(OUT).mkdir(parents=True, exist_ok=True)
open(os.path.join(str(OUT),f'{gid}.pt.json'),'w',encoding='utf-8').write(json.dumps(out,ensure_ascii=False,indent=2))
print('ok')
