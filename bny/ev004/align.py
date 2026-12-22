import re,subprocess,sys,json
mp3,txt,out=sys.argv[1:4]
o=subprocess.run(["ffmpeg","-i",mp3,"-af","silencedetect=noise=-38dB:d=0.12","-f","null","-"],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",o)]; en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",o)]
sil=list(zip(st,en)); t=open(txt).read().replace("\n"," ")
ph=[p.strip() for p in re.findall(r"[^.,:?;]+[.,:?;]+",t)]
D=float(subprocess.run(["ffprobe","-v","0","-show_entries","format=duration","-of","csv=p=0",mp3],capture_output=True,text=True).stdout)
if sil and sil[-1][1]>D-.3: D=sil[-1][0]; sil=sil[:-1]
t0=0
if sil and sil[0][0]<.05: t0=sil[0][1]; sil=sil[1:]
W=[len(p)+(3 if p[-1] in ".?" else 0) for p in ph]; n=len(ph)
speech=D-t0-sum(b-a for a,b in sil); rate=speech/sum(W)
# speech-time coordinate
pts=[(t0,t0)]+sil+[(D,D)]; m=len(pts)
import functools
INF=1e9
best=[[INF]*(n+1) for _ in range(m)]; bk={}
best[0][0]=0
for i in range(1,m):
  for k in range(1,n+1):
    for j in range(max(0,i-6),i):
      for q in range(max(0,k-3),k):
        if best[j][q]>=INF: continue
        dur=sum(pts[a+1][0]-pts[a][1] for a in range(j,i)); w=sum(W[q:k])*rate
        c=(dur-w)**2/w + .10*(k-q-1) + sum(.35*(pts[a][1]-pts[a][0]) for a in range(j+1,i))
        if i<m-1: c-=.25*(pts[i][1]-pts[i][0])*(1 if ph[k-1][-1] in ".?" else .3)
        if best[j][q]+c<best[i][k]: best[i][k]=best[j][q]+c; bk[i,k]=(j,q)
i,k=m-1,n; R=[]
while i: 
  j,q=bk[i,k]; a=pts[j][1]; b=pts[i][0]; w=sum(W[q:k]); x=a
  L=[]
  for z in range(q,k): y=x+(b-a)*W[z]/w; L.append((round(x,2),round(y,2),ph[z],k-q>1)); x=y
  R=L+R; i,k=j,q
json.dump(R,open(out,"w"),ensure_ascii=False,indent=0)
for r in R: print(r[0],r[1],"~" if r[3] else " ",r[2],round(len(r[2])/(r[1]-r[0]),1))
