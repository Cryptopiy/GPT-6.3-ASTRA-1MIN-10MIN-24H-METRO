"""River workers' apartment entrance. A real open passage behind the side-hinged steel door."""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from panels import *
colors.update(dict(doorsch="374d47",edgedoor="503d31",ornament="6d4435",oak="89674e",
    lectern="584e3b",linoleum="574638",postbox="40615d",flyer="9e896d",concrete="72675c",
    grout="656158",frosted="cdc5a9"))
THRESHOLD=.57
GAP=(-.848,.849,THRESHOLD,2.737)
PLATE=(-.836,.841,.582,2.733)
OPEN_WIDTH=1.147

def portal():
    b=envelope("Gatehouse",GAP,"tealmosaic")
    # Galvanised weatherstrip at the foot of the jamb.
    b.box((0,.584,-.098),(1.72,.038,.472),"sill",.006,steps=1)
    frame(b,PLATE,.008,.057,.211,"edgedoor")
    b.box((.595,1.658,-.064),(.442,2.064,.099),"doorsch",.009,steps=1)
    for h in [1.357,2.264]:
        frame(b,(.391,.784,h-.282,h+.27),.012,.03,.046,"edgedoor")
    for x in [.388,.756]:
        b.box((x,1.649,.009),(.033,2.034,.036),"edgedoor")
    # Screws, door intercom, vertical supply trunking.
    c=V((-1.027,1.652,.044))
    b.box(c,(.139,.374,.122),'lectern',.018,steps=1)
    for i in range(3):
        for j in range(4):
            q=c+V((.036*(i-1),.01-j*.04,.067))
            b.tube(q-Z*.011,q+Z*.009,.011,'nut',7,.01)
    for i in range(6):
        b.box(c+V((0,.055+i*.013,.063)),(.086,.004,.003),'black')
    b.tube(c+V((0,.149,.061)),c+V((0,.149,.075)),.008,'pilot',8)
    b.path([c,c+Y*.64,c+Y*.643-X*.21,c+Y*1.234-X*.21],.013,'braid',7)
    for y in [2.611,1.895]:
        b.box((-1.241,y,.036),(.074,.023,.064),'current')
    for y in [.857,2.402]:
        b.tube((-.796,y-.077,.057),(-.796,y+.078,.057),.027,'nut',10)
    return b

def front_door():
    b=Part("SteelDoor")
    w=OPEN_WIDTH
    # Origin is on the lower hinge pin.
    b.box((w*.5,1.024,-.027),(w,2.045,.067),"doorsch",.013,steps=1)
    for x in [.054,w-.054]:
        b.box((x,1.022,.025),(.101,2.023,.062),"doorsch",.006,steps=1)
    for h in [.138,.981,1.983]:
        b.box((w*.5,h,.028),(w-.189,.11,.053),"doorsch",.008,steps=1)
    for z in [1,-1]:
        frame(b,(.119,w-.119,.243,.888),.043 if z>0 else -.053,.044,.017,"edgedoor")
        if z>0:
            b.box((w*.5,.135,.064),(w-.08,.217,.024),"edgedoor",.009,steps=1)
        else:
            b.box((w*.5,1.031,-.084),(w,.066,.059),"edgedoor")
    # Bolted upper vent grille with deep shadows in its slots.
    b.box((w*.5,1.561,.018),(.489,.303,.039),'black')
    frame(b,(.29,w-.29,1.38,1.75),.057,.04,.061,'edgedoor')
    for j in range(6):
        b.box((w*.5,1.421+j*.051,.048),(.496,.051,.021),'doorsch',rot=spin(X,.521))
    for z in [1,-1]:
        c=V((w-.123,.988,-.023+z*.089))
        b.box(c,(.096,.338,.029),"edgedoor",.007,steps=1)
        path=rounded_line([c+Y*.067,c+Y*.067+Z*.083*z,c-Y*.069+Z*.083*z,c-Y*.069],.032,4)
        b.path(path,.016,"nut",7)
        b.tube(c-Y*.129,c-Y*.129+Z*.022*z,.022,"brass",8)
        b.box(c-Y*.129+Z*.024*z,(.006,.028,.004),"black")
        for y in [.152,-.152]:
            stud(b,c+Y*y+Z*.016*z,Z*z,.006,"nut",6,False)
    for z in [-1,1]:
        for x in [.041,w-.041]:
            for y in [.218,.997,1.93]:
                q=V((x,y,-.021+.079*z))
                b.tube(q,q+Z*.016*z,.014,'nut',6,.011)
    return b


