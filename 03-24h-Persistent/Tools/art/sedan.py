"""An original boxy river-town saloon, modelled from Concepts/11_sedan.
Body construction follows shaped steel panels. Separate pivots are positioned
in car space exactly at the hinges, to let the simulation move complete doors.
"""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from chassis import *
colors.update(dict(mint="638b84",mintunder="475859",headlight="d4cbb9",reflector="d6c6ab",blinker="c6751b",
    taillamp="8a160f",lining="533e2b",chrome="bcb7a9",wiper="31383a",wheelrim="746651"))
FRONT=-2.008
TAIL=2.018
POST=-.914
PILLAR=.056
QUARTER=1.054
HALF=.819
WELL=.384
HOOD=V((0,.874,-.941))
BOOT=V((0,.898,1.343))
PANES={}
def hinge(s):return V((s*.788,.267,POST+.013))

def shoulder(z):
    return .882-.091*max(.0,(-.978-z)/1.03)**1.3-.045*max(.0,(z-1.026)/1.)**1.3
def hem(z,extra=0.):
    y=.217+.034*max(0.,abs(z)-1.632)
    if z< -1.795:y+=.349*(-z-1.795)
    if z>1.635:y+=.117*(z-1.635)
    for axle in AXLES:
        dx=abs(z-axle)
        g=WELL+extra
        if dx<=g:
            y=max(y,T+sqrt(max(.0,g*g-dx*dx)))
        elif dx<g+.063:y=max(y,T-(dx-g)*.92)
    return y
def metal_x(z,h):
    t=(h-.159)/max(.4,shoulder(z)-.159)
    waist=.016*math.exp(-((t-.815)/.054)**2)
    top=.041*max(0.,(t-.965)/.036)**1.86
    curve=.055*max(0.,(.417-t)/.417)**2.
    nose=.049*max(0.,(abs(z)-1.662)/.353)**2
    ding=.0073*sin(z*18.7+h*4.38)*sin(z*4.18+h*7.4)
    return HALF-waist-top-curve-nose+ding
def paint_point(s,z,y,add=.0):return V((s*(metal_x(z,y)+add),y,z))

def side_panel(b,s,za,zb,band=0,inner=False):
    rng=random.Random((447+band)*715+s*121)
    # Use equal-angle samples at the wheel arches for a clean pressed return.
    spans={za,zb}
    steps=max(8,int((zb-za)/.058))
    spans.update(mix(za,zb,n/steps) for n in range(1,steps))
    for axle in AXLES:
        spans.update(z for z in [axle+WELL*cos(pi*i/22) for i in range(23)] if za<z<zb)
    spans=sorted(spans)
    heights=[.0,.046,.138,.311,.526,.634,.723,.777,.808,.836,.872,.919,.966,.985,1.]
    edges=[.807,.179,.013,.0,.0,.014,.028,.184,.472,.158,.0,.02,.21,.671,.882]
    b.mat("mint")
    rings=[]
    lower=[]
    lip=[]
    for i,z in enumerate(spans):
        top=shoulder(z)
        bot=hem(z)
        ragged=(rng.uniform(-.021,.038)+.033*max(.0,sin(z*16.+.26)))*max(.0,1.-(bot-.205)/.192)
        if i==0 or i==len(spans)-1:ragged=.0
        row=[]
        for j,h in enumerate(heights):
            y=mix(bot,top,h)+ragged*(1.-h)**9
            p=paint_point(s,z,y)
            dimple=.017*math.exp(-((z-.789)/.214)**2-((h-.487)/.261)**2)
            p.x-=dimple*s
            dirty=edges[j]
            if j<2 and rng.random()>.43:dirty=.98
            if i==0 or i==len(spans)-1:dirty=max(dirty,.66)
            row.append(b.vert(p,None,dirty,.727+.254*min(1.,h*3.1),.266+.588*h))
            if j==0:lower.append(p)
            if j==len(heights)-1:lip.append(p)
        rings.append(row)
    b.connect(rings,False,reverse=s<0)
    # Roll the pressed metal at the lower edge into the interior.
    for a,c in zip(lower,lower[1:]):
        polygon(b,[a,a-X*.042*s,c-X*.042*s,c],-Y,'roadiron',.59,.841)
    for a,c in zip(lip,lip[1:]):
        polygon(b,[a,c,c-X*.039*s,a-X*.039*s],Y,'mint',.833,.48)
    if inner:
        b.mat("lining")
        inner_rows=[]
        for i,z in enumerate(spans):
            a,c=lower[i],lip[i]
            inner_rows.append([b.vert(a-X*.043*s),b.vert(c-X*.042*s)])
        b.connect(inner_rows,False,reverse=s>0)
    for z,lo,hi in [(za,lower[0],lip[0]),(zb,lower[-1],lip[-1])]:
        if z in [FRONT,TAIL]:continue
        side1=-Z if z==za else Z
        for j in range(6):
            a=paint_point(s,z,mix(lo.y,hi.y,j/6))
            c=paint_point(s,z,mix(lo.y,hi.y,(j+1)/6))
            polygon(b,[a,c,c-X*.053*s,a-X*.053*s],side1,'mintunder',.69,.713)
    if band!=2:
        line(b,[paint_point(s,z,shoulder(z)+.001) for z in spans],.0065,'chrome',4)
    if band==0 or band==3:
        line(b,[paint_point(s,z,hem(z)+.012,.003) for z in spans if hem(z)>.245],.015,'mintunder',5)


