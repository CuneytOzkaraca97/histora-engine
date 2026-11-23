#!/bin/bash
set -e; k=$1; title="$2"
python3 - "$k" <<'PY'
import sys, numpy as np, subprocess, wave
k=sys.argv[1]; SR=48000
def load(p):
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).astype(np.float64)
def grms(x,blk=0.1,gate_db=-30):
    B=int(blk*SR); n=len(x)//B; r=np.sqrt((x[:n*B].reshape(n,B)**2).mean(1)+1e-12); keep=r>r.max()*10**(gate_db/20); return np.sqrt((r[keep]**2).mean())
v=load(f"web/stories/{k}/voice.mp3"); m=load(f"work/{k}.music.wav"); s=load(f"work/{k}.sfx.wav")
L=max(len(v),len(m)); v=np.pad(v,(0,L-len(v))); m=np.pad(m,(0,L-len(m)))[:L]; s=np.pad(s,(0,L-len(s)))[:L]
gv=grms(v); m*=0.5*gv/grms(m); s*=0.5*gv/grms(s)
cap=0.7*np.abs(v).max()
if np.abs(s).max()>cap: s*=cap/np.abs(s).max()
mix=v+m+s; mix/=max(1,np.abs(mix).max())
w=wave.open(f"work/{k}.mix.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); w.close()
PY
I=$(ffmpeg -hide_banner -nostats -i work/$k.mix.wav -af ebur128 -f null - 2>&1 | grep -A3 Summary | grep "I:" | awk '{print $2}')
G=$(python3 -c "print(-12.7-($I))")
ffmpeg -v error -y -i work/$k.mix.wav -af "volume=${G}dB,alimiter=limit=0.891:level=false:attack=5:release=50" -ar 48000 -ac 2 work/$k.master.wav
ffmpeg -v error -y -framerate 30 -i work/fr_$k/f%04d.jpg -i work/$k.master.wav -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart -metadata title="$title" out/$k.mp4
echo "$k: $(ffprobe -v error -show_entries format=duration -of csv=p=0 out/$k.mp4)s $(ffmpeg -hide_banner -nostats -i out/$k.mp4 -af ebur128 -f null - 2>&1 | grep -A3 Summary | grep 'I:' | xargs)"
