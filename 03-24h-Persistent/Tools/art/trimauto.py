"""Visible cabin trim of the Zaton car: sprung seats, old analog panel,
gear lever, coat hooks and a tiny life ring hung from the rear view mirror.
"""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from coachworks import *
colors.update(dict(leatherseat="643821",seatline="462818",fleck="8f6633",foam="a67530",carcass="4d3224",
    carpet="362722",dash="322921",maroon="713b26",gaugeold="24201c",dialold="cfb98a",
    maple="977246",orange="c55128",cotton="dbcaae",keyring="695636"))

def backrest(b,x,h,z,w,height,angle,split=0):
    # Side bolsters and individual padded ribs lean back from the pivot.
    n=14 if w>1. else 7
    rot=spin(X,angle)
    up=rot@Y
    fwd=rot@-Z
    c=V((x,h,z))+up*(height*.49)
    b.box(c,(w,height,.143),'carcass',.066,rot,steps=2)
    for s in [-1,1]:
        outer=c+X*s*(w*.5-.062)+fwd*.039
        b.box(outer,(.128,height*.981,.171),'leatherseat',.058,rot,steps=2)
        b.tube(outer-up*height*.44+fwd*.081,outer+up*height*.406+fwd*.081,.005,'seatline',5)
        if w<1.:
            b.tube(c+up*.227+X*.087*s,c+up*.352+X*.087*s,.008,'chrome',6)
            a=c+up*height*.448+X*.091*s
            b.tube(a,a+up*.022,.022,'carcass',7)
    if w<1.:
        b.box(c+up*.372,(.327,.138,.117),'leatherseat',.046,rot,steps=2)
    stride=(w-.21)/n
    for i in range(n):
        pos=c+X*stride*(i-n*.5+.5)+fwd*.063
        b.box(pos,(stride*.976,height*.838,.057),'leatherseat',.017,rot,steps=1)
        if i%2==0:
            b.tube(pos+up*height*.35+fwd*.028+X*stride*.34,pos-up*height*.33+fwd*.028+X*stride*.34,.0023,'seatline',4)
    if split:
        p=c+up*.029+fwd*.097
        end=p+up*.207+X*.063
        vals=[]
        for i in range(13):
            v=p.lerp(end,i/12)+X*R.uniform(-.026,.018)
            vals.append(v)
        for i in range(12):
            q,t=vals[i],vals[i+1]
            polygon(b,[q,q+X*.033,t+X*.041,t],fwd,"foam",.883)
            polygon(b,[q,q-X*.018+fwd*.017,t-X*.021+fwd*.01,t],fwd,"seatline",.762)

def cushion(b,x,z,h,w,depth):
    c=V((x,h,z))
    body=spin(X,.057)
    b.box(c,(w,.172,depth),'carcass',.081,body,steps=2)
    b.box(c+Y*.037,(w,.125,depth),"leatherseat",.057,body,steps=2)
    n=12 if w>.811 else 6
    stride=(w-.12)/n
    for i in range(n):
        p=c+Y*.084+X*stride*(i-n*.5+.5)
        b.box(p,(stride*.982,.067,depth*.833),'leatherseat',.026,body,steps=1)
    for s in [-1,1]:
        p=c-Y*.044+X*s*(w*.5-.094)
        b.box(p-Y*.081,(.052,.137,depth*.96),'burned')
        b.tube(p-Z*depth*.45,p+Z*depth*.46,.018,'nut',7)

def bench():
    b=Part("Vinyl")
    for s in [-1,1]:
        x=s*.367
        z=.048 if s<0 else -.029
        cushion(b,x,z-.139,.427,.559,.497)
        backrest(b,x,.494,z+.071,.571,.579,.134 if s<0 else .229,s<0)
    cushion(b,0,.714,.438,1.314,.445)
    backrest(b,0,.491,.925,1.334,.523,.296)
    b.box((0,.286,.07),(1.428,.083,1.932),"carpet",.036,steps=1)
    b.box((0,.354,-.216),(.219,.123,1.191),'carcass',.042,steps=1)
    for s in [-1,1]:
        b.box((s*.371,.338,-.483),(.443,.023,.541),'tyre',.011,steps=1)
        for j in range(6):
            b.box((s*.371,.351,-.521+.049*j),(.363,.009,.017),'fanbelt')
    return b

