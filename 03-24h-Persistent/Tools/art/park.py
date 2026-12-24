"""Fencing salvaged from the small waterside garden.
X along the boundary, +Z to the pavement. Bay between pier axes: 2.45 metres.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from decay import *

def spike(b,at,direction):
    d=axis(direction)
    u=axis(d.cross(Z))
    if u.length<.05:u=X
    v=axis(d.cross(u))
    b.tube(at-d*.036,at+d*.028,.026,'fence',7,.028,.004)
    b.tube(at+d*.006,at+d*.028,.033,'edgeiron',7,.031,.003)
    rings=[]
    b.mat('fence')
    for h,r,e in [(.028,.021,.0),(.09,.044,.742),(.194,.003,.417)]:
        row=[]
        for i in range(4):
            q=at+h*d+r*(u*cos(pi*.5*i)+v*.563*sin(pi*.5*i))
            row.append(b.vert(q,None,e,.893))
        rings.append(row)
    b.connect(rings)
    b.face(*rings[-1])

def scroll(b,c,side=1,fac=1.):
    points=[]
    for i in range(21):
        t=i/20
        a=-.5*pi+t*tau*1.135
        r=(.138-.117*t)*fac
        points.append(c+r*(X*cos(a)*side+Y*sin(a)))
    b.path(points,.0093*fac,'fence',5,up=Z)
    b.orb(points[-1],V((.016,.016,.012))*fac,'nut',8,4)


def pier():
    b=Part('ParkPier')
    b.box((0,.156,0),(.392,.316,.399),'granite',.027)
    b.box((0,1.018,0),(.288,1.611,.292),'chalk',.017)
    for s in [-1,1]:
        b.box((0,1.032,.137*s),(.227,1.351,.026),'grout',.01)
        b.box((0,1.045,.151*s),(.188,1.301,.012),'granite',.005)
        for y in [.467,1.497]:
            b.box((.163*s,y,0),(.062,.183,.154),'fence',.009)
            for k in [-1,1]:
                stud(b,X*.19*s+Y*(y+.057*k),X*s,.019,n=6)
    b.box((0,1.731,0),(.344,.083,.349),'granite',.011)
    b.box((0,1.848,0),(.411,.159,.411),'chalk',.019)
    b.box((0,1.952,0),(.369,.053,.369),'fence',.008)
    b.tube((0,1.97,0),(0,2.033,0),.087,'edgeiron',12,.067,.006)
    b.orb((0,2.068,0),(.077,.086,.077),'fence',14,7)
    return b


def bay(broken=0):
    b=Part(['ParkBay','ParkBow','ParkBreach'][broken])
    def bent(p):
        x,y,z=p
        if broken==0:return V(p)
        w=max(0.,1.-abs(x-.17)/1.394)
        flat=clamp((y-.28)/1.491,.0,1.3)
        f=.25*sin(2.94*x+1.18)+.823
        return V((x-.133*flat*w,y-(.153 if broken==1 else .27)*w*f*flat,
                  z+(.167 if broken==1 else .274)*flat*w*f))
    for j in range(13):
        x=-.966+.161*j
        hit=broken==2 and j in [5,6,7,8]
        end_y=jitter(.52,.837) if hit else (1.622+.118*cos(x*2.64)+jitter(-.014,.016))
        path=[]
        tilt=random_vec(.096,.23,.27) if hit else V((0.,0.,0.))
        for i in range(6):
            t=i/5
            v=V((x,mix(.342,end_y,t),0))+tilt*t*t
            if broken==2 and j in [4,9]:
                v+=V((.237*(1 if j==9 else -1),-.237,.139))*t*t*t
            path.append(bent(v))
        b.path(path,.022,'fence',5,up=Z)
        if not hit:
            spike(b,path[-1],path[-1]-path[-2])
        for h in [.467,1.326,1.494]:
            if h>end_y or (broken==2 and j in [4,9] and h>1.):continue
            u=bent((x,h,0))
            b.box(u,(.064,.053,.064),'edgeiron',.007,steps=1)
            if h!=1.326:stud(b,u+Z*.032,Z,.013,n=6,washer=False)
    for h in [.465,1.326,1.497]:
        for side in [-1,1]:
            end=.004 if broken<2 or h<.8 else -.458
            points=[]
            for j in range(12):
                x=mix(-1.061,end,j/11)
                p=bent((x*side,h,-.027))
                if broken==2 and h>.8 and j>=7:
                    p+=V((side*.041,-.189,.081))*((j-7)*.25)**2
                points.append(p)
            b.path(points,.028 if h!=1.326 else .016,'fence',6,up=Z)
    if broken==0:
        hub=Y*.89+Z*.024
        b.torus(hub,Z,.309,.021,'fence',28,6)
        b.torus(hub+Z*.007,Z,.266,.009,'edgeiron',28,6)
        b.tube(hub-Z*.022,hub+Z*.041,.117,'plate',8,.101,.006)
        for i in range(5):
            p=X*cos(i*tau/5)+Y*sin(i*tau/5)
            b.tube(hub+Z*.017+p*.089,hub+Z*.024+p*.28,.018,'fence',6,.009)
        for s in [-1,1]:
            for i in range(3):
                scroll(b,V((s*(.426+i*.234),.674,.036)),s,.876)
                scroll(b,V((s*(.49+i*.227),1.149,.035)),-s,.813)
    b.box((0,.153,0),(2.226,.314,.212),'granite',.019)
    b.box((0,.291,0),(2.106,.084,.257),'chalk',.014)
    for x in [-.91,.928]:
        b.box((x,.351,.0),(.096,.093,.132),'edgeiron',.01)
    return b

if __name__=="__main__":
    library('park',[pier,bay,lambda:bay(1),lambda:bay(2)],.166,23)
