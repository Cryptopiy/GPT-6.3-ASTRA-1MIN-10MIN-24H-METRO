"""Parametric sections for transit, architecture and vehicle parts.
All parts in a library keep metric local origins and bake in isolation.
The runtime instantiates only the sections it uses.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from finish import *

def library(file,makers,distance=.22,samples=32):
    reset()
    parts=[]
    for maker in makers:
        result=maker()
        batch=result if isinstance(result,(tuple,list)) else [result]
        for p in batch:
            if len(p.pts)==0:raise ValueError(p.name)
            p.create()
        if distance:bake(batch,distance,samples)
        parts.extend(batch)
    export(file,parts)

def rounded_path(c,u,v,width,height,rad,steps=6,close=True):
    """Counterclockwise rounded rectangle in plane (u,v), normal u cross v."""
    c,u,v=V(c),V(u),V(v)
    pts=[]
    for j in range(4):
        hub=c+u*((1 if j in [0,3] else -1)*(width*.5-rad))+v*((1 if j in [0,1] else -1)*(height*.5-rad))
        for i in range(steps+1):
            t=pi*.5*(i/steps+j)
            pts.append(hub+rad*(u*cos(t)+v*sin(t)))
    if close:pts.append(pts[0].copy())
    return pts

def pressed(b,p,u,v,w,h,r,profile,k,steps=6):
    """List (expansion,depth[,rim wear,occlusion]) from outer lip to inner edge."""
    p,u,v=V(p),V(u),V(v)
    d=u.cross(v)
    b.mat(k)
    rings=[]
    for j,pt in enumerate(profile):
        rise,depth=pt[:2]
        edge=pt[2] if len(pt)>2 else .0
        shade=pt[3] if len(pt)>3 else 1.
        path=rounded_path(p+d*depth,u,v,w+2*rise,h+2*rise,max(r+rise,.001),steps,False)
        rings.append([b.vert(q,None,edge,shade) for q in path])
    b.connect(rings)

def outline(b,p,u,v,w,h,r,radius,k,steps=5,n=8):
    b.sweep([(q,radius) for q in rounded_path(p,u,v,w,h,r,steps)],k,n,up=V(u).cross(V(v)),caps=False,closed=True)

def rolled(b,p,u,v,w,h,r,depth,k,edge=.82,steps=6):
    """Pressed tin box with rounded front and back faces."""
    c,u,v=V(p),V(u),V(v)
    d=u.cross(v)
    dep=min(depth*.25,r*.29,.011)
    prof=[(-dep,-depth*.5,.1),(-dep*.3,-depth*.5+.29*dep,edge),
          (0,-depth*.5+dep,.03),(0,depth*.5-dep,.02),(-dep*.32,depth*.5-.26*dep,edge),
          (-dep,depth*.5,.04)]
    pressed(b,p,u,v,w,h,r,prof,k,steps)
    for s in [-1,1]:
        path=rounded_path(c+d*depth*.5*s,u,v,w-2*dep,h-2*dep,max(r-dep,.001),steps,False)
        b.face(*[b.vert(q,d*s) for q in path[::s]])

def bezier(a,k,b,n=8):
    a,k,b=V(a),V(k),V(b)
    return [a*(1-i/n)**2+k*2*i/n*(1-i/n)+b*(i/n)**2 for i in range(n+1)]

def rounded_line(points,r=.04,n=5):
    raw=[V(v) for v in points]
    res=[raw[0]]
    for a,b,c in zip(raw,raw[1:],raw[2:]):
        x=min(r,(a-b).length*.498)
        y=min(r,(c-b).length*.498)
        res.extend(bezier(b+(a-b).normalized()*x,b,b+(c-b).normalized()*y,n))
    return res+[raw[-1]]

def stud(b,p,d,r=.009,k='nut',n=8,washer=True):
    p,d=V(p),V(d)
    if washer:b.tube(p-d*r*.12,p+d*r*.17,r*1.38,'edgeiron',max(9,n))
    b.tube(p+d*r*.095,p+d*r*.548,r,k,n,r*.88,phase=R.random()*pi)
