"""Track the i20 front in Kling clip 2 (template match over translation + scale) and measure the left headlight glow."""
import subprocess, numpy as np, json, sys
from PIL import Image
raw=subprocess.run(['ffmpeg','-v','error','-i','clips2/2-doors.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
F=np.frombuffer(raw,np.uint8).reshape(-1,1920,1080,3)
REF=int(2.2*24); TX0,TY0,TX1,TY1=630,1005,1030,1135          # template: headlights + grille + plate in the reference frame
def g(a): return a.astype(np.float32).mean(2)
ref=g(F[REF])
def ncc(a,b):
    a=a-a.mean(); b=b-b.mean(); return float((a*b).sum()/(np.sqrt((a*a).sum()*(b*b).sum())+1e-6))
D=2                                                          # work at half resolution
tmpl_full=Image.fromarray(ref[TY0:TY1,TX0:TX1]).convert('F')
res={}
prev=(TX0,TY0,1.0)
for i in range(len(F)-1,-1,-1):                              # go backwards from the reference so the search window stays small
    if i>REF: continue
    img=Image.fromarray(g(F[i])).convert('F')
    best=None
    px,py,ps=prev
    for s in np.arange(ps-0.04,ps+0.0201,0.01):
        tw,th=int((TX1-TX0)*s),int((TY1-TY0)*s)
        t=np.asarray(tmpl_full.resize((tw//D,th//D)))
        for dx in range(-24,25,4):
            for dy in range(-24,25,4):
                x,y=px+dx,py+dy
                if x<0 or y<0 or x+tw>1080 or y+th>1920: continue
                p=np.asarray(img.crop((x,y,x+tw,y+th)).resize((tw//D,th//D)))
                c=ncc(p,t)
                if best is None or c>best[0]: best=(c,x,y,s)
    c,x,y,s=best
    # refine 1px
    for dx in range(-3,4):
        for dy in range(-3,4):
            tw,th=int((TX1-TX0)*s),int((TY1-TY0)*s); xx,yy=x+dx,y+dy
            if xx<0 or yy<0 or xx+tw>1080 or yy+th>1920: continue
            p=np.asarray(img.crop((xx,yy,xx+tw,yy+th)).resize((tw//D,th//D))); t=np.asarray(tmpl_full.resize((tw//D,th//D)))
            cc=ncc(p,t)
            if cc>c: c,x,y=cc,xx,yy
    prev=(x,y,s); res[i]=(x,y,s,c)
for i in range(REF+1,len(F)): res[i]=res[REF]
json.dump({str(k):v for k,v in res.items()},open('clips2/2-doors-track.json','w'))
for i in range(0,REF+1,6): print(i, [round(v,3) for v in res[i]])
