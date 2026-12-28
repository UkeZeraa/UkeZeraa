# IA sem hype · série de 5 vídeos para o LinkedIn

Vídeos 4:5 (1080×1350), 38–44 s, narrados com emoção (Fish Audio, voz NARRADOR, s3-pro), com legendas na tela, trilha e efeitos sincronizados com cada animação. Textos dos posts e agenda: `POSTS.md`.

## Como é montado

1. `series.json`: roteiro. Cada fala tem a direção de emoção (`[surpreso, com ênfase]`), o texto falado (com grafia fonética: `í-á`, `fáin túning`, `rág`, `ene oito ene`, `quéch`) e a legenda escrita certa. Cada cena lista as falas que a narram.
2. `audio/<ep>/l*.mp3`: as falas geradas no Fish Audio (IDs em `audio/tasks.json`). Todas foram transcritas de volta; as que soaram erradas foram regravadas (ex.: "agente" virava "a gente", "IA" no começo da frase virava "E a").
3. `build_timeline.py`: mede cada fala e monta `remotion/src/series/timelines.json`. As cenas duram o tempo da narração, e cada elemento (mensagem, carimbo, check, contador) entra no momento em que o narrador fala dele.
4. Remotion (`remotion/src/series`): 18 tipos de cena animada, 5 transições, legendas palavra por palavra, cabeçalho com barra de progresso. Composições `ep1-chatbot` … `ep5-time`.
5. `mixagem.py`: trilha sintetizada por código (clima diferente por episódio), um efeito sonoro para cada animação, voz tratada (EQ, compressão) e música abaixando sob a fala.
6. `montar.sh`: junta vídeo e áudio (−14 LUFS) e gera a capa.

```bash
python3 build_timeline.py && python3 mixagem.py
(cd ../remotion && npx remotion render src/index.ts ep1-chatbot ../ia-sem-hype/out/ep1-chatbot-video.mp4 --muted --props='{"slug":"ep1-chatbot"}')
./montar.sh ep1-chatbot
```
