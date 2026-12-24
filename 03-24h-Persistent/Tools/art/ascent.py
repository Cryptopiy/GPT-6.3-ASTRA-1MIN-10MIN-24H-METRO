"""Water-abraded concrete nosings, galvanized rails and holders."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from patterns import *

def stair(seed):
    b=Part('Riser%d'%seed)
    # x=0 vertical face, y=0 top edge, +x ascends.
    R=random.Random(85571+seed*3)
    split=[[-1.954,-.646,.646,1.954],[-1.954,.189,1.954],
           [-1.954,-1.147,.994,1.954],[-1.954,-.298,1.954]][seed]
    for index,(left,right) in enumerate(zip(split,split[1:])):
        z0=left+.0038;z1=right-.0038
        k=max(16,int((z1-z0)/.0482))
        faults=[]
        for i in range(1+int((z1-z0)*1.57)):
            faults.append((R.uniform(z0,z1),R.uniform(.028,.149),R.uniform(.009,.051)))
        id=R.uniform(.36,.86)
        rings=[]
        b.mat('marble')
        for j in range(k+1):
            t=j/k
            z=mix(z0,z1,t)
            end=(.004 if j in [0,k] else .0)
            bite=sum(max(0.,1.-abs(z-c)/w)*m for c,w,m in faults)
            front=end+max(0.,bite*R.uniform(.53,1.18)+R.uniform(-.002,.005))
            slump=sin(pi*t)*R.uniform(.002,.006)+end
            wear=min(.055,front*.62)
            # Duplicate vertices where a sharp hard edge is wanted.
            arc=[(.35,-.181,.037),(.35,-slump,.214),(.098,-slump,.0),
                 (.025+front*.782,-slump-wear*.217,.051),(.009+front,-.0024-wear-slump,.287),
                 (-.005+front,-.007-wear-slump,.863),(-.009+front,-.021-wear-slump,.754),
                 (-.01+front*.973,-.034-wear,.34),(.003+front*.612,-.052-wear,.093),
                 (.008+front*.348,-.057-wear,.143),(.009,-.071-wear,.37),
                 (.012,-.168,.0),(.017,-.181,.163)]
            path=[V((x,y,z)) for x,y,_ in arc]
            row=[]
            for l,(x,y,e) in enumerate(arc):
                tangent=(path[l]-path[l-1]).normalized()+(path[(l+1)%len(path)]-path[l]).normalized()
                n=tangent.cross(Z).normalized()
                if l in [0,1,2]:n=Y
                if l in [11,12]:n=-X
                n.z+=R.uniform(-.038,.038)
                occl=.69 if l in [9,10,12] else (.73 if l==1 or j in [0,k] else .987)
                row.append(b.vert((x,y,z),n,e,occl,id))
            rings.append(row)
        b.connect(rings)
        b.face(*rings[0][::-1]);b.face(*rings[-1])
        for z in [z0+.144,z1-.144]:
            p=V((.129,-.093,z))
            b.tube(p-X*.128,p-X*.139,.023,'edgeiron',10,.02)
            b.tube(p-X*.139,p-X*.145,.012,'nut',6)
    return b

def standards():
    b=Part("Hook")
    # Back plate is in XY. Tube centre at Z=.17. Local origin at the rail tangent.
    c=V((.0,-.116,.0))
    rolled(b,c+Z*.019,X,Y,.129,.247,.034,.033,'edgeiron')
    rolled(b,c+Z*.034,X,Y,.088,.179,.023,.024,'shield')
    for s in [-1,1]:
        stud(b,c+Y*.093*s+Z*.044,Z,.016,n=6)
    b.tube(c+Z*.041,c+Z*.079,.038,'plate',14,bevel=.004)
    b.path(rounded_line([c+Z*.04,c+Z*.174,Y*(-.029)+Z*.174],.064,7),.018,'nut',10,up=X)
    b.box((0,-.041,.174),(.132,.031,.067),'edgeiron',.007,spin(Z,.464))
    axis=(X+.5*Y).normalized()
    b.tube(Z*.174-axis*.054,Z*.174+axis*.054,.048,'plate',18,bevel=.008)
    for s in [-1,1]:
        b.torus(Z*.174+axis*.031*s,axis,.047,.005,'nut',16,6)
    return b

def windowpost():
    b=Part('Lightwell')
    # Width 1.92 height 1.42.
    for s in [-1,1]:
        b.box((0,.698*s,0),(1.983,.063,.151),'plate',.009,steps=1)
        b.box((0,.701*s,.079),(1.981,.106,.022),'shield',.006,steps=1)
        b.box((.954*s,0,0),(.061,1.467,.139),'edgeiron',.004,steps=1)
        b.box((.947*s,0,.074),(.094,1.474,.031),'shield',.007,steps=1)
        for j in range(9):stud(b,V((-.886+.22*j,.703*s,.094)),Z,.015,n=6,washer=False)
        for j in range(6):stud(b,V((.948*s,-.578+.23*j,.094)),Z,.015,n=6,washer=False)
    for j in range(11):
        x=-.829+.166*j
        b.tube((x,-.693,.001),(x,.698,.001),.016,'edgeiron',8)
        for s in [-1,1]:
            b.tube((x,.603*s,.001),(x,.686*s,.001),.026,'nut',9)
            b.box((x,.377*s,.0),(.063,.046,.048),'shield',.004,steps=1)
    for y in [-.377,.377]:
        b.box((0,y,.031),(1.88,.038,.023),'shield',.004,steps=1)
    return b

if __name__=="__main__":
    library('ascent',[(lambda i=j:stair(i)) for j in range(4)]+[standards,windowpost],.138,24)
