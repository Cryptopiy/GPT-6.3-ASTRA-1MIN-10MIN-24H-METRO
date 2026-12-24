"""Independently articulated, detachable shell vanes of the Bellringer.
UV and UV2 hold undeformed positions. Red and blue vertex channels are
longitudinal and transverse coordinates on each fluted valve.
"""
from forge import *
import math,random

def carve(factory,bones,curve,detail,weights):
    bundles=[]
    colors.update({"valve":"B5956A","valve_lip":"76522E","valve_inner":"715E46"})
    for sign,side in [(-1,"L"),(1,"R")]:
        for layer in range(3):
            key=side+str(layer)
            name="Valve"+key
            pivot=V((sign*(.549+layer*.095),1.457-layer*.044,-.847+layer*.132))
            bones[name]=("Head",pivot)
            part=factory("Plate"+key)
            part.on(name)
            arrive=shell(part,sign,layer,curve)
            web(detail,weights,name,sign,layer,arrive)
            bundles.append(part)
    return bundles

def shell(p,side,k,curve):
    randomizer=random.Random(74183+k*109+side*7)
    seed=randomizer.random()*5.331
    xs=[.221,.342,.504,.554,.528,.455,.379,.304]
    ys=[.711,.922,1.189,1.462,1.67,1.831,1.968,2.079]
    zs=[-1.026,-1.053,-.949,-.881,-.823,-.759,-.713,-.66]
    path=[]
    for i,(x,y,z) in enumerate(zip(xs,ys,zs)):
        ratio=i/(len(xs)-1)
        x+=k*(.082+.049*sin(ratio*pi))-.021*k*ratio
        y-=k*(.007+.141*ratio)+side*.012
        z+=k*(.112+.049*sin(ratio*pi))
        v=randomizer.uniform
        path.append(V(((x+v(-.009,.009))*side,y+v(-.008,.008),z+v(-.017,.017))))
    notches=[]
    for s in [-1,1]:
        for j in range(6):
            depth=randomizer.uniform(.02,.13)
            width=randomizer.uniform(.006,.021)
            if j==0 and s==1:
                depth=.318 if k==1 else .27
                width=.022
            notches.append((s,randomizer.uniform(.19,.879),width,depth))
    def point(t,u,back):
        profile=sin(pi*t)**.635
        width=profile*(.165+.059*sin(t*pi*3.89-1.251)+.013*sin(t*24.-seed))
        width*=1.-k*.071
        # The hinge and the chipped leading edge are not concentric ellipses.
        bites=sum(depth*max(0.,1.-abs((t-age)/thick)) for face,age,thick,depth in notches if u*face>0.)
        corrugated=.039*sin(t*60.-seed)+.012*sin(t*131.-seed*3.913)+.012*cos(t*201.)
        f=u*(1.+(corrugated-bites)*abs(u)**3.6)
        c=curve(path,t)
        # Three rounded keels and two finer growth lips.
        relief=.0068*cos(f*pi*3.2+t*1.193)+.0031*sin(f*21.+t*7.9+seed)
        ridge=.0147*max(.0,cos(f*pi*3.21+.53*sin(t*3.)+.121*sin(7.*t)))**3.8
        ripple=.0029*sin(t*135.+7.*f+.781*sin(t*41.+f*1.44))
        bend=(1.-f*f)*.054+(.024 if k==0 else .015)*sin(2.6*t+.47)
        outer=bend+relief+ridge+ripple
        depth=outer*profile*(1.-.286*back)
        lateral=width*f
        v=V((.878*side,-.57+1.23*t-.194*sin(t*8.+.67*k),.746+.196*t))
        normal=V((side*.556,.16*(.53-t),-.83))
        pitch=.032*sin(t*4.18+.31*k)*profile
        c+=v*lateral+normal*(depth-back*(.027+.027*profile))+Y*pitch
        return c
    height=56
    width=25
    def vert(t,u,d,ambient):
        return p.vert(point(t,u,d),None,t,ambient,u*.5+.5)
    sheets=[]
    for face in [0.,1.]:
        strips=[]
        p.mat("valve" if face==0. else "valve_inner")
        for i in range(height):
            t=.003+.994*i/(height-1)
            row=[]
            for j in range(width):
                u=2*j/(width-1)-1
                row.append(vert(t,u,face,(.984-.061*k)*(.914+.066*cos(u*5.)+.026*sin(t*9.))))
            strips.append(row)
        p.connect(strips,False,(side>0)!=(face>0.))
        sheets.append(strips)
    p.mat("valve_lip")
    for direction in [-1.,1.]:
        strips=[]
        for i in range(height):
            t=.003+.994*i/(height-1)
            strips.append([vert(t,direction,d,.943) for d in [0.,1.]])
        p.connect(strips,False,direction*side>0)
        strips=[]
        t=.003 if direction<0 else .997
        for j in range(width):
            u=2*j/(width-1)-1.
            strips.append([vert(t,u,d,.782) for d in [0.,1.]])
        p.connect(strips,False,direction*side<0)
    # A thin raised rim curves back into the base of each vane.
    for u in [-.988,.97]:
        points=[point(.008+.985*i/(height-1),u,0.) for i in range(height)]
        p.sweep([(v,.00621*(.713+.291*sin(pi*i/height))*(1.+.117*sin(i*1.97+seed))) for i,v in enumerate(points)],"suture",6)

    return point