def pedals(b):
    for i in range(3):
        q=V((-.558+i*.154,.397,-.679))
        b.tube(q,q+Y*.251-Z*.107,.009,"roadiron",6)
        b.box(q,(.064,.09,.024),'tyre',.007,spin(X,.392),steps=1)
    q=V((0,.41,-.296))
    b.box(q,(.137,.033,.171),'rubber',.014,steps=1)
    for i in range(4):
        b.tube(q+Y*.022*i,q+Y*(.022*i+.02),.061-.01*i,'carhose',9,.054-.01*i)
    tip=q+V((.037,.196,.059))
    b.tube(q,tip,.01,'chrome',8)
    b.orb(tip,(.031,.034,.031),'maple',11,6)
    b.box((.0,.41,.068),(.086,.039,.19),"rubber",.013,steps=1)
    b.tube((0,.419,.107),(0,.539,-.091),.016,'burned',7)
    b.tube((0,.512,-.04),(0,.564,-.133),.021,'fanbelt',8)


def dash():
    b=Part("DriverPanel")
    pedals(b)
    rolled(b,(.0,.73,-.791),X,Y,1.455,.192,.053,.216,'dash',steps=4)
    b.box((0,.831,-.789),(1.432,.059,.243),"fanbelt",.026,steps=1)
    rolled(b,(-.361,.791,-.674),X,Y,.479,.173,.046,.078,"rubber",steps=4)
    for i in range(3):
        q=V((-.51+i*.147,.798,-.633))
        r=.062 if i!=1 else .072
        b.tube(q-Z*.02,q+Z*.01,r,'gaugeold',16)
        b.torus(q+Z*.012,Z,r,.006,'chrome',17,5)
        for j in range(13):
            v=spin(Z,(-.786+j*.386))@X
            p=q+v*r*.91+Z*.013
            b.tube(p,p-v*.009,.0018,'dialold',4,caps=False)
        b.tube(q+Z*.014,q+Z*.014+V((-.037,.012+i*.004,0)),.0023,"motorred",5)
    b.box((.45,.738,-.661),(.379,.123,.032),"carcass",.014,steps=1)
    b.tube((.45,.772,-.639),(.45,.772,-.624),.016,'mill',8)
    for i in range(6):
        x=-.574+i*.084
        b.tube((x,.678,-.649),(x,.678,-.606),.016,'gaugeold',7,.026)
        b.tube((x,.678,-.609),(x,.678,-.601),.009,'nut',7)
    for x in [-.663,.046,.162]:
        p=V((x,.771,-.674))
        b.box(p,(.09,.081,.063),'gaugeold')
        for j in range(4):
            b.box(p+V((0,.024-j*.017,.033)),(.086,.004,.013),'zinc')
    b.box((.091,.683,-.639),(.267,.069,.061),'maroon')
    b.box((.091,.688,-.604),(.161,.021,.015),'dialold')
    for s in [-1,1]:
        q=V((.097+s*.102,.691,-.609))
        b.tube(q-Z*.011,q+Z*.024,.017,'chrome',9)
    # A thin bakelite rim with three stamped spokes.
    wheel=V((-.381,.781,-.444))
    normal=V((.0,.411,.89)).normalized()
    up=normal.cross(X)
    b.tube(wheel-normal*.318,wheel,.043,"fanbelt",11,.036)
    b.torus(wheel,normal,.179,.012,"rubber",34,7)
    for angle in [.167,pi-.167,1.496*pi]:
        u=X*cos(angle)+up*sin(angle)
        d=normal.cross(u)
        b.tube(wheel,wheel+u*.181,.016,"fanbelt",7,.012)
        p=wheel+normal*.013
        polygon(b,[p-d*.021,p+d*.019,p+u*.157+d*.009,p+u*.157-d*.009],normal,"mill")
    b.tube(wheel-normal*.02,wheel+normal*.017,.068,'rubber',15,.058,.006)
    b.tube(wheel+normal*.017,wheel+normal*.023,.043,'chrome',12)
    b.tube(wheel+normal*.019,wheel+normal*.027,.036,'rubber',12)
    b.tube(wheel-normal*.09,wheel-X*.149-normal*.014,.007,'wiper',6)
    return b

def ring():
    b=Part('LifeRing')
    # Rear-view mirror and a bleached ferry mascot tied to the stem.
    p=V((0,1.243,-.506))
    b.tube(p,p+Y*.099+Z*.078,.009,'chrome',7)
    rolled(b,p,X,Y,.202,.064,.016,.027,'rubber',steps=3)
    b.box(p+Z*.014,(.183,.054,.005),'reflector',.002,spin(Y,.097),steps=1)
    b.path([p+Y*.038,p-Y*.099+X*.004,p-Y*.133],.002,'cotton',4)
    c=p-Y*.166
    for i in range(8):
        b.torus(c,Z,.032,.009,'orange' if i%2 else 'cotton',5,5,start=i*tau/8.,end=(i+1)*tau/8.)
    return b

if __name__=="__main__":
    library('trimauto',[bench,dash,ring],.187,22)