def frame_glass(b,name,corners,r=.016,chrome=True,excess=.0):
    # A bilinear frame and a rubber U seal that follows the exact glass outline.
    a,c,d,e=[V(q) for q in corners]
    for p,q in [(a,c),(c,d),(d,e),(e,a)]:
        line(b,[p,q],r*1.361,'gasketcar',7)
        if chrome:
            n=(c-a).cross(e-a).normalized()
            line(b,[p+n*r*1.346,q+n*r*1.346],r*.473,'chrome',5)
    PANES[name]=[q-b.origin for q in (a,c,d,e)]

def plate(b,vertices,n,k,thickness=.021,outline=None):
    polygon(b,vertices,n,k,.983,.22)
    inside=[q-n*thickness for q in vertices]
    polygon(b,inside,-n,'mintunder',.421,.14)
    ctr=average(vertices)
    for i,p in enumerate(vertices):
        j=(i+1)%len(vertices)
        q=vertices[j]
        polygon(b,[p,q,inside[j],inside[i]],(p+q)*.5-ctr,'mintunder',.743,.516)
    if outline:
        line(b,vertices+[vertices[0]],.008,outline,6)

def mirror(b,s):
    mount=V((s*.819,.858,-.747))
    c=mount+V((s*.114,.098,.0))
    b.box(mount,(.028,.051,.108),'roadiron',.007,steps=1)
    b.path([mount,c-Y*.048,c],.013,'chrome',7)
    basis=spin(Y,-.221*s)
    c+=X*.041*s
    rolled(b,c,basis@X,Y,.139,.103,.031,.048,'chrome',.781,3)
    b.box(c+basis@Z*.024,(.114,.083,.01),'reflector',.006,basis,steps=1)

def pull(b,s,z):
    p=V((s*.833,.761,z))
    for k in [-1,1]:
        a=p+Z*.069*k
        b.tube(a-X*.039*s,a+X*.017*s,.021,'roadiron',7,.016)
    b.box(p+X*.021*s,(.021,.021,.183),'chrome',.008,steps=1)
    a=p-Y*.067+Z*.062
    b.tube(a-X*.041*s,a,.023,'chrome',9,.019)
    b.box(a+X*.002*s,(.004,.018,.006),'gasketcar')


