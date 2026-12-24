"""Hand-authored curved sections for the ferryman's gloves and waxed sleeves."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from forge import *

def curve(path,n=3):
    r=[]
    for i in range(len(path)-1):
        a,b,c,d=[V(path[min(len(path)-1,max(0,k))]) for k in (i-1,i,i+1,i+2)]
        for j in range(n):
            t=j/n
            r.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
    return r+[V(path[-1])]

def finger(obj,pts,radius,k='leather',thumb=False,seam=True):
    path=curve(pts,4)
    profile=[]
    for i,p in enumerate(path):
        t=i/(len(path)-1)
        w=radius*(1.06-.22*t-.073*math.cos(3*t*pi)**6+.048*math.sin(3*t*pi))
        if t<.24:w*=1.11
        if t>.85:w*=max(.15,sqrt(max(.0,1-((t-.85)/.15)**2)))
        profile.append((p,w*.94,w*1.01))
    def wrinkles(p,o,u,v,d,a,i,j):
        return o+(p-o)*(1+.035*sin(a*3.0+i*.76)+.032*sin(i*2.15+.81*sin(a)))
    def ao(a,i,j):
        return .72+.18*sin(pi*i/len(path))+.03*sin(i*1.73+a*1.2)
    obj.sweep(profile,k,n=14,shape=wrinkles,brightness=ao)
    if seam:
        strand=[]
        for i,p in enumerate(path[2:-2]):
            d=axis(path[i+3]-path[i+1])
            guide=(Y if not thumb else X)
            v=(guide-d*guide.dot(d))
            if v.length<.28:v=Z
            strand.append(p+v.normalized()*profile[i+2][1]*1.04)
        obj.path(strand,.00079,'seam' if thumb else 'lightleather',5)
        for i in range(1,len(strand)-2,3):
            obj.tube(strand[i],strand[i+1],.000468,'thread',5)

def stitches(obj,points,n=8,r=.0006,key="thread"):
    for a,b in zip(points,points[1:]):
        p,q=V(a),V(b)
        for i in range(n):
            obj.tube(p.lerp(q,i/n),p.lerp(q,(i+.62)/n),r,key,5)

def leather_warp(p,o,u,v,d,a,i,j):
    return o+(p-o)*(1.+.037*sin(4*a+i*.6)+.041*sin(i*2.38+.61*sin(3*a)))

def sleeve(obj,wrist,elbow,side):
    a=V(wrist)
    b=V(elbow)
    d=axis(b-a)
    radius=.061 if side<0 else .058
    u,v=perps(d,Y)
    # Padded glove edge overlaps a long leather cuff, followed by a rolled cloth sleeve.
    starts=[(-.034,.036),(-.012,.041),(.008,.047),(.031,.044),(.049,.048),(.058,.046),(.095,.052),(.131,.057),(.162,.057)]
    obj.sweep([(a+d*t,q,q*.95) for t,q in starts],"leather",26,Y,shape=leather_warp)
    for off,r,k in [(.008,.046,'sole'),(.023,.045,'lightleather'),(.112,.0555,'sole'),(.132,.058,'lightleather')]:
        obj.tube(a+d*(off-.0048),a+d*(off+.0058),r,k,n=26,r2=r+.0012,bevel=.0019)
    obj.tube(a+d*.034,a+d*.102,.051,"sole",32,r2=.055,bevel=.005)
    for off,r in [(.039,.051),(.097,.055)]:
        obj.torus(a+d*off,d,r,.00128,"lightleather",32,7)
        for i in range(24):
            h=i*tau/24
            p=a+d*off+(u*sin(h)+v*cos(h))*r
            obj.tube(p,p+(u*cos(h)-v*sin(h))*.007,.00059,'seam',5)
    length=(b-a).length
    rings=[(.117,.052),(.123,.067),(.131,.069),(.144,.066),(.148,.06),(.153,.065),(.157,.071),(.171,.078),(.187,.076),(.195,.072)]
    for i in range(1,32):
        f=i/31.
        rings.append((.195+(length-.195)*f,.073+f*.023+.008*math.sin(f*13.9)+.005*math.sin(f*28.7)))
    def cloth(p,o,u,v,d,a,i,j):
        scale=1.+.038*sin(4*a+i*.25)+.028*sin(8*a+.51*i)+.013*sin(11*a+i*.79)
        crimp=.064*sin(2*a+.41*sin(6*a)+1.2*i)
        return o+(p-o)*(scale+crimp)+d*(.008*sin(3*a+.26*i)+.004*sin(5*a+.4*i))
    def shade(a,i,j):
        return clamp(.84+.083*sin(3*a+.28*i)+.057*sin(i*1.7+a*2),.5,1.0)
    obj.sweep([(a+d*t,r*.94,r*1.02) for t,r in rings],"canvas",34,Y,shape=cloth,brightness=shade)
    for off in [.126,.149]:
        obj.torus(a+d*off,d,radius+.005,.0028,'strip',32,7)
    for angle in [1.32,2.95,5.91]:
        points=[]
        for i,(t,r) in enumerate(rings):
            o=a+d*t
            points.append(cloth(o+(u*(cos(angle)*.94)+v*sin(angle)*1.02)*r,o,u,v,d,angle,i,1))
        obj.path(points,.00127,"strip",6)
        for p,q in zip(points[2:-1:2],points[3::2]):obj.tube(p,q,.00083,"seam",5)
    return d

def right():
    reset()
    hand=Part('Right')
    trigger=Part('Index',(.043,-.043,.0))
    wrist=V((.056,-.109,.091))
    # Broad pad behind the grip and thenar muscle. Fingers curl forward and around.
    hand.sweep([((.061,-.102,.111),.039,.038),((.053,-.094,.076),.049,.034),((.042,-.084,.055),.058,.032),((.034,-.077,.027),.061,.035),((.033,-.074,.003),.059,.024),((.037,-.071,-.011),.057,.018)],"leather",24,Y,shape=leather_warp)
    hand.orb((.014,-.085,.047),(.044,.045,.037),"leather",22,13,spin(X,-.48))
    for i in range(3):
        y=-.067-.024*i; z=.009+.005*i
        finger(hand,[(.048,y,z+.016),(.05,y-.002,z-.024),(.031,y-.002,z-.046),(.002,y,z-.052),(-.017,y+.003,z-.046),(-.025,y-.001,z-.026)],.0136-.00065*i)
    finger(trigger,[(.045,-.045,.011),(.047,-.044,-.026),(.034,-.039,-.055),(.018,-.04,-.061),(.001,-.043,-.053),(-.006,-.043,-.043)],.013)
    finger(hand,[(.034,-.077,.071),(.007,-.058,.064),(-.014,-.046,.045),(-.027,-.043,.022),(-.035,-.047,-.064),(-.041,-.052,-.079)],.018,"leather",True)
    hand.sweep([((.045,-.091,.07),.035,.035),((.02,-.075,.064),.033,.031),((-.009,-.058,.045),.024,.026),((-.023,-.05,.029),.019,.02)],'leather',21,Y,shape=leather_warp)
    stitches(hand,[(-.037,-.059,.028),(-.029,-.059,.058),(.008,-.071,.085),(.032,-.075,.098)],5,.00074,'lightleather')
    hand.orb((.057,-.081,.027),(.021,.052,.045),'sole',18,12,spin(X,.15))
    for i in range(4):
        hand.orb((.057,-.045-i*.023,.001),(.011,.013,.022),"lightleather",12,8)
    sleeve(hand,wrist,(.34,-.304,.356),1)
    export("glove_r",[hand,trigger])

def health_gauge(hand,wrist,d,grip):
    # Dial sits clear of the support thumb. Needle rotates as a separate node.
    normal=axis(V((-.11,.67,.95)) if grip else V((-.21,.73,.68)))
    normal=axis(normal-d*normal.dot(d)*.46)
    center=wrist+d*.07+normal*.052
    u,v=perps(normal,X)
    radius=.042
    hand.tube(center-normal*.019,center-normal*.004,radius+.005,"sole",36,bevel=.004)
    hand.tube(center-normal*.012,center+normal*.009,radius,"brass",44,bevel=.004)
    hand.torus(center+normal*.006,normal,radius-.0004,.00163,'bronze',44,6)
    hand.tube(center+normal*.008,center+normal*.010,radius-.003,"black",44)
    hand.tube(center+normal*.009,center+normal*.011,radius-.005,"gauge",44)
    hand.torus(center+normal*.011,normal,radius-.004,.0021,'brass',52,8)
    hand.torus(center+normal*.012,normal,radius-.0074,.00071,'iron',52,5)
    for side in (-1,1):
        q=center+u*side*.0432
        hand.tube(q-u*.004,q+u*.004,.009,'bronze',18,bevel=.001)
        hand.screw(q+normal*.006,normal,.0042)
    for i in range(41):
        angle=mix(-.27*pi,1.27*pi,i/40)
        direction=u*cos(angle)+v*sin(angle)
        pos=center+normal*.01175
        major=i%5==0
        col='red' if i>30 else 'iron'
        hand.tube(pos+direction*(.023 if major else .028),pos+direction*.032,.00104 if major else .00051,col,6)
    d0=center+normal*.012
    for i in range(8):
        a=mix(.92*pi,pi*1.27,i/8)
        b=mix(.92*pi,pi*1.27,(i+1)/8)
        hand.tube(d0+(u*cos(a)+v*sin(a))*.0195,d0+(u*cos(b)+v*sin(b))*.0195,.0011,'red',6)
    hand.tube(d0+u*.005-v*.011,d0-u*.005-v*.011,.00122,'red',8)
    hand.tube(d0-v*.006,d0-v*.016,.00122,'red',8)
    needle=Part('Needle',center+normal*.0129)
    p=needle.origin
    needle.tube(p-u*.006,p+u*.028,.0022,"iron",n=8,r2=.00058)
    needle.tube(p-normal*.0005,p+normal*.002,.0042,'brass',16,bevel=.00055)
    needle.screw(p+normal*.002,normal,.0023,'iron')
    print("GAUGE",grip,tuple(normal),tuple(center))
    return needle

def left(pistol=False):
    reset()
    hand=Part("Left")
    if pistol:
        wrist=V((-.096,-.099,.028))
        hand.sweep([(wrist+V((-.006,-.009,.01)),.036,.039),((-.07,-.096,.02),.046,.038),((-.06,-.096,-.012),.052,.032),((-.056,-.097,-.037),.049,.03),((-.044,-.091,-.051),.045,.019)],"leather",23,Y,shape=leather_warp)
        for i in range(4):
            y=-.069-.022*i;z=-.043+.003*i
            finger(hand,[(-.07,y,z+.025),(-.055,y,z-.003),(-.038,y,z-.023),(-.003,y,z-.021),(.023,y,z-.012),(.036,y,z+.004)],.0128-.00071*i)
        finger(hand,[(-.08,-.095,.019),(-.074,-.068,.011),(-.06,-.052,-.007),(-.051,-.041,-.037),(-.048,-.039,-.064)],.0177,'leather',True)
        hand.orb((-.07,-.097,-.017),(.021,.043,.039),'sole',18,10,spin(Y,.27))
        stitches(hand,[(-.083,-.123,.021),(-.079,-.139,-.017),(-.068,-.129,-.042)])
        d=sleeve(hand,wrist,(-.481,-.269,.247),-1)
    else:
        wrist=V((-.088,-.106,-.245))
        hand.sweep([(wrist+V((0,-.013,.028)),.039,.036),((-.05,-.092,-.286),.048,.035),((-.038,-.085,-.33),.054,.031),((-.032,-.082,-.372),.055,.031),((-.031,-.072,-.402),.053,.025),((-.021,-.078,-.426),.044,.021)],"leather",28,X,shape=leather_warp)
        for i in range(4):
            z=-.419+i*.027
            finger(hand,[(-.052,-.093,z),(-.019,-.108,z),(.018,-.093,z-.003),(.043,-.067,z-.011),(.05,-.037,z-.014),(.044,-.016,z-.011)],.0147-.00049*i)
        finger(hand,[(-.066,-.099,-.278),(-.067,-.069,-.312),(-.056,-.044,-.341),(-.047,-.031,-.366),(-.042,-.023,-.399),(-.038,-.019,-.409)],.0172,"leather",True)
        hand.orb((-.068,-.079,-.33),(.018,.029,.057),'sole',22,13,spin(X,.24))
        stitches(hand,[(-.08,-.075,-.291),(-.089,-.052,-.323),(-.077,-.055,-.367)])
        d=sleeve(hand,wrist,(-.417,-.32,.206),-1)
    needle=health_gauge(hand,wrist,d,pistol)
    export("glove_l" if pistol else "glove_long",[hand,needle])

if __name__=="__main__":
    # Current weapon poses are in deckhand.py. The above construction helpers
    # are kept for the ferryman's context-specific hand movements.
    import deckhand
    for i in range(3):deckhand.save(i)
