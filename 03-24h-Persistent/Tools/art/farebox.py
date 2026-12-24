"""Trolleybus interior parts. The outer door leaves fold inward in opposed pairs."""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from streetcar import *

def leaf():
    b=Part("Folding")
    for s in [-1,1]:
        b.box((0,1.553,s*.137),(.057,2.369,.054),'cream',.011,steps=1)
        b.box((0,1.537,s*.169),(.063,2.443,.019),'gasketcar',.006,steps=1)
        for t in range(3):
            y=.444+t*1.022
            p=V((0,y,s*.160))
            b.tube(p-Y*.071,p+Y*.122,.036,'roadiron',8)
            b.tube(p+Y*.031,p+Y*.077,.038,'chrome',8)
    for y,h in ((.505,.378),(1.552,.189),(2.659,.196)):
        b.box((0,y,0),(.056,h,.309),'cream',.014,steps=1)
        for s in [-1,1]:
            for t in [-1,1]:
                p=V((s*.026,y,t*.062))
                b.tube(p,p+X*s*.009,.008,'chrome',6)
    for y,h in ((1.076,.791),(2.094,.933)):
        c=Y*y
        for t in [-1,1]:
            outline(b,c+X*t*.029,-Z,Y,.223,h,.053,.011,'gasketcar',4,6)
            outline(b,c+X*t*.031,-Z,Y,.25,h+.025,.064,.006,'wiper',4,5)
    b.box((0,.318,0),(.046,.089,.294),'gasketcar',.006,steps=1)
    return b

def chair(yellow=False):
    b=Part("Tan" if yellow else "Sienna")
    pad='mustard' if yellow else 'hidebus'
    b.tube((0,0,0),(0,.392,0),.043,'wiper',9,.04)
    b.box((0,.016,0),(.312,.032,.24),'roadiron',.007,steps=1)
    b.box((0,.343,0),(.497,.039,.398),'wiper',.01,steps=1)
    for side in (-1,1):
        a=V((side*.243,0,0))
        path=rounded_line([a+V((0,.363,-.195)),a+V((0,.362,.206)),a+V((0,.959,.316)),V((0,.959,.316))],.079)
        line(b,path,.018,'chrome',7)
        b.tube(a+V((0,.551,.23)),a+V((-.051*side,.552,.208)),.017,'wiper',7)
        b.tube(a+V((0,.817,.289)),a+V((-.051*side,.799,.277)),.017,'wiper',7)
        for x in (-.123,.123):
            wheel_bolt(b,V((x,.032,side*.091)),Y,.009,'roadiron')
    b.box((0,.414,-.039),(.461,.116,.414),pad,.044,spin(X,.044),steps=2)
    b.box((0,.64,.206),(.463,.432,.127),pad,.048,spin(X,.16),steps=2)
    outline(b,(0,.439,-.039),X,-Z,.443,.39,.052,.006,'seatline',3,5)
    v=spin(X,.16)@Y
    outline(b,(0,.643,.221),X,v,.459,.418,.043,.005,'seatline',3,5)
    b.box((0,.64,.272),(.416,.414,.021),'maroon',.009,spin(X,.16),steps=1)
    for y in (.502,.779):
        for s in (-1,1):
            p=V((s*.175,y,.282+(y-.64)*.16))
            b.tube(p-Z*.008,p+Z*.009,.008,'wiper',6)
    return b

def loop():
    b=Part("Strap")
    b.torus(O,Z,.031,.009,'chrome',12,6)
    pts=[(-.013,-.012,0),(-.019,-.098,0),(-.076,-.217,0),(-.058,-.249,0),
         (0,-.262,0),(.062,-.249,0),(.079,-.221,0),(.021,-.11,0),(.014,-.012,0)]
    points=[profile_bend([V(p) for p in pts],i/32) for i in range(33)]
    b.sweep([(v,.014,.006) for v in points],'lining',6,up=Z)
    b.tube((-.027,-.085,0),(.029,-.085,0),.009,'chrome',6)
    b.tube((-.067,-.25,0),(.066,-.25,0),.016,'maple',7)
    return b

def rails():
    b=Part("Stanchions")
    for s in [-1,1]:
        p=V((s*.476,2.821,-4.002))
        b.tube(p,p+Z*9.39,.018,'yellow',9)
        for z in [-3.968,-.571,1.117,3.737,5.301]:
            x=.874 if s==1 and z< -3.9 else .483*s
            if s==1 and z< -3.9:
                b.tube((.475,2.822,z),(x,2.822,z),.021,'yellow',7)
            pts=[(x,DECK,z),(x,2.813,z),(x,3.013,z),(x+s*.339,3.076,z)]
            line(b,rounded_line(pts,.16),.023,'yellow',9)
            for y,dy,r in [(DECK,.051,.056),(1.32,.064,.031),(2.786,.067,.027)]:
                b.tube((x,y,z),(x,y+dy,z),r,'chrome',9,r*.808)
            b.tube((x,2.821,z-.048),(x,2.821,z+.049),.031,'wiper',7)
            if s==1 and z<5.2:
                line(b,rounded_line([(x,1.957,z),(min(1.069,x+.333),1.957,z),(min(1.158,x+.548),1.778,z),(1.239,1.778,z)],.061),.018,'yellow',9)
        for z in [-2.182,2.371]:
            b.tube((s*.474,2.779,z),(s*.474,3.073,z),.018,'yellow',8)
            b.tube((s*.474,2.828,z-.061),(s*.474,2.828,z+.061),.029,'wiper',8)
    for i in range(5):
        z=-4.527+i*2.166
        rolled(b,(0,3.039,z),X,Z,.223,.479,.03,.063,'chrome',steps=3)
        rolled(b,(0,3.006,z),X,Z,.184,.441,.024,.043,'buslight',steps=3)
        for d in (-1,1):
            b.box((0,2.976,z+.144*d),(.19,.012,.017),'wiper')
    return b