def door(b,s,front=True):
    low=POST+.011 if front else PILLAR+.019
    high=PILLAR-.019 if front else QUARTER-.014
    side_panel(b,s,low,high,1 if front else 2,True)
    N=X*s
    if front:
        pts=[V((s*x,y,z)) for x,y,z in [(.759,.899,-.821),(.76,.899,.018),(.664,1.308,.017),(.665,1.302,-.381)]]
        for j in [0,1]:
            z=low if j==0 else high
            for h in [.369,.737]:
                q=V((s*.773,h,z))
                if j==0:
                    b.tube(q-Y*.041,q+Y*.046,.016,'roadiron',7)
                    b.box(q+Z*.038,(.052,.049,.097),'mintunder')
                else:
                    b.box(q-Y*.026,(.073,.087,.027),'mintunder')
        mirror(b,s)
    else:
        pts=[V((s*x,y,z)) for x,y,z in [(.761,.899,.101),(.763,.899,1.003),(.661,1.292,.682),(.664,1.308,.094)]]
    for j in range(len(pts)):
        i=(j+1)%4
        a,c=pts[j],pts[i]
        ctr=average(pts)
        offset=project((a+c)*.5-ctr,(c-a).normalized()).normalized()*.038
        offset.x=.0
        plate(b,[a,c,c+offset,a+offset],N,"mint",.029,"mintunder")
    frame_glass(b,("Front" if front else "Back")+("Right" if s>0 else "Left"),
                pts if s<0 else [pts[1],pts[0],pts[3],pts[2]],.0125)
    # Quarterlight divider and chrome opening lever.
    if front:
        a,c=pts[0].lerp(pts[1],.401),pts[3].lerp(pts[2],.062)
    else:
        a,c=pts[0].lerp(pts[1],.648),pts[3].lerp(pts[2],.951)
    b.tube(a,c,.013,'chrome',6)
    b.tube(a+c.normalized()*.016,a+Z*.071+Y*.031,.006,'chrome',6)
    pull(b,s,high-.16)
    # Vinyl lining, chrome trim and manual winder.
    za=low+.061
    zb=high-.036
    hfloor=.316 if front else .47
    c=V((s*.737,(hfloor+.83)*.5,(za+zb)/2))
    if not front:
        c.z-=.067
        zb-=.134
    b.box(c,(.061,.83-hfloor,zb-za),'lining',.016,steps=1)
    for i in range(13):
        z=mix(za,zb,(i+.5)/13)
        b.tube((s*.705,hfloor+.037,z),(s*.705,.741,z),.004,'seatline',4,caps=False)
    b.box((s*.7,.774,c.z),(.016,.017,zb-za-.027),'chrome')
    b.box((s*.697,.603,c.z+.083),(.053,.038,.291),'seatline',.013,steps=1)
    p=V((s*.692,.672,za+.131))
    q=p+Z*.074-Y*.059
    b.tube(p+N*.016,p-N*.023,.018,'chrome',7)
    b.tube(p-N*.022,q-N*.024,.011,'chrome',6)
    b.tube(q-N*.016,q-N*.053,.013,'gasketcar',7,.017)
    return b

def cabin():
    b=Part("Greenhouse")
    # Roof skin, crown and light rain gutters.
    def cap(u,v):
        x=u*2.-1.
        t=2.*v-1.
        rise=.083*max(0.,1.-x*x)**.49*max(0.,1.-t*t)**.34
        return V((x*(.683-.019*t*t),1.344+rise-.006*t,.134+.609*t))
    grid(b,'mint',16,14,cap,Y,curve=lambda u,v: max(abs(u-.5)*2,abs(v-.5)*2)**8*.697)
    grid(b,'lining',10,10,lambda u,v:cap(u,v)-Y*.041,-Y,lambda u,v:.483)
    for s in [-1,1]:
        a=V((s*.753,.891,-.864))
        q=V((s*.663,1.34,-.468))
        end=V((s*.667,1.335,.732))
        c=V((s*.766,.888,1.344))
        N=X*s
        # A, B and C pillars. There is a steel rim below the drip rail.
        line(b,[a,q],.036,"mint",9)
        line(b,[a-N*.021,q-N*.021],.033,"lining",7)
        line(b,[q,q.lerp(end,.542)+Y*.012,end],.037,"mint",8,3)
        rear=V((s*.76,.887,1.026))
        corner=V((s*.669,1.328,.675))
        plate(b,[rear,c,end,corner],N,"mint",.083)
        line(b,[end,c],.039,"mint",8)
        line(b,[a+N*.027,q+N*.029,end+N*.024,c+N*.031],.011,"chrome",7)
        b.tube((s*.734,.876,.059),(s*.65,1.325,.061),.042,'mintunder',8)
        b.box((s*.731,.556,.056),(.081,.691,.068),'mintunder')
        b.box((s*.711,.239,.045),(.191,.126,1.863),'roadiron',.016,steps=1)
        b.box((s*.767,.189,.012),(.053,.058,1.814),'mintunder')
        grid(b,"mint",8,1,lambda u,v:V((s*mix(.611,.788,u),mix(.834,.895,v),mix(-1.08,-.85,v))),X*s)
        line(b,[V((s*.731,.847,-.912)),V((s*.726,.881,-.05)),V((s*.718,.856,1.19))],.018,'gasketcar',7)
    frame_glass(b,"FrontPane",[V(p) for p in [(.741,.889,-.895),(-.741,.889,-.895),(-.648,1.337,-.468),(.648,1.337,-.468)]],.018)
    frame_glass(b,"RearPane",[V(p) for p in [(-.743,.897,1.332),(.743,.897,1.332),(.646,1.33,.751),(-.646,1.33,.751)]],.018)
    for h,z,high,near in [(.908,-.866,1.346,-.452),(.906,1.326,1.354,.743)]:
        line(b,[(-.659,high,near),(.659,high,near)],.024,'mint',7)
    # Two windscreen wipers left halfway up the glass.
    for i,base in enumerate([-.558,.043]):
        a=V((base,.904,-.927))
        c=a+V((.207,.083,.086)) if not i else a+V((.274,.041,.045))
        angle=V((.233,.039,.037)) if i else V((.192,.113,.108))
        if not i:c+=Y*.059+Z*.065
        b.tube(a-Z*.02,a+Z*.021,.017,'chrome',8)
        b.tube(a,c,.008,'wiper',6)
        b.tube(c-angle,c+angle,.011,'wiper',6)
        b.tube(c-angle*.66-Z*.012,c+angle*.66-Z*.012,.004,'chrome',5)
    return b


