"""Apartments seen through the openings on both sides of the street.
The depth is limited to just under the width of one bay, so the two rooms
at an outside corner can be lit independently without intersecting.
"""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from panels import *
colors.update(dict(blindspot="181510",teacup="dbc589",drape="bba98b",
            tired="857057",cabinetry="64462c",scuffed="927346",dry="77663a",wick="d0a259"))

def room():
    b=Part('Socket')
    d=-2.936
    a,c=-1.574,1.574
    low=.04
    high=PH-.116
    target=V((0,1.57,-1.23))
    for p,q in [(V((a,0,-.013)),V((a,0,d))), (V((c,0,d)),V((c,0,-.013)))]:
        flat(b,[p+Y*low,p+Y*high,q+Y*high,q+Y*low],'wallpaper',target-p,.494)
    for h in [low,high]:
        flat(b,[(a,h,-.01),(a,h,d),(c,h,d),(c,h,-.01)],'wallpaper',target-V((0,h,0)),.648)
    rect(b,a,c,low,high,d,'wallpaper',.395)
    # A door that has lost its leaf.
    rect(b,-1.334,-.482,low,2.185,d+.017,'blindspot',.481)
    frame(b,(-1.379,-.426,low,2.243),d+.074,.076,.061,'cabinetry')
    b.box((.0,2.802,d+.035),(3.141,.089,.073),'scuffed')
    b.box((.522,.12,d+.036),(1.983,.111,.066),'cabinetry')
    b.box((.962,.578,d+.137),(.674,1.018,.233),'cabinetry')
    return b


def chandelier():
    b=Part('Petals')
    c=V((.311,2.079,-1.747))
    b.tube(c+Y*.736,c+Y*.867,.092,'pot',9,.113)
    b.tube(c+Y*.21,c+Y*.75,.007,'braid',6)
    b.tube(c+Y*.152,c+Y*.281,.028,'brass',7,.026)
    b.orb(c+Y*.064,(.061,.077,.061),'wick',9,5)
    b.tube(c-Y*.063,c+Y*.187,.229,'tired',12,.116,caps=False)
    for h,r in [(-.063,.231),(.187,.117)]:
        b.torus(c+Y*h,Y,r,.008,'scuffed',12,4)
        for i in range(12):
            q=V((cos(tau*i/12),0,sin(tau*i/12)))
            b.tube(c+q*.232-Y*.064,c+q*.116+Y*.184,.005,'scuffed',4,caps=False)
            b.tube(c+q*.232-Y*.062,c+q*.23-Y*.112,.007,'tired',4,.012)
    return b

def wardrobe():
    b=Part('Buffet')
    a=V((.465,0,-2.253))
    b.box(a+Y*1.133,(1.452,2.086,.368),'cabinetry',.019,steps=1)
    b.box(a+Y*2.169,(1.514,.067,.404),'scuffed',.012,steps=1)
    for dx in [-.344,.344]:
        c=a+X*dx+Z*.207
        b.box(c+Y*.52,(.646,.814,.049),'scuffed')
        b.box(c+Y*.52+Z*.024,(.558,.64,.039),'cabinetry')
        b.box(c+Y*1.531,(.642,1.172,.043),'blindspot')
        for h in [1.01,1.335,1.685,2.057]:
            b.box(c+Y*h+Z*.041,(.626,.033,.112),'cabinetry')
        if dx>0:
            b.box(c+Y*1.612+Z*.096,(.637,1.082,.021),'oldglass')
        for h in [.946,1.117]:
            b.tube(c+Y*h-X*(dx*.87),c+Y*h-X*(dx*.87)+Z*.066,.017,'brass',6,.026)
        for h,count in [(1.029,4),(1.349,5),(1.702,4)]:
            dx0=R.uniform(-.272,-.179)
            for i in range(count):
                height=R.uniform(.156,.325)-.074*(h==1.029)
                p=c+Y*(h+height*.5)+X*dx0+Z*.064
                b.box(p,(.051,height,.073),R.choice(['scuffed','cabinetry','tired']),rot=spin(Z,R.uniform(-.082,.056)))
                b.box(p+Y*.04+Z*.032,(.048,.013,.012),'wick')
                dx0+=.062
    return b

