"""Sample the whole deformed skin in trolleybus coordinates."""
from pathlib import Path
import numpy as np
import struct
import json
import sys
import os
from collections import Counter
qa = Path(__file__).resolve().parents[1]/"QA"
def skin():
    with (qa.parent/"Source/terrain/strizh_skin.bin").open("rb") as f:
        def get():return f.read(int.from_bytes(f.read(4),"little"))
        h=json.loads(get())
        names=h["joints"]
        fixed=[]
        for i,k in enumerate(names):
            x=np.frombuffer(get(),dtype="<f4").reshape(-1,3)
            if len(x):fixed.append((np.unique(x,axis=0),i))
            get()
        points=np.frombuffer(get(),dtype="<f4").reshape(-1,3)
        joints=np.frombuffer(get(),np.uint8).reshape(-1,4).astype(int)
        weights=np.frombuffer(get(),dtype="<f4").reshape(-1,4)
        head=np.arange(len(points))
        skin=[(head[weights[:,j]>0],j) for j in range(4)]
        owner=np.concatenate([np.full(len(x),i) for x,i in fixed]+[joints[head,np.argmax(weights,axis=1)]])
    def transform(m):
        rigid=[(x@m[i,:3]+m[i,3]) for x,i in fixed]
        soft=np.zeros_like(points)
        for mask,j in skin:
            if len(mask)==0:continue
            t=m[joints[mask,j]]
            q=np.einsum("ni,nij->nj",points[mask],t[:,:3])+t[:,3]
            soft[mask]+=weights[mask,j,None]*q
        return np.vstack(rigid+[soft])
    return names,transform,owner

def main(tag):
    names,deform,owner=skin()
    raw=np.fromfile(qa/(tag+".bin"),dtype="<f4")
    size=len(names)*12
    fields=4 if len(raw)%(size+4)==0 else 2
    raw=raw.reshape(-1,size+fields)
    from scipy.spatial.transform import Rotation
    total=Counter()
    records=[]
    low=1e3
    for i,rec in enumerate(raw):
        t,dead=rec[:2]
        mat=rec[fields:].reshape(-1,4,3)
        q=deform(mat)
        x,y,z=q.T
        section=(np.abs(z+5.697)<.076)&(y>.228)&(np.abs(x)<1.238)
        near=np.abs(z+5.79)<.31
        if fields>2 and np.any(near):
            angle,sag=rec[2],rec[3]
            a,b,d=((q[near]-[.277,1.509,-5.759])@Rotation.from_euler("XYZ",[sag,sag*.115/.183,angle]).as_matrix()).T
            wiper=near.copy()
            wiper[near]=(np.abs(d+.027)<.015)&(np.abs(b-.293-(a-.316)*.577)<.014)&(a>-.005)&(a<.669)
        else:wiper=np.zeros_like(near)
        spread=np.minimum(x-.0415,1.0625-x)
        depth=np.minimum(y-1.545,2.769-y)
        aperture=np.minimum(spread,depth)
        edge=aperture[section].min(initial=1.)
        hits={
            "frame":section & (aperture<0),
            "wiper":wiper,
            "wheel":(np.abs(z+5.05)<.15)&(np.abs(x+.649)<.267)&(np.abs(y-1.734)<.241),
            "panel":(np.abs(z+3.996)<.041)&(x<-.229),
            "till":(np.abs(z+3.989)<.163)&(np.abs(x-.874)<.133)&(np.abs(y-1.94)<.224),
            "shaft":(np.abs(z+3.989)<.035)&(np.abs(x-.874)<.039),
            "console":(np.abs(z+5.4)<.244)&(x<.417)&(y<1.564),
            "floor":(z<-4.)&(z>-5.62)&(y<.812)&(x<.551)
        }
        errors={}
        for k,bad in hits.items():
            n=np.count_nonzero(bad)
            if n:
                col=owner[bad]
                top=Counter(col).most_common(3)
                pt=q[bad].mean(0)
                errors[k]=str(n)+"/"+",".join(names[f] for f,c in top)+"@"+",".join("%.2f"%v for v in pt)
                total[k]+=int(n)
        if edge<low:low=edge
        if errors or np.any(section):
            records.append((i,t,dead,edge,errors))
    text="\n".join(f"{i:03d} {t:.4f} {'dead' if d else 'live'} {edge:6.3f} {log}" for i,t,d,edge,log in records)
    (qa/(tag+"_fit.log")).write_text(text,"utf8")
    print("FIT",tag,len(raw),"frames",len(owner),"pts",len(owner)*len(raw),"samples minimum",low,"overlap",dict(total))
    if text:
        lines=text.splitlines()
        for line in lines[::max(1,len(lines)//12)]:print(line)
if __name__=="__main__":main(sys.argv[1])
