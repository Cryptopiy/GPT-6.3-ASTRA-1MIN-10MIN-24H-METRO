"""Rolling gear, subframe and engine under the bent hood of the courtyard car."""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from coachworks import *
colors.update(dict(tyre="2d2b28",threaded="3e3a34",roadiron="675347",burned="2a231c",
    gasketcar="171515",airfilter="503e31",chrome="b5b4ac",carhose="292927",fanbelt="383634",
    copperwire="9c5e39",oilcan="83714b",volt="b19a74",motorred="88351a"))
AXLES=(-1.398,1.19)
T:float=.269

def flattire(dented):
    b=Part('Flat' if dented else 'Wheel')
    rng=random.Random(9386)
    # X is the local axle, the outboard wheel face is +X.
    d=X
    rings=[(-.054,.191,.14,.746),(-.079,.208,.27,.895),(-.091,.234),(-.097,.261,.36),
           (-.092,.295,.58),(-.073,.315,.58),(-.058,.322,.24),(-.042,.323,.01),
           (-.032,.312,.0,.58),(-.024,.323),(-.009,.324),(.0,.314,.0,.56),(.009,.325),
           (.026,.324),(.032,.311,.0,.6),(.042,.322),(.058,.322),(.075,.317,.35),
           (.092,.294,.443),(.097,.279),(.099,.276,.48),(.097,.27),(.098,.252),(.099,.239,.21),
           (.096,.226),(.091,.209,.11,.874),(.078,.196,.24,.578),(.063,.191,.06,.473)]
    bands(b,'tyre',d,O,rings,32)
    b.torus(X*.098,X,.258,.0027,'threaded',32,4)
    for i in range(26):
        a=tau*i/26
        v=Y*cos(a)+Z*sin(a)
        for sx in [-1,1]:
            q=v*.318+X*sx*.047
            m=spin(X,a)@spin(Y,sx*.352)
            b.box(q,(.067,.014,.028),'threaded',rot=m)
    # Flatten the contact patch and bulge the sidewalls under the axle.
    limit=.246 if dented else .276
    for j,(x,ny,y) in enumerate(b.pts):
        dist=max(.0,-y-limit)
        s=clamp((-y-limit+.061)/.076,.0,1.)
        x*=1.+s*.142+(dist*.631)
        if dented:y+=.009*sin(ny*14)*s+.009*x*s
        y=max(y,-limit)
        b.pts[j]=(x,ny*1.013,y)
    rim=[(-.081,.203,.579,.531),(-.092,.216,.78),(-.082,.222,.37),(-.061,.212,.04),
         (.072,.209,.04),(.081,.223,.521),(.094,.22,.883),(.095,.21,.23),(.087,.201,.06,.723),
         (.083,.188,.31,.614),(.061,.177,.23,.521),(.057,.164,.1,.414)]
    bands(b,'roadiron',d,O,rim,28)
    b.tube(-X*.067,X*.034,.176,'burned',26)
    # Pressed ventilation holes. Each sector has a real opening and rolled lip.
    for i in range(12):
        angle=i*tau/12
        u=Y*cos(angle)+Z*sin(angle)
        v=d.cross(u)
        c=X*.066+u*.14
        rings=[]
        b.mat('roadiron')
        points=[]
        for j in range(8):
            t=tau*j/8
            radius=.14+.0328*round(cos(t)*1.046)
            phi=angle+.2618*round(sin(t)*1.046)
            rad=Y*cos(phi)+Z*sin(phi)
            points.append(b.vert(rad*radius+X*(.064-.008*cos(t)),X+rad*.32,.128,.739))
        rings.append(points)
        for rad,dx,edge,oc in [(.022,.003,.55,.91),(.0188,.001,.863,.772),(.018,-.016,.031,.311)]:
            hole=[]
            for j in range(8):
                t=tau*j/8
                side=u*cos(t)+v*sin(t)
                hole.append(b.vert(c+X*dx+side*rad,X*(1.2 if edge>.3 else .29)-side*.535,edge,oc))
            rings.append(hole)
        b.connect(rings)
    bands(b,'roadiron',X,O,[(.072,.109,.13,.781),(.085,.084,.631,.939),(.078,.07,.07,.768),(.084,.051,.741,.696)],18)
    b.tube(X*.045,X*.097,.052,'roadiron',15,.047,.005)
    b.tube(X*.089,X*.109,.038,'zinc',11,.033,.004)
    for i in range(5):
        d=spin(X,i*tau/5)@Y
        c=X*.079+d*.068
        wheel_bolt(b,c,X,.011,'mill')
    b.tube((.084,.0,.189),(.128,.0,.18),.007,'gasketcar',6,.005)
    return b


