"""Panel beating tools for the vehicles in the estate.
Car coordinates are in metres with +Y up, -Z forward and -X driver's side.
Parts that open use a local hinge origin in the resulting Godot resource.
"""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from patterns import *
def average(points):
    return sum((V(x) for x in points),V((0,0,0)))/len(points)

def polygon(b,points,normal,k,ao=1.,edge=.0,extra=.5):
    pts=[V(x) for x in points]
    n=V(normal)
    if sum((pts[i].cross(pts[(i+1)%len(pts)]) for i in range(len(pts))),O.copy()).dot(n)<0:
        pts.reverse()
    b.mat(k)
    b.face(*[b.vert(p,n,edge,ao,extra) for p in pts])

def profile_bend(points,t):
    """Piecewise cubic through a list of profile samples, preserving endpoints."""
    n=len(points)-1
    s=max(.0,min(float(n),t*n))
    i=min(n-1,int(s));u=s-i
    p0,p1,p2,p3=[points[max(0,min(i+x,n))] for x in [-1,0,1,2]]
    return p1+.5*u*((p2-p0)+u*((2*p0-5*p1+4*p2-p3)+u*(3*(p1-p2)+p3-p0)))

def line(b,points,r,k,n=6,smooth=0,up=None,caps=False):
    vs=[V(p) for p in points]
    if smooth:
        steps=(len(vs)-1)*smooth
        vs=[profile_bend(vs,i/steps) for i in range(steps+1)]
    b.path(vs,r,k,n,up=up,caps=caps)

def grid(b,k,dim1,dim2,at,towards,occlusion=None,curve=None,overlap=False):
    """Sample a regular UV domain, with outward winding determined by a normal hint."""
    a=V(at(.391,.543))
    n=(V(at(.392,.543))-a).cross(V(at(.391,.544))-a)
    b.mat(k)
    rows=[]
    for j in range(dim2+1):
        v=j/dim2
        row=[]
        for i in range(dim1+1):
            u=i/dim1
            q=V(at(u,v))
            e=curve(u,v) if curve else .0
            occ=occlusion(u,v) if occlusion else 1.
            row.append(b.vert(q,None,e,occ))
        rows.append(row)
    b.connect(rows,False,n.dot(towards)<0.)
    if overlap:b.connect(rows,False,n.dot(towards)>=.0)
    return rows

def project(v,n):
    return V(v)-V(n)*V(v).dot(n)

def bands(b,k,axis,origin,profile,count,phase=.0):
    """Lathe section (depth,radius,weathering,shade) about any axis."""
    d=V(axis).normalized()
    u,v=perps(d,Y if abs(d.y)<.983 else X)
    o=V(origin)
    rings=[]
    b.mat(k)
    for section in profile:
        z,r=section[:2]
        edge,ao=(section[2] if len(section)>2 else .0),(section[3] if len(section)>3 else 1.)
        ring=[]
        for i in range(count):
            angle=tau*i/count+phase
            p=o+d*z+(u*cos(angle)+v*sin(angle))*r
            ring.append(b.vert(p,None,edge,ao))
        rings.append(ring)
    b.connect(rings)

def wheel_bolt(b,c,d,r,k):
    b.tube(c,c+d*r*.68,r*1.1,'roadiron',7)
    b.tube(c+d*r*.288,c+d*r*1.189,r,k,6,r*.91)
