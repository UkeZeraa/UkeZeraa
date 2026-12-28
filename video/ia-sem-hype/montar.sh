#!/usr/bin/env bash
# Junta o vídeo do Remotion com a mixagem (voz + trilha + efeitos) e faz a capa.
#   ./montar.sh            → todos os episódios
#   ./montar.sh ep1-chatbot
set -euo pipefail
cd "$(dirname "$0")"
for slug in ${@:-ep1-chatbot ep2-rag ep3-crm ep4-custo ep5-time}; do
  ffmpeg -y -v error -i "out/$slug-video.mp4" -i "audio/$slug/mix.wav" \
    -filter_complex "[0:v]scale=1080:1350:in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p[v];[1:a]loudnorm=I=-14:TP=-1.0:LRA=11[a]" \
    -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 17 -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "out/$slug.mp4"
  # cover: the hook title fully landed
  at=2.6; [ "$slug" = ep3-crm ] && at=4.4
  ffmpeg -y -v error -ss "$at" -i "out/$slug.mp4" -frames:v 1 -q:v 2 "out/$slug-capa.jpg"
  echo "$slug → out/$slug.mp4"
done
