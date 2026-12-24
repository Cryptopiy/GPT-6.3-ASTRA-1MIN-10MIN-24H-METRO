"""Forecastle and teak capping, from the sheer line and section table.
The centre bollard is the root of the pennant in Source/fairway.gd.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from swallow import *
TEAK='mahogany'
GUN='washboard'
FIN='swiftbrass'
BIND='garnet'
CAULK='jute'
colors.update(dict(mahogany='773922',washboard='efe4c1',swiftbrass='a16935',garnet='b2301a',jute='665245'))
a,c=8.5,BOW
for i in range(24):
    z=(a+c)*.5
    if half(z)>.093-.017*.947:a=z
    else:c=z
TIP=a
def point(s,z,h=.947):
    return V((s*max(.0,half(z)-.093+.017*h),sheer(z)+h,z))
def frame(s,z):
    x=point(s,min(z+.001,TIP))-point(s,max(z-.001,4.594))
    t=axis(x)
    n=axis(Y.cross(x))*s
    u=axis(x.cross(n))*s
    return n,u,t

def station(s,z,a,h):
    n,u,t=frame(s,z)
    # The upper deckhouse end is open. The two boards meet on a mitre
    # at the stem head. Project their ends into that vertical plane.
    p=point(s,z)+n*a+u*h
    blend=eased(8.463,TIP,z)
    return p-t*(blend*(p.x-point(s,z).x)/t.x)

class Capped(Part):
    def __init__(self,name):
        super().__init__(name)
        self.tex={}
    def create(self):
        obj=super().create()
        m=obj.data
        uv=m.uv_layers.new(name="Boards")
        for loop in m.loops:
            uv.data[loop.index].uv=self.tex.get(loop.vertex_index,(.0,.0))
        return obj

STOPS=samples(4.59,TIP,.018)
DIST=[0]
for za,zb in zip(STOPS,STOPS[1:]):
    DIST.append(DIST[-1]+(point(1,zb)-point(1,za)).length)

def metres(z):
    import bisect
    i=max(0,bisect.bisect_left(STOPS,z)-1)
    return DIST[i]+(point(1,z)-point(1,STOPS[i])).length

def extrude(b,k,s,lo,hi,profile,step=.073):
    b.mat(k)
    rings=[]
    for z in samples(lo,hi,step):
        inner=[]
        along=metres(z)
        tangent=frame(s,z)[2]
        for a,h,edge in profile:
            p=station(s,z,a,h)
            idx=b.vert(p,None,edge,.96)
            inner.append(idx)
            if k==TEAK:
                seam=along+(p-point(s,z)).dot(tangent)
                cross=a+max(.044-h,0)*(.991 if a>=0 else -.991)
                b.tex[idx]=(seam+.291*s,1.-cross-.238*s)
        rings.append(inner)
    b.connect(rings,True,s<0)
    for ids,invert in [(rings[0],s>0),(rings[-1],s<0)]:
        row=ids[::-1] if invert else ids
        # Separate the end normals from the edge radius.
        face=[]
        for i in row:
            x,y,z=b.pts[i]
            idx=b.vert(V((x,z,-y)),None,.076,.65)
            if k==TEAK:b.tex[idx]=b.tex[i]
            face.append(idx)
        b.face(*face)

def rounded(a,h,w,d,r,gloss=.23,n=3):
    data=[]
    for j in range(4):
        for i in range(n+1):
            t=pi*.5*(i/n+j)
            cx=a+(w*.5-r)*(1 if j in (0,3) else -1)
            cy=h+(d*.5-r)*(1 if j in (0,1) else -1)
            data.append((cx+r*cos(t),cy+r*sin(t),gloss*(.47+.53*sin(pi*i/n))))
    return data

def capping():
    b=Capped("NoseCapping")
    fittings=Part("NoseBolts")
    rail=[(.098,.031,.74),(.087,.043,.71),(.066,.046,.33),(.034,.047,.063),(.0,.0477,.027),
        (-.034,.047,.071),(-.066,.046,.21),(-.087,.043,.72),(-.098,.031,.87),
        (-.1,.017,.683),(-.1,-.027,.387),(-.098,-.034,.73),(-.093,-.037,.61),
        (.094,-.037,.61),(.1,-.029,.34),(.1,.017,.52)]
    for s in [-1,1]:
        # Inlaid tarred joints, dowelled scarf on each side.
        all_z=[4.59,6.369,7.901,8.448,TIP]
        for lo,hi in zip(all_z,all_z[1:]):
            if lo>4.6:
                extrude(b,RUB,s,lo-.0024,lo+.0024,[(u*.991,v*.971,.2) for u,v,e in rail])
                lo+=.00164
            extrude(b,TEAK,s,lo,hi-.00164 if hi<TIP else hi,rail,.044)
        # Beaded lower rail, cream-painted washboard, and small flange
        # on the inside. The ribs tie it into the original railposts.
        extrude(b,GUN,s,4.597,TIP,rounded(0,-.045,.164,.028,.007,.5,2))
        extrude(b,GUN,s,6.34,TIP,rounded(-.0003,-.456,.081,.838,.008,.28,2))
        extrude(b,SEA,s,6.335,TIP,rounded(0,-.863,.117,.052,.006,.56,2))
        extrude(b,GUN,s,6.348,TIP,rounded(-.058,-.064,.021,.022,.009,.64))
        extrude(b,GRAY,s,6.343,TIP,rounded(.041,-.141,.009,.042,.004,.37,2))
        for z in [6.369,7.194,7.885,8.448]:
            n,u,t=frame(s,z)
            rot=Matrix((n*s,Y,t-Y*t.y)).transposed()
            rot.normalize()
            pos=point(s,z)-Y*.444
            b.box(pos-n*.039,(.037,.808,.074),GUN,.005,rot)
            b.box(pos-n*.056,(.024,.798,.026),GUN,.007,rot)
            for y in [-.084,.238,.354,.169,-.35]:
                root=pos-n*.066+Y*y
                fittings.tube(root,root-n*.011,.0121,GUN,12,.0113,.004)
        for z in [8.037,8.134,8.221,8.302,8.385,8.47,8.543,8.631]:
            n,u,t=frame(s,z)
            y=point(s,z)-Y*.097-n*.04
            if z==8.47:continue
            for sign in (-1,1):
                p=y+n*(1+sign)*.04
                fittings.tube(p,p+n*sign*.007,.0133,GUN,12,.0117,.004)
                fittings.torus(p+n*sign*.0017,n,.0138,.00164,TIN,12,5)
        for z in [4.642,5.363,6.307,6.411,7.194,7.531,7.858,7.936,8.169,8.406,8.488,8.579]:
            n,u,t=frame(s,z)
            for a in [-.051,.051]:
                top=station(s,z,a,.0465)
                fittings.tube(top-u*.001,top+u*.0028,.009,TAR,14,.008,.001)
                fittings.tube(top+u*.0025,top+u*.0053,.0068,FIN,16,.0068,.0014)
                d=spin(u,R.uniform(-1.41,1.67))@t
                q=top+u*.0051
                fittings.tube(q+d*.005,q-d*.005,.000734,DARK,5)
    return b,fittings

def stem():
    b=Part("NoseStem")
    z=8.677
    deck=V((0,3.239,z))
    for k,y0,y1,r0,r1 in [(RUB,-.019,.005,.067,.067),(FIN,.003,.013,.067,.065),(FIN,.011,.016,.063,.051),
               (FIN,.011,.021,.043,.032),(FIN,.019,.041,.032,.024),
               (FIN,.039,.127,.024,.021),(FIN,.126,.133,.026,.027),(FIN,.132,.16,.022,.021)]:
        b.tube(deck+Y*y0,deck+Y*y1,r0,k,34,r1,bevel=.0021)
    for i in range(6):
        angle=i*tau/6+.19
        axis1=X*cos(angle)+Z*sin(angle)
        p=deck+Y*.014+axis1*.053
        b.tube(p-Y*.003,p+Y*.0025,.0085,TIN,12,.0082,.001)
        b.tube(p+Y*.001,p+Y*.007,.0065,FIN,6,.0063,.0009)
    b.orb(deck+Y*.173,(.044,.045,.044),FIN,n=40,lats=26)
    b.torus(deck+Y*.153,Y,.0354,.0036,FIN,34)
    # A sailor's short double turn, winding around the throat. The two
    # loose lengths are simulated separately, starting in this knot.
    for i in range(3):
        coil=[]
        for j in range(37):
            t=tau*j/36
            coil.append(deck+V((.025*cos(t),.11+i*.011+.004*cos(t*2+i*2.7),.025*sin(t))))
        b.path(coil,.0086,BIND,9,Y,False)
    p=deck+V((.027,.12,-.014))
    b.orb(p,(.022,.021,.021),BIND,16,12)
    for i in range(3):
        d=axis(V((1,.53-i*.36,-.22)))
        b.torus(p+d*((i-1)*.0083),d,.018,.0069,BIND,17,7,oval=.83)
    print("BOLLARD",deck,"tether",p)
    return b

if __name__=="__main__":
    library('caprail',[capping,stem],.234,38)
