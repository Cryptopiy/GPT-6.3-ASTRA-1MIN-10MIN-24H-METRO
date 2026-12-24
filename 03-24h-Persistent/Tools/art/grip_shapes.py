"""Additional grip shapes on the existing glove meshes.
The same glove can close around a shell and open again without a mesh swap.
No skinning dependency is introduced. Every world-space point of a seam and
its next panel receives the same displacement before going to GLB."""
from forge import *

SHELL=V((.0,-.042,-.374))

def soften(a,b,x):
    t=clamp((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)

def pinch(p):
    q=p-SHELL
    radius=max(.00001,sqrt(q.x*q.x+q.y*q.y))
    closed=max(.0138+.177*(radius-.04),radius-.0286)
    q.x*=closed/radius
    q.y*=closed/radius
    q.z*=.879
    w=soften(.265,.325,-p.z)
    return p.lerp(q+SHELL,w)

def shape(part,key,displace):
    if part.obj is None:part.create()
    o=part.obj
    if not o.data.shape_keys:o.shape_key_add(name="Basis",from_mix=False)
    pose=o.shape_key_add(name=key,from_mix=False)
    span=.0
    for v in pose.data:
        x,z,y=tuple(v.co)
        p=V((x,y,-z))+part.origin
        q=displace(p)
        span=max(span,(q-p).length)
        v.co=xyz(q-part.origin)
    pose.value=0.
    print("CLOSED",part.name,key,"max",round(span,5))

def long_glove(parts):
    for p in parts:
        if p.name.startswith("Finger") or p.name in ["Thumb","Left"]:
            shape(p,"Parcel",pinch)
