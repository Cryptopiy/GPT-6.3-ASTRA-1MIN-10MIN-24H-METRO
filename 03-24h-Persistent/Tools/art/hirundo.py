"""Two barn swallows of Zaton. Model in metres, looking down -Z.
Study of the folded and extended wings in Concepts/34_hirundo.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from forge import *
from fauna import bind, skeleton, spline, weight_pair, smooth, remap
from cranes import Plumage, series, feather, blend, linear, M

SIDES=((-1,"L"),(1,"R"))
PLUME="263759"
FLASH="446299"
INK="151829"
TIP="292638"
GOLD="d28f48"
THROAT="aa4023"
SNOW="fff0ce"
CREAM="d4b895"
MOUTH="210e13"
JAW="483b38"
R=random.Random(65279)
BONES={}
FIELDS={}
def joint(key,parent,p):
    BONES[key]=(parent,V(p))

joint("Keel",None,(0.,0.,0.))
joint("Tail","Keel",(0.,.002,.036))
joint("Skull","Keel",(0.,.008,-.029))
joint("Jaw","Skull",(0.,.011,-.049))
for s,sd in SIDES:
    joint("Arm"+sd,"Keel",(s*.014,.005,-.019))
    joint("Elbow"+sd,"Arm"+sd,(s*.043,.008,-.004))
    joint("Wrist"+sd,"Elbow"+sd,(s*.085,.011,-.032))
    joint("Tip"+sd,"Wrist"+sd,(s*.129,.006,-.007))
    joint("Shin"+sd,"Keel",(s*.009,-.013,.002))
    joint("Toe"+sd,"Shin"+sd,(s*.009,-.025,-.005))
    joint("Fork"+sd,"Tail",(s*.005,.001,.039))
    def primary(v,side=sd):
        x=abs(v.x)
        if x<.049:return weight_pair("Arm"+side,"Elbow"+side,smooth(.034,.051,x))
        if x<.094:return weight_pair("Elbow"+side,"Wrist"+side,smooth(.069,.096,x))
        return weight_pair("Wrist"+side,"Tip"+side,smooth(.113,.148,x))
    FIELDS["Flying"+sd]=primary
def neck(p):
    return weight_pair("Keel","Skull",smooth(.021,.036,-p.z))
FIELDS["Collar"]=neck

def profile(knots):
    def sections(t):
        y,z,w=spline([v[:3] for v in knots],t)
        h=spline([(v[3],.0,.0) for v in knots],t).x
        return V((0.,y,z)),w,h
    return sections

def body(b):
    h=profile([(.003,.051,.003,.003),(.0,.033,.011,.011),
        (-.002,.011,.017,.016),(-.001,-.009,.019,.0185),(.002,-.021,.018,.018),
        (.005,-.029,.015,.0155),(.007,-.036,.01,.012),(.011,-.041,.005,.006)])
    def colour(t,a):
        top=-sin(a)
        ink=blend(INK,FLASH,.19+.63*max(.0,top))
        light=blend(CREAM,SNOW,.367+.521*abs(top))
        edge=top+.077*sin(16.*t+2.*a)+.071*cos(a*7.)
        bib=smooth(.496,.59,t-.08*edge)
        dark=max(smooth(-.21,.021,edge),bib)
        return blend(light,ink,dark)*(.91+.086*sin(9.*a+7.*t))
    b.on("Collar")
    series(b,h,34,32,colour)
    # The outline along the lit belly is feathered and slightly irregular.
    for i in range(5):
        for j in range(15):
            a=tau*(j+.414*(i%2)+R.uniform(-.17,.17))/15
            n=V((cos(a),-sin(a),.0))
            u=.597-.083*i+R.uniform(-.013,.013)
            def point(t):
                p,w,r=h(t)
                return p+V((w*cos(a),-r*sin(a),.0))
            start=point(u)-n*.00229
            end=point(u-.131)+n*.00146
            c=colour(u,a)
            feather(b,start,end,n,.00388,c,c*R.uniform(.84,1.14),
                n*.00218,.05,segs=5,detail=False)
    b.on("Skull")
    skull=profile([(.011,-.022,.004,.006),(.012,-.029,.0128,.0141),
        (.013,-.038,.016,.0166),(.013,-.048,.0139,.0133),(.013,-.055,.0091,.0085),
        (.012,-.058,.003,.004)])
    def mask(t,a):
        top=-sin(a)
        rust=blend(THROAT,"dc6630",.631+.233*cos(3*a+.16))
        blue=blend(INK,FLASH,.27+.53*max(.0,top))
        throat=1.-smooth(-.541,-.414,top-.436*(t-.5))
        cap=smooth(.545,.716,t)*smooth(.56,.78,top)
        f=max(throat,cap,smooth(.697,.874,t))
        return blend(blue,rust,f)*(.933+.086*sin(9.*a+4.*t))
    series(b,skull,28,30,mask)
    for s,sd in SIDES:
        eye=V((.01226*s,.0158,-.0468))
        b.paint("402c22",.873)
        b.orb(eye,(.00331,.00373,.00383),M,21,12)
        p=eye+V((.00058*s,.00023,-.00059))
        b.paint("111019",.896)
        b.orb(p,(.00306,.00301,.00343),M,20,12)
        b.paint("e6effc",.954)
        b.orb(p+V((.00216*s,.00141,-.00165)),(.00047,.00052,.00043),M,8,7)
        b.paint("51353b")
        b.sweep([(eye+V((.00116*s,.00384,-.0004)),.000411),
            (eye+V((.00263*s,.00343,.00202)),.00052),
            (eye+V((.00213*s,.00077,.00473)),.00016)],M,6)
    for lower in [0,1]:
        k=-1. if lower else 1.
        b.on("Jaw" if lower else "Skull")
        bill=profile([(.011,-.048,.01,.0012),(.011+.0011*k,-.0541,.008,.0016),
            (.011+.00092*k,-.0591,.004,.00123),(.011+.0007*k,-.065,.00019,.00024)])
        series(b,bill,16,16,lambda u,a:blend(GOLD,JAW,smooth(.13,.41,u))*(.85-.24*sin(a)),part=.862)
        b.paint("8f301f")
        b.orb((0.,.011,-.054),(.00671,.00047,.00622),M,12,6)
    for s,sd in SIDES:
        b.on("Shin"+sd).paint("623e31")
        b.sweep([((.009*s,-.011,.0),.00249),((.0093*s,-.02,.0024),.00104),
            ((.009*s,-.025,-.005),.00092)],M,8)
        b.on("Toe"+sd)
        for k in [-1,0,1]:
            x=.009*s+.00234*k
            d=-.00121*abs(k)
            b.paint("64443b")
            b.sweep([((.009*s,-.025,-.005),.00076),((x,-.026,-.008),.00066),
                ((x,-.031,-.012-d),.00068),((x,-.036,-.013-d),.00042),
                ((x,-.039,-.012-d),.000083)],M,5)
        b.sweep([((.009*s,-.025,-.005),.00091),((.009*s,-.025,.001),.00072),
            ((.009*s,-.029,.004),.00061),((.009*s,-.036,.003),.000047)],M,6)

def tail(b,s,sd):
    b.on("Fork"+sd)
    for i in range(6):
        u=(i+.44)/6.
        a=V((.0042*s*u,.004,.037+.0013*i))
        t=V(((.0008+.037*u)*s,.0-.0037*u,.076+.034*u*u+.035*(i==5)))
        if i==5:t.x+=.0042*s
        width=.0062-.00147*u
        feather(b,a,t,Y,width,INK,PLUME,Y*.0031+.0021*X*s,s*.171,.0,14,True,.0,1.08,-s*.2)
        if i<5:
            center=a.lerp(t,.718)+Y*.00281
            b.paint(SNOW)
            rot=spin(Y,s*(.259+.423*u))
            b.orb(center,(.00217,.00039,.00542),M,10,7,rot)
            b.orb(center-Y*.00211,(.00217,.00034,.00542),M,9,5,rot)

def wing(b,s,sd):
    b.on("Flying"+sd)
    def edge(u):
        return V((s*(.011+.101*u),.005+.0046*sin(pi*u),-.022-.0114*sin(pi*u)+.0023*u))
    # Arm cover, pointed secondaries and a narrow alula on the wrist.
    b.paint(PLUME)
    b.sweep([(edge(i/14.)+Z*.009,.0054*(1.12-.662*i/14.),.0148*(1.-.767*i/14.)) for i in range(15)],M,13,Y)
    for i in range(11):
        u=i/10.
        a=edge(u*.664)
        z=V(((.019+.077*u)*s,.001+.0018*u,.051-.0166*u))
        feather(b,a,z,Y,.00681,PLUME,blend(TIP,PLUME,.66*u),Y*.005,s*.087,.0,11,True,.0,1.,-.092*s)
    for i in range(10):
        u=i/9.
        a=edge(.611+.38*u)
        tip=V(((.102+.083*u**.86)*s,.0-.006*u,.039+.027*sin(u*pi-.191)))
        feather(b,a,tip,Y,.0075-.0014*u,INK,blend(TIP,PLUME,.382),Y*.0052,
            -.219*s,.000136,14,True,.0,1.137,-.19*s)
    for side in (-1,1):
        for row in range(3):
            n=16+row
            for j in range(n):
                b.on("Flying"+sd)
                u=(j+row*.27+.15)/n
                a=edge(u)+Y*side*(.00361-.0016*u)+Z*(.006-.0031*row)
                z=a+V((s*(.011+.022*u**3),-.00183*side,(.039-.0093*row)*(.961-.397*u)))
                c=blend(FLASH,PLUME,.128+.682*u) if side>0 else blend(SNOW,CREAM,.742*u)
                c*=R.uniform(.762,1.209)
                feather(b,a,z,Y*side,.00588-.00151*row,c*.79,c,Y*side*(.00592+.0011*row),.143*s,segs=5,detail=False)
    b.on("Wrist"+sd)
    for i in range(3):
        a=edge(.613+i*.051)
        z=a+V((.032*s,.00034,-.00012+.003*i))
        feather(b,a,z,Y,.00361,PLUME,FLASH,Y*.00241,s*.12,segs=7,detail=False)

def tucked(p,s):
    x,y,z=p
    u=clamp((abs(x)-.011)/.175,.0,1.)
    core=clamp((z+.027-.071*smooth(.398,1.,u))/.091,.0,1.)
    spread=sin(pi*core)
    turn=sin(.591+core*1.467)
    width=.0159+.0058*spread+.0043*sin(6.7*u)-.015*pow(u,1.18)
    depth=-.025+.124*u+.029*core
    height=.017-.0273*core-.022*u+.0051*sin(4.661*u)
    return V((s*(width+y*.32),height+y*.711,depth+y*.29))

def make():
    reset()
    b=Plumage()
    b.name="Hirundo"
    body(b)
    folding={}
    for s,sd in SIDES:
        tail(b,s,sd)
        start=len(b.pts)
        wing(b,s,sd)
        for k in range(start,len(b.pts)):
            folding[k]=tucked(remap(b.pts[k]),s)
    ob=b.create()
    arm=skeleton(BONES)
    arm.name="Swallow"
    bind(b,arm,FIELDS)
    ob.shape_key_add(name="Basis")
    fold=ob.shape_key_add(name="Nest")
    for k,q in folding.items():fold.data[k].co=xyz(q)
    name="hirundo"
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'Tools'/'art'/(name+'.blend')),compress=True)
    opts=dict(filepath=str(src/(name+'.glb')),export_format='GLB',export_yup=True,export_apply=False,
        export_materials='EXPORT',export_animations=False,export_all_vertex_colors=True,export_vertex_color='ACTIVE',
        export_cameras=False,export_lights=False,export_normals=True,export_tangents=False,export_attributes=False,
        export_extras=False,export_skins=True,export_all_influences=False,export_def_bones=True,export_morph=True)
    valid=bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    bpy.ops.export_scene.gltf(**{k:v for k,v in opts.items() if k in valid})
    print("ZATON ART",name,len(b.pts),sum(len(f)-2 for f in b.polys),"triangles",len(BONES),"bones")
if __name__=="__main__":make()
