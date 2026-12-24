"""Modular, exterior precast walls for the workers' estate.
X to the right along the street facade, Y upwards from a floor, Z outwards.
Each 3210 mm bay sits on a 3040 mm storey grid. There are real openings for
the windows and loggia doors. Shaft walls can also take a shallow basement light.
"""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from patterns import *
PW=3.21;PH=3.04
EDGE=PW*.5
H=.309
WIDE=(-.922,.894,.888,2.489)
NARROW=(-.617,.611,.881,2.487)
FLAT=(-.839,.851,.908,1.779)
FRENCH=(-1.022,1.068,.137,2.489)
colors.update(dict(render='cec6b6',tealmosaic='317376',gasket='332e2b',fenestration='725035',oldglass='314554',
    agedwood='836b57',flaked='c5b495',corrugated='70827c',pottery='9d442d',balcony='546864',sill='756957',
    reveal='7f786b',lightroom='696966',wallpaper='ad805f',night='241919'))

def corners(box,z,extra=.0):
    a,b,c,d=box
    return [V((x,y,z)) for x,y in [(a-extra,c-extra),(b+extra,c-extra),(b+extra,d+extra),(a-extra,d+extra)]]

def front_rim(b,box,profile,k):
    b.mat(k)
    rings=[]
    for j,(extra,z,e,ao) in enumerate(profile):
        cps=corners(box,z,extra)
        rings.append([b.vert(v,None,e,ao) for v in cps])
    b.connect(rings)

def flat(b,points,key,n=Z,light=1.,edge=.0):
    b.mat(key)
    pts=[V(p) for p in points]
    if (pts[1]-pts[0]).cross(pts[2]-pts[0]).dot(n)<0:pts.reverse()
    b.face(*[b.vert(q,n,edge,light) for q in pts])

def rect(b,x1,x2,y1,y2,z,k,ao=1.,edge=.0):
    flat(b,corners((x1,x2,y1,y2),z),k,Z,ao,edge)

def envelope(name,aperture=WIDE,skin='render'):
    b=Part(name)
    outside=(-EDGE+.012,EDGE-.012,.012,PH-.012)
    outer_frame=corners(outside,0.,-.021)
    if aperture:
        inner_frame=corners(aperture,0.,.019)
        b.mat(skin)
        # Interleaved corners keep the surface normals flat on the tile panels.
        r=[[b.vert(p,Z,.03,.992) for p in layer] for layer in [outer_frame,inner_frame]]
        b.connect(r)
        front_rim(b,aperture,[(.019,.0,.064,.997),(.004,-.009,.774,.896),(-.003,-.029,.416,.784),
            (-.009,-.177,.043,.66),(-.023,-.209,.011,.451),(-.027,-.313,.0,.328)],'reveal')
        a,d,h,t=aperture
        # A sill with a projecting galvanized drip and turned-up returns.
        if aperture!=FRENCH:
            b.box(((a+d)/2,h+.019,-.039),(d-a+.059,.042,.394),'sill',.006,spin(X,.044),steps=1)
            b.box(((a+d)/2,h-.011,.152),(d-a+.074,.043,.017),'sill',.004,steps=1)
        # Recessed rear wall of the room is two metres behind the actual pane.
    else:
        flat(b,outer_frame,skin)
    profile=[(-.008,-H,.03,.592),(.0,-.071,.11,.41),(.0,-.023,.336,.843),(-.008,-.009,.84,.964),(-.021,.0,.079,.998)]
    front_rim(b,outside,profile,skin)
    # The recessed expansion gasket is visible where adjacent casts meet.
    b.box((-EDGE+.003,PH*.5,-.096),(.044,PH,.078),'gasket')
    b.box((0,.006,-.101),(PW,.038,.086),'gasket')
    return b


def house_modules():
    parts=[]
    for suffix,bounds in [('Double',WIDE),('Narrow',NARROW),('Cellar',FLAT),('Loggia',FRENCH),('Blind',None)]:
        for kind,name in [('render','Cast'),('tealmosaic','Tiled')]:
            parts.append(envelope(name+suffix,bounds,kind))
    return parts

def fractures(b,box,z,mode,rng):
    a,d,h,t=box
    if mode=='empty':return
    if mode=='complete':
        rect(b,a,d,h,t,z,'oldglass',.92)
        return
    local=(d-a,t-h)
    for k in range(4):
        if k not in [0,2] and rng.random()<.54:continue
        if mode=='lost' and rng.random()<.636:continue
        origin=V((a if k in [0,3] else d,h if k in [0,1] else t,z))
        x=X*local[0]*(1 if k in [0,3] else -1)
        y=Y*local[1]*(1 if k in [0,1] else -1)
        scale=.2 if mode=='lost' else rng.uniform(.293,.544)
        prev=origin+x*(rng.uniform(.62,1.016)*scale)
        n=rng.randint(3,7)
        for j in range(1,n+1):
            f=j/n*pi*.5
            v=origin+(x*cos(f)+y*sin(f))*rng.uniform(.263,1.0)*scale
            flat(b,[origin,prev,v],'oldglass',Z,.966)
            if j in [1,3]:
                b.tube(prev,v,.0027,'glint',4,caps=False)
            prev=v


