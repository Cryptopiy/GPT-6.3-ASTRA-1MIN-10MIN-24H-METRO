"""Fibre and deck stores. The three strands follow parallel transport frames.
Measured in the coordinate system of pontoon.py.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from pontoon import *
TWINE='towline'
FIBRE='lighttow'
STRAP='chalkstrap'
RING='rescue'
GREEN='locker'
colors.update(dict(towline='a6916c',lighttow='d9b786',chalkstrap='e0caba',rescue='e05022',locker='496341'))
def uniform_path(path,spacing):
    q=[V(p) for p in path]
    lengths=[.0]
    for a,b in zip(q,q[1:]):lengths.append(lengths[-1]+(b-a).length)
    count=max(5,int(lengths[-1]/spacing+.5))
    j=1
    out=[]
    for i in range(count+1):
        dist=lengths[-1]*i/count
        while j<len(q)-1 and dist>lengths[j]:j+=1
        local=(dist-lengths[j-1])/max(.000001,lengths[j]-lengths[j-1])
        out.append(q[j-1].lerp(q[j],local))
    return out,lengths[-1]

def rope(b,path,g,step=5,shag=0.,pitch=7.6,cloth=TWINE,quality=10):
    pts,total=uniform_path(path,g*pitch/quality)
    turns=total/(pitch*g)
    last=None
    strands=[[],[],[]]
    b.mat(cloth)
    for i,p in enumerate(pts):
        d=axis(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)])
        u,v=perps(d,last)
        last=u
        alpha=turns*tau*i/(len(pts)-1)
        for k,ribbon in enumerate(strands):
            a=alpha+tau*k/3
            normal=u*cos(a)+v*sin(a)
            across=axis(d.cross(normal)-d*.336)
            dist=g*(.516+un(-.019,.021))
            radius=g*un(.502,.556)
            center=p+normal*dist
            row=[]
            for j in range(step):
                theta=tau*j/step+.049
                n=normal*cos(theta)+across*sin(theta)
                ao=.811+.187*cos(theta)
                row.append(b.vert(center+n*radius,n,.301+.196*k,ao,.93*(i%2)))
            ribbon.append(row)
        if shag>0 and R.random()<shag:
            a=un(.0,tau)
            normal=u*cos(a)+v*sin(a)
            root=p+g*.963*normal
            tip=root+d*g*un(-1.3,1.3)+g*(normal*un(.15,.55)+u*un(-.37,.37))
            b.tube(root,tip,g*.037,cloth,3,.00008,caps=False)
    for ribbon in strands:
        b.connect(ribbon)
        b.face(*ribbon[0][::-1])
        b.face(*ribbon[-1])

def coiled():
    b=Part("Hauling")
    # Stow a single heaving line in a Flemish coil, then wind it round the bitt.
    p=V((1.294,.037,-9.538))
    turn=5.712
    end=.126
    path=[]
    for i in range(318):
        t=i/317
        a=end-tau*turn*(1.-t)
        r=.082+.361*t+.002*sin(4*a)
        path.append(p+V((r*cos(a)*1.055,.004*sin(2*a)-.006*t,-r*sin(a))))
    anchor=V((1.874,0.,-10.473))
    next_pt=anchor+X*.171+Y*.116
    neck=rounded_line([path[-1],V((1.752,.034,-9.905)),V((2.021,.067,-10.212)),next_pt],.126,6)
    path+=neck[1:]
    for i in range(1,111):
        t=i/110.
        a=tau*2.39*t
        r=.159+.016*math.exp(-t*7.)-.007*t
        path.append(anchor+V((r*cos(a),.12+t*.145,-r*sin(a))))
    path+=rounded_line([path[-1],anchor+V((-.224,.216,.047)),
        anchor+V((-.349,.101,.032)),anchor+V((-.516,.039,-.017)),anchor+V((-.693,.034,.011))],.098,4)[1:]
    rope(b,path,.029,6,.193,8.,quality=12)
    # Whip the free end with a thinner and lighter binding.
    for j in range(8):
        d=axis(path[-1]-path[-2])
        b.torus(path[-1]-d*(.008*j+.016),d,.03,.0044,FIBRE,12,5)
    for j in range(13):
        v=Y*un(-.018,.018)+Z*un(-.018,.018)
        b.tube(path[-1]+v*.623,path[-1]-X*un(.019,.059)+v*1.12,.006,TWINE,5,.002)
    return b


def lifebelt():
    b=Part("LifeBelt")
    # Broad cork ring with separate canvas panels. The cord sags between loops.
    c=V((-1.942,.638,-6.612))
    d=axis(V((.914,-.071,.39)))
    u=axis(Y.cross(d))
    v=d.cross(u)
    phase=.289
    def radial(a):return u*cos(a)+v*sin(a)
    for k in range(4):
        angle=phase+k*pi/2
        for start,end,rad,mat,n in [(angle-.149,angle+.149,.097,STRAP,7),
                                    (angle+.149,angle+pi/2-.149,.094,RING,21)]:
            b.mat(mat)
            rows=[]
            for j in range(n+1):
                a=mix(start,end,j/n)
                spoke=radial(a)
                strip=un(.998,1.005)
                r=rad*strip
                row=[]
                for l in range(18):
                    t=tau*l/18
                    normal=axis(spoke*(cos(t)*.95)+d*sin(t))
                    p=c+spoke*(.332+r*1.092*cos(t))+d*r*sin(t)*.876
                    worn=un(.0,.44) if l<3 or l>15 else .0
                    row.append(b.vert(p+normal*un(-.0016,.0012),normal,worn,1.,.51))
                rows.append(row)
            b.connect(rows,True,True)
        for t in [angle-.147,angle+.147]:
            b.torus(c+radial(t)*.332,radial(t+pi*.5),.091,.0042,STRAP,19,5,oval=1.043)
        section=radial(angle)
        point=c+section*.434
        cap=radial(angle+.5*pi)
        loop=[point-d*.069-section*.038,point-d*.029+section*.028,
              point+d*.012+section*.034,point+d*.047-section*.023]
        for j in [-1,0,1]:
            line(b,rounded_line([x+cap*.009*j for x in loop],.027,3),.0064,STRAP,6)
    # The perimeter grab line and its lower knot.
    path=[]
    for j in range(149):
        a=phase+tau*j/148
        extra=abs(sin(2.*(a-phase)))
        r=.448+.053*extra
        point=c+radial(a)*r-v*.032*extra+d*(.014*sin(a*2)-.026)
        path.append(point)
    rope(b,path,.0127,5,.054,8.35,quality=9)
    # A retaining strap and two loops over the top of the rail.
    tip=V((-2.323,1.053,-6.743))
    for j in [-1,1]:
        pin=V((-2.076,1.067,-6.712+.061*j))
        loop=[pin,tip+Z*.129*j,tip-X*.168+Z*.178*j,tip-X*.181-Y*.116+Z*.137*j,
              tip+Z*.088*j-Y*.146,pin-Y*.161,c-v*-.221+d*.021+u*.039*j,
              c+v*.241+d*.094+u*.023*j,c+v*.429+d*.081+u*.034*j,
              c+v*.462-d*.027+u*.051*j,pin]
        rope(b,rounded_line(loop,.064,5),.014,5,.029,9.3,quality=9)
    knot=c+v*.414+d*.073
    for j in range(3):
        b.torus(knot+v*(j*.019),v,.049,.012,TWINE,18,6)
    p=c+v*.373+d*.091
    rope(b,rounded_line([knot+v*.056,p,p+u*.051-v*.067,p-v*.131+u*.04-d*.009,
              p-v*.218+u*.074-d*.062],.029,3),.012,5,.216,8.7,FIBRE,8)
    return b


def storebox():
    b=Part("LifeChest")
    # Shallow weatherproof locker. Hinges away from the fairway.
    p=V((-1.996,.0,-7.732))
    for j in [-1,1]:
        a=p+Z*.358*j
        b.box(a+Y*.018,(.494,.034,.098),STEEL,.006)
        for k in [-1,1]:
            q=a+X*.161*k
            b.box(q+Y*.083,(.053,.168,.069),GREEN,.006)
            rivet(b,q+X*.058*k+Y*.032,Y,.014)
            b.box(q+X*.023*k+Y*.146,(.041,.039,.096),CRUST,.009)
        for k in [-1,1]:
            q=p+X*.166*k+Z*.156*j
            b.box(q+Y*.136,(.041,.053,.421),STEEL,.007)
    b.box(p+Y*.364,(.413,.446,.866),GREEN,.031,steps=4)
    b.box(p+Y*.163,(.426,.043,.877),STEEL,.009)
    b.box(p+Y*.594,(.427,.041,.877),'black',.012)
    b.box(p+Y*.614,(.445,.074,.892),GREEN,.017,steps=3)
    b.box(p+Y*.588,(.448,.014,.899),CRUST,.005)
    for s in [-1,1]:
        for j in [-1,1]:
            q=p+X*.207*s+Z*.353*j+Y*.372
            b.box(q,(.017,.416,.064),STEEL,.006)
            b.box(q+Y*.225,(.044,.068,.063),IRON,.007)
            b.box(q+Y*.28-X*.205*s,(.407,.024,.058),STEEL,.007)
            for h in [-.171,.166,.228]:
                stud(b,q+X*.012*s+Y*h,X*s,.009)
        # Recessed panel and rolled bead at either end.
        q=p+Z*.432*s+Y*.379
        pressed(b,q,X*s,Y,.292,.268,.044,[(.023,.0),(.016,.006),(.008,.01,.95),(-.003,.014),(-.015,.009),(-.023,-.003)],GREEN,4)
        b.box(q+Z*.014*s+Y*.032,(.194,.058,.027),STEEL,.009)
        line(b,rounded_line([q+X*.081+Y*.041,q+X*.081+Z*.042*s+Y*.037,q+X*.089+Z*.063*s-Y*.044,
             q+X*.061+Z*.071*s-Y*.061,q-X*.047+Z*.071*s-Y*.061,q-X*.086+Z*.066*s-Y*.046,
             q-X*.079+Z*.043*s+Y*.036,q-X*.076+Y*.032],.022,4),.011,IRON,n=9)
        for j in [-1,1]:
            rivet(b,q+Z*.023*s+X*.059*j+Y*.033,Z*s,.01)
    # Piano hinges and a sprung hasp.
    for j in [-1,1]:
        q=p-X*.222+Y*.58+Z*.219*j
        b.box(q-Y*.01,(.013,.126,.118),IRON,.004)
        b.tube(q-Z*.077,q+Z*.077,.017,STEEL,10)
        for k in range(3):
            r=q+Z*((k-1)*.051)
            b.tube(r-Z*.019,r+Z*.019,.022,IRON,9)
            stud(b,q+Z*.041*(k-1)-X*.012-Y*.042,-X,.011)
    f=p+X*.225+Y*.557
    b.box(f-X*.008-Y*.042,(.027,.149,.112),IRON,.009)
    b.box(f+X*.01-Y*.004,(.017,.167,.063),STEEL,.005)
    b.tube(f-Z*.051,f+Z*.051,.019,IRON,12)
    b.box(f+X*.026-Y*.027,(.017,.099,.063),'brass',.006)
    for z in [-.032,.032]:
        stud(b,f+Z*z-Y*.098+X*.003,X,.008)
    lock=f+X*.051-Y*.097
    line(b,rounded_line([lock+Z*.023,lock+Z*.023+Y*.056,lock-Z*.023+Y*.056,lock-Z*.023],.023,5),.007,'nut',8)
    b.box(lock-Y*.021,(.034,.063,.078),'brass',.01)
    b.tube(lock+X*.016-Y*.021,lock+X*.021-Y*.021,.014,IRON,14)
    b.box(lock+X*.021-Y*.021,(.006,.017,.004),'black')
    return b
if __name__=="__main__":
    library('hawser',[lifebelt,storebox,coiled],.134,26)
