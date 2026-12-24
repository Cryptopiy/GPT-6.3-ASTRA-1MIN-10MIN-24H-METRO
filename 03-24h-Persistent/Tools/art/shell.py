"""An apartment block with the mine-facing corner torn away.
Make the four shallow hollow-core precast slabs different, model the inner pipe
voids, rubble, bent steel and the two torn strips of outer wall separately.
"""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from panels import *
colors.update(dict(stripped='ac7653',strippedblue='757974',strippedpink='ba7954',rebar="6f3820",
    spall="8e8573",pitting="5f5a51",bore="251e19",interlay="886646",vine="5b6b32"))

def bar(b,p,d,length,rng,hook=False):
    a=V(p)
    d=V(d).normalized()
    t=a+d*length
    mid=a.lerp(t,.47)+V((rng.uniform(-.041,.039),rng.uniform(-.042,.035),rng.uniform(-.044,.049)))
    path=[a,mid,t]
    if hook:
        path+=[t+d*.037-Y*.088,t-.147*Y-d*.023,t-Y*.147-d*.148]
    b.path(path,rng.uniform(.009,.017),'rebar',5)

def board(b,a,c,width,holes,rng):
    # Hole linings face the viewer through their real rim. Extrude through
    # most of the broken front edge, with a dark core at the back.
    x=(c-a).normalized()
    broad=x.cross(Y)
    length=(c-a).length
    h=.117
    material='spall'
    for i in range(holes):
        centre=mix(a,c,(i+.5)/holes)
        rx=length/holes*.5
        r=min(.078,rx*.83)
        corners=[]
        for j in range(8):
            ang=j*tau/8
            u,v=cos(ang),sin(ang)
            outer=centre+x*(rx*round(u*1.041))+Y*(h*round(v*1.041))
            if abs(u)<.138:outer+=broad*rng.uniform(-.022,.025)
            corners.append(outer)
        b.mat(material)
        rings=[[b.vert(p,broad,.53,.78) for p in corners]]
        for k in range(2):
            ring=[]
            for j in range(8):
                t=j*tau/8
                n=x*cos(t)+Y*sin(t)
                centre2=centre-broad*(.004+k*.041)
                ring.append(b.vert(centre2+n*r*rng.uniform(.819,1.116),broad*.78-n*.49,.118 if k else .879,.586 if k else .871))
            rings.append(ring)
        b.connect(rings)
        b.mat('bore')
        pocket=[b.vert(centre-broad*.176+(x*cos(tau*j/8)+Y*sin(tau*j/8))*r,
                       -x*cos(tau*j/8)-Y*sin(tau*j/8),.0,.13) for j in range(8)]
        b.connect([rings[-1],pocket])
        b.face(*pocket)

def slab(variant):
    b=Part('Fracture'+str(variant))
    rng=random.Random(38491+variant*13)
    # Back and right are intact. The exposed edge is an irregular crescent
    # built as a fan from a spine well inside the room.
    p=V((1.554,0,-3.242))
    front_right=V((1.64,.0,.033))
    start=V((-1.666,.0,-3.242))
    blow=[.09,.38,.55,.72][variant]
    edge=[start]
    for j in range(1,10):
        f=j/10
        x=-1.613+max(.0,f-.34)/.66*3.22
        z=-3.213+min(1.,f/.519)*3.29
        x+=rng.uniform(-.151,.229)+blow*sin(pi*f)*.724
        z+=rng.uniform(-.241,.137)-blow*sin(pi*f)
        v=V((x,rng.uniform(-.088,.04)*(1+blow),z))
        edge.append(v)
    edge.append(front_right)
    for i in range(len(edge)-1):
        a,c=edge[i:i+2]
        up=Y*.117
        flat(b,[p+up,a+up,c+up],'spall',Y,.829)
        flat(b,[p-up,a-up,c-up],'pitting',-Y,.746)
        if i in [3,5,6,7,9]:
            board(b,a,c,.17,max(1,round((c-a).length/.267)),rng)
        else:
            flat(b,[a-up,c-up,c+up,a+up],'spall',(c-a).cross(Y),.781,.662)
        if i in [0,1,2,4,7,8] or rng.random()>.51:
            d=(c-a).cross(Y).normalized()
            o=a.lerp(c,rng.uniform(.217,.711))-up*.66-d*.057
            s=rng.uniform(-.617,.163)
            bar(b,o,d+Y*s,rng.uniform(.188,.677),rng,rng.random()>.631)
        if i==4:
            bar(b,a+up,rng.choice([-X,Z])+V((-.32,-1,.3)),1.28,rng,True)
        # Loose blocks at the exposed lip and pieces of the old floor.
        for j in range(5):
            q=a.lerp(c,rng.random()).lerp(p,rng.uniform(.017,.148))+up*1.152
            extent=rng.uniform(.056,.274)
            b.box(q,(extent*.61,extent*.267,extent),rng.choice(['pitting','spall','interlay']),
                rot=spin(Y,rng.uniform(-1.67,1.631))@spin(Z,rng.uniform(-.617,.431)))
    for a,c in [(edge[0],p),(p,edge[-1])]:
        flat(b,[a-up,c-up,c+up,a+up],'spall',-Z if a==edge[0] else X)
    return b