def fenders():
    b=Part("Skirts")
    for s in [-1,1]:
        side_panel(b,s,FRONT,POST-.006)
        side_panel(b,s,QUARTER,TAIL,3)
        door(b,s,False)
        # Recessed inner arch return with a thin chromed edge and rusty lip.
        for axle in AXLES:
            def at(u,v):
                t=pi*u
                angle=V((.0,sin(t),cos(t)))
                p=V((s*.005,T,axle))+angle*(WELL+.006)+X*s*(.808-.171*v)
                return p
            grid(b,"roadiron",19,2,at,-Y,lambda u,v:.863-.531*v)
            line(b,[at(i/19,.0)-X*s*.009 for i in range(20)],.009,'roadiron',5)
        for h in [.352,.707]:
            b.box((s*.773,h,POST-.032),(.037,.067,.096),'roadiron')
        b.box((s*.73,.804,-1.412),(.112,.087,1.176),'mintunder')
        b.box((s*.747,.83,1.501),(.118,.054,1.029),'mintunder')
    # Bulkheads and boot aperture.
    b.box((0,.584,-.926),(1.513,.714,.086),'mintunder',.022,steps=1)
    b.box((.0,.864,-.948),(1.551,.048,.153),'mint',.017,steps=1)
    b.box((0,.541,1.038),(1.426,.569,.045),'burned')
    b.box((0,.855,1.136),(1.523,.074,.419),'lining')
    b.box((0,.294,1.43),(1.448,.084,1.07),'roadiron')
    return b


HEADS=V((.616,.625,-2.047))
def face():
    b=Part("Nose")
    n=-Z
    c=V((0,.611,-2.003))
    # Gently rounded radiator aperture, pressed and painted front mask.
    rolled(b,c,-X,Y,1.574,.353,.108,.107,"mint",.672,5)
    b.box((0,.402,-1.967),(1.498,.107,.116),'mint',.036,steps=1)
    b.box((0,.304,-1.932),(1.382,.124,.152),'mintunder',.047,steps=1)
    b.box((0,.738,-1.981),(1.328,.096,.156),'mintunder',.021,steps=1)
    grille=c-Z*.064+Y*.006
    w=.958
    rolled(b,grille,-X,Y,w,.218,.048,.037,"burned",steps=4)
    outline(b,grille-Z*.024,-X,Y,w+.029,.253,.061,.012,'roadiron',4,7)
    outline(b,grille-Z*.038,-X,Y,w,.228,.049,.006,'chrome',4,6)
    for i in range(39):
        x=(i-19)*.024
        ang=.0
        if i in [3,4,36]:ang=.069*(i%3-1)
        if i==33:continue
        b.box(grille+X*x-Z*.027,(.007,.192,.021),'chrome',rot=spin(Z,ang))
    for s in [-1,1]:
        a=V((HEADS.x*s,HEADS.y,HEADS.z))
        b.tube(a+Z*.064,a-Z*.024,.151,'roadiron',20,.148,.006)
        b.tube(a-Z*.024,a-Z*.034,.134,'gasketcar',20,.126)
        b.torus(a-Z*.042,Z,.122,.013,'chrome',24,5)
        b.tube(a-Z*.031,a-Z*.038,.103,'burned',17,.092)
        # Wing indicator small enough to cast a warm point at grazing angles.
        p=V((.789*s,.676,-1.943))
        b.tube(p-X*.021*s,p+X*.021*s,.039,'chrome',12)
        b.tube(p+X*.02*s,p+X*.038*s,.031,'blinker',12,.027,.005)
        for z in [-1.988,-1.882]:
            wheel_bolt(b,V((s*.639,.77,z)),Y,.009,'chrome')
    return b

