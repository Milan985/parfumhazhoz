#!/bin/bash
# Robi Reels (25 mp) a Seedance resz3-ból, eredeti hanggal, feliratokkal, záróképpel
set -e
D="$HOME/Letöltések/parfumhazhoz-videok"
R="https://raw.githubusercontent.com/milan985/parfumhazhoz/claude/project-thread-7n5k1p/tmp-video"
W="$D/_build"; mkdir -p "$W"; cd "$W"
for f in brand m_robi p_mystory p_alhambra m_szag end; do curl -sfL -o $f.png "$R/ov/$f.png"; done
curl -sfL -o hang.mp4 "$R/robi_2.mp4"
ffmpeg -v error -y -i "$D/robi_ai_resz3.mp4" -i hang.mp4 \
 -loop 1 -t 25 -i brand.png -loop 1 -t 25 -i m_robi.png -loop 1 -t 25 -i p_mystory.png -loop 1 -t 25 -i p_alhambra.png -loop 1 -t 25 -i m_szag.png \
 -loop 1 -t 3.5 -framerate 30 -i end.png -f lavfi -t 3.5 -i anullsrc=r=48000:cl=stereo \
 -filter_complex "\
[0:v]trim=0:25,setpts=PTS-STARTPTS,scale=1080:1920,fps=30,format=yuv420p[b];\
[3:v]format=rgba,fade=t=in:st=0.2:d=0.3:alpha=1,fade=t=out:st=2.8:d=0.3:alpha=1[o1];\
[4:v]format=rgba,fade=t=in:st=3.2:d=0.3:alpha=1,fade=t=out:st=9.8:d=0.3:alpha=1[o2];\
[5:v]format=rgba,fade=t=in:st=10.5:d=0.3:alpha=1,fade=t=out:st=21.2:d=0.3:alpha=1[o3];\
[6:v]format=rgba,fade=t=in:st=21.8:d=0.3:alpha=1[o4];\
[b][2:v]overlay=0:0:shortest=1[v1];[v1][o1]overlay=0:0:enable='between(t,0,3.1)'[v2];[v2][o2]overlay=0:0:enable='between(t,3.2,10.1)'[v3];\
[v3][o3]overlay=0:0:enable='between(t,10.5,21.5)'[v4];[v4][o4]overlay=0:0:enable='between(t,21.8,25)',format=yuv420p[vm];\
[1:a]atrim=0:25,asetpts=PTS-STARTPTS,afade=t=out:st=24.5:d=0.5,aresample=48000,aformat=channel_layouts=stereo[am];\
[7:v]scale=1080:1920,fps=30,format=yuv420p,fade=t=in:d=0.4[ve];[8:a]anull[ae];\
[vm][am][ve][ae]concat=n=2:v=1:a=1[vo][ao]" \
 -map "[vo]" -map "[ao]" -c:v libx264 -preset medium -crf 20 -c:a aac -b:a 160k -movflags +faststart "$D/ParfumHazhoz_Robi_Reels_AI.mp4"
echo "KESZ: $D/ParfumHazhoz_Robi_Reels_AI.mp4"
