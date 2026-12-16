#!/usr/bin/env bash
# Builds the final LinkedIn video: HyperFrames hook + Remotion main + synthesized soundtrack.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
(cd hyperframes/hook && npx hyperframes render . -o ../../out/hook.mp4 -q delivery)
(cd remotion && npm run render)
python3 -I audio/make_audio.py
# hard cut on the matching frame (hook ends on the cyan core, Remotion starts on it)
ffmpeg -y -loglevel error -i out/hook.mp4 -i out/main.mp4 -i audio/trilha.wav \
  -filter_complex "[0:v]fps=30,scale=1080:1350,setsar=1[a];[1:v]fps=30,scale=1080:1350,setsar=1[b];[a][b]concat=n=2:v=1:a=0[v];[2:a]loudnorm=I=-14:TP=-1.0:LRA=11[au]" \
  -map "[v]" -map "[au]" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -profile:v high -movflags +faststart \
  -c:a aac -b:a 192k -ar 48000 -shortest out/linkedin-automacao.mp4
# cover image (thumbnail) from the strongest frame of the Remotion title
ffmpeg -y -loglevel error -ss 8.4 -i out/linkedin-automacao.mp4 -frames:v 1 -q:v 2 out/capa.jpg
echo "done: out/linkedin-automacao.mp4"