def head_lamp(damaged):
    b=Part("Chipped" if damaged else "Eye")
    origin=-Z*.045
    r=.1135
    rng=random.Random(631)
    area=.101 if damaged else .021
    b.mat("headlight")
    rings=[]
    for j in range(4):
        row=[]
        for i in range(30):
            a=-tau*i/30
            u,v=cos(a),sin(a)
            if j<3:t=r*(1.-j*.186)
            else:t=r*(rng.uniform(.181,.603) if damaged else .161)
            p=origin+(X*u+Y*v)*t-Z*(.031-.026*(t/r)**2)
            n=(X*u+Y*v)*t*2.7-Z
            row.append(b.vert(p,n,.07,.964))
        rings.append(row)
    b.connect(rings)
    if not damaged:
        b.face(*rings[-1])
        for i in range(8):
            x=-.091+.026*i
            h=sqrt(.105**2-x*x)
            pts=[]
            for j in range(5):
                y=mix(-h,h,j/4)
                pts.append(origin+V((x,y,-.031+.026*(y*y+x*x)/r**2)))
            line(b,pts,.0017,"reflector",4)
    else:
        for i in range(6):
            a=tau*i/6
            q=X*cos(a)+Y*sin(a)
            p=origin+q*r-Z*.007
            u=origin+q*r*.714-Z*.02
            c=origin+q*r*.363-Z*.031
            b.path([p,u+X*.009,c],.002,'glint',4)
    return b

def bumper(front=True):
    b=Part("Bumper" if front else "Tailbar")
    s=-1. if front else 1.
    z=-2.121 if front else 2.111
    h=.371 if front else .409
    mid=V((0,h,z))
    for side in [-1.,1.]:
        bracket=mid+X*side*.486
        b.box(bracket-Z*s*.114,(.074,.089,.261),"roadiron")
        q=bracket+Z*s*.059
        b.box(q,(.09,.194,.083),'tyre',.026,spin(X,-.147*s),steps=2)
        b.box(q+Y*.024-Z*s*.016,(.108,.163,.041),"roadiron",.019,steps=1)
        b.tube(q-X*.059,q+X*.059,.011,'mill',7)
    def edge(u,v):
        x=u*2.-1.
        t=v*2.-1.
        dent=.027*math.exp(-((x+.164)/.261)**2) if front else .0
        curve=1.-abs(x)**12
        return mid+V((x*.869,h*.123*t+.014*sin(x*3.1)+dent,
                  s*(.044*(1.-t*t)-.186*(1.-curve)+dent)))
    grid(b,'chrome',22,7,edge,Z*s,curve=lambda u,v:.49*abs(v-.5)*2.)
    for v in [0.,1.]:
        pts=[edge(i/22,v) for i in range(23)]
        line(b,pts,.008,'chrome',5)
        for a,c in zip(pts,pts[1:]):
            polygon(b,[a,c,c-Z*s*.078,a-Z*s*.078],Y*(2*v-1),'roadiron',.896,.512)
    for side in [-1.,1.]:
        b.box(mid+X*side*.839-Z*s*.197,(.051,.077,.139),"chrome",.019,steps=1)
    # Blank, predrilled registration plate.
    plate_c=mid+(Y*.082 if front else Y*.18)+Z*s*.077
    b.box(plate_c,(.43,.107,.023),"roadiron",.008,steps=1)
    for dx in [-.194,.194]:
        b.tube(plate_c+X*dx,plate_c+X*dx+Z*s*.021,.008,"mill",6)
    return b