def frame(b,box,z,w,depth,k,edge=.717,ao=.881):
    front_rim(b,box,[(-.007,z-depth,.04,.371),(.0,z-depth+.009,.06,.478),
                       (.0,z-.006,edge,ao),(-.004,z,.38,ao),(-w+.004,z,.09,ao),
                       (-w,z-.004,edge,.76),(-w,z-depth,.044,.484)],k)

def casement(b,box,material,glass,rng,upper=False,close=True):
    a,d,h,t=box
    z=-.121
    frame(b,box,z,.048,.067,material)
    if upper and t-h>.976:
        level=t-.359
        b.box(((a+d)/2,level,z-.024),(d-a-.091,.051,.056),material)
        fractures(b,(a+.044,d-.044,h+.045,level-.021),z-.029,glass,rng)
        fractures(b,(a+.044,d-.044,level+.021,t-.045),z-.024,
                  'complete' if rng.random()>.62 else 'holes',rng)
    else:
        fractures(b,(a+.045,d-.045,h+.045,t-.045),z-.026,glass,rng)
    if close:
        for dy in [.137,t-h-.139]:
            u=V((a+.018,h+dy,z-.009))
            b.tube(u-Y*.058,u+Y*.058,.012,'nut',7)
        handle=V((d-.034,h+.385*(t-h),z+.009))
        b.box(handle,(.028,.105,.017),'sill')
        b.box(handle+V((.033,.0,.017)),(.084,.014,.028),'nut')

def joinery(name,aperture,seq):
    rng=random.Random(43413+seq*77+len(name))
    b=Part('Frame'+name+str(seq))
    a,d,h,t=aperture
    hue=['fenestration','agedwood','flaked','agedwood','fenestration','flaked'][seq]
    outer=(a+.01,d-.01,h+.012,t-.01)
    frame(b,outer,-.144,.068,.121,hue)
    a+=.071;d-=.071;h+=.073;t-=.071
    if aperture==FRENCH:
        dx=a+.723
        spans=[a,dx,dx+.636,d]
        b.box(((a+dx)/2,h+.304,-.173),(dx-a,.615,.034),'agedwood')
        b.box((mix(dx,d,.5),h+.352,-.183),(d-dx,.715,.094),'render')
        b.box((mix(dx,d,.5),h+.728,-.137),(d-dx+.063,.047,.177),'sill')
    elif aperture==NARROW:spans=[a,mix(a,d,.439),d]
    elif seq in [2,3]:
        spans=[a,mix(a,d,.289),mix(a,d,.683),d]
    else:spans=[a,mix(a,d,.389 if seq==0 or seq==4 else .542),d]
    for j in range(len(spans)-1):
        xa,xb=spans[j:j+2]
        low=h+.731 if aperture==FRENCH and j>0 else h
        if j>0:
            b.box((xa,(t+h)/2,-.18),(.052,t-h,.086),hue)
        glass=[['complete','complete','complete'],['lost','holes','complete'],['lost','holes','empty'],
               ['complete','holes','complete'],['holes','lost','holes'],['empty','lost','empty']][seq][j]
        if seq==5 and j==0:continue
        xa0=xa+.013*(j>0)
        xb0=xb-.013*(j<len(spans)-2)
        start=len(b.pts)
        transom=seq!=2 and (j!=0 or seq in [2,4,5])
        casement(b,(xa0,xb0,low,t),hue,glass,rng,transom,seq!=0)
        # One sash is hanging open. Swing it around a physical pair of hinges.
        if (seq==4 and j==0) or (seq==5 and j==1):
            rotation=spin(Y,-.533 if seq==4 else -.179)
            pivot=V((xa0,low,-.159))
            for n in range(start,len(b.pts)):
                x,y,z=b.pts[n]
                b.pts[n]=xyz(pivot+rotation@(V((x,z,-y))-pivot))
                x,y,z=b.ns[n]
                b.ns[n]=xyz(rotation@V((x,z,-y)))
    return b

def window_modules():
    parts=[]
    for suffix,bounds in [('Double',WIDE),('Narrow',NARROW),('Cellar',FLAT),('Loggia',FRENCH)]:
        for case in range(6):
            parts.append(joinery(suffix,bounds,case))
    return parts

if __name__=="__main__":
    reset()
    shapes=house_modules()+window_modules()
    for part in shapes:
        part.create()
        bake([part],.258,21)
    export('panels',shapes)
