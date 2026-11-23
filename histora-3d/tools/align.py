"""Align a known script to a voiceover by pause detection. Usage: align.py script.txt voice.mp3 out.json"""
import sys, re, json, subprocess
txt, mp3, out = sys.argv[1:4]
words = open(txt).read().split()
dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",mp3],capture_output=True,text=True).stdout)
log = subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",mp3,"-af","silencedetect=noise=-35dB:d=0.15","-f","null","-"],capture_output=True,text=True).stderr
ss=[float(x) for x in re.findall(r"silence_start: ([0-9.]+)",log)]; se=[float(x) for x in re.findall(r"silence_end: ([0-9.]+)",log)]
gaps=[(a,b) for a,b in zip(ss,se) if b < dur-0.05 and a > 0.05]
lead = se[0] if ss and ss[0] <= 0.05 else 0.0
tail = ss[-1] if ss and (len(se)<len(ss) or se[-1] >= dur-0.05) else dur
def syl(w):
    w=re.sub(r"[^a-z]","",w.lower())
    if not w: return 1
    n=len(re.findall(r"[aeiouy]+",w)); n-= 1 if w.endswith("e") and not w.endswith("le") and n>1 else 0
    return max(1,n) + (len(re.sub(r"[^0-9]","",w))*1.5)
W=[syl(w)+0.6 for w in words]
# digits read aloud: weight numbers by their spoken length
for i,w in enumerate(words):
    d=re.sub(r"[^0-9]","",w)
    if d: W[i]=1.2*len(d)+1.6
cum=[0]
for x in W: cum.append(cum[-1]+x)
tot=cum[-1]
speech=(tail-lead)-sum(b-a for a,b in gaps)
def exp_time(b):  # expected time of boundary after word b-1, mapping weight onto speech + already-passed gaps handled in DP
    return cum[b]/tot
B=len(words)  # boundaries 1..B-1
G=len(gaps)
# speech-time position of each gap start
sp=[]; acc=0; prev=lead
for a,b in gaps: acc+=a-prev; sp.append(acc/speech); prev=b
INF=1e18
rate=speech/tot
pen=lambda b: 0.0 if words[b-1][-1] in ",.?!:;" else 0.35
segT=[]; prev=lead
for a,b in gaps: segT.append(a-prev); prev=b
segT.append(tail-prev)
NS=G+1
dp=[[INF]*(B+1) for _ in range(NS+1)]; bk=[[0]*(B+1) for _ in range(NS+1)]
dp[0][0]=0
for k in range(1,NS+1):
    for b in range(1,B+1):
        if k==NS and b!=B: continue
        if k<NS and b==B: continue
        best=INF; arg=0
        for b0 in range(0,b):
            if dp[k-1][b0]>=INF: continue
            e=segT[k-1]-rate*(cum[b]-cum[b0])
            c=dp[k-1][b0]+e*e/(0.3+segT[k-1])+(pen(b) if b<B else 0)
            if c<best: best=c; arg=b0
        dp[k][b]=best; bk[k][b]=arg
assign=[]; b=B
for k in range(NS,0,-1): b=bk[k][b]; assign.append(b)
assign=assign[::-1][1:]
# segments
bounds=[0]+assign+[B]; starts=[lead]+[g[1] for g in gaps]; ends=[g[0] for g in gaps]+[tail]
res=[]
for s in range(len(bounds)-1):
    i0,i1=bounds[s],bounds[s+1]; a,b=starts[s],ends[s]
    if i1<=i0: continue
    ww=sum(W[i0:i1]); t=a
    for i in range(i0,i1):
        d=(b-a)*W[i]/ww; res.append({"w":words[i],"t0":round(t,3),"t1":round(t+d,3),"seg":s}); t+=d
json.dump({"dur":dur,"words":res},open(out,"w"),indent=0)
print(out, len(res), "words", G, "gaps", "dur", round(dur,2))
