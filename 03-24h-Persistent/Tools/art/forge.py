"""Small modelling utilities for the original Zaton props.
Coordinates in metres: x to the right, y up, -z down the line of sight.
Run inside Blender in background mode. No scene data or downloaded parts are used.
"""
from pathlib import Path
import math,sys,random
from math import sin,cos,pi,sqrt,tau
import bpy
from mathutils import Vector as V,Matrix,Quaternion
root=Path(__file__).resolve().parents[2]
src=root/'Source'/'art'
src.mkdir(exist_ok=True,parents=True)
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));O=V((0,0,0))
R=random.Random(38491)
def xyz(v):return (v[0],-v[2],v[1])
def axis(v):return V(v).normalized()
def spin(a,amount):return Matrix.Rotation(amount,3,a)
def perps(d,up=None):
    if up is not None:
        u=(V(up)-d*V(up).dot(d)).normalized()
    else:u=d.cross(Z if abs(d.z)<.92 else Y).normalized()
    return u,d.cross(u).normalized()
def clamp(x,a,b):return max(a,min(b,x))
def mix(a,b,x):return a+(b-a)*x
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.scene.render.engine='BLENDER_EEVEE'
    bpy.context.preferences.filepaths.save_version=0
def material(key):
    m=bpy.data.materials.get(key)
    if m is None:
        m=bpy.data.materials.new(key)
        color=colors.get(key,"565c5b")
        m.diffuse_color=tuple((int(color[i:i+2],16)/255.)**2.2 for i in [0,2,4])+(1.,)
        m.metallic=.6 if key in ['brass','iron','polish','bronze','blue','teal'] else .05
        m.roughness=.54
    return m
