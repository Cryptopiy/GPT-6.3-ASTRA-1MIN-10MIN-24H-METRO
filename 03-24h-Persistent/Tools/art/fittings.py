"""Foundry pieces for the station wall, disused lift and evacuation gangway."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from decay import *
colors.update(dict(fitting='4e4541',safety='b66224',enamelled='b5b4ab',cork='37362f',foglight='ffb15e',frost='edbe8b',lacquer='722f21'))

def garland(b,p,d,r,key='fitting'):
    d=axis(d)
    p=V(p)
    u,v=perps(d)
    for a,h in [(-1,-.037),(1,.006)]:
        b.tube(p+d*h,p+d*(h+.031),r*1.387,key,28,bevel=.004)
        b.torus(p+d*(h+.022 if a<0 else h+.008),d,r*1.372,.004,'edgeiron',26,5)
    b.tube(p-d*.006,p+d*.006,r*1.336,'black',26)
    for i in range(8):
        t=i*tau/8
        k=p+(u*cos(t)+v*sin(t))*r*1.204
        b.tube(k-d*.066,k+d*.056,r*.072,'edgeiron',7)
        for j in [-1,1]:
            stud(b,k+d*j*.037,d*j,.014 if r>.09 else .012,'nut',6,True)
def handle_wheel(b,p,d,r,k='lacquer'):
    p=V(p);d=axis(d)
    u,v=perps(d)
    b.torus(p,d,r,r*.084,k,32,8)
    b.torus(p+d*r*.035,d,r*.923,r*.016,'edgeiron',34,5)
    for i in range(5):
        theta=.28+tau*(i/5)
        radial=u*cos(theta)+v*sin(theta)
        q=p+radial*r
        b.tube(p-d*.037,q,r*.076,k,9,r*.052)
        b.orb(q,(r*.092,r*.112,r*.091),k,9,6)
    b.tube(p-d*.072,p+d*.008,.043,k,18,bevel=.003)
    b.tube(p+d*.008,p+d*.017,.036,'edgeiron',18,bevel=.0016)
    b.tube(p+d*.017,p+d*.032,.022,'carbrim',6,bevel=.002)
    b.tube(p+d*.032,p+d*.041,.012,'nut',8)

def wall_pipe():
    b=Part("WallPipe")
    b.tube((0,-.04,0),(0,3.187,0),.108,'fitting',22,bevel=.006)
    for h in [.369,2.411]:
        garland(b,(0,h,0),Y,.109)
        b.box((-.131,h+.172,0),(.243,.081,.082),'edgeiron',.007,steps=1)
        b.box((-.233,h+.171,0),(.053,.223,.326),'fitting',.014,steps=1)
        for s in [-1,1]:stud(b,(-.207,h+.17,s*.113),X,.017)
        b.tube((0,h+.153,0),(0,h+.197,0),.117,'edgeiron',18,bevel=.003)
    for i in range(4):
        b.torus((0,.617+i*.141,0),Y,.108,.0041,'fitting',23,6)
    v=Y*1.352
    d=axis((.916,.061,.231))
    b.orb(v,(.143,.164,.149),'fitting',20,15)
    b.tube(v+d*.063,v+d*.184,.079,'edgeiron',18,r2=.067,bevel=.004)
    b.tube(v+d*.128,v+d*.154,.089,'fitting',16,bevel=.004)
    b.tube(v+d*.175,v+d*.209,.053,'brass',8,bevel=.005)
    b.tube(v+d*.209,v+d*.362,.015,'nut',12)
    for i in range(6):
        b.torus(v+d*(.219+i*.009),d,.016,.0024,'edgeiron',13,5)
    for a in range(6):
        u,w=perps(d)
        at=v+d*.156+(u*cos(a*pi/3)+w*sin(a*pi/3))*.077
        stud(b,at,d,.009)
    handle_wheel(b,v+d*.338,d,.237)
    return b


def electric():
    b=Part("WallBreaker")
    c=V((-.169,1.694,.495))
    rolled(b,c,-Z,Y,.41,.601,.039,.174,'edgeiron')
    rolled(b,c+X*.089,-Z,Y,.428,.627,.041,.039,'enamelled')
    pressed(b,c+X*.107,-Z,Y,.355,.532,.021,[(.017,.0),(.011,.005,.93),(.004,.006,.42),(-.003,0)],'enamelled')
    for s in [-1,1]:
        for h in [-1,1]:
            stud(b,c+X*.109+Y*h*.267+Z*s*.18,X,.012,'nut',8)
        q=c-Y*.202*s-Z*.217
        b.tube(q-Y*.057,q+Y*.053,.021,'edgeiron',12)
        b.tube(q-Y*.028,q+Y*.028,.026,'fitting',12)
        b.box(q+Z*.048+X*.083,(.028,.051,.101),'fitting',.006,steps=1)
    rolled(b,c+X*.134-Y*.151,-Z,Y,.143,.041,.006,.021,'rubber',.266,4)
    for i in [-1,0,1]:
        b.box(c+X*.151-Y*.151+Z*.041*i,(.016,.031,.023),'brass',.002,spin(X,.07),steps=1)
    for j in range(3):
        q=c+Z*(j*.119-.121)
        for t in [-1,1]:
            p=q+Y*t*.312
            b.tube(p-Y*.027,p+Y*.029,.044,'edgeiron',6,bevel=.004)
            b.tube(p-Y*.059,p+Y*.051,.034,'fitting',10)
            b.tube(p-Y*.083,p+Y*.071,.029,'nut',11)
            if t<0:
                b.path(rounded_line([p,p-Y*.54,p-Y*.663+Z*.017,p-Y*.79+X*.017,p-Y*1.418],.112),.0226,'cork',10)
            else:
                pts=[p,p+Y*.673,p+Y*.94+Z*.084,p+Y*(1.124+.094*j),p+Y*(1.124+.094*j)-Z*(1.435+.02*j)]
                b.path(rounded_line(pts,.197),.024,'cork',10)
    for h in [.674,2.573,2.956]:
        b.box((-.184,h,.493),(.059,.046,.387),'edgeiron',.007,steps=1)
        for i in range(-1,2):
            b.tube((-.161,h-.031,.493+.119*i),(-.161,h+.032,.493+.119*i),.03,'carpipe',10)
    return b

def sconce():
    b=Part("Sconce")
    # Origin is the centre of the ribbed heat-resistant glass.
    hub=V((-.818,.173,.0))
    rolled(b,hub,-Z,Y,.194,.317,.062,.059,'fitting')
    for s in (-1,1):
        for h in (-1,1):stud(b,hub+X*.033+Z*s*.062+Y*h*.118,X,.012)
    b.path(rounded_line([hub,hub+X*.094,hub+V((.232,.196,0)),(.0,.369,.0),(.0,.169,0)],.098,8),.032,'edgeiron',12)
    b.path(rounded_line([hub-Y*.091,hub+V((.158,-.047,0)),hub+V((.464,.196,.0))],.096,8),.014,'fitting',9)
    b.path(rounded_line([hub-Y*.045,hub+V((.18,.023,.042)),hub+V((.22,.136,.051)),(.041,.291,.051),(.054,.189,.045)],.141),.012,'cork',8)
    for i in range(3):
        b.tube((-.297-.142*i,.364,0),(-.272-.142*i,.364,0),.041,'fitting',13)
    # Bell top with stepped rings and compression gland.
    b.tube((0,.145,0),(0,.278,0),.049,'nut',8,bevel=.004)
    b.sweep([(Y*y,r) for y,r in [(.109,.167),(.125,.176),(.141,.166),(.184,.121),(.201,.072),(.214,.061),(.233,.058)]],'fitting',32,caps=True)
    b.torus((0,.124,0),Y,.174,.008,'nut',34,7)
    b.torus((0,.19,0),Y,.104,.007,'edgeiron',28,6)
    b.sweep([(Y*y,r) for y,r in [(-.196,.016),(-.184,.057),(-.163,.086),(-.129,.105),(-.071,.114),(.029,.114),(.072,.109),(.104,.126),(.116,.127)]],'foglight',32,caps=True)
    # Two accurately bent protective hoops and the meridians covering the lower dome.
    for y,r,g in [(.096,.144,.012),(.021,.141,.007),(-.104,.137,.007),(-.18,.096,.008)]:
        b.torus((0,y,0),Y,r,g,'edgeiron',29,7)
    for i in range(7):
        a=tau*i/7
        u=cos(a)*X+sin(a)*Z
        prof=[(.123,.14),(.09,.145),(-.041,.143),(-.139,.129),(-.183,.092),(-.212,.049),(-.213,.021)]
        b.path([Y*h+u*r for h,r in prof],.007,'edgeiron',7)
        stud(b,u*.147+Y*.09,u,.009,'carbrim')
    b.tube(-Y*.224,-Y*.201,.043,'fitting',15,bevel=.003)
    b.tube(-Y*.237,-Y*.216,.023,'nut',6)
    return b
if __name__=="__main__":
    library('fittings',[sconce,electric,wall_pipe],.194,35)
