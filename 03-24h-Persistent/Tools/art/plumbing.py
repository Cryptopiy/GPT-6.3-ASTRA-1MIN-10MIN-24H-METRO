"""Architectural services. Rolled steel rainwater sections overlap at joints.
The collector, spout, shut-off and brackets do not repeat with each storey.
"""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from panels import *
colors.update(dict(spout="817367",gas="d49537",throat="424946",motor="827870",dross="878275",
            mill="86775a",slab="7b7264",zinc="927e72",tape="714319"))

def down():
    b=Part("Fall")
    p=Z*.123
    b.tube(p-Y*.022,p+Y*1.526,.072,'spout',12,.079)
    b.tube(p+Y*1.517,p+Y*(PH+.023),.07,'spout',12,.078)
    for h in [.036,1.52]:
        q=p+Y*h
        b.tube(q-Y*.039,q+Y*.036,.083,'zinc',12,.084)
        b.torus(q+Y*.037,Y,.084,.005,'zinc',12,4)
        b.tube(q-Y*.194,q-Y*.153,.088,'current',12,.088)
        b.box(q-Y*.174-Z*.071,(.237,.052,.129),'current')
        for s in [-1,1]:
            stud(b,q+X*(.093*s)-Y*.174-Z*.009,Z,.013,"nut",6,False)
    b.tube(p+Z*.074,p+Z*.078+Y*PH,.006,'tape',4)
    return b

def collector():
    b=Part("Header")
    p=Z*.123
    b.tube(p-Y*.473,p-Y*.163,.071,'spout',14,.077)
    b.tube(p-Y*.193,p+Y*.106,.078,'spout',9,.184)
    b.tube(p+Y*.082,p+Y*.19,.178,'zinc',9,.194)
    b.tube(p+Y*.193,p+Y*.196,.172,'throat',9)
    b.torus(p+Y*.18,Y,.196,.016,'zinc',9,5)
    b.tube((0,.331,-.156),(0,.281,.154),.071,'spout',10,.082)
    return b

def end():
    b=Part("Outlet")
    pts=rounded_line([(0,3.073,.123),(.0,1.418,.121),(.0,.581,.123),(.074,.36,.359)],.164,7)
    b.path(pts,.072,'spout',12,caps=False)
    c=pts[-1]
    d=(c-pts[-2]).normalized()
    b.torus(c,d,.071,.008,'zinc',12,5)
    b.tube(c-d*.117,c-d*.016,.069,'throat',11,.064)
    b.tube(c-d*.02,c-d*.015,.066,'blindspot',12)
    for h in [1.01,1.442,2.218]:
        q=Y*h+Z*.123
        b.tube(q-Y*.049,q+Y*.023,.081,'zinc',12)
        b.torus(q+Y*.026,Y,.081,.006,'zinc',12,4)
        if h==1.442:continue
        b.tube(q-Y*.027,q+Y*.005,.089,'current',12)
        b.box(q-Y*.011-Z*.071,(.261,.047,.153),'current',.006,steps=1)
        for s in [-1,1]:
            stud(b,q+X*(.104*s)-Y*.01+Z*.008,Z,.014,"nut",6)
    return b


def wall_box():
    b=Part("Condenser")
    c=V((0,0,.227))
    b.box(c,(.821,.537,.354),"dross",.034,steps=2)
    b.box(c+Y*.274,(.839,.021,.372),"mill",.009,steps=1)
    for s in [-1,1]:
        a=V((s*.277,-.294,.014))
        b.box(a+Z*.22,(.051,.032,.46),'current')
        b.box(a+Y*.13,(.056,.593,.027),'current')
        b.tube(a-Y*.156,a+Z*.28,.018,'zinc',5)
        for h in [-.129,.371]:
            stud(b,a+Y*h+Z*.014,Z,.012)
    q=c+V((-.118,.0,.194))
    b.tube(q-Z*.027,q,.231,"throat",25)
    b.torus(q,Z,.23,.012,"zinc",24,5)
    b.tube(q,q+Z*.027,.049,"motor",11)
    for i in range(5):
        d=V((cos(tau*i/5),sin(tau*i/5),0))
        v=d.cross(Z)
        p=q+Z*.008
        flat(b,[p,p+d*.211-v*.039,p+d*.188+v*.108,p+v*.046],"motor",Z)
    for j in range(6):
        b.torus(q+Z*.033,Z,.058+j*.033,.0032,"mill",21,4)
    for i in range(8):
        d=V((cos(tau*i/8),sin(tau*i/8),0))
        b.tube(q+Z*.034+d*.041,q+Z*.034+d*.229,.004,"zinc",4)
    for j in range(11):
        b.box(c+V((.256,.033-j*.021,.182)),(.162,.011,.008),"throat")
    b.box(c+V((.264,.178,.182)),(.194,.068,.011),"doorsch")
    for j in range(8):
        b.box(c+V((.407,.074-j*.024,.011)),(.016,.01,.217),"throat")
    for h in [-.164,-.111]:
        p=c+V((.413,h,-.072))
        b.tube(p,p+X*.089,.026,'brass',7)
        b.path(rounded_line([p+X*.053,p+X*.116,p+X*.187-Y*.238,p+X*.36-Y*.31-Z*.146],.138),.011,'rubber',6)
    return b