def operator():
    b=Part("Operator")
    # Screen and ticket hatch behind the grey coat of the driver's seat.
    b.box((-.713,1.317,-3.996),(.939,.906,.06),'panelbus',.018,steps=1)
    for x in [-1.16,-.270]:
        b.box((x,2.104,-3.996),(.061,1.778,.075),'chrome',.014,steps=1)
    for i in range(8):
        x=-1.071+.104*i
        b.tube((x,1.736,-3.987),(x,2.86,-3.987),.012,'wiper',7)
    for y in [1.804,2.354,2.835]:
        b.tube((-1.15,y,-3.978),(-.270,y,-3.978),.017,'chrome',8)
    b.box((-.713,1.688,-3.947),(.943,.047,.107),'chrome',.011,steps=1)
    # Instrument console, levers and steering wheel.
    b.box((-.393,1.171,-5.483),(1.588,.631,.308),'panelbus',.024,steps=1)
    b.box((-.391,1.478,-5.399),(1.601,.134,.477),'dash',.027)
    b.box((-.652,1.572,-5.373),(.621,.273,.233),'dash',.043,spin(X,-.479))
    d=spin(X,-.479)@Z
    for i in range(5):
        c=V((-.652+(i-2)*.108,1.592,-5.377))+d*.124
        r=.075 if i==2 else .043
        b.tube(c-d*.048,c+d*.019,r,'chrome',17,r*.961,.006)
        b.tube(c+d*.019,c+d*.024,r*.855,'gaugeold',16)
        n=d.cross(X)
        phi=-.763*i-.272
        b.tube(c+d*.029,c+d*.029+(X*cos(phi)+n*sin(phi))*r*.681,.003,'dialold',5)
        for t in range(7):
            a=pi*(t/6.)
            q=X*cos(a)+n*sin(a)
            b.tube(c+d*.027+q*r*.641,c+d*.027+q*r*.781,.0019,'dialold',4)
    for i in range(8):
        x=-.192+i*.059
        b.tube((x,1.537,-5.341),(x,1.558,-5.341),.019,'chrome',9)
        b.tube((x,1.558,-5.341),(x,1.581,-5.341),.017,['motorred','gasketcar','blinker','gasketcar'][i%4],8)
    c=V((-.649,1.734,-5.067))
    d=V((0,.843,.507)).normalized()
    b.tube(c-d*.471,c,.052,'wiper',10,.036)
    b.torus(c,d,.244,.017,'gasketcar',33,8)
    for i in range(3):
        q=spin(d,i*tau/3+.291)@X
        b.tube(c-d*.041,c+q*.244,.021,'wiper',8,.012)
        b.tube(c-d*.031,c+q*.238,.008,'chrome',6)
    b.tube(c-d*.104,c+d*.021,.053,'gasketcar',16,.061,.012)
    b.tube(c+d*.017,c+d*.028,.043,'chrome',14)
    b.box((-.992,1.331,-4.786),(.243,.087,.963),'dash',.037,steps=1)
    for z in (-4.741,-4.91):
        p=V((-.978,1.53,z))
        b.tube(p-Y*.213,p+Z*.057,.011,'chrome',7)
        b.orb(p+Z*.064,(.031,.037,.031),'wiper',9,5)
    b.box((-.644,1.04,-4.557),(.47,.353,.474),'wiper',.044,steps=1)
    b.box((-.649,1.271,-4.596),(.572,.177,.511),'lining',.067)
    b.box((-.649,1.548,-4.342),(.53,.663,.161),'lining',.063,spin(X,.11))
    for s in (-1,1):
        p=V((-.649+s*.25,1.304,-4.41))
        b.tube(p,p+Y*.497+Z*.069,.013,'chrome',7)
    # Coin receiver with a manual ticket cutter on a post.
    c=V((.874,1.94,-3.989))
    b.tube(c+Y*.213,c-Y*.267,.022,'yellow',9)
    b.tube(c+Y*.214,c+Y*.214+X*.286,.02,'yellow',9)
    b.tube(c-Y*.269,c-Y*.269+X*.291,.02,'yellow',9)
    rolled(b,c,X,Y,.258,.319,.051,.215,'motorred',steps=4)
    b.box(c+Z*.116-Y*.041,(.211,.089,.033),'wiper',.014,steps=1)
    b.box(c+Z*.137-Y*.043,(.148,.023,.013),'gasketcar')
    b.tube(c+X*.082,c+X*.161,.036,'chrome',9,.04)
    b.box(c+Y*.151-Z*.014,(.099,.02,.018),'gasketcar',.006,steps=1)
    b.box(c+Y*.161-Z*.014,(.061,.014,.009),'burned')
    for j in range(13):
        b.box(c+V((-.073+.012*j,-.057,.136)),(.007,.009,.014),'chrome')
    return b

def crank():
    b=Part("Winder")
    b.tube((0,0,0),(.022,0,0),.029,'roadiron',12,.026,.004)
    b.tube((.012,0,0),(.019,.119,.118),.014,'chrome',10)
    b.tube((.011,.119,.118),(.118,.119,.118),.021,'maple',12,.027,.006)
    wheel_bolt(b,V((.116,.119,.118)),X,.014,'chrome')
    return b

if __name__=="__main__":
    library('farebox',[leaf,chair,lambda:chair(True),loop,rails,operator,crank],.211,27)