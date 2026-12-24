"""On the bank near Zaton. A family of migrating common cranes.
Modelled in metres from the flight and takeoff studies in Concepts/24.
X spans the wings, Y up. Rest pose: forward flight along -Z. A single
material for the whole animal, including the individual remiges.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from fauna import Organic, skeleton, bind, smooth, weight_pair, spline
from forge import *
import numpy as np
from functools import lru_cache

R=random.Random(310947)
M="pennant"
colors[M]="aba192"
LEFT_RIGHT=((-1,"L"),(1,"R"))
COAT="978f87"
SLATE="7b7676"
CREAM="e3dcd1"
CARBON="302930"
WALNUT="51443f"
CROWN="bf2721"
BILL="907755"
IRIS="ca873d"
DARK="180f0c"
LIMB="413534"
FLASH="f3dda4"

@lru_cache(maxsize=256)
def linear(k):
    return V([(int(k[j:j+2],16)/255.)**2.2 for j in (0,2,4)])

def tint(c):
    return linear(c) if isinstance(c,str) else V(c)
def blend(c1,c2,t):
    return tint(c1).lerp(tint(c2),clamp(t,.0,1.))

BONES={}
FIELDS={}
def joint(key,parent,p):
    BONES[key]=(parent,V(p))
    return V(p)
CENTRE=joint("Keel",None,(0.,0.,0.))
TAIL=joint("Tail","Keel",(0.,.016,.158))
NECK=joint("Cervical","Keel",(0.,.018,-.133))
LONG=joint("Column","Cervical",(0.,.018,-.313))
NUCHAL=joint("Nape","Column",(0.,.027,-.47))
HEAD=joint("Skull","Nape",(0.,.047,-.587))
MANDIBLE=joint("Gape","Skull",(0.,.034,-.628))
for s,suffix in LEFT_RIGHT:
    joint("Humerus"+suffix,"Keel",(s*.068,.027,-.106))
    joint("Ulna"+suffix,"Humerus"+suffix,(s*.309,.068,-.011))
    joint("Carpus"+suffix,"Ulna"+suffix,(s*.574,.047,-.144))
    joint("Manus"+suffix,"Carpus"+suffix,(s*.694,.026,-.143))
    joint("Hip"+suffix,"Keel",(s*.036,-.018,.081))
    joint("Knee"+suffix,"Hip"+suffix,(s*.032,-.057,.195))
    joint("Hock"+suffix,"Knee"+suffix,(s*.021,-.088,.414))
    joint("Toes"+suffix,"Hock"+suffix,(s*.023,-.113,.657))

def origin(key):
    return BONES[key][1]

class Plumage(Organic):
    def __init__(self):
        super().__init__("Palustris")
        self.coords=[]
        self.flags=[]
        self.ink=linear(COAT)
        self.region=.0
        self.mat(M)
    def paint(self,k,zone=.0):
        self.ink=tint(k)
        self.region=zone
        return self
    def vert(self,p,n=None,edge=.0,ao=1.,extra=.5,*,uv=None,ink=None,part=None):
        k=super().vert(p,n,edge,ao,extra)
        c=self.ink if ink is None else tint(ink)
        self.c[-4:]=[clamp(a*ao,.0,1.) for a in c]+[1.]
        self.coords.append(uv if uv else (.0,.0))
        self.flags.append((self.region if part is None else part,1. if uv else .0))
        return k
    def create(self):
        ob=super().create()
        me=ob.data
        loops=np.empty(len(me.loops),dtype=np.int32)
        me.loops.foreach_get("vertex_index",loops)
        for layer,data in [("Vanes",self.coords),("Details",self.flags)]:
            channel=me.uv_layers.new(name=layer)
            table=np.asarray(data,dtype=np.float32)
            table[:,1]=1.-table[:,1]
            channel.data.foreach_set("uv",table[loops].ravel())
        me.update()
        return ob

def series(b,path,count,span,color,up=X,part=.0):
    # A sequence of true cross sections in a parallel-transport frame.
    rows=[]
    for i in range(count):
        u=i/(count-1)
        p,w,h=path(u)
        forward=axis(path(min(1.,u+.007))[0]-path(max(.0,u-.007))[0])
        a,v=perps(forward,up)
        up=a
        ring=[]
        for j in range(span):
            t=tau*j/span
            c=color(u,t)
            pos=p+a*(cos(t)*w)+v*(sin(t)*h)
            ring.append(b.vert(pos,ink=c,part=part))
        rows.append(ring)
    b.connect(rows)
    b.face(*rows[0][::-1])
    b.face(*rows[-1])

def feather(b,base,tip,n,span,shade,second=None,bow=O,rake=.0,quill=.0,
        segs=10,detail=True,region=.0,rolled=1.,asymmetry=.0):
    # Each web has two unequal halves, a convex rachis and a sharp end.
    # Camber is modelled on both long primaries and the smaller coverts.
    n=axis(n)
    v=tip-base
    normal=axis(n-v*n.dot(v)/v.length_squared)
    tangent=axis(normal.cross(v))
    secondary=shade if second is None else second
    rows=[]
    for i in range(segs+1):
        u=i/segs
        sine=max(.0,sin(pi*u))
        p=base+u*v+bow*sine
        r=span*(.161+.857*pow(sine,.413))*pow(max(.0003,1.-u**6),.351)
        r*=1.+.21*u-.117*smooth(.0,.287,u)
        t=spin(axis(v),u*rake)@tangent if rake else tangent
        tilt=axis(v.cross(t))
        row=[]
        for q in ((-1.,-.38,.0,.38,1.) if detail else (-1.,.0,1.)):
            delta=r*q*(1.+q*asymmetry)
            lifted=-r*q*q*.217*rolled
            a=p+t*delta+tilt*lifted
            # A lighter edge where the vane thins out.
            lit=(.521+.587*smooth(.053,.619,u)+.219*q*q+.097*(1.-abs(q)))*(.941+.066*rolled)
            c=blend(shade,secondary,smooth(.0,.87,u))
            row.append(b.vert(a,ink=c,ao=lit,uv=(q*.5+.5,u),part=region))
        rows.append(row)
    b.connect(rows,False,True)
    if quill:
        b.paint(blend(shade,CREAM,.16))
        shaft=[]
        for j in range(7):
            u=.967*j/6.
            shaft.append((base+v*u+bow*sin(pi*u)+normal*.00029,quill*(1.-.779*u)))
        b.sweep(shaft,M,4,normal)

def neck_field(p):
    z=-p.z
    if z<.24:return weight_pair("Keel","Cervical",smooth(.114,.162,z))
    if z<.4:return weight_pair("Cervical","Column",smooth(.264,.359,z))
    if z<.54:return weight_pair("Column","Nape",smooth(.431,.51,z))
    return weight_pair("Nape","Skull",smooth(.55,.614,z))
FIELDS["neck"]=neck_field

def trunk(b):
    def sections(u):
        profile=[(.0,.211,.024,.021),(.009,.167,.063,.071),(.0,.063,.093,.092),
                 (.0,-.038,.106,.113),(.006,-.119,.089,.092),(.013,-.179,.053,.051),
                 (.022,-.221,.023,.024)]
        y,z,w,h=spline([p[:2]+(p[2],) for p in profile],u).to_tuple()+(spline([(p[3],.0,.0) for p in profile],u).x,)
        return V((0.,y,z)),w,h
    def pigment(u,a):
        c=blend(SLATE,COAT,.48+.337*sin(a))
        return c*(.94+.137*sin(6.*a+u*2.)+.07*sin(8.*u))
    b.on("Keel")
    series(b,sections,26,24,pigment)
    # Individual contour feathers sweep back from the shoulders around the keel.
    for i in range(6):
        for j in range(21):
            t=tau*(j+.53*(i%2)+R.uniform(-.26,.26))/21.
            n=V((cos(t),-sin(t),.0))
            u=.819-.101*i+R.uniform(-.017,.017)
            def point(f):
                p,w,h=sections(f)
                return p+V((w*cos(t),-h*sin(t),.0))
            a=point(u)-n*.011
            z=point(u-.231)+n*.008
            v=blend(COAT,SLATE,.317+.411*cos(t+u))
            feather(b,a,z,n,.0221,v,v*R.uniform(.833,1.103),n*.0128,segs=4,detail=False)
    b.on("Tail")
    for j in range(-7,8):
        t=j/7.
        a=V((.042*t,.026-.017*t*t,.119))
        z=V((.098*t,-.029-.024*t*t,.372-.061*t*t+R.uniform(-.009,.013)))
        v=blend(CARBON,WALNUT,R.random()*.58)
        feather(b,a,z,Y,.0217,v,CARBON,Y*(.036-.018*t*t),t*.227,segs=8)
    for j in range(23):
        t=R.uniform(-1.,1.)
        p=V((t*.051,.019+.031*sin(j*1.1),.124))
        q=V((t*.103,-.041-.039*cos(5.1*j),.298+.048*R.random()))
        v=blend(SLATE,CARBON,R.random())
        feather(b,p,q,Y,.0169,v,CARBON,Y*.0487,.116*t,segs=6,detail=False)
    b.on("neck")
    pts=[(.0,.0,-.11),(.0,.019,-.171),(.0,.024,-.219),(.0,.019,-.283),(.0,.017,-.346),
         (.0,.023,-.396),(.0,.031,-.451),(.0,.043,-.515),(.0,.053,-.58),(.0,.051,-.63)]
    def shape(u):
        w=.0199+.039*(1.-smooth(.0,.367,u))+.0036*smooth(.691,.971,u)
        return spline(pts,u),w,w*1.057
    def pattern(u,t):
        x=cos(t)
        y=-sin(t)
        w=smooth(.874,1.061,abs(x)+.489*y)*smooth(.496,.783,u)
        c=blend(COAT,CARBON,smooth(.241,.391+.021*cos(5.*t),u))
        return blend(c,CREAM,w)*(.935+.133*y)
    series(b,shape,34,26,pattern,part=.47)
    for i in range(10):
        for j in range(12):
            u=.871-.064*i
            t=tau*(j+.5*(i%2)+R.uniform(-.116,.114))/12.
            a,r,h=shape(u)
            n=V((cos(t),-sin(t),.0))
            base=a+n*(r-.004)
            z,r2,h2=shape(u-.109)
            tip=z+n*(r2+.0014+R.uniform(-.0008,.0008))
            ink=pattern(u,t)*R.uniform(.794,.961)
            feather(b,base,tip,n,.0087+.003*sin(u*4.11),ink,pattern(u-.062,t),n*.0043,
                    segs=4,detail=False,region=.47)
    b.on("Skull")
    profile=[(.054,-.553,.014,.017),(.054,-.582,.023,.026),(.057,-.61,.032,.034),
             (.057,-.634,.032,.033),(.054,-.652,.026,.027),(.048,-.668,.017,.017)]
    def headshape(u):
        p=spline([v[:3] for v in profile],u)
        h=spline([(v[3],.0,.0) for v in profile],u)
        return V((0.,p.x,p.y)),p.z,h.x
    def contrast(u,t):
        white=(1.-smooth(.381,.653,u))*smooth(.766,.958,abs(cos(t))+.106*sin(t))
        scarlet=smooth(.809,.944,-sin(t))*smooth(.167,.392,u)*(1.-smooth(.637,.73,u))
        return blend(blend(CARBON,CREAM,white),CROWN,scarlet)
    series(b,headshape,24,24,contrast,part=.56)
    b.paint(CROWN,.56)
    b.orb((0.,.086,-.614),(.017,.0054,.0198),M,14,7)
    for s,sd in LEFT_RIGHT:
        eye=V((s*.0299,.061,-.636))
        for d,r,col in [(.0,.0078,DARK),(.0024,.00647,IRIS),(.0046,.00467,DARK)]:
            b.paint(col,.894)
            b.orb(eye+X*d*s,(r*.56,r,r),M,12,8)
        b.paint(FLASH,.919)
        b.orb(eye+V((s*.0065,.0029,-.0017)),(.0008,.00137,.00133),M,7,5)
    for side in (-1,1):
        b.on("Skull" if side==1 else "Gape")
        def bill(u):
            p=V((.0,.044+side*(.0011+.005*(1.-u))-.006*u,-.646-.151*u))
            w=max(.00035,.014*(1.-u)+.002*pow(1.-u,.4))
            return p,w,.00067+.0093*(1.-u)**1.781
        series(b,bill,13,9,lambda u,t:blend(BILL,CREAM,.311*u)*(.81-.28*side*sin(t)),part=.71)
    b.on("Skull").paint(WALNUT,.771)
    for s,_ in LEFT_RIGHT:
        b.orb((.012*s,.053,-.679),(.0018,.0019,.011),M,7,5,spin(Y,.144*s))

def shanks(b,s,sd):
    names=["Hip"+sd,"Knee"+sd,"Hock"+sd,"Toes"+sd]
    hip,knee,hock,foot=[origin(k) for k in names]
    # The upper legs disappear under the grey flanks in level flight.
    b.on(names[0]).paint(SLATE)
    b.sweep([(hip,.048,.052),(hip.lerp(knee,.419),.038,.036),(knee,.021,.022)],M,13,X)
    b.on(names[1]).paint("6f665e")
    b.sweep([(knee,.022),(knee.lerp(hock,.264),.017),(knee.lerp(hock,.371),.011)],M,11,X)
    for i,(a,z) in enumerate([(knee,hock),(hock,foot)]):
        b.on(names[i+1]).paint(LIMB)
        start=.21 if i==0 else .0
        b.sweep([(a.lerp(z,mix(start,1.,u)),(.0081+.0017*cos(pi*u*1.76)-.0018*i))
            for u in [.0,.13,.411,.684,.924,1.]],M,9,X)
        b.orb(z,(.0098,.0113,.0124),M,10,7)
        b.torus(z,axis(z-a),.0094,.00164,M,9,4)
        b.paint(WALNUT)
        for j in range(3):
            p=a.lerp(z,.833+.038*j)
            b.torus(p,axis(z-a),.0076-.0013*i,.00079,M,8,4)
    for f in range(-1,3):
        q=foot+V((.011*f,-.009+.009*f,.093-.021*abs(f)))
        if f==2:q=foot+V((.018*s,.008,.037))
        half=q.lerp(foot,.452)-Y*.005
        b.on(names[3]).paint(LIMB)
        b.sweep([(foot,.0054),(half,.0042),(q,.0031)],M,7,X)
        b.paint(DARK)
        b.sweep([(q,.0031),(q+Z*.009,.0023),(q+Y*.0027+Z*.013,.00032)],M,6,X)

def wing_field(p,sd):
    u=abs(p.x)
    if u<.173:return weight_pair("Keel","Humerus"+sd,smooth(.043,.124,u))
    if u<.436:return weight_pair("Humerus"+sd,"Ulna"+sd,smooth(.223,.387,u))
    if u<.643:return weight_pair("Ulna"+sd,"Carpus"+sd,smooth(.519,.618,u))
    return weight_pair("Carpus"+sd,"Manus"+sd,smooth(.658,.73,u))

def mainplane(b,s,sd):
    shoulder,elbow,wrist,metacarpus=[origin(k+sd) for k in ["Humerus","Ulna","Carpus","Manus"]]
    FIELDS["leading"+sd]=lambda p:wing_field(p,sd)
    b.on("leading"+sd)
    # Thick leading edge. The spreading flight feathers start inside it.
    def wing(u):
        guide=[shoulder,elbow-Y*.007-Z*.044,elbow.lerp(wrist,.54)-Z*.026,wrist+Y*.016,metacarpus+Z*.022,
               metacarpus+V((.121*s,-.022,.057))]
        c=spline(guide,u)
        w=.083*(1.-u**1.676)+.0097+.029*sin(pi*u)**2
        h=.042*(1.-u*.877)+.0031
        return c+Z*(w-.016),h,w
    series(b,wing,38,12,lambda u,t:blend(COAT,SLATE,.624*u+.26*sin(t)),Y)
    # Secondaries grow in a curved row along the ulna and pivot with the arm.
    for i in range(24):
        u=i/23.
        t=mix(.0,.744,u)
        a=wing(t)[0]-Z*.024
        z=V((s*(.093+.672*u),-.046+.045*sin(pi*u)-.015*u,
             .271+.017*sin(4.44*u)-.139*u**3+R.uniform(-.011,.011)))
        ash=blend(SLATE,WALNUT,.117+.39*u)*R.uniform(.813,1.053)
        edge=blend(SLATE,CARBON,.21+.62*u)
        b.on("leading"+sd)
        feather(b,a,z,Y,.0368-.007*u,ash,edge,Y*.019,(-.119-.23*u)*s,.00086,
                segs=9,detail=True,asymmetry=.128*s)
    # Fingered outer wing, deeply separated hand feathers. Independent
    # bending over the long outer tips for passive airflow response.
    ends=[
        (.761,.193),(.827,.186),(.906,.166),(.986,.141),(1.056,.118),
        (1.097,.081),(1.134,.034),(1.151,-.016),(1.147,-.082),(1.115,-.139)]
    for j,(x,z) in enumerate(ends):
        t=j/9.
        root=wrist.lerp(metacarpus,t)+V((.051*s,-.008,.076*(1.-t)+.026))
        tip=V((x*s,-.054-.031*t+.011*sin(2.07*j),z))
        flex="Fan"+str(j)+sd
        bend="Remex"+str(j)+sd
        main="Manus"+sd if j>3 else "Carpus"+sd
        pivot=joint(flex,main,root)
        joint(bend,flex,root.lerp(tip,.536))
        def weight(p,a=root.copy(),v=tip-root,base=flex,end=bend):
            return weight_pair(base,end,smooth(.336,.776,(p-a).dot(v)/v.length_squared))
        FIELDS["rib"+str(j)+sd]=weight
        b.on("rib"+str(j)+sd)
        grey=blend(SLATE,WALNUT,.533+t*.284)*R.uniform(.873,1.141)
        coal=blend(CARBON,"443732",.143+.26*R.random())
        curving=V((.024*s,.021+.014*t,.013+.021*t))
        feather(b,root,tip,Y,.0381-.008*t,grey,coal,curving,s*(.081-.32*t),.00103,
                segs=14,detail=True,rolled=1.+.117*t,asymmetry=-.27*s)
        b.on("leading"+sd)
        root=wing(.6+.31*t)[0]
        feather(b,root,root.lerp(tip,.472),Y,.0424,COAT,SLATE,Y*.031,.03*s,
                segs=8,detail=True,asymmetry=.127*s)
    # Greater, median and lesser coverts, top and underwing.
    for sign in (-1,1):
        for row in range(3):
            count=26+row*2
            for j in range(count):
                u=(j+.26*row)/count
                a,h,w=wing(u)
                c=a+Y*sign*h*.76+Z*w*(-.217-.317*row)
                length=(.162-.036*row)*(.791+.213*sin(pi*u))*(1.-.393*u*u)
                drift=V((s*(.051+.122*u*u),-.064*sign*h,length-.061*u*u))
                z=c+drift+V((s*.014,-.023,.0))*u
                shade=blend(COAT,SLATE,.2+.39*abs(sin(tau*u*1.71+row)))
                shade*=R.uniform(.82,1.221)*(.83 if sign<0 else 1.)
                b.on("leading"+sd)
                feather(b,c,z,Y*sign,.0297-.0111*u,shade,shade*1.148,
                    Y*sign*(h*.389+.014),s*.109,segs=5,detail=False)
    # Three projecting alula feathers on the thumb.
    b.on("Carpus"+sd)
    for j in range(3):
        feather(b,wrist+Y*.026,metacarpus+V((s*(.011+.017*j),.023,-.026+j*.018)),
                Y,.0224,SLATE,CARBON,Y*.009,.194*s,segs=6,detail=False)

def make():
    reset()
    b=Plumage()
    trunk(b)
    for s,sd in LEFT_RIGHT:
        start=len(b.pts)
        mainplane(b,s,sd)
        for k in range(start,len(b.pts)):
            b.flags[k]=(.21,b.flags[k][1])
        shanks(b,s,sd)
    b.create()
    rig=skeleton(BONES)
    rig.name="Grus"
    bind(b,rig,FIELDS)
    name="grus"
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'Tools'/'art'/(name+'.blend')),compress=True)
    opts=dict(filepath=str(src/(name+'.glb')),export_format='GLB',export_yup=True,export_apply=False,
        export_materials='EXPORT',export_animations=False,export_all_vertex_colors=True,export_vertex_color='ACTIVE',
        export_cameras=False,export_lights=False,export_normals=True,export_tangents=False,export_attributes=False,
        export_extras=False,export_skins=True,export_all_influences=False,export_def_bones=True)
    valid=bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    bpy.ops.export_scene.gltf(**{k:v for k,v in opts.items() if k in valid})
    print("ZATON ART",name,len(b.pts),sum(len(f)-2 for f in b.polys),"triangles",len(BONES),"bones")
if __name__=="__main__":make()
