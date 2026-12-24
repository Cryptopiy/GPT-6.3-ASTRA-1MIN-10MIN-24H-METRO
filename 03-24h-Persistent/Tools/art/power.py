"""Original electromechanical fittings of the Zaton pump chamber.
Cabinet local Z points towards the operator. Shaft centre is a separate pivot.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from forge import *
colors.update(dict(cabinet='759688',edgeiron='554C40',insulator='E9DAB5',pureblack='161514',rubber='282522',galvanized='968a73',pilot='ffaa12',copper='aa6739',lever='bf311c',cage='534438',tin='938571',slate='374440',plate='262c29',nut='857460',braid='312d29'))

def fixing(b,c,normal,r=.017,k='nut',washer=True):
    p=V(c);n=axis(normal)
    if washer:b.tube(p,p+n*r*.33,r*1.285,'edgeiron',12,bevel=r*.126)
    b.tube(p+n*r*.219,p+n*r*.956,r,k,6,bevel=r*.157,phase=R.random()*pi)
    b.tube(p+n*r*.853,p+n*r*1.09,r*.492,'edgeiron',9,bevel=r*.176)
def rounds(b,c,ratio,rad=.012,k='nut'):
    p=V(c)
    for sx in [-1,1]:
        for sy in [-1,1]:
            fixing(b,p+V((ratio[0]*sx,ratio[1]*sy,0)),Z,rad,k)

def cover(b,c,wh,k='cabinet',r=.018,depth=.044):
    p=V(c)
    b.box(p-Z*(depth*.5),(wh[0],wh[1],depth),k,r)
    rounds(b,p,(wh[0]*.5-.032,wh[1]*.5-.032),.011)
def cabinet():
    reset()
    b=Part("Cabinet")
    parts=[b]
    # The rear has a folded over seam and a blind inspection hatch.
    b.box((0,-.116,-.301),(1.17,2.426,.466),'cabinet',.034)
    b.box((0,-.18,-.529),(1.111,2.224,.063),'edgeiron',.026)
    b.box((0,-.108,-.075),(1.192,2.416,.073),'edgeiron',.019)
    b.box((0,.219,-.046),(1.17,1.671,.047),'pureblack',.017)
    cover(b,(0,.221,0.),(1.165,1.667),r=.02)
    cover(b,(0,-.959,-.006),(1.158,.652),r=.016)
    b.box((0,-1.345,-.272),(1.248,.092,.592),'slate',.016)
    for s in [-1,1]:
        for z in [-.468,-.093]:
            b.box((s*.48,-1.372,z),(.125,.124,.138),'edgeiron',.014)
        for y in [-.89,-.424,.864]:
            center=V((s*.578,y,-.021))
            b.tube(center-Y*.126,center+Y*.126,.028,'edgeiron',13,bevel=.004)
            for i in [-1,0,1]:
                h=center+Y*i*.069
                b.tube(h-Y*.031,h+Y*.031,.035,'nut',16,bevel=.0037)
                b.box(h+V((-.032*s,0,.026)),(.064,.046,.017),'edgeiron',.006)
                b.screw(h+V((-.046*s,0,.036)),Z,.008,'nut','pureblack')
        # Porcelain feedthroughs and flanged cable entries.
        for j in range(3):
            p=V((s*(.164+j*.137),1.074,-.271+.031*j))
            b.tube(p,p+Y*.047,.057,'edgeiron',14,bevel=.006)
            b.tube(p+Y*.025,p+Y*.109,.038,'braid',14,bevel=.007)
            b.tube(p+Y*.041,p+Y*.075,.048,'nut',8,bevel=.004)
            b.torus(p+Y*.104,Y,.038,.006,'brass',14,5)
    for i in [-1,1]:
        for j in range(6):
            p=V((i*.251,-.814-j*.064,.001))
            b.box(p,(.362,.037,.013),'pureblack',.005)
            b.box(p+V((0,.01,.016)),(.369,.053,.018),'cabinet',.008,spin(X,-.615),.91)
            for s in [-1,1]: b.box(p+V((s*.177,0,.013)),(.013,.041,.028),'cabinet',.006)
    # Printed tags are rendered at exact scale on separate plates in Godot.
    b.box((0,.981,.009),(.856,.09,.019),'plate',.008)
    for s in [-1,1]:b.screw((s*.4,.981,.018),Z,.011,'brass','pureblack')
    b.box((.0,-.694,.004),(.442,.072,.022),'edgeiron',.007)
    b.box((-.108,-.492,.009),(.339,.084,.019),'plate',.006)
    b.box((.281,.173,.006),(.225,.062,.015),'plate',.006)
    for y in [-.331,.093]:b.box((.153,y,.007),(.094,.057,.015),'plate',.006)
    # Loom feeds secured inside porcelain clips on the service edge.
    for j in range(3):
        p=V((-.469,.099-j*.192,0))
        b.tube(p,p+Z*.026,.07,'pureblack',21,bevel=.006)
        b.tube(p+Z*.015,p+Z*.095,.049,'insulator',24,bevel=.012)
        for k in range(3):b.torus(p+Z*(.035+k*.019),Z,.05,.01,'insulator',24,7)
        b.tube(p+Z*.086,p+Z*.11,.041,'brass',24,bevel=.005)
        b.tube(p+Z*.107,p+Z*.125,.034,'edgeiron',8,bevel=.004)
        b.screw(p+Z*.124,Z,.016,'nut','pureblack')


    # Round and square gauges have real pointers, pinions, adjustment screws and bezels.
    for j,(x,y,r) in enumerate([(0,.71,.188),(-.362,.657,.133),(.357,.657,.133)]):
        p=V((x,y,0.))
        b.tube(p,p+Z*.032,r*1.14,'edgeiron',48,bevel=.012)
        for k in range(4):
            a=pi*.25+k*pi*.5
            v=V((sin(a),cos(a),0))
            b.screw(p+v*r*1.05+Z*.029,Z,.009,'nut','pureblack')
        b.tube(p+Z*.022,p+Z*.086,r,'plate',48,bevel=.012)
        b.torus(p+Z*.071,Z,r,.009,'copper',44,7)
        b.torus(p+Z*.098,Z,r*.919,.015,'nut',48,9)
        b.torus(p+Z*.105,Z,r*.923,.009,'edgeiron',48,9)
        b.torus(p+Z*.099,Z,r*.849,.003,'pureblack',48,6)
        b.screw(p-Y*r*.677+Z*.089,Z,.012,'nut','pureblack')
        along="Meter"+str(j)
        n=Part(along,p+Z*.095)
        n.tube(n.origin-Y*.035,n.origin+Y*r*.706,.00411,'pureblack',8,r2=.00171)
        n.tube(n.origin-Y*.029,n.origin+Y*.056,.007,'pureblack',8,r2=.003)
        n.tube(n.origin-Z*.008,n.origin+Z*.009,.013,'nut',16,bevel=.003)
        n.screw(n.origin+Z*.007,Z,.005,'brass','pureblack')
        parts.append(n)
    for i,x in enumerate([-.367,-.107]):
        p=V((x,.347,.0))
        b.box(p+Z*.03,(.23,.174,.068),'plate',.009)
        for s in [-1,1]:
            b.box(p+V((s*.106,0,.066)),(.017,.168,.025),'edgeiron',.007)
            b.box(p+V((0,s*.078,.066)),(.217,.017,.024),'edgeiron',.005)
        center=p-Y*.067+Z*.071
        n=Part("Meter"+str(i+3),center)
        n.tube(center,center+Y*.12,.0031,'pureblack',7,r2=.0015)
        n.screw(center,Z,.009,'nut','pureblack')
        parts.append(n)


    # A Bakelite lens, three contacts and a relay test button.
    p=V((.28,.337,0))
    b.tube(p,p+Z*.048,.103,'plate',24,bevel=.012)
    b.tube(p+Z*.036,p+Z*.069,.079,'copper',24,bevel=.009)
    b.torus(p+Z*.071,Z,.067,.009,'edgeiron',28,7)
    for k in range(3):
        v=V((sin(k*tau/3),cos(k*tau/3),0))
        b.screw(p+v*.088+Z*.047,Z,.009,'nut','pureblack')
    lens=Part('Pilot',p+Z*.066)
    lens.orb(lens.origin,(.061,.061,.041),'pilot',28,14)
    parts.append(lens)
    for i in [1,2,3]:
        b.torus(p+Z*(.068+i*.01),Z,sqrt(1.-(i/4.2)**2)*.061,.0018,'edgeiron',32,5)
    b.tube((.453,.274,0),(.453,.274,.037),.037,'edgeiron',18,bevel=.004)
    b.tube((.453,.274,.032),(.453,.274,.048),.025,'pureblack',18,bevel=.006)
    # Knife switch on the front. Rusted stops, rolled edges, and bolted cheeks.
    shaft=V((-.111,-.084,.156))
    base=shaft-Z*.156
    b.box(base+Z*.024,(.398,.658,.048),'edgeiron',.016)
    b.box(base+Z*.045,(.337,.596,.039),'nut',.013)
    rounds(b,base+Z*.047,(.173,.295),.014,'nut')
    b.box(base+Z*.069,(.151,.554,.044),'pureblack',.007)
    for s in [-1,1]:
        b.box(base+V((.099*s,0,.123)),(.044,.478,.104),'plate',.017)
        b.tube(shaft+X*.078*s,shaft+X*.119*s,.131,'edgeiron',32,bevel=.008)
        b.tube(shaft+X*.115*s,shaft+X*.132*s,.079,'copper',24,bevel=.007)
        b.tube(shaft+X*.119*s,shaft+X*.161*s,.053,'nut',8,bevel=.005)
        b.screw(shaft+X*.16*s,X*s,.021,'nut','pureblack')
        for q in [-1,1]:
            fixing(b,base+V((.099*s,q*.193,.176)),Z,.017)
            b.box(base+V((.067*s,q*.244,.107)),(.039,.043,.058),'copper',.005)
    for s in [-1,1]:
        b.tube(base+V((-.089,.244*s,.14)),base+V((.089,.244*s,.14)),.017,'nut',12,bevel=.002)
    switch=Part('Pull',shaft)
    switch.tube(shaft-X*.079,shaft+X*.079,.093,'nut',32,bevel=.009)
    for i in range(-2,3):
        switch.torus(shaft+X*.028*i,X,.094,.005,'edgeiron',28,6)
    switch.box(shaft+Z*.22,(.092,.081,.377),'lever',.014,steps=3)
    switch.box(shaft+Z*.097,(.123,.111,.072),'edgeiron',.012)
    for s in [-1,1]:
        switch.box(shaft+Z*.229+X*.046*s,(.009,.029,.223),'copper',.003)
        for t in [.113,.326]:
            switch.screw(shaft+Y*.041*s+Z*t,Y*s,.01,'nut','pureblack')
    switch.tube(shaft+Z*.354,shaft+Z*.412,.079,'edgeiron',28,bevel=.008)
    switch.tube(shaft+Z*.372,shaft+Z*.418,.071,'lever',28,bevel=.011)
    switch.orb(shaft+Z*.445,(.097,.097,.097),'lever',36,22)
    switch.torus(shaft+Z*.508,Z,.072,.0036,'copper',28,6)
    switch.screw(shaft+Z*.539,Z,.012,'nut','pureblack')
    parts.append(switch)
    from finish import finish
    finish("switchboard",parts,.162)

if __name__=="__main__":
    cabinet()