def rear():
    b=Part("Stern")
    c=V((0,.61,1.979))
    rolled(b,c,X,Y,1.587,.502,.083,.073,"mint",.639,5)
    for s in [-1,1]:
        q=c+X*.632*s+Z*.054
        rolled(b,q,X,Y,.248,.187,.041,.046,"chrome",steps=4)
        rolled(b,q+Z*.026,X,Y,.223,.149,.032,.037,"taillamp",steps=3)
        rolled(b,q+Z*.035+Y*.051,X,Y,.221,.042,.016,.027,"blinker",steps=3)
        for j in range(8):
            p=q+X*.025*(j-3.5)+Z*.047
            b.tube(p-Y*.065,p+Y*.024,.0025,"motorred",4,caps=False)
    b.box((0,.731,2.053),(.694,.017,.024),"chrome")
    b.tube((0,.724,2.041),(0,.724,2.084),.024,"mill",8)
    return b


def lid(front,bent):
    pivot=HOOD if front else BOOT
    b=Part(("Hood" if front else "Boot")+("Bent" if bent else ""),pivot)
    d=-1 if front else 1
    def shape(u,v):
        x=u*2.-1.
        z=pivot.z+(1.116 if front else .717)*v*d
        half=.713-.041*v**3
        height=mix(pivot.y,.793 if front else .863,v**1.4)
        height+=(.031-.038*x*x)*sin(v*pi*.82)
        height-=abs(x)**5*.011
        if bent:
            height+=v**1.6*(.047*sin(x*5.312+.618)+.023*sin(x*12.881+v*2.841))
            height+=.04*math.exp(-((x+.073)/.514)**2)*v**3
            width=.009*sin(v*8.331)*x
            z+=v*v*.024*sin(x*5.-.664)
            half+=width
        return V((x*half,height,z))
    grid(b,'mint',24,10,shape,Y,curve=lambda u,v:.49*max(abs(u-.5)*2.,2.*abs(v-.5))**7)
    grid(b,'mintunder',16,9,lambda u,v:shape(u,v)-Y*.023,-Y,
        lambda u,v:.553+.16*sin(u*pi))
    for k in [0,1]:
        line(b,[shape(k,i/12.) for i in range(13)],.013,'mintunder',6)
        line(b,[shape(i/24.,k) for i in range(25)],.016,'mint',6)
    for k in [-1,1]:
        path=[shape(.5+k*.37,i/12)-Y*.039 for i in range(13)]
        line(b,path,.021,'roadiron',5)
        path=[shape(.5+k*.281*t/9,.036+.913*t/9)-Y*.039 for t in range(10)]
        line(b,path,.017,'roadiron',5)
        q=pivot+X*k*.514
        b.box(q-Y*.027,(.076,.046,.16),"roadiron")
    if front:
        b.box(shape(.5,.919)-Y*.046,(.11,.069,.069),'throat')
        b.torus(shape(.5,.921)-Y*.073,Z,.026,.004,'chrome',8,4)
        for k in [-1,1]:
            path=[shape(.5+k*.22,.086),shape(.5+k*.26,.094)]
            for i in range(9):
                x=.5+k*(.177+i*.017)
                b.box(shape(x,.073),(.011,.005,.073),"wiper")
    return b

def emit():
    dest=root/'Source'/'graphics'/'automobile.gd'
    def v(q):return 'Vector3(%.6f,%.6f,%.6f)'%tuple(q)
    lines=['extends RefCounted','# Matched pivots and glass outlines. Generated by Tools/art/sedan.py.']
    for name,q in [('HOOD',HOOD),('BOOT',BOOT),('EYE',HEADS),('LEFT',hinge(-1)),('RIGHT',hinge(1))]:
        lines.append('const '+name+':='+v(q))
    lines+=['const AXLES:=[%.5f,%.5f]'%AXLES,'const WINDOWS:={']
    for name,points in PANES.items():
        lines.append('\t"'+name+'":['+','.join(v(p) for p in points)+'],')
    lines+=['}']
    dest.write_text('\n'.join(lines)+'\n','utf8')

if __name__=="__main__":
    library('sedan',[fenders,cabin,face,rear,
        lambda:door(Part("Driver",hinge(-1)),-1),
        lambda:door(Part("Passenger",hinge(1)),1),
        lambda:head_lamp(False),lambda:head_lamp(True),
        lambda:bumper(True),lambda:bumper(False),
        lambda:lid(True,False),lambda:lid(True,True),
        lambda:lid(False,False),lambda:lid(False,True)],.227,28)
    emit()
