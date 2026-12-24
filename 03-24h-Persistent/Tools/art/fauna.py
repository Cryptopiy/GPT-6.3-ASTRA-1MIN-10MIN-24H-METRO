"""Anatomy, surface preparation and binding for the two river species.
Coordinates of joints here are also read from the rig in Godot by the procedural animator.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from forge import *
from mathutils import kdtree
from collections import defaultdict
import time,os
import numpy as np
start_time=time.time()

colors.update({"hide":"503839","belly":"876852","ridged":"493436","lip":"533230","maw":"451C21","tongue":"8F4642","gums":"683333","bone":"CFB18B","fang":"e8d2b2","shell":"d4bb9b","suture":"785840","lure":"ff8619","frill":"9F4023","eye":"ffb526","glint":"ffebc4","pupil":"100c0c","resin":"251E1A","spine":"673621","claw":"3F312D","wart":"715041","horn":"a89170"})
def smooth(a,b,t):
    f=clamp((t-a)/(b-a),0.,1.)
    return f*f*(3.-2.*f)
def remap(p):
    return V((p[0],p[2],-p[1]))
def curve(pts,n=3):
    return [spline(pts,i/(n*(len(pts)-1))) for i in range(n*(len(pts)-1)+1)]
def spline(pts,t):
    n=len(pts)-1
    idx=clamp(t,0.,1.)*n
    i=min(n-1,int(idx));f=idx-i
    a,b,c,d=[V(pts[max(0,min(n,j))]) for j in (i-1,i,i+1,i+2)]
    return .5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f*f*f)
def arc(p,q,r,t):
    return V(p).lerp(V(q),t).lerp(V(q).lerp(V(r),t),t)
def spike(part,a,b,c,r,k="fang",segs=6,n=8):
    part.sweep([(arc(a,b,c,t/segs),r*max(.021,(1-t/segs)**.78)) for t in range(segs+1)],k,n,brightness=lambda a,i,j: .49+i/segs*.5)
def cords(part,path,r,k='ridged',steps=4,n=8):
    pts=curve(path,steps)
    part.sweep([(p,r*(.11+sin(pi*j/(len(pts)-1))**.61)) for j,p in enumerate(pts)],k,n)
def line(a,b,n=9):
    return [V(a).lerp(V(b),i/(n-1)) for i in range(n)]
class Organic(Part):
    def __init__(self,name):
        super().__init__(name)
        self.active_bone="Spine"
        self.labels=[]
    def on(self,bone):
        self.active_bone=bone
        return self
    def vert(self,*args,**kwargs):
        self.labels.append(self.active_bone)
        return super().vert(*args,**kwargs)

def select_only(ob):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=ob
    ob.select_set(True)
def skin_remesh(part,spacing,limit):
    ob=part.create()
    select_only(ob)
    # Resolve coincident rings and caps before the voxel union.
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.remove_doubles(threshold=.00005)
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.data.remesh_voxel_size=spacing
    ob.data.use_remesh_fix_poles=True
    ob.data.use_remesh_preserve_volume=True
    bpy.ops.object.voxel_remesh()
    mo=ob.modifiers.new("Blend muscle insertions",'SMOOTH')
    mo.factor=.8
    mo.iterations=5
    bpy.ops.object.modifier_apply(modifier=mo.name)
    mesh=ob.data
    # Subtle tension lines and skin folds break up overly regular ellipsoids.
    p=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get("co",p)
    norm=np.empty_like(p);mesh.vertices.foreach_get("normal",norm)
    x,z,y=p.reshape((-1,3)).T
    f=spacing*(.21*np.sin(x*48+z*13+1.93*np.sin(y*17))*.56 + .23*np.sin(78*y+8*x+7*z+1.2*np.sin(z*12.7)) + .154*np.cos(73*z-6.3*np.sin(y*7-x*3)+8*x))
    p+=np.repeat(f,3)*norm
    mesh.vertices.foreach_set('co',p)
    mesh.update()
    mo=ob.modifiers.new("Surface detail budget",'DECIMATE')
    mo.ratio=min(1.,limit/(len(mesh.polygons)*2.))
    mo.use_collapse_triangulate=True
    bpy.ops.object.modifier_apply(modifier=mo.name)
    mesh=ob.data
    mesh.materials.clear()
    mesh.materials.append(material("hide"))
    mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
    mesh.update()
    kd=kdtree.KDTree(len(part.pts))
    for j,p in enumerate(part.pts):kd.insert(p,j)
    kd.balance()
    part.labels=[part.labels[kd.find(v.co)[1]] for v in mesh.vertices]
    part.pts=[v.co.copy() for v in mesh.vertices]
    part.polys=[f.vertices[:] for f in mesh.polygons]
    print('BODY',len(mesh.vertices),len(mesh.polygons),'elapsed',time.time()-start_time)

def skin_data(part,kind):
    mesh=part.obj.data
    # Rest coordinates supplied explicitly so material features follow muscle deformations.
    p=np.empty((len(mesh.vertices),3),np.float32)
    mesh.vertices.foreach_get("co",p.ravel())
    x,z,y=p.T;z=-z
    loop=np.empty(len(mesh.loops),dtype=np.int32)
    mesh.loops.foreach_get("vertex_index",loop)
    ventral=np.clip((1.17+.19*np.cos(z*3.)-y)*1.78-np.abs(x)*2.02,.0,1.) if kind==0 else np.clip((.664-y)*5.-np.abs(x)*1.74,.0,1.)
    for name,q,r in [('LocalXY',x*.34+.5,y*.342+.061),('LocalZ',z*.248+.466,ventral)]:
        layer=mesh.uv_layers.new(name=name)
        uv=np.column_stack((q,1.-r)).astype(np.float32)
        layer.data.foreach_set("uv",uv[loop].ravel())
    if not part.name.startswith("Plate"):
        # Fractional projection weights from smoothed bind normals.
        # Avoid visible per-triangle seams when magnifying the wet skin.
        flags=np.full(len(p),True,dtype=bool)
        if part.name!="Hide":
            ids=np.empty(len(mesh.polygons),np.int32)
            totals=np.empty_like(ids)
            mesh.polygons.foreach_get('material_index',ids)
            mesh.polygons.foreach_get('loop_total',totals)
            flags.fill(False)
            for i,mat in enumerate(mesh.materials):
                if mat.name=="hide":flags[loop[np.repeat(ids==i,totals)]]=True
        normals=np.empty_like(p)
        mesh.vertices.foreach_get("normal",normals.ravel())
        w=np.abs(normals)**2.32
        w/=np.maximum(1e-8,w.sum(1,keepdims=True))
        col=mesh.color_attributes.active_color
        result=np.empty((len(p),4),np.float32)
        col.data.foreach_get("color",result.ravel())
        result[flags,0]=w[flags,0]
        result[flags,2]=w[flags,1]
        col.data.foreach_set("color",result.ravel())
    mesh.update()
def bind(part,arm,weights):
    groups=defaultdict(list)
    names=[b.name for b in arm.data.bones]
    lut={b:i for i,b in enumerate(names)}
    weight_table=np.zeros((len(part.pts),len(names)),np.float32)
    for i,(p,key) in enumerate(zip(part.pts,part.labels)):
        influence=weights[key](remap(p)) if key in weights else [(key,1.)]
        for joint,t in influence: weight_table[i,lut[joint]]=clamp(t,0.,1.)
    relax=getattr(part,'relax',32 if part.name=='Hide' else 0)
    if relax>0:
        # Relax the fields along the fused surface, never across the air gap
        # separating the inside of a leg from the ribcage.
        edges=np.empty((len(part.obj.data.edges),2),np.int32)
        part.obj.data.edges.foreach_get('vertices',edges.ravel())
        pairs=np.concatenate((edges,edges[:,::-1]))
        pairs=pairs[pairs[:,0].argsort()]
        a,b=pairs.T
        degree=np.maximum(np.bincount(a,minlength=len(weight_table)),1)
        offsets=np.cumsum(degree)-degree
        counts=degree[:,None].astype('float32')
        for _ in range(relax):
            avg=np.add.reduceat(weight_table[b],offsets,axis=0)/counts
            weight_table=weight_table*.257+avg*.743
        print('WEIGHTS worst edge',np.max(abs(weight_table[a]-weight_table[b])))
    idx=np.argpartition(-weight_table,4,axis=1)[:,:4]
    active=np.take_along_axis(weight_table,idx,axis=1)
    active/=np.maximum(1e-8,active.sum(1,keepdims=True))
    for j in range(4):
        values=(active[:,j]*224).round().astype(int)
        for i in np.flatnonzero(values):
            groups[(names[idx[i,j]],values[i])].append(int(i))
    for (name,q),idx in groups.items():
        g=part.obj.vertex_groups.get(name) or part.obj.vertex_groups.new(name=name)
        g.add(idx,q/224.,'REPLACE')
    mod=part.obj.modifiers.new("Tendons",'ARMATURE')
    mod.object=arm
    mod.use_deform_preserve_volume=False
    part.obj.parent=arm

def skeleton(bones):
    obj=bpy.data.objects.new('Creature',bpy.data.armatures.new('Skeleton'))
    bpy.context.collection.objects.link(obj)
    select_only(obj)
    bpy.ops.object.mode_set(mode='EDIT')
    for key,(parent,coord) in bones.items():
        b=obj.data.edit_bones.new(key)
        b.head=xyz(coord)
        b.tail=xyz(V(coord)+Y*.113)
        if parent:
            b.parent=obj.data.edit_bones[parent]
            b.use_connect=False
        b.use_deform=True
    bpy.ops.object.mode_set(mode='OBJECT')
    return obj

def weight_pair(b1,b2,x):
    return [(b1,1-x),(b2,x)]
def muscle_weights(prefix,side,bones):
    arm,fore,hand=(["Arm","Fore","Hand"] if prefix=="front" else ["Thigh","Shin","Foot"])
    first,mid,last=arm+side,fore+side,hand+side
    a,b,c=[V(bones[k][1]) for k in (first,mid,last)]
    d=axis(c-a)
    upper=axis(b-a)
    lower=axis(c-b)
    lf=(b-a).length;ls=(c-b).length
    def weight(p):
        t=(p-b).dot(d)
        root=(p-a).dot(upper)/lf
        end=(p-c).dot(lower)/ls
        if t<-.28*lf:
            return weight_pair("Spine",first,smooth(-.21,.34,root))
        if t>.35*ls:return weight_pair(mid,last,smooth(-.23,.177,end))
        return weight_pair(first,mid,smooth(-.28*lf,.282*ls,t))
    return weight

def organic_limb(obj,points,rx,ry,up,k="hide",levels=4,n=23):
    path=curve(points,levels)
    def warp(p,q,u,v,d,a,i,j):
        f=1.+.035*sin(a*3.1+i*.25)+.028*sin(5*a-i*.22)+.014*sin(a*9.+i*.28)
        return q+(p-q)*f
    profile=[]
    for j,p in enumerate(path):
        f=j/levels
        a=min(len(points)-2,int(f));t=f-a
        profile.append((p,mix(rx[a],rx[a+1],t),mix(ry[a],ry[a+1],t)))
    obj.sweep(profile,k,n,up,shape=warp)

def animal_rig(kind):
    heavy=kind==0
    body=Organic("Hide")
    detail=Organic("Scutes")
    bones={
        "Spine":(None,V((0,1.12,.28)) if heavy else V((0,.628,.12))),
        "Head":("Spine",V((0,1.49,-.593)) if heavy else V((0,.658,-.54))),
        "Jaw":("Head",V((0,1.438,-.826)) if heavy else V((0,.632,-.807))),
    }
    weights={}
    for s,side in [(-1,'L'),(1,'R')]:
        if heavy:
            shoulder=(.632*s,1.519,-.223)
            elbow=(1.017*s,.915,.017)
            wrist=(.93*s,.224,-.69)
            hip=(.391*s,.911,.69)
            knee=(.546*s,.553,.403)
            ankle=(.525*s,.193,.948)
        else:
            shoulder=(.246*s,.661,-.286)
            elbow=(.365*s,.426,.004)
            wrist=(.358*s,.102,-.473)
            hip=(.239*s,.67,.514)
            knee=(.33*s,.443,.276)
            ankle=(.325*s,.134,.823)
        for tag,parent,p in [('Arm','Spine',shoulder),('Fore','Arm'+side,elbow),('Hand','Fore'+side,wrist),('Thigh','Spine',hip),('Shin','Thigh'+side,knee),('Foot','Shin'+side,ankle)]:
            bones[tag+side]=(parent,V(p))
        for mode in ['front','rear']: weights[mode+side]=muscle_weights(mode,side,bones)
    if heavy:
        bell_body(body,detail,bones,weights)
        bell_head(body,detail,bones,weights)
    else:
        skimmer_body(body,detail,bones,weights)
        skimmer_head(body,detail,bones,weights)
    def neck_blend(p):
        t=smooth(-.28,-.866,p.z) if heavy else smooth(-.39,-.684,p.z)
        return weight_pair('Spine','Head',t)
    weights['neck']=neck_blend
    pieces=[]
    if heavy:
        from nacre import carve
        pieces=carve(Organic,bones,spline,detail,weights)
    arm=skeleton(bones)
    skin_remesh(body,.0119 if heavy else .0074,96500 if heavy else 68100)
    for item in [detail,*pieces]:item.create()
    shapes=[body,detail,*pieces]
    bake_cavities(shapes,.38 if heavy else .21)
    for part in shapes:
        skin_data(part,kind)
        bind(part,arm,weights)
    export("zvonar" if heavy else "strizh",shapes)


def bell_body(body,orn,bones,weights):
    b=body.on('Spine')
    organic_limb(b,[(0,.919,1.14),(0,.93,.905),(0,.982,.602),(0,1.21,.34),(0,1.34,.0),(0,1.38,-.31),(0,1.42,-.57),(0,1.42,-.668)],
        [.133,.434,.493,.636,.751,.71,.502,.297],[.194,.423,.466,.626,.754,.737,.473,.343],X,n=32)
    b.orb((0,1.23,.16),(.621,.622,.78),"hide",28,16,spin(X,.25))
    b.orb((0,1.655,-.001),(.644,.662,.668),"hide",28,16)
    b.orb((0,1.089,-.312),(.484,.347,.355),"hide")
    for s,side in [(-1,'L'),(1,'R')]:
        b.on('Spine')
        b.orb((s*.375,1.482,-.099),(.418,.674,.561),'hide',24,15,spin(Z,-.35*s))
        b.orb((s*.337,1.228,-.347),(.334,.387,.442),'hide',24,15,spin(Z,-.11*s))
        for t in range(5):
            # Ribs and layered throat muscles, with folded sides.
            j=t/4
            a=(s*(.611-j*.069),1.263-j*.191,.304-j*.064)
            q=(s*(.547-j*.087),.997-j*.259,-.176-j*.035)
            c=(s*.056,.84-j*.216,-.509+j*.13)
            cords(b,[a,q,c],.094,'hide',3,10)
        # One continuous volume for each powerful hand and forearm.
        b.on('front'+side)
        a,e,w=[V(bones[tag+side][1]) for tag in ('Arm','Fore','Hand')]
        organic_limb(b,[a+V((-.17*s,.119,.052)),a,a.lerp(e,.31),a.lerp(e,.68),e,e.lerp(w,.25),e.lerp(w,.56),e.lerp(w,.83),w,w+V((0,-.045,-.137))],
            [.229,.386,.333,.301,.252,.291,.249,.177,.151,.117],
            [.246,.427,.373,.309,.263,.332,.256,.186,.155,.132],X,n=25)
        b.orb(a+V((-.085*s,.062,.016)),(.375,.391,.46),'hide',24,16)
        b.orb(a.lerp(e,.5)+V((.061*s,-.029,-.181)),(.218,.317,.194),'hide',20,13,spin(Z,.622*s))
        b.orb(e.lerp(w,.32)+V((.059*s,.063,.071)),(.257,.346,.228),'hide',20,12,spin(X,.71))
        for idx in [-1,0,1]:
            x=idx*.083
            cords(b,[e+V((x,.065,-.127)),e.lerp(w,.4)+V((x,.168,-.178)),w+V((x,.067,-.058))],.051,'hide',4,9)
        # Clusters of warts and ridges are anchored in the fused skin.
        for start,end,rad0,rad1 in [(a,e,.379,.267),(e,w,.321,.169)]:
            v=(end-start).normalized()
            u,q=perps(v,X)
            for _ in range(74):
                t=R.uniform(.061,.883)
                theta=R.uniform(-1.41,1.56)
                direction=(u*cos(theta)*s+q*sin(theta))
                p=start.lerp(end,t)+direction*(mix(rad0,rad1,t)*R.uniform(.94,.999))
                r=R.uniform(.018,.049)
                b.orb(p,(r,r*.87,r),'hide',8,6)
        for t in [.656,.719,.769,.821,.865]:
            pos=e.lerp(w,t)
            r=.246-(t-.65)*.317
            b.orb(pos,(r,.084,r*1.03),'hide',21,9,spin(X,.744+.083*sin(42*t)))
        b.on("Hand"+side)
        b.orb(w+V((0,-.052,-.08)),(.236,.164,.216),'hide',22,12,spin(X,-.12))
        orn.on("Hand"+side)
        for i in [-1,0,1]:
            pad=w+V((.154*i,-.048,-.211+.045*abs(i)))
            organic_limb(b,[w+V((.106*i,.014,-.068)),pad,pad+V((.019*i,-.027,-.105))],[.083,.079,.06],[.081,.089,.059],X,n=13)
            b.orb(pad,(.083,.088,.084),'hide',13,8)
            start=pad+V((.014*i,-.002,-.059))
            spike(orn,start,start+V((.041*i,.068,-.177)),start+V((.073*i,-.173,-.217-.027*(1-abs(i)))),.076,'bone',13,16)
            orn.torus(start,Z,.077,.011,'ridged',17,7)
            orn.torus(start-Z*.016+Y*.0063,Z,.072,.0051,'horn',18,6)
            orn.torus(start-Z*.031+Y*.0118,Z,.071,.0036,'horn',18,6)
            for loc in [.16,.34,.54]:
                center=w.lerp(pad,loc)+V((.053*i,-.016,-.05))
                b.torus(center,axis(pad-w),.102-.038*loc,.0147,"hide",15,6)
            cords(orn,[w+V((.085*i,.091,.021)),pad+V((0,.088,0)),start+V((0,.081,-.012))],.011)
        thumb=w+V((-.18*s,-.044,-.029))
        b.orb(thumb,(.091,.081,.11),'hide',16,10)
        spike(orn,thumb,thumb+V((-.144*s,-.014,-.031)),thumb+V((-.13*s,-.121,-.113)),.047,'horn',7)
        # Folded hind leg and splayed heel. The small feet contrast with the front claws.
        b.on('rear'+side)
        a,e,w=[V(bones[tag+side][1]) for tag in ('Thigh','Shin','Foot')]
        organic_limb(b,[a,a.lerp(e,.53),e,e.lerp(w,.46),e.lerp(w,.78),w],
            [.292,.275,.204,.176,.135,.109],[.317,.291,.21,.206,.139,.11],X,n=22)
        b.orb(a,(.286,.339,.366),'hide',19,14,spin(X,.66))
        b.orb(a.lerp(e,.55)+X*(s*.095),(.21,.291,.244),'hide',19,12,spin(X,.811))
        b.on("Foot"+side)
        b.orb(w+V((0,-.054,-.113)),(.163,.125,.211),'hide',19,12)
        orn.on("Foot"+side)
        for j in [-1,0,1]:
            p=w+V((j*.098,-.091,-.241+.05*abs(j)))
            b.orb(p,(.056,.077,.123),'hide',10,7)
            spike(orn,p-Z*.069,p-Z*.15,p+V((.032*j,-.076,-.182)),.036,'horn',6,7)
    # River-bed concretions and raised scutes across the hump.
    b.on("Spine")
    orn.on("Spine")
    for i in range(164):
        a=R.uniform(-1.32,1.32)
        z=R.uniform(-.51,.39)
        radius=sqrt(max(.0,1.-(z/.668)**2))
        normal=axis(V((sin(a)*radius,cos(a)*radius,z/.668)))
        p=V((.644*normal.x,1.655+.662*normal.y,-.001+.668*normal.z))
        q=R.uniform(.012,.049)
        b.orb(p,(q*1.04,q,q*1.12),'hide',9,6)
        if i%4==0:
            orn.torus(p+normal*q*.76,normal,q*.62,.108*q,'wart',10,5)
            orn.orb(p+normal*q*.796,(q*.53,q*.51,q*.53),'resin',8,6)
    for i in range(9):
        z=.12+i*.092
        y=2.334-1.026*pow(z,1.664)
        b.orb((.013*sin(i*1.81),y,z),(.118,.087,.15),'hide',15,9,spin(X,.781))

def bell_head(body,orn,bones,weights):
    b=body.on('neck')
    organic_limb(b,[(0,1.447,-.236),(0,1.476,-.529),(0,1.53,-.738),(0,1.539,-.849)],[.449,.516,.381,.36],[.489,.481,.376,.29],X,n=23)
    b.on('Head')
    b.orb((0,1.57,-.781),(.411,.386,.421),'hide',28,18)
    b.orb((0,1.564,-1.043),(.319,.209,.277),'hide',28,17,spin(X,-.09))
    b.orb((0,1.516,-1.193),(.287,.098,.173),'hide',23,15)
    orn.on("Head")
    for s in [-1,1]:
        b.orb((s*.311,1.506,-.909),(.121,.174,.241),'hide',20,13,spin(Y,.38*s))
        # Long sloping forehead. Both eyelids sit inside the slope of the skull.
        organic_limb(b,[(s*.128,1.637,-1.226),(s*.171,1.686,-1.166),(s*.198,1.746,-1.046),(s*.194,1.784,-.879),(s*.128,1.807,-.739)],
            [.074,.103,.119,.149,.174],[.046,.071,.089,.111,.169],X,n=22)
        b.orb((s*.182,1.598,-1.164),(.121,.079,.119),'hide',21,12,spin(Z,s*.143))
        for j in range(4):
            q=V((.046*j*s,1.603+.018*j,-1.266+.017*j))
            cords(b,[q,q+V((.018*s,.117-.009*j,.088)),V((s*(.026+.036*j),1.869-.021*j,-.891))],.041-j*.0028,"hide",5,8)
        p=V((s*.184,1.634,-1.243))
        # Sunken, narrow eye. A web of ridges runs from the lids up into the skull.
        tilt=spin(Y,-.539*s)@spin(Z,.143*s)
        orn.orb(p,(.056,.026,.023),'pupil',18,12,tilt)
        orn.orb(p+V((.004*s,-.002,-.008)),(.029,.022,.024),'resin',17,12,tilt)
        orn.orb(p+V((.008*s,0,-.027)),(.011,.0097,.007),'eye',16,10,tilt)
        orn.orb(p+V((.012*s,.0,-.033)),(.0029,.0081,.0027),'pupil',10,7,tilt)
        orn.orb(p+V((.005*s,.006,-.035)),(.0026,.0026,.0026),'glint',9,6)
        cords(orn,[p+V((-.054*s,.001,-.017)),p+V((-.014*s,.014,-.029)),p+V((.011*s,.018,-.024)),p+V((.062*s,.019,.016)),p+V((.104*s,.036,.101))],.0116,"ridged")
        cords(orn,[p+V((-.067*s,.016,-.011)),p+V((-.007*s,.03,-.014)),p+V((.074*s,.039,.037)),p+V((.115*s,.065,.088))],.0145,"hide")
        cords(orn,[p+V((-.052*s,-.012,-.018)),p+V((.001*s,-.015,-.029)),p+V((.058*s,-.005,.014)),p+V((.094*s,.017,.066))],.007,"ridged")
        cords(orn,[p+V((-.045*s,-.016,-.016)),p+V((.012*s,-.021,-.016)),p+V((.089*s,-.004,.012))],.008,"hide")
        for j in range(5):
            u=j/4.
            pt=p+V(((.068-.079*u)*s,.007+u*.037,.035-.039*u))
            cords(b,[pt,pt+V((.046*s,.069*u,.093)),V((s*(.308-.087*u),1.684+.186*u,-.929))],.029+.011*u,'hide',3,8)
        for j in range(4):
            q=V((.051*s,1.544+j*.046,-1.338+.044*j))
            cords(b,[q,q+V((s*.029,.032,.011)),q+V((s*.043,.061,.036))],.022,'hide',3,8)
        noz=V((s*.071,1.562,-1.339))
        orn.orb(noz,(.021,.013,.012),"pupil",16,10,spin(Z,.56*s))
        orn.torus(noz-Z*.002,Z,.018,.0042,"ridged",18,6,oval=.61)
        for j in range(15):
            u=R.uniform(.15,1.42)
            br=R.uniform(.011,.035)
            q=V((s*.283*sin(u),1.504+R.uniform(-.01,.062),-.965-.361*cos(u)))
            b.orb(q,(br,br*.84,br*1.12),'hide',10,6)
        for j in range(9):
            pt=V((.249*s,1.485+j*.017,-1.134+.015*j))
            cords(b,[pt,pt+V((.064*s,-.022,.025)),pt+V((.121*s,-.051,.193))],.031,'hide',3,9)
        # The fleshy attachment also supports the pointed free edge of the whorl.
        organic_limb(b,[(s*.275,.886,-.751),(s*.356,1.084,-.761),(s*.446,1.331,-.644),(s*.462,1.552,-.574),(s*.429,1.761,-.499),(s*.364,1.915,-.523)],[.072,.125,.184,.161,.132,.066],[.09,.137,.188,.181,.159,.079],X,n=18)
        for i in range(6):
            pos=V((s*.201,1.674,-1.118))+V((s*R.uniform(-.11,.07),R.uniform(-.01,.06),R.uniform(.07,.18)))
            b.orb(pos,(.051,.046,.061),'hide',11,7)
    # A dark concave palate, separate raised gums and individually curved teeth.
    orn.orb((0,1.411,-1.025),(.335,.089,.325),"maw",28,13)
    orn.orb((0,1.379,-.926),(.276,.153,.151),"maw",23,14)
    def row(a,lower=False):
        f=abs(sin(a))
        return V((.315*sin(a),1.444-.037*f+.004*sin(14*a)-(.041 if lower else .0),-.928-.431*cos(a)+(.022 if lower else .0)+.004*sin(11*a)))
    for lower in [False,True]:
        orn.on("Jaw" if lower else "Head")
        path=[row(mix(-1.64,1.64,i/52),lower) for i in range(53)]
        sgn=1. if lower else -1.
        orn.sweep([(p,.021+.004*cos(j*2.844),.019+.0045*sin(j*3.43)) for j,p in enumerate(path)],"lip" if lower else "ridged",10)
        orn.path([p+V((.036*p.x,.013*sgn,-.011)) for p in path],.013,"gums",9)
        for i in range(3):
            off=V((0.,-sgn*(.019+i*.018),-.006+i*.005))
            orn.sweep([(p+off+V((.058*p.x,.0037*sin(j*1.52+i*.624),-.004*cos(i+j*.832))),.015+.0034*sin(j+2*i)) for j,p in enumerate(path)],"ridged" if i==1 else "hide",8)
        count=30 if lower else 35
        for i in range(count):
            angle=mix(-1.511,1.541,(i+(.35 if lower else .0)+R.uniform(-.17,.16))/count)
            base=row(angle,lower)
            base+=V((.011*base.x,-.002*sgn,-.009*cos(angle)))
            h=R.uniform(.062,.127)*(.779 if lower else .901)
            if i%7==3:h*=1.53
            if i in (4,7,24,28):h*=1.266
            tip=base+V((-base.x*.082+R.uniform(-.015,.009),h*sgn,.033+R.uniform(-.022,.013)))
            spike(orn,base,base.lerp(tip,.5)-Z*.023,tip,.0076+h*.047,"fang",7,9)
            start=base+V((-.14*base.x,.012*sgn,.044))
            spike(orn,start,start.lerp(tip,.23),tip+V((-.077*base.x,-.31*h*sgn,.051)),.011,"horn",4,6)
            orn.orb(base+V((.006*base.x,-.011*sgn,.006)),(.016,.017,.017),"gums",9,6)
    # A thin mucosal fold spans the hinge of each jaw. The left and right
    # borders are ridged, while a web stretches between the two bones.
    for sign in (-1,1):
        orn.mat("gums")
        lining=[]
        for i in range(16):
            t=i/15.
            key='cheek%02d'%i
            weights[key]=lambda p,w=t:weight_pair('Head','Jaw',w)
            orn.on(key)
            line=[]
            for j in range(15):
                f=j/14
                angle=sign*(.738+1.228*f+.431*sin(pi*t)*(1.-f))
                pm=row(angle).lerp(row(angle,True),t)
                pm.x+=sign*(.019-.039*f+.011*cos(24.*f+2.18*t))
                pm.z+=.023*sin(pi*t)
                pm.y+=.038*(.5-t)
                line.append(orn.vert(pm,None,0.,.782-.27*f))
            lining.append(line)
        orn.connect(lining,False,sign<0)
    # Deep throat lining and the flexible mass behind the row of resonators.
    orn.on("Head")
    orn.orb((0,1.173,-.714),(.304,.283,.199),'maw',25,14)
    organic_limb(orn,[(0,.701,-.48),(0,.826,-.572),(0,.951,-.636),(0,1.133,-.719),(0,1.254,-.766)],
        [.125,.212,.274,.312,.306],[.104,.181,.227,.223,.201],X,"ridged",levels=3,n=27)
    # A stretchable throat inside the two rows of teeth. Each ring follows
    # a different fraction of jaw motion; nothing behind can shine through.
    strips=[]
    rings=28
    for i in range(rings+1):
        orn.mat("maw")
        j=i/rings
        key='throat_%02d'%i
        weights[key]=lambda p,w=j:weight_pair('Head','Jaw',w)
        orn.on(key)
        line=[]
        for k in range(57):
            a=pi*(k/56.-.5)
            u=sin(a)
            stretch=sin(pi*j)
            # Vertical membrane sits ahead of the fused neck in every pose.
            # Shallow concentric bands and the lateral folds follow its strain.
            rim=math.hypot(u*1.41,(j-.51)*2.22)
            band=cos(17.7*rim+.27*cos(7.*a))
            valley=.0074*band*stretch+.0033*cos(32.*a+.891*sin(j*6.))
            plane=-1.176+.179*u*u-.026*stretch+valley
            y=mix(1.462-.041*u*u,1.333+.009*u*u,j)
            p=V((.296*u,y,plane))
            line.append(orn.vert(p,None,0.,.39-.152*band+.061*cos(a*9.)))
        strips.append(line)
    orn.connect(strips,False)
    orn.on('Jaw')
    orn.orb((0,1.321,-1.056),(.324,.087,.304),'hide',28,15)
    orn.orb((0,1.357,-1.065),(.309,.054,.259),'maw',24,14)
    # Tongue with a central sulcus. The grooves are displaced from the same
    # surface as the tip, so they cannot float in the open maw.
    roots=curve([(0,1.393,-.86),(0,1.419,-.93),(0,1.417,-1.024),(.011,1.41,-1.106),(.003,1.398,-1.183),(-.009,1.413,-1.242),(-.019,1.423,-1.28)],5)
    tongues=[]
    for i,c in enumerate(roots):
        v=i/(len(roots)-1)
        w=.179-.072*v+.012*sin(13.*v)
        w*=1.-.91*smooth(.774,1.,v)
        thickness=.089-.061*v-.017*smooth(.881,1.,v)
        tongues.append((c,w,thickness))
    def groove(p,q,u,v,d,a,i,j):
        depth=max(.0,-sin(a))
        s=(p-q).x
        h=sin(i*.513+.381*cos(74.*s))
        y=.0043*sin(s*244.+.101*i)+.0023*sin(s*163.+.36*i)+.0041*h
        y-=.017*math.exp(-((s+.005*cos(i*.274))/.013)**2)
        return p+Y*(y*depth)
    orn.sweep(tongues,"tongue",49,X,shape=groove)
    from resonator import throat
    throat(orn,bones,weights)

def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if not args or 'bell' in args:
        reset()
        animal_rig(0)
    if not args or 'skimmer' in args:
        reset()
        animal_rig(1)


def skimmer_body(body,orn,bones,weights):
    # Main trunk. A lean flexible back narrows into a strong tail root.
    b=body.on('Spine')
    organic_limb(b,[(0,.661,-.579),(0,.642,-.445),(0,.626,-.282),(0,.653,-.114),(0,.709,.068),(0,.72,.24),(0,.707,.383),(0,.655,.556),(0,.623,.725)],
        [.167,.232,.269,.29,.281,.237,.202,.23,.166],
        [.154,.246,.297,.317,.302,.238,.186,.205,.157],X,n=29)
    b.orb((0,.533,-.077),(.256,.192,.384),'hide',23,12,spin(X,-.163))
    for s,side in [(-1,'L'),(1,'R')]:
        b.on("Spine")
        # Breathing creases and raised dorsal seams.
        for j in range(9):
            t=j/8.
            z=-.224+t*.557
            p=V((s*(.262-.071*t),.81-t*.011,z))
            q=V((s*(.296-.086*t+.022*sin(t*pi)),.622+t*.048,z+.051))
            r=V((s*.111,.337+.114*t,z+.028))
            v=V((s*(.229-.078*t),.419+.083*t,z+.039))
            cords(b,[p,q,v,r],.039+.003*sin(4.24*t),"hide",4,10)
            if j<7:
                t0=V((s*(.298-.075*t),.738+t*.018,z))
                t1=t0+V((.018*s,.044,.061))
                b.orb(t0,(.046,.028,.041),"hide",11,8)
                b.orb(t1,(.016,.016,.027),"hide",9,6)
        for j in range(5):
            u=j/4.
            c=V((s*(.293-.052*u),.759+.05*u,-.223))
            cords(b,[c+V((-.033*s,-.013,-.089)),c,c+V((-.051*s,.061,.291))],.031-.017*u,"hide",4,8)
        cords(b,[(s*.106,.905,-.136),(s*.117,.937,.074),(s*.112,.863,.309),(s*.1,.811,.555),(s*.086,.745,.67)],.033,'hide',3,10)
        # Tight gait. Raised rear heels are longer than the front palms.
        for front in [True,False]:
            tags=('Arm','Fore','Hand') if front else ('Thigh','Shin','Foot')
            a,e,w=[V(bones[tag+side][1]) for tag in tags]
            label=('front' if front else 'rear')+side
            b.on(label)
            rad=.145 if front else .172
            b.orb(a+V((-.034*s,.022,0)),(rad,rad*1.14,rad*1.19),'hide',20,13)
            pts=[a+V((-.09*s,.067,0)),a,a.lerp(e,.38),a.lerp(e,.76),e,e.lerp(w,.249),e.lerp(w,.57),e.lerp(w,.85),w]
            radii=[.131,.134,.112,.096,.073,.079,.053,.041,.045] if front else [.114,.151,.139,.111,.078,.077,.055,.049,.043]
            organic_limb(b,pts,radii,[k*1.075 for k in radii],X,levels=4,n=19)
            p=a.lerp(e,.49)
            b.orb(p+V((.042*s,.022,-.011)),(.082 if front else .112,.184,.073 if front else .119),'hide',16,10,spin(X,-.74 if front else .81))
            cords(b,[a+X*.082*s,p+X*.074*s,e+X*.06*s],.033,'hide',3,9)
            for i in [-1,1]:
                v=X*i*.029
                offs=V((0,.047,-.034 if front else .034))
                cords(b,[e+v+offs,e.lerp(w,.32)+v+offs,w+v*.78+offs*.49],.018,'hide',3,9)
            if not front:
                b.orb(e.lerp(w,.38)+V((.012*s,.021,0)),(.079,.111,.074),'hide',16,9,spin(X,-.91))
            # Four spreading digits, distinct cuticles and curved black river claws.
            b.on(tags[2]+side)
            orn.on(tags[2]+side)
            palm=w+V((.008*s,.058-w.y,-.072))
            b.orb(w,(.058,.064,.067),'hide',14,8)
            b.orb(palm,(.093,.052,.125),'hide',17,12,spin(X,-.115))
            organic_limb(b,[w+Y*.036,w,palm],[.042,.057,.063],[.049,.056,.049],X,levels=2,n=14)
            for j in range(4):
                t=(j-1.5)/1.5
                toe=palm+V((.123*t,-.014,-.127+.047*abs(t)))
                knuckle=toe+V((-.012*t,.019,.034))
                organic_limb(b,[palm+X*.065*t,knuckle,toe],[.033,.035,.025],[.031,.037,.026],X,levels=2,n=11)
                b.orb(toe,(.034,.033,.039),'hide',13,8)
                b.orb(knuckle,(.041,.039,.037),'hide',14,7)
                b.torus(toe-Z*.013,Z,.033,.0061,'hide',13,6)
                nail=toe+V((t*.025,-.04,-.104+.037*abs(t)))
                spike(orn,toe,knuckle+V((.022*t,.043,-.092)),nail,.023,'claw',9,11)
                cords(orn,[palm+Y*.049+X*.045*t,knuckle+Y*.029,toe+Y*.018],.0042,"ridged",3,6)
    # A scalloped, striated sail carried by four independent dorsal muscles.
    b.on('Spine')
    orn.on('Spine')
    colors["sail"]="ac4e24"
    def sail_curve(h):
        return spline([(0,.808,-.525),(0,.916,-.301),(0,.971,-.076),(0,.996,.154),(0,.849,.418),(0,.778,.626),(0,.674,.841)],h)
    ribs=[]
    count=17
    for i,peak in enumerate([.027,.049,.074,.113,.132,.178,.259,.313,.424,.448,.356,.309,.229,.184,.131,.071,.037,.019]):
        t=i/count
        p=sail_curve(t)
        q=p+V((.018*sin(t*9.),peak,.045+peak*.827))
        via=p+V((.021*sin(t*5.),peak*1.022,.03+peak*.281))
        if i in (8,9,10,12,14):
            via.y-=.063
            q.y-=.034 if i in (8,10) else .0
        if i in (7,11,13,15):
            via.y+=.023
            q.z+=.041
        ribs.append((p,via,q))
        b.orb(p-Y*.027,(.056,.058,.094),'hide',15,8)
    anchors=[2,6,9,13]
    for k,j in enumerate(anchors):
        bones["Fan"+str(k)]=("Spine",ribs[j][0])
    def attach(t,p):
        idx=clamp(int(sum(1 for i in anchors if t>i))-1,0,2)
        r=smooth(anchors[idx],anchors[idx+1],t)
        height=smooth(-.038,.171,p.y-sail_curve(t/count).y)
        return [("Spine",1.-height),("Fan"+str(idx),height*(1.-r)),("Fan"+str(idx+1),height*r)]
    for i,(p,via,q) in enumerate(ribs):
        label='Rib%02d'%i
        weights[label]=lambda v,t=i:attach(t,v)
        orn.on(label)
        spike(orn,p-Y*.025,via,q,.0138+min(i/count,1.-i/count)*.009,'spine',12,10)
        if i in range(3,14):
            for s in (-1,1):
                cords(orn,[arc(p,via,q,t)+X*s*(.012-.012*t) for t in [.0,.339,.669,.948]],.0048,"wart",4,6)
    for idx,(left,right) in enumerate(zip(ribs,ribs[1:])):
        strips=[]
        orn.mat("sail")
        for i in range(15):
            row=[]
            h=i/14
            for j in range(12):
                t=j/11
                label='sheet%03d_%02d'%(idx,j)
                weights[label]=lambda v,t=idx+t:attach(t,v)
                orn.on(label)
                cut=(.031 if idx in [4,5,6,7,9,10,13,15] else .142)
                scallop=sin(pi*t)**.687*(cut+.017*sin(22*t+idx*1.284))
                if idx in (8,13,15):
                    scallop+=.074*math.exp(-((t-.62)/.053)**2)
                f=h*(.995-scallop)
                p=arc(*left,f).lerp(arc(*right,f),t)
                p.x+=(.016*sin(idx*.88+h*2.)+.0039*sin(t*35.+h))*sin(pi*t)
                p.y-=.027*(1.-h)
                p.y+=.0023*sin(47.*t+.483*idx)*h
                p.z+=.004*sin(11.*t+.413*idx)*h
                row.append(orn.vert(p,None,h,.594+.358*f+.075*cos(t*pi*4),t))
            strips.append(row)
        orn.connect(strips,False)
        if idx in [3,5,6,7,8,9,10,12,14,15]:
            orn.on('sheet%03d_%02d'%(idx,6))
            cords(orn,[arc(*left,h).lerp(arc(*right,h),.534) for h in [.0,.27,.54,.79]],.0042,"spine",4,6)


    # Seven steerable tail joints. Skin and rudder share the same interpolation.
    def tail_point(t):
        return V((0,.633-.079*t-.159*t*t+.029*sin(pi*t*3.),.648+1.18*t))
    links=7
    for i in range(links):
        bones['Tail'+str(i)]=('Spine' if i==0 else 'Tail'+str(i-1),tail_point(i/links))
    def tail_bind(p):
        t=(p.z-.648)*links/1.18-.385
        j=max(-1,min(links-2,math.floor(t)))
        return weight_pair('Spine' if j<0 else 'Tail'+str(j),'Tail'+str(j+1),clamp(t-j,.0,1.))
    weights['tail']=tail_bind
    b.on('tail')
    orn.on('tail')
    xr=[.162,.126,.09,.069,.058,.044,.035,.03,.021,.014,.0038]
    organic_limb(b,[tail_point(i/10) for i in range(11)],xr,[r*1.04 for r in xr],X,n=20)
    # Finish the very tip with an explicit sweep below the remesh threshold.
    orn.sweep([(tail_point(f/20),.005+.031*(20.-f)/6.) for f in range(14,21)],'ridged',9)
    for i in range(6):
        t=.089+i*.051
        p=tail_point(t)+Y*(.146-.249*t)
        spike(orn,p-Y*.025,p+V((0,.079-.141*t,.032)),p+V((0,.063-.101*t,.119)),.0183,'spine',6,7)
    strips=[]
    for i in range(16):
        t=i/15;p=tail_point(.49+t*.51)
        q=p+V((.022*sin(t*4.8),-.163*sin(pi*t)**.738,.124*sin(pi*t)**.74))
        orn.mat("sail")
        strips.append([orn.vert(p.lerp(q,j/6),None,j/6.,.63+.32*j/6,(i%3)/3.) for j in range(7)])
        if i%2==1 and i<15:
            spike(orn,p,p.lerp(q,.5)-Z*.014,q,.006,"spine",4,6)
    orn.mat("sail")
    orn.connect(strips,False)


def skimmer_head(body,orn,bones,weights):
    # Rest axes point down the length of the head. Eye rims, the nostril fold
    # and both lips share this taper from the jaw hinge to the nasal pad.
    b=body.on('neck')
    organic_limb(b,[(0,.649,-.285),(0,.634,-.517),(0,.623,-.694),(0,.661,-.827)],[.248,.221,.209,.173],[.238,.197,.189,.169],X,n=29)
    b.on("Head")
    orn.on("Head")
    b.orb((0,.689,-.74),(.229,.177,.289),'hide',24,15,spin(X,-.163))
    b.orb((0,.739,-.824),(.193,.123,.303),'hide',24,16,spin(X,-.249))
    upper=[(-.751,.684,.201,.158),(-.851,.701,.197,.135),(-.933,.699,.179,.121),(-1.026,.689,.162,.108),(-1.087,.679,.152,.093),(-1.163,.665,.134,.078),(-1.221,.659,.124,.065),(-1.268,.658,.115,.067),(-1.312,.659,.095,.058),(-1.34,.653,.062,.047),(-1.351,.647,.028,.026)]
    organic_limb(b,[(0,y,z) for z,y,w,h in upper],[w for z,y,w,h in upper],[h for z,y,w,h in upper],X,levels=5,n=28)
    for s,side in [(-1.,'L'),(1.,'R')]:
        b.orb((s*.134,.651,-.808),(.101,.107,.194),'hide',18,12,spin(Y,.206*s))
        # The cheek slopes up into a pronounced crest just over the eye.
        dome=V((s*.152,.731,-1.027))
        q0=V((s*.128,.72,-1.142))
        q1=V((s*.161,.781,-1.023))
        q2=V((s*.187,.804,-.894))
        q3=V((s*.162,.796,-.732))
        organic_limb(b,[q0,q1,q2,q3],[.022,.045,.059,.069],[.026,.046,.048,.057],X,n=19)
        p0=V((s*.111,.731,-1.101))
        for j in range(5):
            f=j/4.
            shift=V((-s*.027*j,.006*j,-.021*f))
            cords(b,[p0+shift,q1+shift+V((.018*s,.008,.0)),q3+shift+V((-.016*s,.023+.011*f,-.026))],.02-.004*f,'hide',5,9)
        notch=V((s*.162,.701,-1.037))
        cords(b,[(s*.119,.654,-1.177),notch,(s*.192,.681,-.909),(s*.203,.654,-.816)],.029,"hide",5,9)
        # Recessed gold iris and vertical pupil. A curved triangular canthus
        # hides the back of the globe from above and from the side.
        f=axis((s*.769,.071,-.64))
        rot=spin(Y,-.876*s)
        eye=dome+f*.004
        orn.orb(eye,(.046,.044,.036),'pupil',21,15,rot)
        orb=eye+f*.011
        orn.orb(orb,(.039,.037,.035),'resin',23,14,rot)
        orn.orb(orb+f*.019,(.0255,.0267,.019),'eye',21,14,rot)
        orn.orb(orb+f*.036,(.0044,.018,.0041),'pupil',13,9,rot)
        orn.orb(orb+f*.034+V((.001*s,.011,-.003)),(.0042,.0042,.004),'glint',11,8)
        line=[eye+V((-.027*s,-.013,-.064)),eye+V((.008*s,.036,-.018)),eye+V((.042*s,.039,.037)),eye+V((.058*s,.036,.101)),eye+V((.061*s,.034,.177))]
        cords(orn,line,.0132,"ridged",5,8)
        cords(orn,[eye+V((-.035*s,-.012,-.066)),eye+V((.021*s,-.033,-.027)),eye+V((.053*s,-.032,.036)),eye+V((.062*s,-.017,.096))],.012,"hide",5,9)
        cords(b,[eye+V((-.034*s,-.018,-.054)),eye+V((.014*s,-.049,-.017)),eye+V((.062*s,-.044,.063)),eye+V((.061*s,-.037,.213))],.023,"hide",5,10)
        # Nostrils in skin-lined pits. The long groove down each side
        # of the rostrum bends over a few asymmetrical little scales.
        noz=V((s*.072,.688,-1.314))
        n=axis((s*.53,.413,-.77))
        tilt=spin(Y,-.57*s)@spin(X,.367)
        b.orb(noz-n*.026,(.045,.043,.058),'hide',17,12,tilt)
        b.torus(noz+n*.001,n,.028,.0125,"hide",22,10,oval=.809)
        orn.orb(noz-n*.004,(.021,.016,.009),"pupil",15,9,tilt)
        orn.torus(noz+n*.002,n,.0208,.0037,"lip",19,7,oval=.783)
        cords(b,[noz+V((.016*s,-.012,.013)),(s*.109,.697,-1.205),(s*.13,.712,-1.131),(s*.14,.735,-1.053)],.017,"hide",4,9)
        for j in range(19):
            u=(j+R.uniform(-.27,.27))/19
            x=.093+.062*u
            pos=V((s*x,.651+R.uniform(-.024,.029),-1.304+.232*u))
            scale=R.uniform(.005,.014)
            b.orb(pos,(scale,scale,scale),'hide',9,6)
        for i in range(6):
            cords(b,[(s*.185,.787-i*.047,-.836),(s*(.215+.012*sin(i*.743)),.7-i*.044,-.73),(s*.194,.621-i*.028,-.526)],.027,"hide",4,8)
        swift_gills(orn,bones,weights,s,side)
        orn.on("Head")
    swift_jaws(orn,weights)


def swift_gills(orn,bones,weights,s,side):
    base="Gill"+side
    tip_bone="Tuft"+side
    bones[base]=("Head",V((s*.201,.652,-.698)))
    bones[tip_bone]=(base,V((s*.335,.669,-.56)))
    for i in range(4):
        orn.on("Head")
        reach=sin(pi*i/3.)
        root=V((s*(.202+.014*reach),.568+i*.049,-.773+.011*i))
        out=V((s*(.119+.074*reach),.108*i-.124,.203+.086*reach))
        tip=root+out
        elbow=root+out*.6+V((.047*s,-.053-.009*i,.0))
        start=arc(root,elbow,tip,.176)
        depth=V((s*.057,.002,.065))
        organic_limb(orn,[root-depth,root,start],[.021,.028,.012],[.023,.024,.014],Y,"ridged",levels=3,n=11)
        # Interpolate along the quill rather than bending all four orange
        # plumes as a single flat fan. The outward portion trails the head.
        key=base+"_stem_"+str(i)
        def weights_stem(p,root=root,out=out):
            q=(p-root).dot(out)/out.length_squared
            a=smooth(-.04,.21,q)
            b=smooth(.249,.779,q)
            return [("Head",1.-a),(base,a*(1.-b)),(tip_bone,a*b)]
        weights[key]=weights_stem
        orn.on(key)
        stem=[(arc(root,elbow,tip,j/19),mix(.013,.0017,(j/19)**.893)) for j in range(20)]
        orn.sweep(stem,"spine",9)
        orn.sweep([(p+X*s*d*.376,d*.573) for p,d in stem],"frill",8)
        for j in range(23):
            u=.093+j*.039
            origin=arc(root,elbow,tip,u)
            tangent=axis(arc(root,elbow,tip,u+.041)-origin)
            side_axis=axis(tangent.cross(X))
            radius=(.041+.01*reach)*sin(pi*u)**.73
            for sign in (-1.,1.):
                scale=radius*R.uniform(.84,1.08)
                via=origin+(side_axis*sign*.556+tangent*.211+X*s*.144)*scale
                end=origin+(side_axis*sign+tangent*R.uniform(.56,1.156)-X*s*.176)*scale
                spike(orn,origin,via,end,.00493*R.uniform(.82,1.08),"frill",4,5)


def swift_jaws(orn,weights):
    # A shallow overbite with raised tooth sockets. The outside of the
    # lower jaw narrows to a thin point with a flexible web at either corner.
    def mouth_line(t,lower):
        u=abs(t)
        x=.124*sin(t*4.574) if u<.289 else math.copysign(.12+.079*(u-.289)/.711,t)
        w=.937 if lower else 1.
        y=.624+.046*u-.027*sin(pi*u*.94)+.0041*sin(t*18.7)+.0023*cos(t*28.)
        z=-1.349+.538*(u**1.61)+.0047*sin(t*16.8)
        return V((x*w,y-(.041 if lower else .0),z+(.013 if lower else .0)))
    orn.on("Head")
    orn.orb((0,.604,-.879),(.176,.092,.146),"maw",23,14)
    organic_limb(orn,[(0,.614,-.811),(0,.628,-.928),(0,.634,-1.052),(0,.613,-1.178),(0,.615,-1.289),(0,.627,-1.338)],
        [.167,.181,.154,.118,.089,.036],[.079,.087,.063,.036,.027,.018],X,"maw",levels=4,n=24)
    for lower in [False,True]:
        orn.on("Jaw" if lower else "Head")
        path=[mouth_line(-1+2*i/58,lower) for i in range(59)]
        sgn=1. if lower else -1.
        lip=[p+V((.037*p.x,-.012*sgn,-.002)) for p in path]
        orn.sweep([(p,.017+.0031*cos(j*2.844),.016+.0027*sin(j*3.43)) for j,p in enumerate(lip)],"hide",12)
        orn.sweep([(p+V((.043*p.x,-.019*sgn,.002)),.014+.002*sin(j*1.81)) for j,p in enumerate(lip)],"hide",9)
        orn.sweep([(p+V((.027*p.x,-.006*sgn,.004)),.0062+.0021*cos(j*2.17)) for j,p in enumerate(path)],"lip",8)
        orn.sweep([(p+V((-.073*p.x,.002*sgn,.011)),.011+.0023*sin(j*3.13)) for j,p in enumerate(path)],"gums",9)
        count=31 if lower else 32
        for i in range(count):
            t=-.933+1.866*(i+(.317 if lower else .0)+R.uniform(-.13,.13))/count
            base=mouth_line(t,lower)
            base+=V((-.059*base.x,-.0031*sgn,.011))
            length=R.uniform(.031,.059)*(.919 if lower else 1.)
            if i in (5,10,17,21,26):length*=1.477
            end=base+V((-base.x*.077+R.uniform(-.006,.006),sgn*length,.017+R.uniform(-.006,.008)))
            via=base.lerp(end,.48)+V((.043*base.x,.0,-.017))
            spike(orn,base,via,end,.0053+.071*length,"fang",6,8)
            orn.orb(base-Y*(.004*sgn),(.011,.013,.012),"gums",8,5)
    orn.on('Jaw')
    organic_limb(orn,[(0,.589,-.741),(0,.598,-.847),(0,.569,-1.048),(0,.546,-1.188),(0,.529,-1.269),(0,.544,-1.311),(0,.556,-1.343)],
        [.145,.193,.158,.121,.11,.088,.028],[.087,.078,.059,.046,.039,.037,.019],X,"hide",levels=5,n=28)
    organic_limb(orn,[(0,.614,-.812),(0,.622,-.923),(0,.601,-1.074),(0,.578,-1.189),(0,.567,-1.281),(0,.566,-1.324)],
        [.172,.167,.144,.115,.091,.032],[.038,.033,.026,.023,.02,.012],X,"maw",levels=4,n=26)
    organic_limb(orn,[(0,.621,-.831),(.009,.612,-.949),(.002,.609,-1.057),(.0,.587,-1.173),(-.007,.584,-1.23),(-.011,.576,-1.276)],
        [.104,.097,.083,.061,.046,.017],[.038,.059,.034,.027,.018,.009],X,"tongue",levels=4,n=19)
    for s in [-1,1]:
        orn.on('Jaw')
        for i in range(4):
            u=i/4
            p=V((.061*s,.517+u*.026,-1.286))
            cords(orn,[p,(.136*s,.538+u*.036,-1.097),(.187*s,.573+u*.061,-.856)],.0072,"hide",5,7)
        orn.mat("gums")
        lining=[]
        for i in range(14):
            fraction=i/13
            key='lip%02d'%i
            weights[key]=lambda p,w=fraction:weight_pair('Head','Jaw',w)
            orn.on(key)
            line=[]
            for j in range(13):
                f=j/12
                angle=s*(.631+.369*f+.091*sin(pi*fraction)*(1.-f))
                pm=mouth_line(angle,False).lerp(mouth_line(angle,True),fraction)
                pm.x+=s*(.007-.039*f+.004*cos(26.*f))
                pm.z+=.006*sin(pi*fraction)
                pm.y+=.073*(.5-fraction)
                line.append(orn.vert(pm,None,0.,.689-.219*f))
            lining.append(line)
        orn.connect(lining,False,s<0)
    # The pharynx stays dark through the entire range of the jaw.
    strips=[]
    orn.mat("maw")
    for i in range(18):
        t=i/17
        key='lining%02d'%i
        weights[key]=lambda p,w=t:weight_pair('Head','Jaw',w)
        orn.on(key)
        line=[]
        for j in range(23):
            a=pi*(j/22.-.5)
            v=V((.149*sin(a),mix(.692,.568,t),-.957+.087*cos(a)-.013*sin(pi*t)+.019*sin(6.51*a)))
            line.append(orn.vert(v,None,0.,.43+.263*cos(a*8.)**2))
        strips.append(line)
    orn.connect(strips,False)


def bake_cavities(parts,reach):
    """Short hemispherical occlusion. Stored in the green vertex channel in bind pose."""
    from mathutils.bvhtree import BVHTree
    pts,polys=[],[]
    for part in parts:
        n=len(pts)
        pts.extend(part.pts)
        polys.extend([tuple(i+n for i in p) for p in part.polys])
    tree=BVHTree.FromPolygons(pts,polys)
    rays=[]
    for j in range(46):
        t=j*2.39996323
        z=(j+.5)/23.-1.
        rays.append(V((cos(t)*sqrt(1.-z*z),sin(t)*sqrt(1.-z*z),z)))
    det=(reach*.0163)
    for part in parts:
        mesh=part.obj.data
        values=[]
        for v in mesh.vertices:
            n=v.normal
            origin=v.co+n*det
            dark=0.
            for d in rays:
                cos_theta=n.dot(d)
                if cos_theta<=.055:continue
                dist=tree.ray_cast(origin,d,reach)[3]
                if dist is not None: dark+=cos_theta*(1.-dist/reach)**1.17
            values.append(clamp(1.047-.075*dark,.263,1.))
        x=np.array(values,np.float32)
        edges=np.empty((len(mesh.edges),2),np.int32)
        mesh.edges.foreach_get('vertices',edges.ravel())
        a,b=np.concatenate((edges,edges[:,::-1])).T
        degree=np.maximum(np.bincount(a,minlength=len(x)),1)
        for j in range(2):
            x=.32*x+.68*np.bincount(a,weights=x[b],minlength=len(x))/degree
        col=mesh.color_attributes.active_color
        colors=np.empty((len(values),4),np.float32)
        col.data.foreach_get("color",colors.ravel())
        colors[:,1]*=np.clip(x,.28,1.)
        col.data.foreach_set("color",colors.ravel())
        mesh.update()
        print('AO',part.name,colors[:,1].mean(),time.time()-start_time)

if __name__=="__main__":main()