def web(p,weights,key,s,k,arrive):
    """Pleated adductor between the bony cheek and the flexible edge.
    The hard face can fracture. All of these vertices stay with the
    retracting muscle even at the outermost ring on the blade.
    """
    colors.update({"adductor":"914337"})
    p.mat("adductor")
    def cell(t,f):
        height=.204+.534*t
        if k==1:height=.223+.447*t
        if k==2:height=.319+.356*t
        angle=2.46*t+.193*k
        u=.282+.184*sin(angle)-.117*t+.091*sin(4.91*t+.84*k)
        tip=arrive(height,u,.667)
        root=V((s*(.302+.074*k+.016*cos(t*4.732)),
                1.306+.438*t-.039*k,
                -.766+.103*k+.029*sin(t*pi)+.026*cos(t*7.32)))
        # The folds run lengthwise like the fibres inside the mouth.
        out=axis((s*.832,.018*cos(t*5.),.558))
        cross=axis((s*.558,.0,-.832))
        d0=sin(pi*f)
        angle=t*5.31+.041*sin(f*pi*1.711+.33*k)
        ribs=max(.0,cos(angle*tau))**3.71
        taut=1.-abs(2.*t-1.)**2.12
        pos=root.lerp(tip,f)
        pos+=out*d0*(.061+.027*ribs+.029*(1.-taut))
        pos+=cross*d0*(.012*sin(t*16.72-.93*k)+.009*sin(t*32.))
        pos-=Y*d0*(.026+.054*(2.*t-1.))
        return pos,out,ribs
    def bind(i,n):
        label=key+"_cord"+str(i)
        w=i/n
        weights[label]=lambda q,a=w,b=key:[("Head",1.-a),(b,a)]
        p.on(label)
        return w
    nx=13 if k==0 else 9
    ny=38 if k==0 else 31
    sheet=[]
    for i in range(nx+1):
        f=bind(i,nx)
        row=[]
        for j in range(ny+1):
            t=j/ny
            pos,normal,r=cell(t,f)
            row.append(p.vert(pos,None,f,1.+r*.171,t))
        sheet.append(row)
    p.connect(sheet,False,s<0)
    # Thick elastic margins and two branching cables. Each cross-section
    # follows the same pair of bones as its neighbours on the membrane.
    for strand,(u,r) in enumerate([(.0,.0341),(1.,.026),(.378,.014),(.752,.0118)]):
        if k==2 and strand>=2:continue
        ribs=[]
        for i in range(nx+1):
            f=bind(i,nx)
            t=u+.021*sin(6.34*f+.391*strand) if strand>1 else u
            pos,out,groove=cell(t,f)
            radius=r*(1.-k*.161)*(1.24-.456*sin(pi*f)+.088*sin(9.*f+.431*k))
            row=[]
            ring=9 if strand<2 else 6
            for j in range(ring):
                a=tau*j/ring
                offset=(out*cos(a)+Y*sin(a))*radius
                row.append(p.vert(pos+offset,None,f,.962,t))
            ribs.append(row)
        p.connect(ribs,True,s>0)
