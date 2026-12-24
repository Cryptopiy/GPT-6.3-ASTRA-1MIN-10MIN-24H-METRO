"""Insulators, ship channel diamonds and overhead railway catenary."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from spanwork import *
colors.update(dict(honey='93ac9a',ember='9e3022',dovetail='2c2927'))
def spool(b,p,d,n=3,scale=.1,skip=False):
    a=V(p)
    r=scale*.892
    b.tube(a-d*scale*.136,a+d*scale*(n+.91),scale*.291,'foundry',7)
    if not skip:
        for i in range(n):
            q=a+d*(i+.433)*scale
            b.tube(q,q+d*scale*.723,r,'honey',9,r*.49)
    else:
        b.tube(a+d*scale*.652,a+d*scale*(n+.361),r*.817,'honey',7)
def mast():
    g=Assembly(0,'Signal')
    b=g.b
    b.name="Telegraph"
    b.tube((0,-.8,0),(0,12.722,0),.167,'tracktie',10,.113)
    b.box((0,-.321,-.084),(.371,1.043,.386),'foundry',.037,steps=1)
    for i in [.21,-.512]:
        b.box((0,i,-.277),(.591,.189,.248),'steelbeam')
        for s in (-1,1):
            b.tube((s*.19,i,-.429),(s*.19,i,.097),.053,'nickel',6)
    for j in range(2):
        y=12.493-j*.997
        b.box((.0,y,.031),(.164,.151,2.426),'tracktie')
        for z in [-1.017,-.624,.624,1.017]:
            if j==1 and abs(z)>.887:continue
            spool(b,V((.0,y+.031,z)),Y,3,.116)
        for k in (-1.,1.):
            g.rod(V((.0,y-.786,.0)),V((.0,y-.033,.86*k)),.071,.068,'foundry',X)
    for h in [.421,1.976,3.521,6.237,8.34,9.633,11.347]:
        b.tube((0,h-.064,0),(0,h+.064,0),.179-.00361*h,'redlead',10)
    return b
def hanger():
    g=Assembly(0,'Live')
    b=g.b
    b.name="Tensioner"
    spool(b,V((.0,.0,.0)),-Y,6,.138)
    b.tube((0,-.882,0),(0,-1.621,0),.039,'metalroad',7)
    b.box((.0,-.978,.0),(.448,.11,.152),'strut')
    b.box((.0,-1.616,.0),(.596,.098,.103),'flange')
    return b
def guide():
    g=Assembly(0,'Diamond')
    b=g.b
    b.name="Setting"
    b.box((.0,.0,-.384),(.147,2.618,.182),'foundry',.014,steps=1)
    for y in [-.477,.55]:
        b.box((.0,y,-.624),(.148,.147,1.016),'steelbeam')
        b.box((.0,y,-.124),(1.314,.114,.13),'foundry')
    m=spin(Z,pi*.25)
    b.box(O,(1.762,1.762,.091),'foundry',.018,m,steps=1)
    b.box(Z*.042,(1.718,1.718,.061),'whitewash',.017,m,steps=1)
    b.box(Z*.074,(1.446,1.446,.044),'ember',.019,m,steps=1)
    for k in [-.598,.598]:
        for side in (-1,1):
            p=m@V((k,.591*side,.0))
            b.tube(p+Z*.041,p+Z*.126,.047,'nickel',8)
    b.box((.0,.0,.102),(.179,1.267,.034),'whitewash')
    b.tube((.0,1.262,-.377),(.0,1.451,-.377),.194,'redlead',12,.149)
    b.tube((.0,1.439,-.377),(.0,1.692,-.377),.128,'dovetail',12)
    b.tube((.0,1.679,-.377),(.0,1.731,-.377),.174,'foundry',12,.12)
    for j in range(5):
        d=V((sin(tau*j/5.)*.139,0,cos(tau*j/5.)*.139))
        a=V((0,1.416,-.377))+d
        b.tube(a,a+Y*.326,.019,'nickel',6)
    return b
if __name__=="__main__":
    library('causeway',[mast,hanger,guide],.373,21)
