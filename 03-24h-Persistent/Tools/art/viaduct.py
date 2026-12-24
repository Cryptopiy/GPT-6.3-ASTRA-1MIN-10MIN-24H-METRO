"""Tapered ice piers, roller bearings and caged ladders at Zaton.
All dimensions are metres, Y=0 at mean water. +X runs down the railway,
+Z looks toward the quay. Shaft and corbel are distinct concrete pours.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from patterns import *
colors.update(dict(bedrock='736959',steelbeam='83533e',redlead='97402b',foundry='4f443f',strut='776250',whitewash='d9c9b5',ochre='d48836'))
SPAN=68.544
FOOT=4.577
HEAD=10.876
SHOE=12.186
LOW=13.787
HIGH=24.431
BEAMS=12
GAP=SPAN/BEAMS
def octagon(w,d,cut):
    a=w*.5;b=d*.5
    return [(a,-b+cut),(a,b-cut),(a-cut,b),(-a+cut,b),(-a,b-cut),(-a,-b+cut),(-a+cut,-b),(a-cut,-b)]
def section(b,p,lines,material='bedrock',seed=2,stonework=False):
    """Variable-profile chamfered section with shallow course joints and dressed edges."""
    p=V(p)
    rr=random.Random(seed)
    b.mat(material)
    points=[]
    for row in lines:
        y,w,d,bev,rim=row
        nodes=[]
        for x,z in octagon(w,d,bev):
            q=p+V((x,y,z))
            if stonework:q+=V((rr.uniform(-.021,.021),rr.uniform(-.019,.019),rr.uniform(-.022,.022)))
            nodes.append(q)
        points.append(nodes)
    for i,(l,h) in enumerate(zip(points,points[1:])):
        for j in range(8):
            k=(j+1)%8
            a,c=l[j],l[k]
            d,e=h[j],h[k]
            normal=(d-a).cross(c-a).normalized()
            ids=[b.vert(q,normal,lines[y][4]) for q,y in [(a,i),(d,i+1),(e,i+1),(c,i)]]
            b.face(*ids)
    b.face(*[b.vert(q,-Y) for q in points[0]])
    b.face(*[b.vert(q,Y) for q in reversed(points[-1])])

def ashlar(b,c,w,z,h,depth,t,sloped,shade=1.):
    # Triangular buttress on the upstream and downstream faces. Each row
    # steps in from the sharp nose to the tapered face of the piling.
    b.mat("bedrock")
    rows=[]
    for i,(x,y) in enumerate([(w*.5,h),(w*.465,h+t)]):
        hi=z+depth-(t*1.013 if sloped and i else .0)
        lo=z-.61
        rows.append([c+V((v,y,u)) for v,u in [(-x,lo),(x,lo),(x,hi-.831),(.31*x,hi),(-.31*x,hi),(-x,hi-.831)]])
    for i in range(6):
        j=(i+1)%6
        a,b1=rows[0][i],rows[0][j]
        d,e=rows[1][i],rows[1][j]
        n=(d-a).cross(b1-a).normalized()
        b.face(*[b.vert(v,n,.66,shade) for v in [a,d,e,b1]])
    b.face(*[b.vert(v,Y,.32,shade) for v in reversed(rows[1])])
    b.face(*[b.vert(v,-Y,.13,shade) for v in rows[0]])

def plinth(lod=False):
    b=Part('Masses' if lod else 'Piers')
    for s in [-1,1]:
        p=Z*FOOT*s
        # Rough granite toe, outer casing, recessed horizontal pours,
        # chamfered shoulders and an oversailing cap slab.
        profile=[(-2.844,6.042,5.427,.551,.096),(.461,6.016,5.378,.55,.336),(.626,5.849,5.205,.514,.571),
                 (.644,5.351,4.783,.419,.27),(.743,5.334,4.752,.418,.421)]
        center=range(1,8) if not lod else []
        for j in center:
            h=.747+j*1.117
            w=5.334-(h-.742)*.121
            d=4.752-(h-.742)*.084
            profile.extend([(h-.022,w,d,.417,.093),(h,w-.044,d-.046,.412,.287),(h+.027,w-.011,d,.413,.317)])
        profile.extend([(9.184,4.307,4.04,.402,.159),(9.238,4.443,4.19,.392,.263),
                        (9.641,5.607,5.247,.486,.534),(9.747,5.746,5.416,.527,.452),
                        (10.616,5.746,5.416,.527,.062),(10.669,5.691,5.353,.493,.425),
                        (10.721,5.878,5.497,.526,.521),(HEAD,5.864,5.481,.516,.354)])
        if s==1:
            ashlar(b,p,3.713,2.52,-2.541,2.452,2.862,False,.81)
            ashlar(b,p,3.762,2.51,.324,2.533,.582,False,.961)
            ashlar(b,p,3.473,2.405,.908,2.294,1.121,True)
            ashlar(b,p,3.026,2.312,2.012,1.236,.672,True)
        section(b,p,profile,'bedrock',seed=23+s,stonework=not lod)
        section(b,p,[(HEAD-.012,4.064,3.543,.229,.311),(HEAD+.143,4.041,3.552,.218,.314),
                     (HEAD+.179,3.898,3.412,.218,.604)],'bedrock')
        if lod:b.box(p+Y*11.667,(3.664,1.09,2.04),'foundry')
    return b
def bearing():
    b=Part('Rockers')
    for side in (-1,1):
        for k in (-1,1):
            p=Z*FOOT*side+X*.901*k+Y*(HEAD+.168)
            b.box(p+Y*.093,(1.721,.189,2.105),'foundry',.027,steps=1)
            for x in [-.704,.704]:
                for z in [-.861,.861]:
                    q=p+V((x,.151,z))
                    b.tube(q,q+Y*.226,.061,'iron',8)
                    b.tube(q+Y*.047,q+Y*.169,.108,'nut',6)
            # Pinned rocker on the western side, a short expansion bed on the other.
            b.box(p+Y*.243,(1.414,.146,1.452),'iron',.026,steps=1)
            if k<0:
                for x in [-.493,-.168,.168,.493]:
                    c=p+Y*.492+X*x
                    b.tube(c-Z*.697,c+Z*.697,.159,'strut',12,bevel=.014)
                    b.tube(c-Z*.794,c+Z*.794,.083,'iron',9)
                for s in (-1,1):
                    b.box(p+Y*.497+Z*.715*s,(1.346,.194,.072),'redlead',.017,steps=1)
            else:
                for x in (-.58,.58):
                    b.box(p+Y*.449+X*x,(.193,.38,1.336),'foundry',.019,steps=1)
                c=p+Y*.543
                b.tube(c-Z*.854,c+Z*.854,.223,'strut',12,bevel=.017)
                for s in (-1,1):
                    b.tube(c+Z*.786*s,c+Z*.923*s,.141,'redlead',8)
            b.box(p+Y*.711,(1.527,.159,1.411),'steelbeam',.013,steps=1)
            for x in (-.548,.548):
                b.box(p+Y*.896+X*x,(.163,.343,1.139),'iron')
            b.box(p+Y*1.053,(1.606,.181,1.314),'foundry',.017,steps=1)
    return b


def cage():
    b=Part("Inspect")
    p=Z*(FOOT+2.955)-X*.813
    base=2.723
    for s in (-1,1):
        a=p+Y*base+X*(.326*s)
        b.tube(a,p+Y*10.963+X*(.326*s),.052,'steelbeam',9)
        curve=bezier((.0,10.947,0),(.0,11.541,0),(.0,11.541,-.332),8)
        head=[p+q+X*(.326*s) for q in curve]+[p+V((.326*s,11.542,-.92))]
        b.path(head,.052,'redlead',8,X)
    for j in range(25):
        q=p+Y*(base+.196+j*.334)
        b.tube(q-X*.341,q+X*.341,.035,'strut',7)
        if j%5==1 or j==22:
            b.box(q-Z*.643,(1.431,.135,.091),'foundry')
            for k in (-1,1):
                a=q+X*.321*k
                b.tube(a,a-Z*.971,.048,'steelbeam',7)
    for i in range(5):
        a=p+Y*(3.894+i*1.643)
        hoops=[(a-X*.409,.033)]
        for j in range(13):
            phi=pi*j/12.
            hoops.append((a+V((-.47*cos(phi),.0,.326+.476*sin(phi))),.043,.021))
        hoops.append((a+X*.409,.033))
        b.sweep(hoops,'redlead',5,Y)
    for j in [1,3,6,9,11]:
        phi=pi*j/12
        q=p+V((-.47*cos(phi),.0,.326+.476*sin(phi)))
        b.tube(q+Y*3.79,q+Y*10.591,.026,'strut',6)
    return b

def flood_mark():
    b=Part("Flood")
    # Tall black and cream staff gauge fastened alongside the upstream ladder.
    p=Z*(FOOT+2.523)+X*1.815
    v=axis((.0,1.,-.041))
    n=X.cross(v)
    orient=Matrix((X,v,n)).transposed()
    b.box(p+v*2.844,(.556,6.918,.083),'foundry',.019,orient,steps=1)
    b.box(p+v*2.844+n*.054,(.502,6.857,.036),'whitewash',.009,orient,steps=1)
    for i in range(32):
        h=.2*i
        q=p+v*h+n*.081
        s=-1 if (i%10)<5 else 1
        b.box(q+X*(s*.091),(.301,.091,.022),'redlead' if i>19 else 'foundry',.0,orient)
        if i%5==4:
            b.box(q+v*.097,(.47,.038,.024),'foundry',.0,orient)
        if i%8==0:
            b.tube(q,q-n*.651,.063,'foundry',7)
    return b

def base():
    library("abutments",[plinth,lambda:plinth(True),bearing,cage,flood_mark],.592,28)

if __name__=="__main__":base()
