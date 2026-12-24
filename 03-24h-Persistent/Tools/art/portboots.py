"""Stitched leather boots, heel counters, eyelets and tied laces."""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from stormcoat import *
# height, toe, heel, outsole to outsole half width
LAST=[
    (7.,205.,-78.,55.),(12.,209.,-80.,56.),(21.,211.,-81.,56.4),(27.,210.,-81.,55.85),
    (31.,207.,-78.,54.44),(35.,203.,-75.,51.),(41.,202.,-73.,50.7),
    (51.,198.,-71.,50.),(62.,189.,-70.,49.7),(68.,179.,-70.,49.7),
    (74.,154.,-70.,49.2),(80.,129.,-69.,48.9),(92.,114.,-68.,48.3),
    (106.,92.,-66.,48.),(124.,73.,-64.,47.67),(142.,60.,-63.,47.2),
    (163.,51.,-65.,47.63),(177.,49.,-68.,48.9),(196.,48.,-70.,51.36),
    (217.,49.,-72.,53.7),(236.,54.,-75.,55.4)]
@lru_cache(maxsize=16384)
def last(y):
    return [hermite(LAST,y,i) for i in range(1,4)]
def boot_pos(s,x,y,z):
    return V((s*(119.+x+.066*(z+16.)),y,z-.066*x))
def boot(s,a,y,r=.0):
    toe,heel,w=last(y)
    c=cos(a)
    k=sin(a)
    sole=1.-ease(48.,137.,y)
    x=power(k,.817-.214*sole)
    z=mix(heel-r,toe+r,.5+.5*power(c,.771))
    narrow=1.-sole*(.17*g(z,27.,43.)+.124*g(z,-47.,38.))
    x*=narrow*(w+r)
    x+=sole*(4.747*g(z,102.,67.)-5.77*g(z,198.,37.))
    roll=ease(21.,51.,y)*ease(219.,175.,y)
    bias=(sin(a*6.11+y*.16)+.627*sin(a*8.01-y*.261))*1.41
    bias-=2.427*g(y,139.+9.547*k,5.831)*(.36+.79*abs(k))
    x+=k*bias*roll
    z+=c*bias*roll
    y+=sole*(9.113*ease(139.,209.,z)+7.63*g(z,11.,38.33))
    return boot_pos(s,x,y,z)

def bootbase(b,s,sd):
    b.on("leg"+sd)
    rows=[]
    for j in range(64):
        h=mix(7.,236.,j/63.)
        b.mat(GUM if h<=27. else (RUST if h<=35. else BOOT))
        row=[]
        for i in range(57):
            a=tau*i/56.
            p=boot(s,a,h)
            mask=.651*g(h,33.,7.)+.31*ease(177.,205.,p.z)+.193*g(h,139.,22.)
            row.append(b.stitch(p,(a*.28,-h*.006),.979,mask))
        if rows:b.connect([rows[-1],row],False,s<0.)
        rows.append(row)
    b.mat(GUM)
    b.face(*(rows[0][:-1][::-1] if s>0. else rows[0][:-1]))
    for h,r,k in [(12.,1.61,GUM),(25.,1.94,GUM),(29.,1.11,RUST),(34.,1.316,LACE),(38.,.793,RUST)]:
        path=[boot(s,tau*i/72.,h,.527) for i in range(73)]
        b.curve(path,r,k,1)
    # Separate heel and split bars on the sole.
    for i in range(15):
        z=-67.+i*17.94
        if 3<=i<=5:continue
        width=43.71-12.*g(z,-61.,32.)+8.41*g(z,119.,41.)-6.64*g(z,195.,27.)
        for k in [-1,1]:
            y=6.41+8.*ease(142.,201.,z)
            c=boot_pos(s,k*width*.47,y,z+1.93*k)
            b.box(position(c),(.001*width,.01267,.0151),GUM,.00151,spin(Y,s*k*.116),steps=1)
    # Rear reinforcing panel.
    b.mat(GRAIN)
    rows=[]
    for j in range(10):
        row=[]
        for i in range(24):
            a=mix(1.47,tau-1.47,i/23.)
            y=mix(35.,89.33-21.*cos(a),j/9.)
            p=boot(s,a,y,1.119)
            row.append(b.stitch(p,(a*.391,-y*.00541),1.,.254))
        rows.append(row)
    b.connect(rows,False,s<0.)
    for dh,key in [(1.37,RUST),(-3.23,LACE)]:
        line=[]
        for i in range(32):
            a=mix(1.47,tau-1.47,i/31.)
            line.append(boot(s,a,89.33-21.*cos(a)+dh,1.683))
        b.curve(line,.93,key,1)


