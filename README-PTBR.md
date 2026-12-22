# WoWT Guides (PT-BR)

C?pia local (uso privado/guild) dos guias de raid do WoW Forever, com PT-BR.

## Rodar (recomendado, sem cache)
```bat
cd /d D:\wowfguides-ptbr\dist
serve.cmd
```
Abra: http://127.0.0.1:8877/  (fa?a Ctrl+F5 na primeira vez)

## O que est? pronto
- 23/23 guias de raid com texto PT-BR + EN
- ?udio PT (edge-tts pt-BR-AntonioNeural) + ?udio EN
- Seletor de ?udio/legenda (PT/EN) ? padr?o PT
- 3D/props verificados (verify-assets)
- Valida??o de conte?do/encoding e de ?udio/TIM
- Sem arquivos .bak/temp duplicados no projeto

## Notas de comportamento
- Trocar idioma (?udio/legenda) recarrega a p?gina (comportamento determin?stico, evita dessincroniza??o).
- O i18n ? carregado com hash de vers?o (evita cache velho).
- O servidor `serve.cmd` envia `Cache-Control: no-store`.

## Rebuild / verifica??o
```bat
cd /d D:\wowfguides-ptbr
py tools\build.py
```
O build roda: `validate_content` + `validate_audio` + `verify_assets`, carimba hash no `i18n.js` e gera `dist/`.

## Ferramentas
- `tools/validate_content.py` ? valida UTF-8/mojibake/estrutura PT/EN
- `tools/validate_audio.py` ? valida mp3/TIM/contagem de passos e frases
- `tools/verify_assets.py [--fix]` ? verifica (e opcionalmente baixa) refs 3D
- `tools/build.py` ? build reprodut?vel para `dist/`

## Sa?da
- `dist/` ? a sa?da para compartilhar com a guild.
