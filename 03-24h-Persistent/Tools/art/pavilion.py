"""Limestone columns, platform nosing and timber boarding ramp of Zaton station."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from decay import *
colors.update(dict(portland='c2b9a2',marble='958b78',cap='bfae8a',bronze='98723d',tread='6d573f',
                   corner='776f63',ochre='cc8d31',lamp_case='774522',porphyry='745140'))

def leaf(b,start,tip,normal,rise):
    b.mat("bronze")
    a,q,n=V(start),V(tip),axis(normal)
    d=q-a
    perp=axis(d.cross(n))
    rows=[]
    for i in range(6):
        t=i/5
        width=.0004+rise*sin(pi*t)**.712
        p=a+d*t+n*sin(pi*t)*.009+perp*width*.429
        row=[]
        for j in [-1,0,1]:
            row.append(b.vert(p+perp*width*j+n*width*(1-j*j)*.49,None,.121 if j else .659,.688+.264*t))
        rows.append(row)
    b.connect(rows,False)
def laurel(b,origin,u,d):
    v=Y
    # Tied sheaves of bronze leaves flanking a cast ship's wheel.
    for sign in (-1,1):
        p=origin+v*.013
        path=[]
        for j in range(14):
            t=j/13.
            theta=-pi*.55+t*pi*.669
            radius=.172+.013*t
            q=p+u*sign*cos(theta)*radius+v*sin(theta)*radius+d*.017
            tangent=axis(u*sign*-sin(theta)+v*cos(theta))
            normal=axis(u*sign*cos(theta)+v*sin(theta))
            path.append((q,.008-.005*t))
            if j<2:continue
            for n in (-1,1):
                tip=q+tangent*(.068-.026*t)+normal*n*(.044-.023*t)+d*.011
                leaf(b,q,tip,d,.018-.007*t)
        b.sweep(path,'bronze',7,d)
        b.box(origin+u*sign*.019-v*.166+d*.021,(.049,.021,.043),'bronze',.004,spin(d,-.231*sign),steps=1)
    p=origin+d*.021
    b.torus(p,d,.071,.008,'bronze',24,6)
    b.tube(p-d*.021,p+d*.019,.022,'bronze',12)
    for i in range(7):
        a=tau*i/7
        out=u*cos(a)+v*sin(a)
        b.tube(p,p+.088*out,.006,'bronze',6)
        b.orb(p+.094*out,(.008,.008,.008),'bronze',7,4)

def pier():
    b=Part("Stanchion")
    b.box((0,.269,0),(.841,.538,.841),'marble',.009,steps=1)
    b.box((0,3.717,0),(.871,.528,.871),'cap',.009,steps=1)
    for h,t,w,k in [(.028,.071,.496,'marble'),(.091,.077,.466,'portland'),(.414,.047,.45,'marble'),
                     (.474,.054,.462,'cap'),(.516,.037,.422,'portland'),(.572,.064,.394,'marble'),
                     (.633,.056,.354,'cap'),(3.35,.032,.353,'portland'),(3.41,.066,.379,'portland'),
                     (3.456,.028,.44,'marble'),(3.504,.061,.477,'cap'),(3.934,.054,.469,'cap'),
                     (4.013,.115,.528,'portland'),(4.102,.062,.578,'marble'),(4.181,.119,.637,'cap')]:
        b.box((.0,h,0),(w*2,t,w*2),k,.013 if t>.03 else .006,steps=2)
    for j in range(4):
        t=j*pi/2
        n=axis((sin(t),0,cos(t)))
        u=Y.cross(n)
        if j!=1:laurel(b,Y*3.722+n*.434,u,n)
        profile=[]
        for i in range(7):
            x=-.282+.094*i
            for k in range(8):
                r=k/7
                profile.append((x+(r-.5)*.084,.326-.027*max(0.,sin(pi*r))**.476,.61 if k in [0,7] else .0))
        b.mat('portland')
        rows=[]
        for h,depth,ao in [(.572,.0,.446),(.653,.074,.613),(.722,.72,.816),(.783,1.,.884),(1.39,1.,.903),
                           (2.43,1.,.939),(3.217,1.,.886),(3.277,.721,.829),(3.332,.042,.639),(3.451,.0,.411)]:
            row=[]
            for x,width,rim in profile:
                p=u*x+Y*h+n*mix(.329,width,depth)
                row.append(b.vert(p,None,rim,ao))
            rows.append(row)
        b.connect(rows,False)
        b.box(u*.325+n*.326+Y*1.973,(.021,2.77,.021),'marble',.005,steps=1)
    return b
def stone_bed():
    b=Part("WetFoot")
    for j in range(27):
        t=j*tau/27.
        p=axis((sin(t),0,cos(t)))
        org=p*(.431/max(abs(p.x),abs(p.z)))
        r=jitter(.036,.122)
        rock(b,org+Y*.036,(r,.069,r),pick(['lichen','gravel','granite','lichen']),spin(Y,R.random()*tau),6)
        if j%5==1:tuft(b,org+Y*.055+p*.076,Y,jitter(.242,.657),9)
    return b


def sill(id):
    b=Part("Nosing"+str(id))
    zmax=.993
    # Free edge is at x=-.13. Dropped sections have exposed coarse aggregate.
    v=[(.009,-.224),(-.138,-.207),(-.16,-.181),(-.159,-.128),(-.143,-.042),(-.118,.007),
       (-.079,.012),(.011,.013),(.193,.015),(.27,.012),(.293,-.031),(.286,-.124)]
    strips=[]
    z0=jitter(-.617,.557)
    b.mat('marble')
    for j in range(32):
        z=mix(-zmax,zmax,j/31)
        dip=math.exp(-((z-z0)/.181)**2)*jitter(.716,.997)
        if id==2:dip*=.316
        row=[]
        for i,(x,y) in enumerate(v):
            damage=jitter(.0,.015)*(.35+dip)+dip*jitter(.026,.092)
            p=V((x,y,z))
            if 1<=i<=5:p.x+=damage
            if 2<i<8:p.y-=damage*.693
            if j in [0,31]:p.z+=jitter(.0,.005)*(-1 if j<2 else 1)
            row.append(b.vert(p,None,jitter(.0,.74) if i<7 else .078,.651 if i<3 else .989))
        strips.append(row)
    poly_triangles(b,strips,True)
    b.face(*strips[0]);b.face(*strips[-1][::-1])
    # Thin metal safety band set back on top of the platform.
    b.box((.126,.016,0),(.116,.011,1.971),'ochre',.004,steps=1)
    for s in [-1,1]:
        stud(b,(.133,.022,.887*s),Y,.012,'nut',7)
        b.tube((-.044,-.228,.894*s),(-.044,-.234,.894*s),.029,'nut',7)
    for j in range(12):
        z=z0+jitter(-.129,.129)
        q=V((-.094,jitter(-.171,-.069),z))
        r=jitter(.018,.064)
        rock(b,q,(r,r*.641,r),pick(['gravel','granite','grout']),spin(X,jitter(-1.,1.)),6)
    if id!=0:
        for j in range(15):
            p=V((-.128,jitter(-.181,-.069),jitter(-.89,.868)))
            r=jitter(.021,.069)
            rock(b,p,(r*.69,r*1.164,r*1.487),'lichen',spin(X,jitter(.0,2.1)),5,.461,.117,False)
            if j%5==1:ivy(b,p,jitter(.156,.473),r=.007,scale=.51)
    return b

def gangway():
    # x from 0.14 to 2.67, y from 0 to .72, z +/- 1.24.
    b=Part("Gangway")
    turn=spin(Z,math.atan2(.72,2.53))
    d=turn@X
    up=turn@Y
    length=math.hypot(.72,2.53)
    org=V((.141,.003,.0))
    for j in [-1,1]:
        for offset in [.58,1.18]:
            b.box(org+d*length*.5+Z*offset*j-up*.047,(length+.19,.124,.106),'oak',.009,turn,steps=1)
    for i in range(15):
        p=org+d*(i*length/14.)+up*.026+Z*jitter(-.021,.021)
        b.box(p,(.179,.065,2.448+jitter(-.026,.018)),'tread',.008,turn,steps=1)
        if i%4==1:
            b.box(p+up*.043,(.049,.026,2.284),'railshoe',.005,turn,steps=1)
        for side in (-1,1):
            for dz in [.58,1.129]:
                stud(b,p+Z*dz*side+up*.033,up,.012,'nut',6,True)
            if i%2==0:
                q=p+Z*side*1.218
                b.box(q,(.122,.079,.056),'ochre',.01,turn,steps=1)
    for j in [-1,1]:
        p=org+Z*j*1.223
        b.box(p+up*.071+d*length*.5,(length+.187,.114,.065),'railshoe',.006,turn,steps=1)
        b.box(p+up*.127+d*length*.5,(length+.186,.019,.082),'ochre',.003,turn,steps=1)
    # A single guard rail guides traffic around the wet edge. Near side is open for entry.
    foot=org-Z*1.23
    for i in range(4):
        t=i/3
        p=foot+Y*.114+d*(.674+(length-.764)*t)
        b.tube(p-Y*.137,p+Y*.897,.031,'ochre',12)
        b.tube(p-Y*.062,p+Y*.131,.046,'fitting',13)
        b.tube(p+Y*.873,p+Y*.932,.042,'fitting',14)
        for h in [.161,.443,.756]:
            b.tube(p+Y*h,p+Y*(h+.062),.033,'edgeiron',12)
        for h in [.391,.891]:stud(b,p+Y*h+Z*.032,Z,.013)
    for level in [.51,1.014]:
        a=foot+Y*level
        b.tube(a+d*.609,a+d*length+X*.069,.029,'ochre',11)
        b.tube(a+d*.761,a+d*.953,.03,'fitting',12)
        b.tube(a+d*(length-.508),a+d*(length-.291),.03,'fitting',12)
    return b

if __name__=="__main__":
    library('platform',[pier,stone_bed,lambda:sill(0),lambda:sill(1),lambda:sill(2),gangway],.29,30)
