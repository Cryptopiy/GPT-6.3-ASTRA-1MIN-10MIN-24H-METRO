"""Cantilever balconies, sheet-metal siding and home-built rain screens.
Bases are in metres above the balcony door sill. +Z points into the yard.
"""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from panels import *
colors.update(dict(cement="6e685f",slats="836143",ribbed="775945",current="446158",cladding="718783",
                      marine="395b71",dish="b6aea4",concrete="756863"))
EXTENT=1.437
FRONT=1.215
FRAME=1.147

def slab():
    b=Part("Overhang")
    # Two distinct drip lines, one in the base slab and one under the rail.
    b.box((0,.027,.598),(2.946,.167,1.377),"concrete",.019,steps=1)
    b.box((0,.107,.622),(2.937,.031,1.329),"cement",.009,steps=1)
    b.box((0,-.074,.588),(2.821,.059,1.249),"cement",.008,steps=1)
    for s in [-1,1]:
        b.box((1.368*s,-.059,.586),(.067,.041,1.279),"current")
        q=V((1.12*s,-.102,.404))
        b.box(q,(.056,.022,.833),"current")
        b.box(q-Y*.027,(.018,.043,.811),"slats")
    b.box((0,-.07,1.241),(2.863,.042,.054),"current")
    return b

def siding(b,a,c,n,skin,low=.164,high=1.067,sag=.0):
    a,c,n=V(a),V(c),V(n)
    b.mat(skin)
    rows=[]
    for j in [0,1]:
        row=[]
        for i in range(4*int((a-c).length/.117)+1):
            t=i/(4*int((a-c).length/.117))
            bend=(.0 if i%4 in [0,1] else .024)
            bulge=sin(t*pi)*sag
            y=(high if j else low)-.47*bulge-.121*sag*t
            p=a.lerp(c,t)+n*(.017+bend+bulge*(.34 if j else 1.))+Y*y
            row.append(b.vert(p,None,.58 if i%2 else .11,.632+.24*j))
        rows.append(row)
    b.connect(rows,False, (c-a).cross(Y).dot(n)<0)


def railing(sequence):
    b=Part("Parapet"+str(sequence))
    rng=random.Random(72917+sequence)
    skin=["ribbed","cladding","marine","current","ribbed","marine"][sequence]
    corners=[V((x,0,z)) for x,z in [(-EXTENT,-.031),(-EXTENT,FRONT),(EXTENT,FRONT),(EXTENT,-.031)]]
    for j in range(3):
        q,p=corners[j:j+2]
        n=[-X,Z,X][j]
        ang=.0 if j==1 else pi/2
        w=(p-q).length
        broken=sequence==4 and j==1
        # Flat bar rail, square posts, flange at the attachment.
        below=.219
        for h in [below,1.038,FRAME]:
            if broken and h>1.:
                b.tube(q+Y*h,X*.019+Y*(h-.138)+Z*1.391,.02,'current',5)
                b.tube(p+Y*h,X*.795+Y*(h-.084)+Z*1.164,.02,'current',5)
            else:
                size=(w+.021,.042,.054) if h==FRAME else (w+.017,.024,.038)
                b.box(q.lerp(p,.5)+Y*h,size,'slats' if h==FRAME else 'current',rot=spin(Y,ang))
        num=4 if j==1 else 2
        for i in range(num):
            base=q.lerp(p,i/num)
            tip=base+Y*(FRAME+.014)
            if broken and i==num//2:tip+=Z*.174-Y*.127
            b.tube(base+Y*.089,tip,.024,'current',5)
            b.box(base+Y*.142,(.083,.062,.083),'ribbed')
        pickets=sequence in [3,5] or (j!=1 and sequence==1)
        if pickets or broken:
            num=21 if j==1 else 9
            for i in range(num):
                if broken and 9<i<15:continue
                base=q.lerp(p,(i+.5)/num)
                tilt=rng.uniform(-.041,.039)
                bend=V((tilt,.0,.0)) if j==1 else V((0,0,tilt))
                tip=base+Y*1.042+bend
                if broken and 7<i<11: tip+=Z*.219-Y*.174
                b.tube(base+Y*below,tip,.009,'current',4,caps=False)
                if i%2==0 and sequence==3:
                    b.torus(base+Y*.662,n,.066,.007,'slats',7,4,oval=1.911)
        if not pickets:
            if broken:
                siding(b,q,q.lerp(p,.431),n,skin,.081,1.064,.203)
                siding(b,p.lerp(q,.21),p,n,'cladding',.173,1.018,.036)
            else:
                siding(b,q,p,n,skin,.172,1.111 if sequence!=2 else .989,.066 if sequence==0 else .015)
        elif sequence==5 and j==1:
            siding(b,q,q.lerp(p,.622),n,skin,.173,.966,.05)
    if sequence in [0,2]:
        for dx in [-.886,.798]:
            p=X*dx+Z*1.317+Y*1.083
            b.tube(p,p-Y*.216,.023,'current',4,.026)
            b.box(p+Z*.153-Y*.183,(.057,.029,.317),'current')
        b.box((-.071,.931,1.495),(2.046,.118,.217),'slats')
        b.box((-.071,1.007,1.495),(2.071,.04,.241),'ribbed')
        b.box((-.071,1.023,1.495),(2.002,.049,.186),'blindspot')
        for s in [-1,1]:
            for j in range(5):
                x=s*rng.uniform(.134,.854)
                p=V((x,1.017,1.518))
                q=p+V((rng.uniform(-.084,.124),rng.uniform(.053,.21),rng.uniform(-.054,.114)))
                b.tube(p,q,.005,'dry',4,.002,caps=False)
    return b