def drapery(seq):
    b=Part('Curtain'+str(seq))
    rng=random.Random(301+seq)
    def cloth(side,start,width,stop,length,freedom,tear):
        b.mat("drape")
        segments=23
        rows=[]
        # Every vertical thread is a strip, with a folded top and a frayed bottom.
        holes={}
        for i in range(tear):
            base=rng.randint(1,segments-1)
            holes[base]=rng.randint(2,7)
        waves=rng.uniform(3.12,4.67)
        for j in range(12):
            t=j/11.
            r=[]
            for i in range(segments+1):
                u=i/segments
                f=waves*tau*u+.823*sin(4.37*t+2.35*u+seq)
                out=freedom*t**1.59
                rise=(rng.uniform(-.057,.114)+sin(u*6.66)*.141)*t**7 if tear else .0
                x=(start-width*u-t*.173*width*(.69-u)+stop*t**1.55*u)*side
                y=2.547-t*length+.054*sin(u*6.94)*t+.038*cos(f)*t+rise
                z=-.483+.063*sin(f)+.017*sin(f*2.1)-t*.086+out*(.29+.17*cos(u*3.1+t*4.12))
                r.append(b.vert((x,y,z),None,t,.549+.19*sin(f-.97)+.198*t,.071+.86*u))
            rows.append(r)
        for j in range(11):
            a,c=rows[j:j+2]
            for i in range(segments):
                if j>=11-holes.get(i,0):continue
                ids=[a[i],a[i+1],c[i+1],c[i]]
                b.face(*(ids if side>0 else ids[::-1]))
    pole=V((0,2.566,-.473))
    b.tube(pole-X*1.21,pole+X*1.21,.017,'scuffed',7)
    if seq==0:
        cloth(-1,1.033,.693,.247,1.48,.668,5)
        cloth(1,1.041,.542,.26,2.153,.531,4)
    elif seq==1:
        cloth(-1,1.027,1.178,.533,2.268,1.24,5)
    elif seq==2:
        cloth(1,1.073,.821,.26,1.816,.453,3)
    elif seq==3:
        cloth(1,1.028,.938,.102,2.083,.174,0)
        cloth(-1,1.048,.971,.377,2.189,.23,1)
    else:
        cloth(1,.771,.62,.22,1.034,.519,8)
    return b


def sill_contents(seq):
    b=Part('Sill'+str(seq))
    rng=random.Random(96867+seq)
    def jarcup(x,r,h,k,lid=True,handle=False):
        p=V((x,.0,-.331+r*.3))
        b.tube(p,p+Y*h,r,k,10,r*.983,.003)
        b.tube(p+Y*h*.871,p+Y*h*1.08,r*.97,k,10,r*.754)
        if lid:
            b.tube(p+Y*h*1.07,p+Y*h*1.121,r*.82,'nut',10)
        else:
            b.tube(p+Y*h*1.057,p+Y*h*1.08,r*.731,'blindspot',10)
        b.torus(p+Y*.018,Y,r,.003,k,10,4)
        if handle:b.torus(p+X*r+Y*h*.53,Z,r*.62,.005,k,11,4,oval=.758)
    if seq==0:
        for i in range(6):
            jarcup((i-2.82)*.167+.224,.068,rng.uniform(.135,.243),'oldglass',i%2==0)
        jarcup(-.573,.098,.297,"oldglass",False)
    elif seq==1:
        for n in range(6):
            p=V((-.368+rng.uniform(-.064,.034),.019+.039*n,-.372))
            rot=spin(Y,rng.uniform(-.136,.174))
            w=rng.uniform(.25,.354)
            b.box(p,(w,.027,.206),'tired',rot=rot)
            for s in [-1,1]:
                b.box(p+Y*(.015*s),(w+.011,.005,.213),'scuffed' if n%2 else 'cabinetry',rot=rot)
            b.box(p+rot@V((-w*.492,0,0)),(.016,.039,.216),'cabinetry',rot=rot)
        # One surviving flowerpot with dry leaves pointing towards the sun.
        c=V((.207,.0,-.371))
        b.tube(c,c+Y*.169,.073,'pottery',12,.107)
        b.tube(c+Y*.144,c+Y*.189,.118,'pottery',12,.114)
        b.tube(c+Y*.183,c+Y*.196,.105,'blindspot',12)
        for j in range(16):
            p=c+Y*.193
            r=spin(Y,j*2.39)
            h=rng.uniform(.063,.308)
            q=p+Y*h+(r@X)*(.048+rng.uniform(.0,.145))
            b.tube(p,q,.003,'dry',4,.0025,caps=False)
            mids=(p+q)*.5
            wing=(r@Z)*.038
            end=q+r@V((.074,-.068,.0))
            flat(b,[q,mids-wing,end],'dry',Y)
            flat(b,[q,end,mids+wing],'dry',Y)
        jarcup(.563,.047,.093,'teacup',False,True)
    elif seq==2:
        # A photograph with a fading, featureless silhouette.
        basis=spin(Y,.251)@spin(X,-.347)@spin(Z,.058)
        c=V((-.172,.145,-.31))
        for dx in [-.114,.114]:
            b.box(c+basis@X*dx,(.016,.303,.019),'cabinetry',rot=basis)
        for h in [-.142,.142]:
            b.box(c+basis@Y*h,(.216,.018,.019),'scuffed',rot=basis)
        b.box(c,(.214,.274,.009),'tired',rot=basis)
        b.orb(c+basis@V((0,.026,.008)),(.056,.076,.006),'scuffed',10,7,basis)
        b.orb(c+basis@V((.0,-.082,.008)),(.094,.052,.006),'cabinetry',10,7,basis)
        jarcup(.309,.048,.118,'teacup',False,True)
        jarcup(.493,.066,.132,'oldglass')
    else:
        for i in range(3):
            jarcup(-.386+.217*i,.078,.147,'teacup',False,i==1)
    return b

if __name__=="__main__":
    library('bedsit',[room,chandelier,wardrobe]+[lambda i=i:drapery(i) for i in range(5)]+
            [lambda j=j:sill_contents(j) for j in range(4)],.287,24)