def tap():
    b=Part('Stopcock')
    c=V((0,0,.117))
    b.tube(c+Y*.056,c-Y*2.813,.032,'gas',10)
    p=c-Y*.044
    b.tube(p+Y*.118,p-Y*.106,.048,'gas',10)
    d=c-Y*.814
    b.tube(d-Y*.156,d+Y*.158,.054,'gas',12,.058)
    b.tube(d-Z*.062,d+Z*.128,.066,'gas',13,.079,.011)
    b.tube(d+Z*.121,d+Z*.187,.023,'nut',8,.023)
    for s in [-1,1]:
        b.tube(d+Y*(s*.191),d+Y*(s*.224),.076,'gas',11,.081,.009)
        for i in range(6):
            offset=V((cos(tau*i/6),0,sin(tau*i/6)))*.061
            b.tube(d+offset+Y*(s*.174),d+offset+Y*(s*.239),.008,"nut",6)
    b.torus(d+Z*.176,Z,.098,.009,'valve',17,5)
    for j in range(5):
        r=V((cos(j*tau/5),sin(j*tau/5),0))
        b.tube(d+Z*.151,d+Z*.174+r*.098,.007,'tape',5)
    for h in [.352,1.237,2.127]:
        p=c-Y*h
        b.box(p-Z*.112,(.128,.126,.038),"mill",.008,steps=1)
        b.tube(p-Z*.104,p,.029,'nut',7)
        b.tube(p+Y*.031,p-Y*.029,.044,'zinc',10,.045)
    return b


def mast():
    b=Part("FishingPole")
    p=O+Y*.172
    q=Y*3.764
    b.tube(p-Y*.189,p+Y*.083,.201,"current",9,.186)
    b.tube(p,q,.038,"zinc",6,.023)
    for h in [.352,1.628,3.151]:
        a=Y*h
        b.tube(a-Y*.067,a+Y*.059,.053,'mill',8,.061)
    for h,w,d in [(1.674,.467,V((.46,0,.8))),(3.593,1.21,X)]:
        a=Y*h
        c=d.cross(Y)
        b.tube(a+d*w,a-d*w,.017,'throat',6)
        for k in range(7):
            r=.637-.055*k
            v=a+d*w*(k/3-.993)
            b.tube(v+c*r,v-c*r,.012,'zinc',5)
        b.box(a,(.144,.266,.144),'current')
    for i in range(3):
        q=Y*2.821
        p=V((cos(tau*i/3),0,sin(tau*i/3)))*1.604
        b.path([q,q.lerp(p,.5)-Y*.131,p],.008,'braid',4)
    b.path([Y*3.534,Y*1.89+X*.261,Y*1.712+X*.426,Y*1.32+X*.414,Y*.71+X*.114,Y*.184+X*.044],.013,'braid',4)
    return b

def finial():
    b=Part('VentHood')
    b.box((0,.728,0),(1.862,1.612,1.276),"slab",.029,steps=1)
    b.box((0,1.534,0),(1.993,.171,1.418),"pitting")
    for x in [-.742,-.311,.123,.561]:
        p=V((x,1.517,.284))
        y=V((x,1.96+R.uniform(-.075,.228),.284))
        b.tube(p,y,.127,'spout',9,.129)
        b.tube(y-Y*.067,y+Y*.128,.139,'throat',9)
        b.tube(y+Y*.083,y+Y*.31,.239,'mill',9,.063)
    for x in [-.832,.871]:
        for z in [-.572,.567]:
            b.tube((x,1.517,z),(x,2.38,z),.053,'current',5)
    b.box((0,2.351,0),(2.134,.043,1.497),"zinc",rot=spin(X,.087))
    return b

if __name__=="__main__":
    library('plumbing',[down,end,collector,wall_box,tap,mast,finial],.327,23)
