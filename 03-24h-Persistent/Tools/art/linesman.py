"""Roof trolley bases, insulators, return spring barrels and loose shoe ends."""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from streetcar import *

def insulator(b,p):
    p=V(p)
    b.tube(p,p+Y*.146,.053,'wiper',9,.048)
    for i in range(4):
        q=p+Y*(.022+.03*i)
        b.tube(q,q+Y*.018,.083,'ceramic',12,.058)
    b.tube(p+Y*.117,p+Y*.159,.058,'roadiron',8)

def poles():
    b=Part("PoleGear")
    for x in [-.679,.679]:
        b.box((x,3.257,-.467),(.064,.061,2.4),'roadiron',.007,steps=1)
        for z in (-1.543,-.439,.504):
            insulator(b,(x,3.119,z))
            b.box((0,3.28,z),(1.541,.063,.071),'wiper',.01,steps=1)
    for s in (-1,1):
        p=V((s*.347,3.306,-.774))
        b.tube(p-Y*.049,p+Y*.089,.29,'roadiron',21,.209,.017)
        b.torus(p+Y*.077,Y,.208,.027,'chrome',20,6)
        b.tube(p+Y*.083,p+Y*.178,.16,'wiper',16,.129,.009)
        p+=Y*.173
        b.box(p+Z*.141,(.183,.154,.43),'roadiron',.036,steps=1)
        b.tube(p-X*.169,p+X*.167,.108,'wiper',12,.117,.012)
        for side in (-1,1):
            pivot=p+X*(side*.152)
            wheel_bolt(b,pivot,X*side,.052,'roadiron')
            q=p+X*(side*.116)+Z*.052
            end=q+Z*1.058-Y*.052
            b.tube(q-Z*.409,end,.023,'roadiron',7)
            b.tube(q-Z*.363,q,.063,'chrome',9,.056)
            b.tube(q,end,.048,'wiper',9,.043)
            for i in range(16):
                c=q.lerp(end,(i+.321)/16.5)
                b.torus(c,end-q,.065,.017,'roadiron',9,4)
            for c in [q+Z*.015,end]:
                b.tube(c-Z*.028,c+Z*.018,.083,'chrome',10)
            b.tube(end,end-Y*.086,.036,'wiper',6)
        top=V((s*.331,3.381,5.431))
        tilted=top+V((s*.091,.136,.013))
        if s>0:tilted+=V((.195,.17,.06))
        line(b,[p,p+Z*.643+Y*.031,p.lerp(tilted,.51)+Y*.016,tilted],.035,'roughtin',10,3)
        for t in [.086,.213,.23,.423,.765,.948]:
            q=p.lerp(tilted,t)+Y*(.017 if t<.7 else .006)
            b.tube(q-Z*.073,q+Z*.071,.046,'roadiron',8,.044)
        b.tube(p-Z*.451,p,.039,'carhose',8)
        line(b,[p-Z*.43,p-Z*.503-Y*.052,p-Z*.616-Y*.29,p-Z*.781-Y*.338,p-Z*1.516-Y*.348],.021,'carhose',7,3)
        for j in range(2):
            c=tilted+X*.037*(j*2-1)
            line(b,[c-Z*.091,c+Z*.061+Y*.032,c+Z*.166,c+Z*.184-Y*.057,top+Z*.113],.017,'wiper',7,3)
        b.box(top+Z*.109,(.087,.053,.286),'chrome',.015,spin(X,.11),steps=1)
        b.tube(top-X*.061+Z*.092,top+X*.058+Z*.092,.031,'roadiron',8)
        line(b,[top+Z*.145,top+Z*.191-Y*.028,top-Y*.113+Z*.144,top],.013,'carhose',6,3)
    # Guard at tail end behind the insulated equipment.
    for s in [-1,1]:
        path=[(s*.657,3.123,4.609),(s*.672,3.354,4.673),(s*.619,3.39,4.719),(s*.048,3.392,4.717),(s*.018,3.304,4.717),(s*.018,3.124,4.713)]
        line(b,path,.018,'roadiron',7,3)
        for i in [0,5]:
            b.box(path[i],(.154,.065,.126),'chrome',.009,steps=1)
    return b

def resistor():
    b=Part("Controller")
    p=V((0,3.231,-2.131))
    b.box(p,(1.496,.249,.922),'cream',.063,steps=2)
    for s in [-1,1]:
        c=p+X*s*.746
        b.box(c,(.012,.154,.612),'wiper',.004,steps=1)
        for i in range(6):
            b.box(c+Y*(.065-i*.027)+X*s*.012,(.039,.014,.644),'chrome',rot=spin(Z,.39*s))
        for j in [-1,1]:
            q=c+Z*.377*j
            b.box(q,(.039,.184,.023),'roadiron')
            b.box(q-Y*.086,(.146,.035,.038),'wiper')
        line(b,[p+X*s*.274+Y*.121-Z*.181,p+X*s*.274+Y*.17-Z*.181,p+X*s*.274+Y*.17+Z*.181,p+X*s*.274+Y*.121+Z*.181],.011,'wiper',7,3)
    b.box(p+Y*.129,(1.211,.026,.64),'roughtin',.009,steps=1)
    for i in range(8):
        x=.498-i*.139
        b.box((x,3.087,-4.607),(.061,.144,1.596),'cream',.013,steps=1)
    return b

if __name__=="__main__":
    library("linesman",[poles,resistor],.291,24)
