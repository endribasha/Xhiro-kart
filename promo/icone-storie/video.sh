# i due video (servono le scene e la canzone, non nel repository): S = cartella di lavoro del calendario
S=${1:?cartella}; D=$(cd $(dirname $0); pwd); M=$D/../video-piloti/musica
X="-c:v libx264 -crf 26 -maxrate 2800k -bufsize 5M -preset slow -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart"; A="afade=t=in:d=0.02,loudnorm=I=-14:TP=-1.5,aresample=48000"
ffmpeg -v error -y -i $S/sc/h1.mp4 -i $S/sc/t2.mp4 -i $S/sc/t3.mp4 -i $D/lavoro/v-kart.png -ss 49.74 -t 6.6 -i $M/neon-velocity.mp3 -filter_complex "[0:v]fps=30,setsar=1[a];[1:v]fps=30,setsar=1[b];[2:v]fps=30,setsar=1[c];[a][b][c]concat=n=3:v=1[v];[v][3:v]overlay,format=yuv420p[o];[4:a]$A,afade=t=out:st=6:d=0.6[u]" -map '[o]' -map '[u]' -t 6.6 $X $D/storie/kart-1-xhiro.mp4 &
ffmpeg -v error -y -loop 1 -framerate 30 -i $D/lavoro/v-mali.png -i $S/nuovi/reel-mali-3nga4.mp4 -ss 24.95 -t 7 -i $M/turbo-balkan-boost.mp3 -filter_complex "[1:v]crop=1080:880:0:620[w];[0:v][w]overlay=0:490:shortest=1,format=yuv420p[o];[2:a]$A,afade=t=out:st=6.4:d=0.6[u]" -map '[o]' -map '[u]' -t 7 $X $D/storie/mali-1-sa-larg.mp4 &
wait