def frame():
    b=Part("Axles")
    b.box((0,.241,.077),(1.386,.104,1.976),"burned",.018,steps=1)
    for x in [-.424,.424]:
        b.box((x,.236,.127),(.124,.114,3.519),"burned",.014,steps=1)
        b.tube((x,.181,-1.839),(x,.181,1.68),.018,"roadiron",6)
    for i,z in enumerate(AXLES):
        c=V((0,T,z))
        b.tube(c-X*.721,c+X*.721,.037,'roadiron',8)
        b.orb(c,(.148,.087,.134),"burned",11,6)
        for side in [-1,1]:
            hub=c+X*.624*side
            b.tube(hub-X*.072,hub+X*.072,.104,'roadiron',9)
            base=hub-Y*.061
            b.tube(base,base-X*.18*side+Y*.163+Z*.107,.036,"burned",6)
            # Inner arch shields behind the tires.
            r=.369
            def cover(u,v):
                a=u*pi
                return V((side*(.427+v*.358),T+r*sin(a),z+r*cos(a)))
            grid(b,"burned",19,1,cover,-Y)
            grid(b,"roadiron",19,1,cover,Y)
            b.box((.441*side,.433,z),(.031,.436,.69),'burned')
    line(b,[(.19,.28,-1.32),(.264,.161,-.96),(.234,.124,.1),(.26,.163,.842),(.211,.241,1.331),(.341,.185,1.751),(.443,.191,2.117)],.033,'roadiron',7,3)
    b.tube((.298,.199,1.358),(.399,.177,1.903),.087,'zinc',9,.078,.014)
    b.tube((.431,.187,2.113),(.444,.191,2.118),.027,'burned',10)
    return b