def shells(case):
    b=Part("Gash"+str(case))
    rng=random.Random(222+17*case)
    # Torn and delaminated returns of the precast exterior panels.
    for start,d,normal in [(V((-1.605,.0,-3.221)),Z,-X),
                           (V((1.616,0,.0)),-X,Z)]:
        rng2=random.Random(631+case)
        last=None
        for i in range(13):
            h=i*PH/12
            w=.122+rng.uniform(.081,.327)
            if i>=9:w+=(i-9)*.157
            if i<=2:w+=(2-i)*.163
            u=start+Y*h
            p=u+d*w
            q=p-.052*normal-d*rng.uniform(.0,.088)+Y*rng.uniform(-.041,.079)
            r=p-.224*normal+d*rng.uniform(-.063,.078)-Y*rng.uniform(.011,.089)
            t=p-.286*normal-d*rng.uniform(.012,.148)
            vertices=[u,p,q,r,t,u-.286*normal]
            if last:
                for j in range(len(vertices)-1):
                    aim=normal if j==0 else (-normal if j==4 else d)
                    k="render" if j==0 else ("stripped" if j==4 else "spall")
                    flat(b,[last[j],vertices[j],vertices[j+1],last[j+1]],k,aim,
                         .852 if j!=4 else .682,.634 if j in [1,3] else .06)
            if i in [3,6,9,10]:
                o=q.lerp(r,rng.random())-d*.051
                bar(b,o,d+Y*rng.uniform(-.416,.188),rng.uniform(.187,.612),rng,case==0 and i==9)
            last=vertices
        if case in [1,3]:
            # One trailing incandescent cable, left dangling by a collapsed wall.
            lead=start+d*.691-normal*.084+Y*2.888
            pts=[lead,lead+d*.24-Y*.062,lead+d*.262-Y*.48,lead+d*.137-Y*1.35,
                lead+d*.014-Y*1.819,lead+d*.047-Y*2.138]
            b.path(pts,.012,'braid',5)
            b.tube(pts[-1],pts[-1]-Y*.084,.031,"bore",7,.018)
        # Hanging strips of insulation.
        for j in range(7):
            p=start+d*rng.uniform(.259,.921)-normal*.182+Y*2.984
            q=p+d*.127+Y*.013
            end=Y*rng.uniform(.143,.73)
            a=p+d*.082-end*.52-normal*.029
            c=q+d*.01-end*.54-normal*.02
            flat(b,[p,q,c,a],'interlay',normal,.774)
            flat(b,[a,c,p+d*.047-end],'interlay',normal,.717)
    return b

def living(case):
    b=Part('Parlor'+str(case))
    coat=['stripped','strippedblue','strippedpink'][case]
    b.box((1.577,1.52,-1.62),(.089,PH,3.257),coat)
    b.box((0,1.52,-3.189),(3.264,PH,.086),coat)
    # Remains of a door opening, a crooked picture and a vertical pipe.
    d=.186 if case else -.591
    rect(b,d-.43,d+.43,.079,2.273,-3.137,'blindspot')
    frame(b,(d-.469,d+.469,.092,2.321),-3.027,.073,.118,'cabinetry')
    if case!=1:
        b.box((d+.141,1.197,-2.899),(.87,2.185,.047),'interlay',
              rot=spin(Y,.337)@spin(Z,.104))
    else:
        b.box((d+.223,2.059,-3.076),(.64,.066,.059),'scuffed',rot=spin(Z,.641))
    for h in [.146,2.848]:
        b.box((1.498,h,-1.62),(.089,.078,3.141),'interlay')
        b.box((.0,h,-3.09),(3.034,.079,.077),'interlay')
    centre=V((1.49,1.884,-1.641))
    m=spin(X,.11-.197*case)
    b.box(centre,(.033,.623,.447),"cabinetry",rot=m)
    b.box(centre-X*.019,(.019,.545,.381),"wick",rot=m)
    b.box(centre-X*.036,(.016,.498,.321),"doorsch",rot=m)
    for dx in [-.087,.089]:
        b.tube((1.294+dx,-.032,-.673),(1.294+dx,PH+.023,-.673),.023,"current",8)
    if case!=2:
        for i in range(11):
            a=V((1.41,.349,-.826-i*.079))
            b.box(a+Y*.261,(.143,.57,.047),'fence')
            b.tube(a+Y*.274-X*.087,a+Y*.261+X*.079,.026,"tin",6)
    return b

if __name__=="__main__":
    library('shell',[lambda i=i:slab(i) for i in range(4)]+
            [lambda j=j:shells(j) for j in range(4)]+[lambda k=k:living(k) for k in range(3)],.421,23)
