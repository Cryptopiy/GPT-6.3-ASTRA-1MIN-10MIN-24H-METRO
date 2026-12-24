"""Travelling portal cranes, grab hook and a scuttled collier."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from harbor import *

def portal(b):
    h=9.68
    for s in (-1,1):
        for t in (-1,1):
            p=V((s*4.827,.771,t*3.093))
            q=V((s*2.114,h,t*2.143))
            beam(b,p,q,.891,.766,'ashsteel')
            beam(b,p+Y*.1,q+Z*.227*t,.319,.876,'belt')
            b.box(p,(2.214,.671,1.173),'cinder')
            for k in (-1,1):
                a=p+X*(k*.619)-Y*.33
                b.tube(a-Z*.451,a+Z*.451,.53,'smoke',10)
                b.tube(a-Z*.55,a+Z*.55,.194,'ashsteel',8)
            beam(b,p+Y*.171,q-Y*2.14-X*4.297*s,.187,.213,'cinder')
            beam(b,p+Y*.49,q-Y*2.113-Z*4.167*t,.226,.237,'ashsteel')
            b.box((.0,1.778,t*3.063),(9.3,.274,.261),'cinder')
            b.box((s*4.656,1.739,.0),(.366,.281,6.167),'cinder')
    for s in (-1,1):
        p=V((.0,6.823,s*2.516))
        b.box(p,(6.47,.653,.517),'ashsteel')
        b.box((s*3.08,6.823,.0),(.472,.679,5.208),'ashsteel')
        for k in (-1,1):
            beam(b,p+X*(k*2.16),p+X*(k*3.677)-Y*1.713,.297,.442,'ashsteel')
            beam(b,p+X*(k*2.316),p-X*(k*2.083)+Y*2.783,.188,.243,'ashsteel')
    b.box((0,h,.0),(7.231,.757,6.576),'ashsteel')
    b.box((0,h+.164,0),(8.542,.182,7.72),'belt')
    for k in (-1.,1.):
        rail(b,V((-4.08,10.,3.672*k)),V((4.08,10.,3.672*k)),1.221)
        rail(b,V((4.061*k,10.,-3.672)),V((4.061*k,10.,3.672)),1.221)
    b.tube(Y*9.953,Y*11.52,2.38,'cinder',20,2.056)
    b.tube(Y*10.36,Y*10.862,2.621,'ashsteel',20)
    # Back access ladder.
    for d in (-1,1):
        a=V((-4.717,1.317,-3.452+d*.526))
        beam(b,a,V((-3.83,10.96,-3.327+d*.526)),.116,.138,'keyplate')
    for j in range(20):
        q=V((-4.716+.043*j,1.31+.451*j,-3.348))
        beam(b,q-Z*.571,q+Z*.571,.089,.129,'ashsteel')

def house(b):
    b.box((-.468,11.682,0),(9.631,.601,6.336),'cinder')
    b.box((-1.653,13.469,.0),(7.583,3.664,5.617),'belt')
    gable(b,(-1.653,15.284,.0),7.931,5.853,.646,'ashsteel')
    for x in [-4.449,-2.681,-.931,.824]:
        for s in [-1,1]:
            frames(b,(x,14.286,s*2.993),s*X,Y,1.372,1.183,2,2)
            b.box((x+.829,13.651,2.956*s),(.23,3.224,.216),'ashsteel')
    b.box((3.301,13.452,2.12),(2.764,3.687,2.256),'keyplate')
    b.box((3.301,15.337,2.12),(3.029,.184,2.461),'cinder')
    frames(b,(3.252,14.253,3.441),X,Y,2.418,1.622,3,2)
    frames(b,(4.832,14.253,2.127),-Z,Y,1.926,1.642,2,2)
    rail(b,V((4.941,11.931,.572)),V((4.941,11.931,3.499)),1.127)
    # Hanging counterweight at the tail.
    for x in [-5.347,-4.862]:
        b.box((x,11.523,.0),(.41,2.163,4.217),'smoke')
def pulley(b,p,r=.527):
    p=V(p)
    b.tube(p-Z*.169,p+Z*.169,r*.723,'smoke',12)
    for k in [-1,1]:
        b.tube(p+Z*.113*k,p+Z*.191*k,r,'ashsteel',14)
    b.tube(p-Z*.266,p+Z*.266,r*.293,'keyplate',8)

def crane(low=False):
    b=Part('Grain' if low else 'Coal')
    portal(b)
    house(b)
    # Walking beam made of four continuous angles with triangular lacing.
    p=V((2.683,13.826,-.781))
    end=V((22.967,23.714,-.781)) if low else V((14.61,32.88,-.781))
    b.tube(p-Z*2.831,p+Z*2.041,.411,'smoke',12)
    axis1=axis(end-p)
    v=Z.cross(axis1)
    n=11
    def q(i,s,d):
        t=i/n
        wide=(1.-abs(2.*t-1.)**3)*.661+.458
        return p.lerp(end,t)+v*s*wide+Z*d*wide*.82
    for i in range(n):
        for s in (-1,1):
            a,c=q(i,s,-1),q(i,s,1)
            beam(b,a,c,.171,.143,'ashsteel')
            for k in (-1,1):
                beam(b,q(i,s,k),q(i+1,s,k),.218,.191,'ashsteel')
            side=1 if i%2 else -1
            beam(b,q(i,-side,s),q(i+1,side,s),.133,.118,'cinder')
            beam(b,q(i,s,side),q(i+1,s,-side),.137,.128,'belt')
    d=V((-2.52,20.916,-.533))
    for k in [-1,1]:
        a=d+Z*1.11*k
        for sign in (-1,1):
            beam(b,a,d+V((sign*2.368,-5.629,1.453*k)),.247,.317,'belt')
        beam(b,a,d+V((1.563,-5.843,-1.443*k)),.137,.134,'ashsteel')
        for z in [-.363,.464]:
            pulley(b,a+Z*z,.639)
        for t in [-.22,.171]:
            cable(b,a+Y*.371+Z*t,end+Y*.489+Z*(.588*k+t),.172,.057)
        cable(b,a,q(5,1,k),.251,.077)
        beam(b,a,a-X*1.27,.237,.307,'ashsteel')
        cable(b,a-X*.966,(-4.913,14.347,k*2.041),.13,.061)
    beam(b,d-Z*1.524,d+Z*1.524,.462)
    beam(b,end-Z*1.201,end+Z*1.201,.287)
    # Block and chain. Hook follows the same vertical line regardless of jib pitch.
    bottom=end-Y*(11.614 if low else 12.611)
    for k in (-1,1):
        pulley(b,end+Z*.633*k,.551)
        for side in (-1,1):
            a=end+Z*(k*.627)+X*(side*.448)
            c=bottom+Z*(k*.216)+X*(side*.372)
            b.tube(a,c,.066,'smoke',5)
    pulley(b,bottom,.533)
    b.box(bottom-Y*.461,(.743,1.176,.886),'keyplate',.194,steps=1)
    b.tube(bottom-Y*.97,bottom-Y*1.882,.157,'cinder',8)
    c=bottom-Y*2.057+X*.218
    b.path([bottom-Y*1.513,c+V((-.432,.279,0)),c-X*.563,c+V((-.436,-.467,.0)),c-Y*.586,c+V((.412,-.321,.0)),c+V((.538,.112,.0))],.144,'smoke',7,Z)
    return b


def collier():
    b=Part("Collier")
    u=[(-21.,1.623),(-20.073,3.713),(-14.63,4.104),(17.65,4.107),(20.393,2.911),(20.878,.0),(20.393,-2.911),(17.65,-4.107),(-14.63,-4.104),(-20.073,-3.713),(-21.,-1.623)]
    rows=[]
    b.mat("belt")
    for x,y,z in [(.887,-2.821,.873),(.963,-1.47,.964),(1.,1.81,1.)]:
        rows.append([b.vert((i*x,y,j*z)) for i,j in u])
    b.connect(rows)
    b.face(*rows[-1])
    for a,c in zip(u,u[1:]+[u[0]]):
        beam(b,(a[0],1.763,a[1]),(c[0],1.763,c[1]),.307,.347,'smoke')
    for s in (-1,1):
        for i in range(10):
            q=V((-16.+3.47*i,.768,s*4.116))
            b.torus(q,Z,.471,.106,'smoke',10,5)
        b.box((-3.634,2.124,3.574*s),(28.031,.869,.174),'cinder')
    b.box((13.467,3.416,.0),(6.344,3.621,6.163),'blastbrick')
    b.box((13.467,5.234,.0),(6.927,.216,6.344),'ashsteel')
    b.box((12.914,6.11,.0),(4.447,2.152,4.471),'belt')
    b.box((12.913,7.297,.0),(5.117,.223,5.09),'cinder')
    for s in (-1,1):
        frames(b,(13.467,4.113,s*3.273),s*X,Y,5.479,1.257,6,1)
        frames(b,(12.917,6.477,s*2.412),s*X,Y,4.018,1.069,4,1)
    b.tube((16.527,3.933,.0),(16.527,7.298,.0),.613,'smoke',8,.517)
    for i in range(11):
        b.orb((-15.47+2.106*i,R.uniform(1.78,2.29),R.uniform(-.476,.312)),(R.uniform(2.2,3.64),R.uniform(.84,1.677),R.uniform(1.817,3.39)),'smoke',9,5,spin(Y,R.uniform(-.24,.24)))
    return b
if __name__=="__main__":
    library('portwork',[crane,lambda:crane(True),collier],.77,22)
