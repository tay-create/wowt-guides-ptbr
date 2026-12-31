# WoW Tele Raids

Projeto da guild (Tay, <Snakes Forever>) com guias de raid narrados em 3D (PT-BR) para WoW Forever.

## Rodar local (recomendado, sem cache)
```bat
cd /d D:\wowfguides-ptbr\dist
serve.cmd
```
Abra: http://127.0.0.1:8877/ (fa?a Ctrl+F5 na primeira vez)

## O que tem
- 23/23 guias de raid com texto e narra??o em PT-BR
- ?udio PT (edge-tts pt-BR-AntonioNeural)
- Visualiza??o 3D + passos/legendas
- Valida??o de conte?do/encoding e de ?udio/TIM
- Build reprodut?vel para `dist/`

## Rebuild / verifica??o
```bat
cd /d D:\wowfguides-ptbr
py tools\build.py
```
O build roda: `validate_content` + `validate_audio` + `verify_assets`, carimba hash no `i18n.js` e gera `dist/`.

## Ferramentas
- `tools/validate_content.py` ? valida UTF-8/mojibake/estrutura
- `tools/validate_audio.py` ? valida mp3/TIM/contagem de passos e frases
- `tools/verify_assets.py [--fix]` ? verifica (e opcionalmente baixa) refs 3D
- `tools/build.py` ? build reprodut?vel para `dist/`

## Backup / rollback
- Tag de backup pr?-rebrand: `backup-pre-rebrand` (estado antes da mudan?a de nome/layout).

## Sa?da
- `dist/` ? sa?da para publicar/compartilhar.
