#!/usr/bin/env bash
# Builds the LinkedIn videos.
#   ./build.sh          -> both cuts
#   ./build.sh neon     -> synthwave cut  (out/linkedin-automacao.mp4)
#   ./build.sh pro      -> pro/editorial cut (out/linkedin-automacao-pro.mp4)
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
BROWSER=${REMOTION_BROWSER:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}

assemble() { # hook main audio output cover_time
  ffmpeg -y -loglevel error -i "$1" -i "$2" -i "$3" \
    -filter_complex "[0:v]fps=30,scale=1080:1350:in_range=tv:out_range=tv:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p,setsar=1[a];[1:v]fps=30,scale=1080:1350:in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p,setsar=1[b];[a][b]concat=n=2:v=1:a=0[v];[2:a]loudnorm=I=-14:TP=-1.0:LRA=11[au]" \
    -map "[v]" -map "[au]" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart \
    -c:a aac -b:a 192k -ar 48000 -shortest "$4"
  ffmpeg -y -loglevel error -ss "$5" -i "$4" -frames:v 1 -q:v 2 "${4%.mp4}-capa.jpg"
}

build_neon() {
  (cd hyperframes/hook && npx hyperframes render . -o ../../out/hook.mp4 -q delivery)
  (cd remotion && npx remotion render src/index.ts Main ../out/main.mp4 --browser-executable="$BROWSER" --crf=16)
  python3 -I audio/make_audio.py
  assemble out/hook.mp4 out/main.mp4 audio/trilha.wav out/linkedin-automacao.mp4 8.4
}

build_pro() {
  (cd hyperframes/hook-pro && npx hyperframes render . -o ../../out/hook-pro.mp4 -q delivery)
  (cd remotion && npx remotion render src/index.ts MainPro ../out/main-pro.mp4 --browser-executable="$BROWSER" --crf=16)
  python3 -I audio/trilhasonora.py
  python3 -I audio/narracao.py
  assemble out/hook-pro.mp4 out/main-pro.mp4 audio/trilha_narrada.wav out/linkedin-automacao-pro.mp4 2.9
}

case "${1:-all}" in
  neon) build_neon ;;
  pro) build_pro ;;
  all) build_neon; build_pro ;;
esac
echo "done"
