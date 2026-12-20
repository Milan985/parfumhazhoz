# ParfumHazhoz Robi-video vago (robi-1218). Hasznalat: python3 build.py full 1 | python3 build.py reel r_nev
import subprocess,json,sys,re,os
D=os.path.dirname(os.path.abspath(__file__))+"/"
CFG=json.load(open(D+"config.json")); OV=D+"ov/"
mode,key=sys.argv[1],sys.argv[2]
if mode=="full":
    V=CFG["videos"][key]; T0,T1=0.0,V["end"]; vk=key
    sched=[tuple(x) for x in V["sched"]]; S=1.08; tail=3.5; name=f"full_{key}"; crf,mr="20","4000k"
else:
    R=CFG["reels"][key]; vk=R["v"]; V=CFG["videos"][vk]; T0,T1=R["t0"],R["t1"]
    sched=[(R["card"],T0+0.2,T1-0.1)]; S=1.1; tail=2.5; name=key; crf,mr="21","3000k"
sched+= [(f"sub_{vk}_{i}",max(a,T0),min(b,T1)) for i,(a,b,_) in enumerate(V["subs"]) if b>T0 and a<T1]
src=D+V["src"]; cuts=V.get("cuts",[])
W=D+f"work/{name}/"; os.makedirs(W,exist_ok=True); os.makedirs(D+"out",exist_ok=True)
r=subprocess.run(["ffmpeg","-i",src,"-af","silencedetect=n=-35dB:d=0.45","-f","null","-"],capture_output=True,text=True).stderr
ev=re.findall(r"silence_(start|end): ([0-9.]+)",r); sil=[];cur=None
for a,v in ev:
    v=float(v)
    if a=="start": cur=v
    elif cur is not None: sil.append((cur,v))
P=0.15; keep=[]; t=T0
for a,b in sil:
    if b<=T0 or a>=T1: continue
    a2,b2=a+P,b-P
    if b2-a2<0.15: continue
    if a2>t: keep.append([t,min(a2,T1)])
    t=max(t,b2)
if t<T1: keep.append([t,T1])
for ca,cb in cuts:
    nk=[]
    for a,b in keep:
        if cb<=a or ca>=b: nk.append([a,b]); continue
        if a<ca: nk.append([a,ca])
        if cb<b: nk.append([cb,b])
    keep=nk
keep=[x for x in keep if x[1]-x[0]>0.2]
def m(t):
    o=0
    for a,b in keep:
        if t<=a: return o
        if t<b: return o+(t-a)
        o+=b-a
    return o
TOT=m(1e9)
flip="hflip," if V.get("mirror") else ""
grade=(f"{flip}scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,hqdn3d=2:2:4:4,"
 "curves=all='0/0 0.25/0.24 0.6/0.6 0.85/0.8 1/0.9',"
 "eq=contrast=1.06:saturation=1.08,colorbalance=rm=0.02:bm=-0.02:rh=0.03:bh=0.01,"
 "unsharp=5:5:0.7,vignette=PI/4.5")
lst=open(W+"list.txt","w")
for i,(a,b) in enumerate(keep):
    z=1.0 if i%2==0 else 1.1
    zf=f",crop=iw/{z}:ih/{z}:(iw-ow)/2:(ih-oh)*0.5,scale=1080:1920" if z>1 else ""
    out=f"{W}s{i:02d}.mov"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(a),"-t",str(b-a),"-i",src,"-filter_complex",
      f"[0:v]{grade}{zf},fps=30,format=yuv420p[v];[0:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.03,afade=t=out:st={max(0,b-a-0.04)}:d=0.04[au]",
      "-map","[v]","-map","[au]","-c:v","libx264","-crf","15","-preset","veryfast","-c:a","pcm_s16le",out],check=True)
    lst.write(f"file '{out}'\n")
lst.close()
inputs=["-f","concat","-safe","0","-i",W+"list.txt"]; fc=[]; last="0:v"
sch=[("brand",0,TOT)]+[(n,m(a),m(b)) for n,a,b in sched]
for n,a,b in sch:
    if b-a<0.4: continue
    inputs+=["-loop","1","-t",str(TOT+0.5),"-i",OV+n+".png"]
    j=sum(1 for x in inputs if x=="-i")-1
    d=0.12 if n.startswith("sub_") else 0.3
    fo="" if n=="brand" else f",fade=t=in:st={a:.2f}:d={d}:alpha=1,fade=t=out:st={b-d:.2f}:d={d}:alpha=1"
    fc.append(f"[{j}:v]format=rgba{fo}[o{j}]")
    fc.append(f"[{last}][o{j}]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})':shortest=1[v{j}]"); last=f"v{j}"
fc.append(f"[{last}]setpts=PTS/{S},fps=30,format=yuv420p[vm]")
fc.append(f"[0:a]atempo={S},highpass=f=80,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3:attack=10:release=200,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,aformat=channel_layouts=stereo[am]")
n=sum(1 for x in inputs if x=="-i")
inputs+=["-loop","1","-t",str(tail),"-framerate","30","-i",OV+"end.png","-f","lavfi","-t",str(tail),"-i","anullsrc=r=48000:cl=stereo"]
fc.append(f"[{n}:v]scale=1080:1920,fps=30,format=yuv420p,fade=t=in:d=0.4[ve];[{n+1}:a]anull[ae]")
fc.append("[vm][am][ve][ae]concat=n=2:v=1:a=1[vo][ao]")
out=D+"out/"+CFG["outnames"][name]
subprocess.run(["ffmpeg","-v","error","-y"]+inputs+["-filter_complex",";".join(fc),"-map","[vo]","-map","[ao]","-c:v","libx264","-preset","medium","-crf",crf,"-maxrate",mr,"-bufsize","8000k","-c:a","aac","-b:a","160k","-movflags","+faststart",out],check=True)
print(name,len(keep),"darab",round(TOT,1),"->",round(TOT/S+tail,1),"mp ->",out)