def postboxes():
    b=Part("Letters")
    # Local +Z points into the room. Individual handles, locks, slots, and letters.
    b.box((0,.0,-.077),(1.572,1.083,.177),"edgeiron",.023,steps=1)
    rng=random.Random(58267)
    for i in range(5):
        for j in range(4):
            q=V(((i-2)*.305,(1.5-j)*.261,.043))
            c="doorsch" if rng.random()>.35 else "postbox"
            angle=rng.choice([.0,.0,.0,.0,-.022,-.147,.038,.0])
            if i==3 and j==2:angle=-.735
            if (i,j) in [(0,2),(4,1)]:
                b.box(q,(.291,.241,.077),"black")
                continue
            b.box(q,(.294,.245,.067),c)
            # Bottom hinged doors, bent outwards at odd angles.
            origin=q+V((.0,-.118,.039))
            basis=spin(X,-angle)
            b.box(origin+basis@Y*.119,(.288,.237,.016),c,.004,basis,steps=1)
            b.box(origin+basis@V((0,.184,.01)),(.221,.022,.005),"black",rot=basis)
            b.box(origin+basis@V((0,.2,.018)),(.229,.011,.036),"nut",rot=basis)
            lock=origin+basis@V((.0,.126,.014))
            b.tube(lock,lock+basis@Z*.014,.015,"nut",7,.012)
            b.box(lock+basis@Z*.016,(.003,.014,.004),"black",rot=basis)
            b.box(origin+basis@V((0,.064,.011)),(.065,.033,.004),"flyer",rot=basis)
            if (i+j*2)%7==1:
                b.box(origin+basis@V((.012,.154,.038)),(.174,.078,.007),'flyer',rot=basis@spin(Z,.067)@spin(X,-.93))
    return b

def rails():
    b=Part("LandingRail")
    p=V((0,.569,.218))
    mid=V((.0,.569,1.584))
    q=V((.0,.0,2.597))
    for pos in [p,mid,V((0,.139,2.427))]:
        b.box(pos+Y*.037,(.122,.074,.134),'current',.009,steps=1)
        b.tube(pos,pos+Y*.922,.027,'ornament',7)
        b.tube(pos+Y*.065,pos+Y*.113,.039,'nut',8,.036)
    for h in [.269,.837,.94]:
        path=rounded_line([p+Y*h,mid+Y*h,q+Y*h],.106,5)
        b.path(path,.022 if h<.86 else .035,"ornament",7)
    for a,c in [(p,mid),(mid,q)]:
        for i in range(1,7):
            base=a.lerp(c,i/7)
            b.tube(base+Y*.276,base+Y*.835,.009,'current',5)
        for i in [2,4,6]:
            hub=a.lerp(c,(i-.5)/7)+Y*.532
            b.torus(hub,X,.074,.007,"ornament",13,4,oval=1.97)
    return b


def canopy():
    b=Part("Awning")
    b.box((0,3.126,1.241),(3.883,.179,2.707),"concrete",.019,steps=1)
    b.box((0,3.239,1.238),(3.931,.053,2.731),"cement",.009,steps=1)
    b.box((.0,2.984,2.225),(3.64,.118,.168),"cement",.009,steps=1)
    for s in [-1,1]:
        b.box((1.66*s,2.984,1.181),(.16,.118,2.431),"concrete")
        c=V((1.664*s,0,2.218))
        b.tube(c-Y*.064,c+Y*2.983,.073,"postbox",13,.067)
        b.tube(c-Y*.093,c+Y*.191,.098,"current",13,.094)
        b.tube(c+Y*.167,c+Y*.223,.112,"ornament",13,.109,.006)
        b.tube(c+Y*2.731,c+Y*2.92,.078,"ornament",11,.13)
        b.box(c+Y*2.918,(.304,.041,.301),"current",.008,steps=1)
        for sx in [-1,1]:
            for sz in [-1,1]:
                stud(b,c+V((.097*sx,2.895,.11*sz)),-Y,.014,"nut",6)
    b.box((0,3.238,2.616),(3.936,.093,.016),"sill")
    for s in [-1,1]:
        b.box((s*1.963,3.231,1.258),(.009,.087,2.702),"sill")
    return b

def sconce():
    b=Part("LandingLamp")
    p=V((0,0,.089))
    b.tube(p-Z*.111,p,.139,"current",20,.152,.01)
    b.tube(p-Z*.007,p+Z*.018,.131,"pot",19,.133,.003)
    b.orb(p+Z*.027,(.113,.113,.063),"frosted",18,11)
    b.torus(p+Z*.023,Z,.117,.011,"ornament",24,6)
    for j in range(5):
        d=V((cos(tau*j/5),sin(tau*j/5),0))
        b.path([p+Z*.013+d*.121,p+Z*.079+d*.116,p+Z*.1+d*.076,p+Z*.103+d*.024],.005,"current",5)
    b.torus(p+Z*.101,Z,.026,.004,"current",12,5)
    b.path([p-Z*.05,p-Z*.05+Y*.158,p-Z*.05+Y*.191],.012,"braid",7)
    return b

def steps():
    b=Part("Doorstep")
    b.box((0,.241,.712),(2.547,.553,1.641),'cement',.024,steps=1)
    b.box((0,.532,.723),(2.628,.077,1.719),'concrete',.013,steps=1)
    for i in range(3):
        h=.4275-i*.1425
        z=1.7125+i*.281
        b.box((0,h*.5-.035,z),(2.583,h,.322),'cement',.011,steps=1)
        b.box((0,h-.031,z+.023),(2.622,.062,.312),'concrete',.007,steps=1)
        b.box((.0,h-.046,z+.181),(2.553,.014,.006),'ornament')
    return b

if __name__=="__main__":
    library('vestibule',[portal,front_door,postboxes,rails,canopy,sconce,steps],.341,36)
