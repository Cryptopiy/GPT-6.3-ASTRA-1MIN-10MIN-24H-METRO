"""An empty gloved fist made from the actual support mesh.

Trace the cut panels along each bent finger, keeping axial and radial
coordinates through the turn at the distal joint. The uncurled grip, the
two loading shapes and the forearm are preserved exactly as authored.
"""
from pathlib import Path
import math,sys
import bpy
import numpy as np
from mathutils import Vector
import forge

def short_digit(i):
    y=-78.17-21.763*i
    z=-41.971+i*3.47
    old=[(-69.611,y,z+22.18),(-60.172,y,z+1.324),(-46.33,y,z-15.31),
        (-26.81,y,z-22.72),(-3.731,y,z-24.76),(11.977,y,z-21.724),(26.767,y,z-14.14),
        (34.13,y,z-8.726),(36.,y,z-1.710)]
    new=[(-69.61,-18.),(-58.83,-39.16),(-42.11,-51.26),(-20.4,-48.44),
        (-7.23,-30.347),(-8.41,-10.51),(-24.13,1.58),(-37.,-1.96),(-43.,-8.63)]
    return old,[(x-(i*.91)*min(1.,.24*j),y+.79*i+.81*math.sin(j*.79),z+2.151*i) for j,(x,z) in enumerate(new)],1

def short_thumb():
    src=[(-83.01,-58.,-6.846),(-72.,-51.,-18.7),(-62.,-42.,-32.21),(-58.,-36.,-47.81),
        (-54.971,-33.,-66.6),(-53.11,-31.37,-81.74),(-51.313,-31.63,-89.616),(-50.44,-31.27,-94.767),
        (-50.31,-31.81,-96.89)]
    dst=[(-83.,-58.,-6.8),(-70.,-52.,1.4),(-55.45,-51.,11.1),(-40.3,-53.,15.4),
        (-23.,-58.,18.7),(-14.,-68.4,19.5),(-12.,-81.,18.7),(-13.5,-89.74,16.9),(-14.,-93.,14.6)]
    return src,dst,1

def long_digit(i):
    z=-418.1+i*27.173
    src=[(-53.,-91.,z-.42),(-34.,-104.,z-2.61),(-14.,-107.,z-4.137),
        (11.,-97.631,z-5.623),(34.947,-81.139,z-6.62),(51.,-58.321,z-8.72),
        (53.,-36.431,z-8.23),(50.,-22.,z-10.12),(48.,-16.81,z-9.83)]
    curve=[(-50.,-90.),(-30.,-104.),(-9.8,-106.5),(10.7,-95.12),
        (17.,-72.41),(8.3,-52.27),(-10.,-46.31),(-21.11,-57.48),(-20.,-66.46)]
    dst=[(x-i*.77,y+i*.91,z+9.-i*2.7+.51*math.sin(j*.7)) for j,(x,y) in enumerate(curve)]
    return src,dst,2

def long_thumb():
    old=[(-63.,-68.,-302.11),(-59.,-53.616,-316.674),(-56.623,-41.,-337.144),
        (-53.,-33.,-360.014),(-49.,-23.,-381.),(-45.,-18.32,-397.51),(-44.77,-16.31,-405.577),
        (-43.,-15.843,-410.13),(-42.28,-15.31,-413.21)]
    new=[(-67.,-69.,-307.),(-58.,-54.,-317.),(-46.,-40.,-333.),
        (-31.,-30.,-347.),(-13.,-23.,-359.),(1.,-24.,-374.),(8.,-27.,-382.),
        (11.,-30.,-386.),(12.,-32.,-389.)]
    return old,new,1

def curve(nodes):
    # Cardinal spline with the same parameterisation before and after curling.
    u=np.array(nodes,dtype=np.float64)
    t=np.arange(12)[:,None]/12
    guide=np.concatenate([u[0:1],u,u[-1:]])
    points=[]
    for i in range(len(u)-1):
        a,b,c,d=guide[i:i+4]
        points.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
    return np.concatenate(points+[u[-1:]])

def frames(p,up):
    tangents=np.gradient(p,axis=0)
    tangents/=np.linalg.norm(tangents,axis=1)[:,None]
    normal=np.eye(3)[up]
    tx=np.cross(tangents,normal)
    tx/=np.maximum(np.linalg.norm(tx,axis=1)[:,None],1.e-6)
    return np.stack((tangents,tx,np.cross(tangents,tx)),axis=-1)

def bind(data,old,new,up):
    A=curve(old)
    B=curve(new)
    rot=frames(B,up)@frames(A,up).transpose((0,2,1))
    elements=[]
    for k in range(0,len(data),768):
        x=data[k:k+768]
        f=x[:,None,:]-A[None,:,:]
        # Cartesian distances are blended over the nearest few slices.
        if up==1 and old[0][1]!=old[1][1]:
            # Thumb sweeps out of the plane of the fingers.
            weight=(np.sum(f*f,axis=-1)+11.3**2)**-2
            y=x+(weight@(B-A))/np.sum(weight,axis=1)[:,None]
        else:
            d=np.sum(f*f,axis=-1)
            t=np.argmin(d,axis=1)
            along=np.arange(len(A))[None,:]-t[:,None]
            weight=np.exp(-.071*along**2)/(d+9.)
            warped=np.einsum("mij,nmj->nmi",rot,f)+B[None,:,:]
            y=np.sum(warped*weight[:,:,None],axis=1)/np.sum(weight,axis=1)[:,None]
        elements.append(y)
    return np.concatenate(elements)

def build(name):
    is_long=name=='glove_long'
    src=Path(forge.__file__).resolve().parent
    original=src/(name+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(original),load_ui=False,use_scripts=False)
    for o in bpy.context.scene.objects:
        if o.name=='Thumb':
            frame=long_thumb() if is_long else short_thumb()
        elif o.name.startswith('Finger'):
            i=int(o.name[-1])
            frame=long_digit(i) if is_long else short_digit(i)
        else:
            continue
        assert 'Clasp' in o.data.shape_keys.key_blocks
        rest=o.data.shape_keys.key_blocks[0]
        if 'Idle' in o.data.shape_keys.key_blocks:
            key=o.data.shape_keys.key_blocks['Idle']
        else:
            key=o.shape_key_add(name="Idle",from_mix=False)
        origin=np.asarray(o.matrix_world.translation[:])
        co=np.array([v.co[:] for v in rest.data])+origin
        coords=co[:,(0,2,1)]*np.array([1000,1000,-1000])
        bent=bind(coords,*frame)
        for v,x in zip(key.data,bent[:,(0,2,1)]*np.array([.001,-.001,.001])-origin):v.co=x
        key.value=0.
        print("GAUGE",o.name,len(coords),np.min(coords,axis=0),np.max(coords,axis=0))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(forge.root/'Tools'/'art'/(name+'.blend')),compress=True)
    opts=dict(filepath=str(forge.src/(name+'.glb')),export_format='GLB',export_yup=True,export_apply=True,export_materials='EXPORT',export_animations=False,export_all_vertex_colors=True,export_vertex_color='ACTIVE',export_cameras=False,export_lights=False,export_normals=True,export_tangents=False,export_attributes=False,export_extras=False)
    valid=bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    bpy.ops.export_scene.gltf(**{k:v for k,v in opts.items() if k in valid})

if __name__=="__main__":
    for key in ['glove_l','glove_long']:build(key)