colors={'brass':'BD8440','iron':'272829','polish':'9A9992','blue':'344458','bronze':'8E5430','wood':'76432A','teal':'2F726D','black':'14151B','red':'963125','redcloth':'b23722','leather':'543525','sole':'2d1f1b','lightleather':'95603B','canvas':'45533B','seam':'8E7857','thread':'B39161','light':'FFD55E','glass':'2F4739','gauge':'D5BD94','orange':'E8862D','ash':'7A6E5B','enamel':'586f66','linen':'a49a80','darkwood':'45281C','rubber':'292828','strip':'2a3332','lamp':'ff7128'}
class Part:
    def __init__(self,name,origin=O,parent=None):
        self.name=name
        self.origin=V(origin)
        self.parent=parent
        self.pts=[]
        self.ns=[]
        self.polys=[]
        self.c=[]
        self.mats=[]
        self.cur=0
        self.ids=[]
        self.obj=None
    def mat(self,k):
        if k not in self.mats:self.mats.append(k)
        self.cur=self.mats.index(k)
    def vert(self,p,n=None,edge=0.,ao=1.,extra=.5):
        self.pts.append(xyz(V(p)-self.origin))
        self.ns.append(xyz(n.normalized()) if n is not None else (0.,0.,0.))
        self.c.extend([clamp(edge,0.,1.),clamp(ao,0.,1.),clamp(extra,0.,1.),1.])
        return len(self.pts)-1
    def face(self,*ids):
        self.polys.append(ids)
        self.ids.append(self.cur)
    def connect(self,rows,cyclic=True,reverse=False):
        for r,q in zip(rows,rows[1:]):
            for i in range(len(r)-(0 if cyclic else 1)):
                j=(i+1)%len(r)
                if reverse:self.face(r[i],q[i],q[j],r[j])
                else:self.face(r[i],r[j],q[j],q[i])
    def create(self):
        if not self.pts:return
        m=bpy.data.meshes.new(self.name+"_Shape")
        m.from_pydata(self.pts,[],self.polys)
        m.update()
        for k in self.mats: m.materials.append(material(k))
        m.polygons.foreach_set("material_index",self.ids)
        m.polygons.foreach_set("use_smooth",[True]*len(m.polygons))
        attr=m.color_attributes.new(name="Patina",type='FLOAT_COLOR',domain='POINT')
        attr.data.foreach_set("color",self.c)
        m.color_attributes.active_color_index=0
        m.color_attributes.render_color_index=0
        m.normals_split_custom_set_from_vertices(self.ns)
        m.update()
        obj=bpy.data.objects.new(self.name,m)
        bpy.context.collection.objects.link(obj)
        if self.parent is not None and self.parent.obj:
            obj.parent=self.parent.obj
            obj.location=xyz(self.origin-self.parent.origin)
        else:obj.location=xyz(self.origin)
        self.obj=obj
        return obj
    def box(self,center,size,k,b=.0,rot=None,ao=1.,edge=1.,steps=2):
        """Rounded box with analytic normals. Patina mask is largest on curved edges."""
        self.mat(k)
        half=V(size)*.5
        b=min(b,min(half)*.934)
        c=V(center)
        basis=rot if rot is not None else Matrix.Identity(3)
        def grid(h):
            if b<1e-6:return [-h,h]
            patch=[h-b+b*sin(.5*pi*j/steps) for j in range(steps+1)]
            return [-v for v in reversed(patch)]+patch
        for dim in range(3):
            i=(dim+1)%3;j=(dim+2)%3
            for sign in (-1,1):
                rows=[]
                for y in grid(half[j]):
                    row=[]
                    for x in grid(half[i]):
                        p=V((0.,0.,0.))
                        p[dim]=half[dim]*sign;p[i]=x;p[j]=y
                        if b<1e-6:
                            n=V((0.,0.,0.));n[dim]=sign
                            e=0.
                        else:
                            q=V([clamp(p[l],b-half[l],half[l]-b) for l in range(3)])
                            n=(p-q).normalized()
                            p=q+n*b
                            e=(1-max(abs(a) for a in n))*3.08*edge
                        row.append(self.vert(c+basis@p,basis@n,e,ao))
                    rows.append(row)
                self.connect(rows,False,sign<0)
    def tube(self,a,b,r,k,n=16,r2=None,bevel=.0,ao=1.,phase=0.,edge=.93,caps=True):
        self.mat(k)
        a,b=V(a),V(b);offset=b-a;d=offset.normalized();h=offset.length
        if h<.000001:return
        r2=r if r2 is None else r2
        u,v=perps(d)
        tr=[cos(phase+tau*i/n)*u+sin(phase+tau*i/n)*v for i in range(n)]
        bevel=min(r*.7,r2*.7,bevel,h*.39)
        if bevel>.000001:
            profile=[(0,r-bevel,-.93,edge*.38),(.26*bevel,r-.28*bevel,-.71,edge),(bevel,r,0.,.04),(h-bevel,r2,0.,.04),(h-.26*bevel,r2-.28*bevel,.71,edge),(h,r2-bevel,.93,edge*.38)]
        else:
            profile=[(0,r,0.,0.),(h,r2,0.,0.)]
        rows=[]
        for t,radius,dy,w in profile:
            ring=[]
            for l,wave in enumerate(tr):
                normal=wave*sqrt(max(.0,1-dy*dy))+d*(dy+(r-r2)/h)
                ring.append(self.vert(a+d*t+wave*radius,normal,w,ao))
            rows.append(ring)
        self.connect(rows)
        if caps:
            for p,rad,normal,reverse in [(a,profile[0][1],-d,True),(b,profile[-1][1],d,False)]:
                ring=[self.vert(p+j*rad,normal,0.,ao) for j in tr]
                if reverse:ring=ring[::-1]
                self.face(*ring)
    def torus(self,p,d,r,g,k,n=28,sides=8,ao=1.,oval=1.,start=0.,end=tau):
        self.mat(k)
        d=axis(d);u,v=perps(d);p=V(p)
        rows=[]
        for i in range(n+1):
            t=mix(start,end,i/n)
            radial=cos(t)*u+sin(t)*v
            pt=p+(cos(t)*u+sin(t)*v*oval)*r
            row=[]
            for j in range(sides):
                a=tau*j/sides
                norm=cos(a)*radial+sin(a)*d
                row.append(self.vert(pt+g*norm,norm,.16*max(.0,cos(a)),ao))
            rows.append(row)
        self.connect(rows,True,True)
    def orb(self,p,size,k,n=20,lats=12,rot=None,ao=1.,edge=0.):
        self.mat(k)
        p=V(p);r=V(size)
        basis=rot if rot is not None else Matrix.Identity(3)
        rows=[]
        for i in range(lats+1):
            a=pi*(i/lats-.5)*.9994
            row=[]
            for j in range(n):
                b=j/n*tau
                v=V((cos(b)*cos(a),sin(a),sin(b)*cos(a)))
                row.append(self.vert(p+basis@(v*r),basis@V((v.x/r.x,v.y/r.y,v.z/r.z)),edge,ao))
            rows.append(row)
        self.connect(rows,True,True)
    def sweep(self,rows,k,n=16,up=None,caps=True,shape=None,brightness=None,closed=False):
        """Sweep elliptical sections (p,radius[,thickness]) along a curved centerline."""
        self.mat(k)
        lines=[]
        entries=[V(r[0]) for r in rows]
        last=up
        for i,data in enumerate(rows):
            p=entries[i];d=axis(entries[min(len(rows)-1,i+1)]-entries[max(0,i-1)])
            if closed and i in (0,len(rows)-1):d=axis(entries[1]-entries[-2])
            u,v=perps(d,last);last=u
            rx=data[1];ry=data[2] if len(data)>2 else rx
            vals=[]
            for j in range(n):
                a=tau*j/n
                pos=p+u*(cos(a)*rx)+v*(sin(a)*ry)
                if shape: pos=shape(pos,p,u,v,d,a,i,j)
                shade=brightness(a,i,j) if brightness else 1.0
                vals.append(self.vert(pos,None,0.,shade))
            lines.append(vals)
        self.connect(lines)
        if caps:
            for ring,rev in ((lines[0],True),(lines[-1],False)):
                ids=[self.vert(V((self.pts[j][0],self.pts[j][2],-self.pts[j][1]))+self.origin) for j in ring]
                if rev:ids.reverse()
                self.face(*ids)
    def path(self,points,r,k,n=8,up=None,caps=True):
        self.sweep([(V(p),r) for p in points],k,n,up,caps)
    def screw(self,center,normal,r=.004,k='polish',slot='black',cross=False,phase=None):
        p=V(center);d=axis(normal);u,v=perps(d)
        a=R.random()*pi if phase is None else phase
        self.tube(p-d*.14*r,p+d*r*.24,r*1.17,'black',n=12,bevel=.11*r)
        self.tube(p+d*.08*r,p+d*r*.59,r,k,n=12,bevel=.2*r)
        for i in range(1+int(cross)):
            line=cos(a+pi*.5*i)*u+sin(a+pi*.5*i)*v
            self.tube(p+d*.588*r-line*.78*r,p+d*.588*r+line*.78*r,r*.104,slot,n=5)
def export(name,parts,save=True):
    for p in parts:
        if p.obj is None:p.create()
    if save:
        bpy.ops.wm.save_as_mainfile(filepath=str(root/'Tools'/'art'/(name+'.blend')),compress=True)
    opts=dict(filepath=str(src/(name+'.glb')),export_format='GLB',export_yup=True,export_apply=True,export_materials='EXPORT',export_animations=False,export_all_vertex_colors=True,export_vertex_color='ACTIVE',export_cameras=False,export_lights=False,export_normals=True,export_tangents=False,export_attributes=False,export_extras=False)
    valid=bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    bpy.ops.export_scene.gltf(**{k:v for k,v in opts.items() if k in valid})
    print("ZATON ART",name,sum(len(p.pts) for p in parts),sum(len(f)-2 for p in parts for f in p.polys),"triangles")
