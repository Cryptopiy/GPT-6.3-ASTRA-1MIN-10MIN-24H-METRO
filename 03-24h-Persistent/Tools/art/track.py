"""Running rails, damp sleepers, old bolts and mineral deposits along the waterline."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from decay import *
colors.update(dict(railtop='aba699',oxidised='7d4d36',ballast='645850',railshoe='574c40',
   oak='7e5233',rot='3c2a22',trackbolt='765645',slurry='514233',gravel='847464',pebble='61594c',chipped='7b5138'))
GAUGE=.775
STRIDE=.682
def profile():
    b=Part("RailProfile")
    # Rail foot, tapered web and polished head. Through station the rails are jointed.
    half=[(.0,.104),(.076,.104),(.082,.107),(.082,.116),(.078,.12),(.031,.126),
          (.018,.131),(.012,.139),(.011,.175),(.015,.183),(.032,.19),
          (.039,.193),(.041,.202),(.04,.222),(.034,.228),(.023,.23),(.0,.2308)]
    section=half+[(-x,y) for x,y in half[-2:0:-1]]
    length=STRIDE*6-.0036
    edge=[.0,.03,.69,.66,.42,.0,.14,.0,.05,.13,.71,.64,.0,.731,.889,.34,.0]
    for i,pt in enumerate(section):
        j=(i+1)%len(section)
        k='railtop' if min(pt[1],section[j][1])>.201 else 'oxidised'
        b.mat(k)
        a,c=V(pt),V(section[j])
        vector=c-a
        norm=axis((vector.y,-vector.x,0))
        strips=[]
        for z in [-length*.5,-length*.5+.016,0.,length*.5-.018,length*.5]:
            row=[]
            for x in [i,j]:
                q=section[x]
                wear=edge[min(x,len(section)-x)]
                if length*.5-abs(z)<.012:wear=max(.62,wear)
                row.append(b.vert((q[0],q[1],z),norm,wear,.66+.33*clamp((q[1]-.103)*7.5,0,1.)))
            strips.append(row)
        b.connect(strips,False)
    b.mat("railshoe")
    for s in (-1,1):
        ids=[b.vert((x,y,length*.5*s),Z*s,.061,.55) for x,y in section]
        b.face(*ids[::s])
    return b
def splice():
    b=Part("Splice")
    for s in [-1,1]:
        b.box((s*.024,.157,.0),(.025,.051,.572),"oxidised",.006,steps=1)
        b.box((s*.041,.131,.0),(.041,.015,.572),"railshoe",.004,spin(Z,-.23*s),steps=1)
        for i in range(4):
            q=V((s*.035,.156,.208-.136*i))
            stud(b,q,X*s,.017,'trackbolt',6)
            b.tube(q-X*.031*s,q+X*.028*s,.0098,'railshoe',9,bevel=.002)
    return b

def clamp_plate():
    b=Part("DogSpikes")
    b.box((.0,.105,.0),(.341,.021,.172),'railshoe',.006,steps=1)
    for s in (-1,1):
        b.box((.098*s,.119,0),(.039,.015,.167),'oxidised',.005,steps=1)
        b.box((.089*s,.131,0),(.062,.025,.057),'railshoe',.006,spin(Z,.25*s),steps=1)
        p=V((.129*s,.103,0))
        b.tube(p,p+.057*Y,.017,'oxidised',10,r2=.0155)
        b.tube(p+Y*.018,p+Y*.027,.032,'edgeiron',12,bevel=.0016)
        b.tube(p+Y*.027,p+Y*.041,.026,'trackbolt',6,bevel=.003,phase=R.random())
        b.tube(p+Y*.041,p+Y*.05,.013,'edgeiron',10)
        stud(b,(.09*s,.122,.061),Y,.009,'trackbolt',6,False)
    return b


def sleeper(id):
    b=Part("Sleeper"+str(id))
    b.mat('oak')
    # Irregular but mechanically cut sides. Eaten-away ends enter the water.
    w=jitter(.11,.132)
    sections=[]
    for i,x in enumerate([-1.27,-1.218,-1.163,-1.081,-.955,-.785,-.59,-.41,-.239,.034,.198,.43,.69,.849,1.03,1.196,1.261]):
        h=.102+jitter(-.006,.006)
        width=w+jitter(-.014,.011)
        decay=.027 if abs(x)>1.24 else .014 if abs(x)>1.08 else .002
        row=[]
        for j,(y,z) in enumerate([(-.012,-width),(.065,-width),(.09,-width+.004),(h,-width+.017),(h,-width*.466),(h,.0),(h+.002,width*.64),(h,width-.012),(.087,width),(.068,width),(-.012,width)]):
            p=V((x,y,z))+random_vec(decay*.721,decay*.603,decay)
            row.append(b.vert(p,None,jitter(.17,.821) if j in [2,3,7,8] else .03,jitter(.673,.92)))
        sections.append(row)
    b.connect(sections)
    for i in [0,-1]:
        b.face(*(sections[i] if i else sections[i][::-1]))
    for j in range(13):
        length=jitter(.056,.636)
        x=jitter(-1.266,1.236-length)
        q=jitter(-.111,.111)
        b.tube((x,.104,q),(x+length,.104+jitter(-.003,.003),q+jitter(-.011,.011)),jitter(.0013,.0051),'rot',5,r2=.00021)
    for i in range(4):
        p=V((pick([-1,1])*jitter(1.171,1.251),.089,jitter(-.103,.086)))
        b.tube(p,p+V((.097*(1 if p.x>0 else -1),jitter(-.027,.055),.012)),jitter(.008,.015),'oak',6,r2=.0014)
    return b

def ballast(id):
    b=Part("Ballast"+str(id))
    for j in range(79):
        r=jitter(.018,.056)
        x=jitter(-.81,.81)
        z=jitter(-.229,.229)
        key=pick(['pebble','pebble','gravel','ballast','slurry'])
        rock(b,(x,jitter(.006,.034),z),(r,jitter(.35,.91)*r,r*jitter(.58,1.273)),key,spin(Y,R.random()*tau),n=5,cube=.767,disorder=.23)
    return b

def rubble(id):
    b=Part("Deposits"+str(id))
    for j in range(26):
        r=R.random()**1.91*.189+.031
        x=jitter(-.227,.252)
        z=jitter(-.78,.78)
        p=V((x,jitter(.0,.062)+r*.183,z))
        key=pick(['slurry','ballast','gravel','pebble','chipped'])
        rot=spin(Y,R.random()*tau)@spin(Z,jitter(-.439,.49))
        rock(b,p,(r*.86,jitter(.35,.864)*r,r*jitter(.78,1.23)),key,rot,6)
        if j%7==3:
            rock(b,p+Y*r*.479,(r*.918,r*.485,r*.58),'lichen',rot,6,.76,.213,False)
        if j%5==1:
            b.tube(p+Y*.018,p+Y*jitter(.05,.178)+random_vec(.221,.022,.059),.011,'rebar',7)
    return b

def growth():
    b=Part("LittleSedge")
    for j in range(5):
        q=random_vec(.108,.047,.097)
        tuft(b,q,Y,jitter(.151,.578),16)
        rock(b,q,(.084,.062,.083),'lichen',spin(Y,jitter(.0,1.)),6,.796,.22,False)
    return b
if __name__=="__main__":
    library('permanent_way',[profile,splice,clamp_plate,lambda:sleeper(0),lambda:sleeper(1),lambda:sleeper(2),
                      lambda:ballast(0),lambda:ballast(1),lambda:rubble(0),lambda:rubble(1),lambda:rubble(2),growth],.176,26)