def screen(case):
    b=Part("Sunroom"+str(case))
    rng=random.Random(9386+case)
    shade=['flaked','fenestration','agedwood'][case]
    # Four to five individual casements on the front and two on the sides.
    for i in [0,-1,1]:
        pivot=V((0,0,FRONT)) if i==0 else V((i*EXTENT,0,FRONT*.5))
        lo=FRAME+.021
        hi=PH-.116
        start=len(b.pts)
        width=2.*EXTENT if i==0 else FRONT
        bounds=(-width*.5,width*.5,lo,hi)
        frame(b,bounds,.047,.061,.084,shade)
        count=4+(case==1) if i==0 else 2
        for j in range(count):
            left=width*(j/count-.5)
            right=left+width/count
            if j>0:b.box((left,(lo+hi)*.5,.008),(.043,hi-lo,.077),shade)
            if case==2 and j==2:continue
            base=lo+.063
            top=hi-.071
            l=left+.025+(.033 if j==0 else .0)
            r=right-.025-(.033 if j==count-1 else .0)
            if case==0:
                b.box(((l+r)*.5,top-.312,.012),(r-l,.031,.061),shade)
                fractures(b,(l,r,top-.316,top),.021,'complete' if j%3!=0 else 'lost',rng)
                top-=.328
            if i==0 and j==1:
                b.tube((l,base,.041),(r,top,.061),.018,'slats',5)
            mode=rng.choice(['complete','lost','holes','holes']) if case<2 else rng.choice(['holes','lost','empty'])
            fractures(b,(l,r,base,top),.0,mode,rng)
        # The lean is deliberate in the dilapidated wooden enclosure.
        basis=spin(Y,i*pi*.5)@spin(Z,.058 if case==2 and i==0 else .0)
        pivot+=Y*lo
        for n in range(start,len(b.pts)):
            x,y,z=b.pts[n]
            b.pts[n]=xyz(pivot+basis@(V((x,z,-y))-Y*lo))
            x,y,z=b.ns[n]
            b.ns[n]=xyz(basis@V((x,z,-y)))
    return b

def aerial():
    b=Part('Receiver')
    # A shallow spun metal dish. The pole and arm are attached to the rail.
    b.box((0,.0,.013),(.148,.301,.076),'current')
    b.path([(0,0,0),(0,0,.307),(.0,.292,.307)],.021,'galvanized',6)
    p=V((0,.277,.348))
    d=V((-.232,.637,.663)).normalized()
    u,v=perps(d,Y)
    b.mat('dish')
    for s in [1,-1]:
        rings=[]
        for j in range(7):
            r=.017+j*.0595
            z=(r/.37)**2*.089+(.0 if s==1 else -.012)
            ring=[]
            for k in range(23):
                a=tau*k/23.
                q=u*cos(a)+v*sin(a)
                ring.append(b.vert(p+q*r+d*z,(d-q*(r*1.382))*s,.092,.776))
            rings.append(ring)
        b.connect(rings,reverse=s>0)
    b.torus(p+d*.086,d,.374,.013,'nut',23,5)
    b.tube(p-d*.06,p+d*.019,.071,'current',9)
    b.path([p-d*.074,p-u*.37,p-u*.446+d*.127,p+d*.38-u*.086],.013,'galvanized',6)
    b.tube(p+d*.301-u*.086,p+d*.407-u*.086,.044,'pot',7,.05)
    b.path([(0,-.015,.009),(.094,-.416,.24),(.22,-.397,.192),p+d*.391-u*.137],.006,'braid',4)
    return b

def tv():
    b=Part('Array')
    p=V((0,0,.0))
    c=V((.083,1.138,.284))
    b.box(p,(.113,.213,.047),'current')
    b.tube(p,c,.014,'galvanized',6)
    d=V((.935,.261,.462)).normalized()
    u=d.cross(Y)
    b.tube(c-d*.527,c+d*.559,.018,'galvanized',7)
    for j in range(8):
        q=c+d*(.142*j-.464)
        r=.48-j*.032
        b.tube(q-u*r,q+u*r,.008,'nut',4)
    b.path([c,c-d*.36,c-d*.572-Y*.59,p+X*.082-Y*.328,p],.008,'braid',4)
    return b

if __name__=="__main__":
    library('balconies',[slab,aerial,tv]+[lambda i=i:railing(i) for i in range(6)]+
            [lambda j=j:screen(j) for j in range(3)],.303,23)
