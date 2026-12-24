"""Directional sky visibility for the yards of Zaton.
Run from Tools or QA after the court_survey scenario. Uses NumPy and
the embreex bindings for the ray/triangle intersections. All input geometry
comes from the original in-game estate, at its final metric placements.
"""
from pathlib import Path
import math
import argparse
import time,os
import sys
import struct
import numpy as np
from PIL import Image

root=Path(__file__).resolve().parents[1]
src=root/"Source"
qa=root/"QA"
sys.path.insert(0,str(qa/"bake_lib"))

def lighting():
    from embreex import rtcore_scene
    from embreex.mesh_construction import TriangleMesh
    mesh=np.fromfile(qa/"estate_triangles.bin",dtype="<f4").reshape(-1,3,3)
    assert np.isfinite(mesh).all()
    scene=rtcore_scene.EmbreeScene()
    fat=TriangleMesh(scene,mesh)
    print("Scene",len(mesh),"triangles",flush=True)
    return (scene,fat,mesh)

def road_y(x,z):
    survey=src/"terrain"/"survey.bin"
    with survey.open("rb") as f:
        ident,n,m,grid,left,back,reservoir,count=struct.unpack("<4sIIIfffI",f.read(32))
        assert ident==b'ZTN3'
        table=np.fromfile(f,dtype="<f4",count=n*m).reshape(m,n)
    # Follow the same diagonal used for the physical ray hits and rain pools.
    x=np.clip((x-left)*grid,0,n-1.0001)
    z=np.clip((z-back)*grid,0,m-1.0001)
    ix=x.astype(np.int32)
    iz=z.astype(np.int32)
    a=table[iz,ix]
    b=table[iz,ix+1]
    c=table[iz+1,ix]
    d=table[iz+1,ix+1]
    u=x-ix;v=z-iz
    return (7.72+np.where(u+v<=1,a*(1-u-v)+b*u+c*v,d*(u+v-1)+c*(1-u)+b*(1-v))).astype("<f4")

def directions(n,ground):
    # Golden-angle spiral quadrature, cosine weighted on the road.
    for j in range(n):
        y=(j+.5)/n
        y=np.sqrt(y) if ground else y*2.-1.
        length=math.sqrt(max(0.,1.-y*y))
        phi=(j+.5)*math.pi*(3-math.sqrt(5))
        yield np.array([length*math.cos(phi),y,length*math.sin(phi)],dtype=np.float32)

def cast(scene,pos,n,road=False):
    org=np.ascontiguousarray(pos.reshape(-1,3))
    vec=np.empty_like(org)
    field=np.zeros((len(org),4),dtype="<f4")
    for direction in directions(n,road):
        vec[:]=direction
        d=scene.run(org,vec,query='DISTANCE')
        np.clip(d,.0,160.,out=d)
        # Three radii distinguish tyre contact, dark recesses and sky occlusion
        # on the scale of a residential block. A distant hit stays bright.
        local=1.-np.exp(d*(-1./.736))
        medium=1.-np.exp(d*(-1./5.514))
        long=1.-np.exp(d*(-1./24.49))
        light=local*.291+medium*.411+long*.298
        if road:
            field[:,0]+=light
            field[:,1]+=local
            field[:,2]+=long
            field[:,3]+=(d>48.)
        else:
            light*=1.+.267*direction[1]
            field[:,0]+=light*direction[0]
            field[:,1]+=light*direction[1]
            field[:,2]+=light*direction[2]
            field[:,3]+=light
    field*=1./n
    if not road:field[:,:3]=.5+field[:,:3]*1.47
    return field.reshape(*pos.shape[:-1],4)

def probes(scene,args):
    # Nonlinear height distribution, precise inside a cabin and at eye level.
    nz,nx=416,224
    y=np.arange(60,dtype=np.float32)
    x=np.arange(nx,dtype=np.float32)*.25+12.125
    z=np.arange(nz,dtype=np.float32)*.25-128.875
    cells=np.empty((len(y),nz,nx,3),np.float32)
    cells[:,:,:,0]=x[None,None,:]
    cells[:,:,:,1]=(7.42+y*(.136+.0047*y))[:,None,None]
    cells[:,:,:,2]=z[None,:,None]
    return calculate(scene,cells,"volume",args,4)

def road(scene,args):
    step=args.step
    x=(np.arange(48*step,dtype=np.float32)+.5)/step+16.
    z=(np.arange(98*step,dtype=np.float32)+.5)/step-127.
    cells=np.empty((len(z),len(x),3),np.float32)
    cells[:,:,0]=x[None,:]
    cells[:,:,2]=z[:,None]
    cells[:,:,1]=road_y(x[None,:],z[:,None])+.014
    return calculate(scene,cells,"road",args,step*6)

def calculate(scene,cells,name,args,stride):
    t0=time.perf_counter()
    layers=np.zeros((*cells.shape[:-1],4),np.float32)
    for i in range(0,len(cells),stride):
        subset=cells[i:i+stride]
        layers[i:i+stride]=cast(scene,subset,args.rays,name=="road")
        completed=min(len(cells),i+stride)
        elapsed=time.perf_counter()-t0
        print(name,completed,"/",len(cells),"%.2fs, approx %.1fs left"%(elapsed,(len(cells)-completed)*elapsed/completed),flush=True)
    print(name,layers.shape,"access",np.percentile(layers[...,0 if name=="road" else 3],[.1,1,5,25,50,75,95,99.9]),flush=True)
    np.save(qa/("sky_"+name+".npy"),layers)
    samples=layers if name=="road" else layers[[2,11,22,44]]
    if name=="road":
        img=samples[...,0]
    else:
        img=np.hstack([sl[...,3] for sl in samples])
    Image.fromarray((np.clip(img,.0,1.)*255.).astype("uint8")).resize((896,1764 if name=="road" else 416)).save(qa/("sky_"+name+".png"))
    return layers

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("field",choices=["road","volume"])
    parser.add_argument("--rays",type=int,default=192)
    parser.add_argument("--step",type=int,default=32)
    args=parser.parse_args()
    t0=time.perf_counter()
    context=lighting()
    (road if args.field=="road" else probes)(context[0],args)
    print("SKY finished in %.1f s"%(time.perf_counter()-t0))
