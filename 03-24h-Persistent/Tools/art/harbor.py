"""Factory, elevator, warehouses and loading equipment on the far river bank.
Metric geometry in Godot coordinates. Modules face the water (+Z).
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from patterns import *
colors.update(dict(blastbrick='744135',cinder='44403c',smoke='312e2b',lintel='a38e78',ashsteel='504944',silos='bcb2a1',belt='70614c',copperroof='4b5150',glaze='242628',firelit='eea760',firebrick='9a543b',tarwood='473126',keyplate='b99057'))
def beam(b,a,c,side,height=None,k='ashsteel',up=Z):
    a,c=V(a),V(c)
    u=axis(c-a)
    if abs(u.dot(up))>.994:up=X
    v=axis(V(up).cross(u));w=u.cross(v)
    b.box(a.lerp(c,.5),((c-a).length,side,height or side),k,rot=Matrix((u,v,w)).transposed())
def cable(b,a,c,sag=.314,r=.051,k='smoke',n=9):
    a,c=V(a),V(c)
    b.path([a.lerp(c,i/n)-Y*sag*(4*i/n)*(1.-i/n) for i in range(n+1)],r,k,5)
def flat(b,pts,k,normal=Z):
    b.mat(k)
    b.face(*[b.vert(q,normal) for q in pts])
def rail(b,a,c,h=1.242,k='ashsteel',gauge=.072):
    a,c=V(a),V(c)
    n=math.ceil((c-a).length/2.373)
    for i in range(n+1):
        p=a.lerp(c,i/n)
        beam(b,p,p+Y*h,gauge,k=k)
    for y in [.483,.987]:
        beam(b,a+Y*h*y,c+Y*h*y,gauge,k=k)

def frames(b,p,u,v,w,h,lites=3,rows=3,roundhead=False,solid=True,rng=None):
    """Large steel industrial windows with shallow brick reveals."""
    d=u.cross(v)
    p=V(p)
    bottom=p-Y*h*.5
    rr=rng or R
    arc=min(.289*w,.234*h) if roundhead else .0
    top=h-arc
    xstep=w/lites
    ystep=top/rows
    if solid:
        b.box(p-d*.183-Y*arc*.5,(w,h-arc,.194),'glaze',rot=Matrix((u,v,d)).transposed())
    if roundhead:
        keystone=bottom+Y*top
        edge=[keystone+u*(w*.5*cos(pi*i/12.))+v*(arc*sin(pi*i/12.)) for i in range(13)]
        if solid:flat(b,[q-d*.084 for q in edge],'glaze',d)
        for i in range(12):
            beam(b,edge[i],edge[i+1],.227,.28,'lintel',d)
            if i%3==0:beam(b,keystone,edge[i],.091,.089,'smoke',d)
    for i in range(lites+1):
        a=bottom+u*(xstep*i-.5*w)
        beam(b,a,a+Y*top,.139 if i in (0,lites) else .087,.149,'ashsteel',d)
        if i==lites:continue
        for j in range(rows):
            if rr.random()>.269:continue
            q=a+Y*ystep*j+d*(-.046)
            k='firelit' if rr.random()<.174 else 'steelglass'
            flat(b,[q,q+u*xstep,q+u*xstep+v*ystep,q+v*ystep],k,d)
    for j in range(rows+1):
        a=bottom+Y*ystep*j-u*(w*.5)
        beam(b,a,a+u*w,.109,.133,'smoke',d)
    beam(b,bottom-u*(w*.5+.253),bottom+u*(w*.5+.253),.232,.482,'lintel',d)

def gable(b,p,width,depth,apex,k='copperroof',missing=.0):
    p=V(p)
    half=depth*.5
    for s in (-1,1):
        a=p-X*width*.5+Z*half*s
        r=p-X*width*.5+Y*apex
        c=p+X*width*.5+Z*half*s
        pitch=s*math.atan2(apex,half)
        # One sloping sheet per bay leaves holes with rafters underneath.
        count=max(1,math.ceil(width/4.15))
        for i in range(count):
            u=(i+.5)/count
            l=a.lerp(c,u)
            center=l-Z*half*s*.5+Y*apex*.5
            if (missing==0. or R.random()>missing):
                b.box(center,(width/count+.024,.251,math.hypot(half,apex)+.854),k,rot=spin(X,pitch))
            beam(b,l-Y*.09,l-Z*half*s+Y*(apex-.091),.211,.241,'ashsteel',X)
        beam(b,a,c,.34,.283,'cinder')
    beam(b,p-X*width*.5+Y*apex,p+X*width*.5+Y*apex,.239,.39,'ashsteel')
    for s in (-1,1):
        q=p+X*width*.5*s
        flat(b,[q+Z*half*s,q-Z*half*s,q+Y*apex],'blastbrick',X*s)

def old_tower(b,origin):
    o=V(origin)
    for z in [-2.114,2.114]:
        for x in [-2.114,2.114]:
            q=o+V((x,.0,z))
            beam(b,q-Y*.456,q+Y*5.146,.291,.291)
            beam(b,q,o+V((-x,4.933,z)),.153)
            beam(b,q,o+V((x,4.933,-z)),.153)
    b.tube(o,o+Y*5.32,1.187,'blastbrick',12)
    b.tube(o+Y*4.912,o+Y*5.663,2.966,'cinder',10,3.713)
    b.tube(o+Y*5.632,o+Y*10.378,3.802,'firebrick',10,phase=.0)
    for h in [5.593,6.014,10.371]:
        b.tube(o+Y*h,o+Y*(h+.17),3.921,'cinder',10,phase=.0)
    for j in range(10):
        theta=tau*j/10.
        u=X*cos(theta)-Z*sin(theta)
        d=u.cross(Y)
        p=o+d*3.756+Y*8.15
        frames(b,p,u,Y,.973,2.705,2,2,False)
        beam(b,p-u*1.127-Y*1.937,p-u*1.127+Y*2.293,.207,.142,'blastbrick',d)
    b.tube(o+Y*10.462,o+Y*12.627,4.128,'copperroof',10,.238,phase=.0)
    b.tube(o+Y*12.536,o+Y*13.678,.143,'nickel',7)
    b.orb(o+Y*13.209,(.277,.392,.277),'ashsteel',8,5)

def factory():
    b=Part('Works')
    # Two storeys. The corner wall failed between the exposed columns,
    # leaving a view right through the third and fourth bays.
    w=6.362
    count=9
    half=9.518
    height=18.368
    ox=-w*count*.5
    for j in range(count):
        x=ox+(j+.5)*w
        z=half
        broken=j in (1,2)
        for sign in [1,-1]:
            centre=V((x,0,z*sign))
            if sign<0:
                if not broken:
                    b.box((x,height*.5,-z),(w,height,.706),'blastbrick')
                    for i in range(3):b.box((x+w*(i*.27-.27),height*.636,-z-.399),(1.134,5.146,.212),'glaze')
                continue
            if not broken:
                b.box((x,height*.5,z-.713),(w-.053,height,1.076),'blastbrick')
            p=centre+Y*10.32
            frames(b,p,X,Y,4.662,7.931,5,5,True,not broken)
            frames(b,centre+Y*3.063,X,Y,4.316,4.58,4,3,True,not broken)
            if broken:
                for i in range(3):
                    a=centre+Y*(1.056+i*5.977)
                    b.box(a-Z*2.925,(w,.471,6.019),'cinder')
                    beam(b,a-X*2.894,a+Y*1.461-X*.665,.251,.384,'smoke')
        if not broken:
            b.box((x,height-.92,z-.015),(w,.212,.53),'lintel')
            b.box((x,5.82,z+.129),(w,.302,.738),'cinder')
        if j%2==1:
            q=V((x,height+1.846,-3.117))
            b.tube(q-Y*1.331,q+Y*1.686,.514,'ashsteel',9,.448)
            b.tube(q+Y*1.636,q+Y*1.931,.744,'cinder',9,.671)
        if j<3:
            for i in range(8):
                y=height-.156-(j*8+i)*.37
                a=V((ox+j*w+i*w/8.+.34,y*.5,half+.065))
                if y<.1:continue
                b.box(a,(.923,y,.863),'firebrick')
    for j in range(count+1):
        x=ox+j*w
        for s in [-1,1]:
            p=V((x,0,half*s))
            b.box(p+Y*height*.5,(.823,height+.911,1.121),'firebrick')
            b.box(p+Y*height,(1.038,.311,1.206),'cinder')
        b.box((x,17.832,.0),(.592,.838,2.*half),'ashsteel')
    for s in [-1,1]:
        b.box((ox*s,height*.5,.0),(.723,height,half*2),'blastbrick')
        for z in [-6.,0.,6.]:
            p=V((ox*s-.522*s,10.317,z))
            frames(b,p,s*Z,Y,4.056,7.921,4,5,True)
    gable(b,(0,height,0),w*count,2*half,2.481,missing=.187)
    old_tower(b,(7.314,19.617,-.51))
    return b


def chimney(broken):
    b=Part('WestKiln' if broken else 'Kiln')
    h=32.761 if broken else 41.442
    r=2.634
    def rad(y):return r-y*.0282
    b.tube(-Y*1.541,Y*5.436,3.368,'cinder',12,2.978)
    b.tube(Y*5.336,Y*h,rad(5.336),'firebrick',24,rad(h))
    for j in range(10):
        y=5.516+j*3.826
        if y>h:break
        b.tube(Y*y,Y*(y+.157),rad(y)+.079,'smoke',18,rad(y+.157)+.079)
    if broken:
        levels=[]
        b.mat('blastbrick')
        for i in range(32):
            a=tau*i/32
            s=X*cos(a)-Z*sin(a)
            head=h+R.uniform(.233,1.752)+max(.0,sin(a*2.421))*1.841
            level=[b.vert(Y*level+s*(rad(level)-width),normal) for level,width,normal in
                [(h-.347,.0,s),(head,.0,s),(head,.417,-s),(h-.317,.417,-s)]]
            levels.append(level)
            if i%7==0:
                q=s*rad(head)+Y*(head-.261)
                b.box(q,(.617,.471,.384),'cinder',rot=spin(Y,a))
        b.connect([list(row) for row in zip(*levels)])
    else:
        for lift,thick,width in [(0,.637,.21),(.638,.515,.13),(1.151,.287,.287)]:
            b.tube(Y*(h+lift),Y*(h+lift+thick),rad(h)+width,'blastbrick',24)
        b.tube(Y*(h+1.414),Y*(h+1.472),rad(h)*.846,'smoke',24)
    return b

def elevator():
    b=Part('Granary')
    r=3.724
    top=26.131
    for j in range(7):
        x=(j-3)*r*1.944+3.374
        for z in [-3.88,3.88]:
            a=V((x,-1.,z))
            b.tube(a,(x,top,z),r,'silos',18,r*.996)
            for y in [4.14,10.81,17.92,24.88]:
                b.tube((x,y,z),(x,y+.136,z),r+.043,'lintel',18)
            b.tube((x,top-.119,z),(x,top+.248,z),r+.247,'ashsteel',18,r+.194)
            b.tube((x,top+.25,z),(x,top+.867,z),r+.131,'lintel',18,r*.42)
            # Inspection covers along the outer edges.
            q=V((x+1.137,26.649,z+(1.119 if z>0 else -1.119)))
            b.tube(q-Y*.173,q+Y*.336,.411,'ashsteel',9,.369)
        if j<6:
            b.box((x+r*.976,top*.5,0),(2.18,top,9.786),'silos')
    west=-24.421
    w=10.602
    h=34.182
    b.box((west,h*.5,.0),(w,h,17.221),'silos')
    b.box((west,h,.0),(w+.763,.437,17.802),'lintel')
    b.box((west+.874,h+.445,.126),(w-.938,.953,15.854),'cinder')
    for s in (-1,1):
        for x in [-4.797,.0,4.797]:
            b.box((west+x,h*.5,8.678*s),(.43,h,.411),'lintel')
        for dx in [-2.341,2.341]:
            frames(b,(west+dx,h-2.807,8.827*s),X*s,Y,2.879,2.726,3,2)
            for k in range(1,7):
                if dx>.0 and k%3==0:continue
                frames(b,(west+dx,k*4.209,8.811*s),X*s,Y,1.706,1.798,2,2)
        for z in [-5.926,-2.,2.,5.926]:
            frames(b,(west+5.513*s,h-2.807,z),-Z*s,Y,2.863,2.712,2,2)
    for z in [-8.254,8.254]:
        rail(b,V((west-w*.5,h+.26,z)),V((west+w*.5,h+.26,z)),1.132)
    for i in range(9):
        x=west+R.uniform(-4.413,4.361)
        z=R.uniform(-6.,6.)
        b.tube((x,h+.29,z),(x,h+R.uniform(1.09,3.308),z),R.uniform(.061,.247),'smoke',7)
    # Continuous transfer house spanning the rows of bins.
    b.box((5.682,28.246,.0),(50.93,3.68,6.204),'belt')
    gable(b,(5.682,30.053,.0),51.77,6.604,.567)
    for i in range(14):
        x=-18.91+(i+.5)*3.461
        if i not in [1,6,11]:frames(b,(x,28.715,3.289),X,Y,2.411,1.297,3,1)
        b.box((x+1.635,28.17,3.163),(.163,3.544,.264),'cinder')
    return b

def shed():
    b=Part('Annex')
    n=8
    dx=6.674
    w=n*dx
    h=7.736
    d=14.75
    for i in range(n):
        x=dx*(i-(n-1)*.5)
        broken=i in [2,3,6]
        front=V((x,0,d*.5))
        b.box((x,h*.5,-d*.5),(dx,h,.491),'blastbrick')
        if not broken:
            b.box(front+Y*h*.5-Z*.433,(dx,h,.486),'firebrick')
            frames(b,front+Y*4.717,X,Y,3.767,3.517,4,3,True)
        else:
            b.box(front-Z*2.983+Y*3.43,(dx,6.86,.163),'smoke')
            for j in range(4):
                z=front-Z*.271+X*(R.uniform(-2.836,2.836))
                b.box(z+Y*4.11,(.109,7.526,.117),'ashsteel')
            beam(b,front-Y*.291-X*dx*.481,front+Y*7.718+X*dx*.441,.121)
        b.box(front-X*dx*.5+Y*h*.5,(.624,h+.554,.933),'blastbrick')
        b.box((x,h,.0),(.476,.421,d+.369),'cinder')
        if i%2==1:
            b.tube((x,h+.425,.46),(x,h+2.945,.46),.373,'ashsteel',8,.318)
            b.tube((x,h+2.893,.46),(x,h+3.217,.46),.553,'cinder',8,.49)
    for side in (-1,1):
        b.box((side*w*.5,h*.5,.0),(.532,h,d+.572),'blastbrick')
    gable(b,Y*h,w,d,1.94,missing=.271)
    return b
if __name__=="__main__":
    library('harbor',[factory,lambda:chimney(False),lambda:chimney(True),elevator,shed],.986,26)
