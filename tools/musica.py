#!/usr/bin/env python3
"""Prepara le canzoni di Endri (Suno) per la gara: taglio, giro senza stacchi, volume uguale. uso: musica.py <cartella mp3 originali>  -> assets/musica/<id>.mp3 e giri.json
Il giro va da X a X+L, due punti della canzone che suonano uguali: L si affina confrontando gli attacchi e poi la forma d'onda."""
import sys, os, json, subprocess, numpy as np, scipy.signal as G, scipy.io.wavfile as W
Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'musica'); os.makedirs(Q, exist_ok=True); SR = 48000
# file, inizio in gara, X e X+L trovati con l'autosimilarità delle note, battiti al minuto
CANZONI = {'turbo': ('turbo-balkan-boost', 88.5, 105.3, 150.83, 168.6), 'neon': ('neon-velocity', 50, 73, 149.4, 176), 'mali': ('final-lap-of-the-mountain', 64, 69.4, 145.6, 169)}
giri = {}
for k, (nome, s0, x0, x1, bpm) in CANZONI.items():
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{sys.argv[1]}/{nome}.mp3', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], stdout=subprocess.PIPE, check=True).stdout
    y = np.frombuffer(raw, np.float32).reshape(-1, 2).copy(); m = y.mean(1); H = 240; fr = SR / H
    f, t, Z = G.stft(m, SR, nperseg=2048, noverlap=2048 - H); A = np.log1p(100 * abs(Z[f < 9000])); o = np.maximum(0, np.diff(A, axis=1)); o = np.stack([b.sum(0) for b in np.array_split(o, 8)]); o -= G.medfilt(o, (1, 151)); o = np.maximum(o, 0)
    def att(t0): b = o.sum(0); i = np.arange(int((t0-.25)*fr), int((t0+.25)*fr)); return i[np.argmax(b[i])] / fr
    # L: spostamento con gli attacchi più simili su 12 s, entro 1,5 s dalla stima
    a = int(x0 * fr); n = int(12 * fr); P = o[:, a:a+n]; P = P / np.linalg.norm(P); c = [(float((P * o[:, a+q:a+q+n]).sum() / (np.linalg.norm(o[:, a+q:a+q+n]) + 1e-9)), q) for q in range(int((x1-x0-1.5)*fr), int((x1-x0+1.5)*fr))]
    sim, q = max(c); L = q / fr; X = att(x0) - .012; s0 = max(0, att(s0) - .012)
    # affina al campione con i bassi+medi vicino alla giunta
    b = G.sosfilt(G.butter(4, 1500, fs=SR, output='sos'), m); i = int(X*SR); w = int(.4*SR); r = b[i:i+w]; j0 = int((X+L)*SR); cc = [(float(np.dot(r, b[j0+d:j0+d+w]) / np.linalg.norm(b[j0+d:j0+d+w])), d) for d in range(-480, 481, 2)]; d = max(cc)[1]
    Ln = int(L*SR) + d; s = int(s0*SR); C = int(.03*SR); D = int(.25*SR)
    z = y[s:i+Ln+D].copy(); e = i + Ln - s; g = np.linspace(0, 1, C)[:, None]   # prima della giunta la fine sfuma in ciò che precede X; dopo è la copia esatta dell'inizio del giro
    z[e-C:e] = z[e-C:e] * np.cos(g*np.pi/2) + y[i-C:i] * np.sin(g*np.pi/2); z[e:e+D] = y[i:i+D]; z[:240] *= np.linspace(0, 1, 240)[:, None]
    W.write('/tmp/x.wav', SR, z); lu = json.loads(subprocess.run(['ffmpeg', '-i', '/tmp/x.wav', '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], stderr=subprocess.PIPE, text=True).stderr.rsplit('{', 1)[1].join(['{', '']))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/x.wav', '-af', f"volume={-16-float(lu['input_i']):.2f}dB", '-c:a', 'libmp3lame', '-b:a', '144k', '-map_metadata', '-1', f'{Q}/{k}.mp3'], check=True); os.remove('/tmp/x.wav')
    giri[k] = [round((i-s)/SR, 5), round(e/SR, 5)]; bt = (Ln/SR)*bpm/60
    print(k, 'inizio', round(s0, 2), 'giro', giri[k], 'battiti nel giro', round(bt, 2), 'somiglianza', round(sim, 2), 'mediana', round(float(np.median([v for v, _ in c])), 2), 'LUFS', lu['input_i'], os.path.getsize(f'{Q}/{k}.mp3')//1024, 'KB')
json.dump(giri, open(f'{Q}/giri.json', 'w'))