def engine():
    b=Part("BonnetSpace")
    at=V((0,.427,-1.431))
    # Crankcase, cylinder block and head.
    b.box(at+Y*.074,(.417,.361,.697),"throat",.036,steps=1)
    b.box(at+Y*.249,(.429,.088,.691),"motor",.022,steps=1)
    b.box(at+Y*.291+X*.064,(.243,.114,.624),"roadiron",.031,steps=2)
    for i in range(7):
        z=-1.693+.083*i
        b.box((.079,.774,z),(.178,.019,.016),"airfilter")
        for s in [-1,1]:
            wheel_bolt(b,V((s*.193,.723,z)),Y,.009,"nut")
    b.tube((.061,.769,-1.618),(.061,.799,-1.618),.039,"throat",9,.038)
    b.box((.059,.801,-1.618),(.057,.014,.017),"nut")
    # Carburettor and the black, pressed steel filter pan.
    c=V((-.131,.77,-1.36))
    b.tube(c-Y*.132,c+Y*.022,.075,"roadiron",10,.083)
    b.tube(c,c+Y*.098,.196,'airfilter',24,.193,.015)
    b.torus(c+Y*.083,Y,.188,.014,"roadiron",24,5)
    b.torus(c+Y*.102,Y,.134,.009,"current",20,5)
    b.tube(c+Y*.093,c+Y*.112,.104,'roadiron',17,.086)
    b.tube(c+Y*.104,c+Y*.132,.018,'zinc',8,.012)
    b.box(c+Y*.128,(.053,.009,.013),'nut')
    b.tube(c-X*.174+Y*.036,c-X*.276+Y*.058-Z*.118,.034,'airfilter',10,.049)
    # Ribbed intake duct, alternator, belt and front pulleys.
    tube=[(.233,.69,-1.19),(.366,.748,-1.361),(.441,.701,-1.578),(.493,.496,-1.657)]
    line(b,tube,.041,"carhose",9,5)
    pts=[V(x) for x in tube]
    for i in range(15):
        p=profile_bend(pts,.02+.059*i)
        q=profile_bend(pts,.027+.059*i)
        b.tube(p,q,.045,'fanbelt',9,.045)
    for x,y,r in [(.0,.489,.074),(.25,.55,.067),(.076,.65,.062)]:
        c=V((x,y,-1.784))
        b.tube(c+Z*.067,c-Z*.022,r,'roadiron',12,r*.916)
        b.torus(c,Z,r,.009,'fanbelt',12,4)
        b.tube(c,c-Z*.033,r*.226,'mill',7,.012)
    line(b,[(-.032,.432,-1.79),(.255,.489,-1.79),(.31,.552,-1.79),(.099,.717,-1.79),(.026,.691,-1.79),(-.066,.5,-1.79),(-.032,.432,-1.79)],.009,'fanbelt',4)
    for j in range(4):
        z=-1.69+j*.123
        q=V((.207,.66,z))
        b.tube(q-X*.051,q+X*.116,.018,'motor',7,.014,.004)
        line(b,[q+X*.092,q+X*.128+Y*.064, (.274,.812,-1.35+j*.023),(.206,.763,-1.149),(.243,.682,-1.133)],.0072,
             "copperwire" if j==2 else "carhose",6,4)
        b.path(rounded_line([(-.163,.58,z),(-.275,.562,z),(-.337,.513,z),(-.304,.427,-1.262)],.076),.023,'roadiron',7)
    # Battery, filler caps, fluid reservoirs and chain of spring clips.
    b.box((-.518,.654,-1.686),(.306,.251,.193),"fanbelt",.013,steps=1)
    b.box((-.518,.781,-1.686),(.318,.034,.202),"throat",.009,steps=1)
    for i in range(6):
        x=-.634+i*.046
        b.tube((x,.797,-1.684),(x,.814,-1.684),.018,"motorred" if i==0 else "oilcan",7)
    for s in [-1,1]:
        c=V((-.515+s*.121,.794,-1.752))
        b.tube(c,c+Y*.029,.018,'mill',8,.014)
        line(b,[c+Y*.023,c+Y*.051+Z*.177,c+Y*.016+Z*.318,c+Y*.069+Z*.424,c+Z*.611],.011,
             'motorred' if s>0 else 'carhose',6,5)
    for i,x in enumerate([-.497,.566]):
        c=V((x,.69,-1.057))
        b.box(c,(.146,.212,.142),"oilcan",.026,steps=2)
        b.tube(c+Y*.089,c+Y*.148,.041,'motorred' if i else 'fanbelt',10,.038)
        b.tube(c+Y*.13,c+Y*.157,.052,'throat',12,.054)
        line(b,[c,c+Z*.023+X*.139,c+X*.184-Z*.074-Y*.045,c+X*.144-Y*.34],.008,'carhose',6,4)
    # Radiator vanes, support saddle and lower crossmember.
    b.box((0,.56,-1.909),(1.112,.41,.057),'burned',.011,steps=1)
    for j in range(20):
        x=-.532+j*.055
        b.box((x,.559,-1.946),(.012,.383,.024),'throat')
    b.tube((-.512,.758,-1.926),(.523,.758,-1.926),.027,'roadiron',8)
    b.tube((.198,.757,-1.921),(.198,.809,-1.921),.04,'mill',10)
    b.box((.197,.809,-1.921),(.09,.011,.036),'roadiron')
    b.box((0,.293,-1.329),(1.267,.046,1.139),'burned')
    return b


if __name__=="__main__":
    library('chassis',[lambda: flattire(False),lambda: flattire(True),frame,engine],.218,28)
