"""Vertex occlusion and final export for multipart mechanical props."""
from forge import *
from mathutils.bvhtree import BVHTree
import numpy as np
from time import perf_counter

def bake(parts,distance,samples=42):
    t0=perf_counter()
    verts=[]
    polygons=[]
    for part in parts:
        base=len(verts)
        offset=V(xyz(part.origin))
        verts.extend([V(p)+offset for p in part.pts])
        polygons.extend([tuple(base+n for n in f) for f in part.polys])
    rays=[]
    for i in range(samples):
        az=i*2.39996323
        z=(i+.5)*(2./samples)-1.
        rays.append(V((cos(az)*sqrt(1.-z*z),sin(az)*sqrt(1.-z*z),z)))
    tree=BVHTree.FromPolygons(verts,polygons)
    bias=distance*.0068
    for part in parts:
        offset=V(xyz(part.origin))
        m=part.obj.data
        col=m.color_attributes.active_color
        colors=np.empty((len(m.vertices),4),np.float32)
        col.data.foreach_get("color",colors.ravel())
        normals=np.asarray(part.ns,dtype=np.float32)
        for i,v in enumerate(m.vertices):
            n=V(normals[i])
            if n.length_squared<.385:n=v.normal
            p=v.co+offset+n*bias
            amount=0.
            for d in rays:
                lambert=n.dot(d)
                if lambert<.046: continue
                hit=tree.ray_cast(p,d,distance)[3]
                if hit is not None:amount+=lambert*(1.-hit/distance)**1.11
            colors[i,1]*=clamp(1.026-amount*3.1/samples,.242,1.)
        col.data.foreach_set("color",colors.ravel())
        m.update()
    print("OCCLUSION",len(verts),"vertices,",round(perf_counter()-t0,2),"seconds")

def finish(key,parts,distance=.2,samples=42,save=True):
    parts=[p for p in parts if len(p.pts)]
    for p in parts:
        if p.obj is None:p.create()
    if distance>0:bake(parts,distance,samples)
    export(key,parts,save)