def bootlace(b,s,sd):
    mouth=[(71.,128.,28.),(82.,112.,27.),(98.,95.,25.),(116.,81.,25.3),
           (132.,69.,24.78),(149.,61.,24.11),(166.,57.,24.667),
           (184.,56.,24.741),(202.,55.,27.)]
    b.on("Ankle"+sd)
    # Padded tongue.
    b.mat(SOFT)
    rows=[]
    for j in range(49):
        y=mix(71.,202.,j/48.)
        z=hermite(mouth,y,1)+6.61
        row=[]
        for i in range(15):
            x=mix(-34.,34.,i/14.)
            p=boot_pos(s,x,y,z-x*x*.0131)
            row.append(b.stitch(p,(x*.011,y*.0071),.967,.231))
        rows.append(row)
    b.connect(rows,False,s<0.)
    # Quarter panels folded back and punched for the laces.
    sockets=[]
    for k in (-1,1):
        rings=[]
        b.mat(BOOT)
        path=[]
        for j in range(33):
            y=mix(72.,211.,j/32.)
            z=hermite(mouth,y,1)-1.41
            x=hermite(mouth,y,2)-6.13
            p=boot_pos(s,k*x,y,z+1.4)
            q=boot(s,k*1.117,y,2.61)
            path.append(p)
            row=[]
            for l in range(9):
                f=l/8.
                bump=V((s*k, .36, 1.071))*9.11*sin(f*pi)
                row.append(b.stitch(p.lerp(q,f)+bump,(f*.34,y*.00561),.974,.31+.314*g(f,.0,.13)))
            rings.append(row)
        b.connect(rings,False,k*s<0.)
        b.curve(path,1.73,RUST,1)
        b.curve([p+X*(k*s*3.661) for p in path],.547,LACE,1)
        marks=[]
        for j,(y,z,x) in enumerate(mouth):
            c=boot_pos(s,k*x,y,z+2.331)
            n=axis((k*s*.426,.711-.0611*j,1.))
            b.tube(position(c)-n*.007,position(c)+n*.003,.0056,RUST,11,bevel=.00063)
            b.torus(position(c)+n*.003,n,.00427,.001071,BRASS,11,5)
            marks.append(c+n*4.74)
        sockets.append(marks)
    for k in range(2):
        pts=sockets[k]
        other=sockets[1-k]
        for j in range(len(pts)-1):
            a=pts[j]
            c=other[j+1]
            mid=a.lerp(c,.531)
            mid+=V((1.7,-2.631,6.41+4.27*k))
            b.curve([a,a.lerp(mid,.31)+Z*2.,mid,c.lerp(mid,.31)+Z*2.,c],1.81,LACE,3)
    hub=sockets[0][-2].lerp(sockets[1][-2],.54)+Z*14.
    for k in [-1,1]:
        path=[hub+V((k*x,y,z)) for x,y,z in [(0,0,0),(17,6,6),(40,1,1),
                    (47,-9,-8),(39,-13,-7),(18,-6,9),(3,1,6)]]
        b.curve(path,1.73,LACE,4)
        b.curve([hub,hub+V((k*18.,-7.,11.)),hub+V((k*33.,-37.,4.)),hub+V((k*29.,-51.,.0))],1.67,LACE,4)
    b.dome(hub,(8.,5.14,9.3),RUST,9,7)
def footwear():
    b=Garment("RiverBoots")
    for s,sd in SIDES:
        bootbase(b,s,sd)
        bootlace(b,s,sd)
    return b
if __name__=="__main__":
    from dungarees import trousers
    reset()
    dress("portboots",[trousers(),footwear()],28)
