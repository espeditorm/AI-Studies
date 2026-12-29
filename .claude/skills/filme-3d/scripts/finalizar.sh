#!/usr/bin/env bash
# finalizar.sh PASTA_QUADROS SOM.wav SAIDA.mp4 [fps] [legendas.ass]   brilho nas luzes, 1080x1920, som
set -euo pipefail
LEG="${5:+,ass=$5}"
ffmpeg -v error -y -framerate "${4:-24}" -i "$1/%04d.png" -i "$2" -filter_complex "[0:v]format=gbrp,hqdn3d=1:1:3:3,scale=1080:1920:flags=lanczos,split[a][b];[b]curves=all='0/0 0.62/0 1/1',gblur=sigma=22[g];[a][g]blend=all_mode=screen:all_opacity=0.65,curves=all='0/0 0.25/0.27 0.6/0.72 1/1',unsharp=5:5:0.35,noise=alls=3:allf=t,vignette=PI/9${LEG},format=yuv420p[v]" \
  -map "[v]" -map 1:a -c:v libx264 -preset slow -crf 20 -c:a aac -b:a 192k -shortest -movflags +faststart "$3"
