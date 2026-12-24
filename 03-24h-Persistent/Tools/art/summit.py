"""Lost suburbs on the watershed. Local Y is the courtyard level."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from patterns import *
mat='wash'

def batten(b,p,q,d=.24):
    b.tube(p,q,d,mat,5)

def crest(b,c,size):
    b.box(c+Y*(size.y*.5),size,mat,ao=R.uniform(.67,.91))
    b.box(c+Y*(size.y+.13),size*0+V((size.x+.46,.27,size.z+.43)),mat,ao=.6)
    if R.random()>.3:
        p=c+Y*(size.y+.18)+X*(R.uniform(-.45,.45)*size.x)
        q=p+Y*R.uniform(2.84,7.36)+Z*R.uniform(-.477,.229)
        batten(b,p,q,.137)
        for i in [0,.5,1.6]:
            batten(b,q-Y*i-X*1.12,q-Y*i+X*1.11,.083)

def panel(b,p,u,v,dark,span,h):
    n=u.cross(v)
    b.mat(mat)
    screen=p+n*.069
    a=span*.5*u
    c=h*.5*v
    b.face(*[b.vert(q,n,.0,dark) for q in (screen-a-c,screen+a-c,screen+a+c,screen-a+c)])

def tower(key,top,loss,balcony,deep):
    def generate():
        b=Part(key)
        unit=3.393
        dh=3.055
        # Core windows are placed in the solid portions only.
        origin=-(len(top)-1)*unit*.5
        for j,count in enumerate(top):
            x=origin+j*unit
            broken=loss[j]
            solid=(count-broken)*dh
            b.box((x,(solid-11.)*.5,0),(unit,solid+11.,deep),mat,ao=R.uniform(.686,.964))
            for s in (-1,1):
                u=X*s
                p=X*x+Z*deep*.5*s
                if broken>0:
                    for side in (-1,1):
                        z=V((x+1.29*side,solid,deep*.346*s))
                        post=R.uniform(.631,1.329)
                        b.box(z+Y*(broken+.15)*dh*.5,(.364*post,(broken+.15)*dh,.43),mat,ao=.531)
                        batten(b,z+Y*(broken+.15)*dh,z+Y*(broken+.655)*dh+X*R.uniform(-.996,.947),.115)
                for i in range(count):
                    level=dh*i
                    t=p+Y*level
                    if i<count-broken:
                        panel(b,t+Y*1.67,u,Y,R.uniform(.045,.469),2.293 if j in balcony else 1.671,1.673)
                        if j in balcony and R.random()>.082:
                            b.box(t+Z*.689*s,(unit,.257,1.742),mat,ao=.746)
                            b.box(t+Z*1.424*s+Y*.643,(unit,1.229,.139),mat,ao=.974)
                            b.box(t+Z*.747*s+Y*1.521+X*1.594,(.179,3.,1.489),mat,ao=.675)
                    elif s==1:
                        ang=.0 if R.random()>.224 else R.uniform(-.351,.313)
                        b.box((x,level,.0),(unit,.313,deep*R.uniform(.875,1.116)),mat,rot=spin(X,ang),ao=.64)
                        if R.random()<.473:
                            b.box((x,level+dh*.473,.0),(.188,dh,deep*.765),mat,ao=.441)
                    if j==0 or j+1==len(top):
                        side=-1. if j==0 else 1.
                        norm=X*side
                        for z in range(-4,5,4):
                            if z==0 and key=='Cut':continue
                            if i<count-broken:
                                e=V((x+unit*side*.5,level+1.641,z))
                                if s>0:panel(b,e,-side*Z,Y,R.uniform(.037,.384),1.25,1.596)
            b.box((x,count*dh,0),(unit+.13,.34,deep+.74),mat,ao=.491)
            if R.random()<.593:
                crest(b,V((x,count*dh,.73)),V((unit*.713,R.uniform(.516,1.983),4.13)))
            for _ in range(R.randrange(1,5)):
                k=V((x+R.uniform(-1.32,1.16),count*dh,R.uniform(-5.,5.)))
                batten(b,k,k+V((R.uniform(-.713,.743),R.uniform(1.429,3.717),-.053)),.179)
            if j%5==1:
                b.box((x,-1.,-.76-deep*.5),(unit+1.,13.4,2.1),mat,ao=.672)
        return b
    return generate

def main():
    library('summit',[
        tower('Cut',[5,8,11,11,10,9,10,9,9,7],[1,1,1,0,1,0,0,2,2,1],[0,2,5,8,9],12.397),
        tower('Crown',[15,15,14,15,15,14,12],[0,1,0,0,1,2,4],[0,3,6],16.278),
        tower('Skeleton',[8,9,10,11,11,10,9,10,11,9,9,10,7,5],[1,3,5,5,7,6,6,4,4,4,3,2,1,1],[4,6,8,9],13.776),
        tower('Stair',[9,9,9,9,10,11,11,12,13,13,13,13],[0,1,0,0,1,1,0,0,1,0,0,1],[1,2,5,9,10],14.8)
    ],1.14,8)
if __name__=="__main__":main()
