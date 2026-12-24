"""Pressure door, over-centre drive and turbine for the service landing.
The door frame is 2.48 x 2.58 m inside. The pivot for each leaf is the lower
end of the vertical hinge shaft. +X is the direction of the open leaf.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from patterns import *

def bolt_circle(b,c,r,n,head=.011,d=Z,phase=0.):
    for j in range(n):
        a=phase+tau*j/n
        stud(b,c+(X*cos(a)+Y*sin(a))*r,d,head,'nut',6)

def latch_wheel(b,p,u=X,v=Y,r=.224,k="valve",model=True):
    d=u.cross(v)
    b.tube(p-d*.145,p+d*.028,.031,'nut',18,bevel=.004)
    b.tube(p-d*.052,p+d*.031,.058,k,18,bevel=.009)
    b.tube(p+d*.028,p+d*.057,.039,'nut',6,bevel=.003,phase=1.0)
    b.torus(p,d,r,.022,k,42,10)
    b.torus(p+d*.018,d,r-.001,.005,'edgeiron',42,6)
    for i in range(5):
        a=(i+.13)*tau/5
        a1=u*cos(a)+v*sin(a)
        a2=u*cos(a-.207)+v*sin(a-.207)
        b.sweep([(p+a1*.041-d*.015,.022),(p+a1*.094-d*.009,.019),(p+a2*(r*.69),.014),(p+a2*r,.016)],k,9,up=d)
        b.orb(p+a2*r,(.027,.027,.026),k,10,5)
    if model:
        tip=p+a2*r
        b.tube(tip+d*.012,tip+d*.115,.013,'nut',10)
        b.tube(tip+d*.035,tip+d*.137,.024,'pureblack',12,bevel=.007)
        stud(b,tip+d*.137,d,.009,washer=False)

def bulkhead():
    b=Part('FloodDoor')
    c=V((.614,1.281,0))
    rolled(b,c,X,Y,1.188,2.489,.083,.115,'shield',steps=7)
    for side in (-1,1):
        u=X*side;d=Z*side
        f=c+d*.057
        profile=[(.0,-.015,.0),(.0,.017,.23),(-.009,.028,.76),(-.026,.028,.13),(-.033,.014,.61),(-.044,-.005,.0)]
        pressed(b,f,u,Y,1.144,2.443,.097,profile,'shield',7)
        outline(b,f+d*.011,u,Y,1.034,2.324,.077,.014,'rubber',6,8)
        for k,y in enumerate([-.861,-.445,.479,.891]):
            mid=f+Y*y
            pressed(b,mid,u,Y,.917,.312,.061,[(0.,-.011),(-.016,.016,.06),(-.023,.022,.544),(-.048,.022,.12),(-.061,.014,.55),(-.088,-.005)],'shield',5)
        for step in range(12):
            for mult in (-1,1):
                stud(b,f+d*.026+Y*(-1.073+.192*step)+X*.551*mult,d,.013,'nut',6,False)
        # Bearing bosses, four-bolt drive plate and wheel communicating through both faces.
        hub=f-X*.124-Y*.119
        rolled(b,hub+d*.017,u,Y,.292,.304,.032,.037,'plate')
        for s in (-1,1):
            for t in (-1,1):stud(b,hub+d*.036+u*.115*s+Y*.116*t,d,.016,n=6)
        b.tube(hub+d*.024,hub+d*.113,.109,'edgeiron',24,.085,.011)
        b.tube(hub+d*.089,hub+d*.143,.063,'brass',20,bevel=.007)
        bolt_circle(b,hub+d*.102,.079,6,.01,d)
        latch_wheel(b,hub+d*.205,u,Y,.253 if side==1 else .199,model=side==1)
        # Folding grip
        a=f+X*.342+Y*.044
        b.path(rounded_line([a-Y*.117,a-Y*.117+d*.109,a+Y*.117+d*.109,a+Y*.117],.047,4),.021,'nut',10,up=X)
        for s in (-1,1):
            b.tube(a+Y*.117*s-d*.008,a+Y*.117*s+d*.022,.045,'edgeiron',10)
        # Anti-crush strip down the free edge.
        for j in range(10):
            pos=c+X*.449+d*.071+Y*(-1.045+j*.221)
            u1=V((.071,-.042,0))
            b.mat('yellow')
            verts=[pos-u1*.5-Y*.061,pos+u1*.5-Y*.061,pos+u1*.5+Y*.061,pos-u1*.5+Y*.061]
            b.face(*[b.vert(q,d,.04,.913) for q in verts[::side]])
    # Drive crank behind the wheel, connecting rods, U guides and dog pins.
    center=c-X*.124-Y*.119+Z*.153
    b.box(center,(.467,.061,.041),'plate',.009,spin(Z,.265))
    for side in (-1,1):
        q=center+V((side*.191,side*.052,.0))
        b.tube(q-Z*.026,q+Z*.052,.034,'brass',14,bevel=.005)
        stud(b,q+Z*.052,Z,.021)
        h=V((q.x,1.275+1.178*side,.123))
        b.tube(q,h,.021,'nut',12)
        for y in [.531,1.009]:
            p=V((q.x,1.275+side*y,.091))
            rolled(b,p,X,Y,.141,.064,.013,.105,'shield',steps=3)
            for s in [-1,1]:stud(b,p+X*.047*s+Z*.052,Z,.009)
        b.tube(h-Y*.261*side,h+Y*.037*side,.034,'edgeiron',14,bevel=.007)
    for h in [.303,1.275,2.238]:
        c=Y*h
        b.tube(c-Y*.207,c+Y*.219,.032,'nut',14,bevel=.008)
        for s in [-1,0,1]:
            q=c+Y*.123*s
            b.tube(q-Y*.058,q+Y*.058,.061,'shield' if s else 'edgeiron',14,bevel=.009)
            b.torus(q+Y*.06,Y,.052,.007,'brass',12,6)
        b.box(c+X*.116,(.241,.111,.166),'edgeiron',.016)
        for x in [.109,.196]:stud(b,c+Z*.083+X*x,Z,.024,n=6)
    return b

def jamb():
    b=Part('PressurePost')
    c=Y*1.285
    # inner edge x=0, outer edge x=.305, central seal z=0
    b.box(c+X*.138,(.299,2.594,.337),'edgeiron',.021)
    for side in (-1,1):
        b.box(c+X*.11+Z*(.174*side),(.311,2.597,.065),'shield',.012)
        for i in range(14):
            if i%2:continue
            u=X*side;v=Y;d=Z*side
            mid=(c+Y*((i-6)*.178)+Z*.207*side+X*.021)
            b.mat('yellow')
            b.face(*[b.vert(mid+u*(.059*x)+v*(y*.098+x*.046),d,.014,.942) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        for j in range(14):
            p=V((.186,.097+j*.184,.207*side))
            stud(b,p,Z*side,.026,'nut',6)
    b.box(c-X*.037,(.052,2.554,.086),'pureblack',.014)
    for z in [.098,-.098]:
        b.box(c-X*.031+Z*z,(.044,2.558,.049),'plate',.011)
    return b


def fan():
    # A thin, stamped blade twists out of the plane of the hub as it flares.
    b=Part('Vanes')
    b.tube(-Z*.128,Z*.037,.112,'plate',24,bevel=.012)
    b.tube(Z*.026,Z*.079,.086,'nut',16,.062,.007)
    b.tube(Z*.074,Z*.101,.044,'edgeiron',6)
    bolt_circle(b,Z*.037,.092,6,.007)
    for i in range(7):
        a=tau*i/7
        u=X*cos(a)+Y*sin(a)
        v=Y*cos(a)-X*sin(a)
        b.mat('galvanized')
        surf=[]
        n=8
        m=5
        for sign in (-1,1):
            rings=[]
            for j in range(n+1):
                row=[]
                t=j/n
                for l in range(m+1):
                    f=l/m-.5
                    radial=.093+.291*t-.103*f*f*t**8
                    tang=.029+.193*t+.034*sin(t*3.1)
                    center=u*radial+v*(.063*t*t-.014*t)
                    z=-.019 + (.103-.043*t)*f-.042*f*f
                    q=center+v*tang*f+Z*(z+sign*.003)
                    row.append(b.vert(q,None,.55 if l in [0,m] or j==n else .0,.76+.24*t))
                rings.append(row)
            b.connect(rings,False,sign==1)
            surf.append(rings)
        loop=[(0,j) for j in range(m)]+[(j,m) for j in range(n)]+[(n,j) for j in range(m,0,-1)]+[(j,0) for j in range(n,0,-1)]
        b.connect([[s[i][j] for i,j in loop] for s in surf])
    return b

def extractor():
    b=Part('FanBox')
    rolled(b,-Z*.177,X,Y,.972,.972,.051,.035,'pureblack')
    b.tube(-Z*.161,-Z*.147,.415,'rubber',46)
    b.tube(-Z*.166,Z*.117,.443,'iron',46,caps=False)
    for d in (.082,.141):
        b.torus(Z*d,Z,.422,.026,'edgeiron',44,9)
    b.torus(Z*.114,Z,.449,.013,'nut',44,7)
    for i in range(4):
        a=pi*.5*(i+.5)
        u=X*cos(a)+Y*sin(a)
        b.box(u*.519-Z*.063,(.211,.113,.237),'plate',.009,spin(Z,a))
        stud(b,u*.559+Z*.056,Z,.031,'nut',6)
    for j in range(-8,9):
        x=j*.048
        h=sqrt(.417**2-x*x)
        b.tube(X*x-Y*h+Z*.139,X*x+Y*h+Z*.139,.007,'edgeiron',7)
        if j%2==0:b.tube(Y*x-X*h+Z*.128,Y*x+X*h+Z*.128,.007,'edgeiron',7)
    bolt_circle(b,Z*.159,.419,14,.014)
    return b

def junction():
    b=Part('Coupler')
    rolled(b,Z*.049,X,Y,.322,.428,.034,.146,'plate')
    rolled(b,Z*.124,X,Y,.353,.449,.022,.034,'shield')
    pressed(b,Z*.141,X,Y,.279,.374,.019,[(.0,-.006),(-.012,.013,.83),(-.029,.013,.09),(-.035,-.007,.67)],'shield')
    for s in [-1,1]:
        for u in (-1,1):
            b.screw(V((.147*s,.192*u,.143)),Z,.013,'nut','rubber')
            p=Y*.207*s+X*.087*u+Z*.051
            b.tube(p,p+Y*.036*s,.034,'brass',12,bevel=.004)
            b.tube(p+Y*.025*s,p+Y*.057*s,.028,'nut',6)
    return b

def louver():
    b=Part('Louver')
    b.box((0,0,.013),(.823,.439,.018),'pureblack')
    for j in range(8):
        p=V((0,-.174+j*.051,.063))
        b.box(p,(.813,.013,.084),'edgeiron',.005,spin(X,.471),steps=1)
    pressed(b,Z*.021,X,Y,.922,.532,.031,[(0.,-.021),(.0,.082,.57),(-.016,.093,.426),(-.047,.093,.08),(-.056,.087,.771),(-.057,-.014)],'shield')
    for x in (-.422,.422):
        for y in (-.237,0,.237):
            stud(b,V((x,y,.114)),Z,.013,n=6,washer=False)
    return b
if __name__=="__main__":
    library('locks',[bulkhead,jamb,fan,extractor,junction,louver],.293,29)
