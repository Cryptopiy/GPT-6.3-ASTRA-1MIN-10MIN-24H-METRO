"""Lightweight spent cases in the same model coordinates as the live
ammunition. A torn and opened paper crimp for Burun, fluted head, hot rim.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from loading_lips import *
from finish import finish
colors.update(dict(paperred='9d211b',leafred='d54a31',carmine='4a1116'))

def spent():
    reset()
    R.seed(419)
    short=Metal("Short")
    case(short,O,-Z,False,True,False)
    long=Metal("Long",(.0,.0,160.))
    case(long,160.*Z,-Z,True,True,False)
    p=V((.0,.0,-146.))
    o=Metal("Red",p)
    # The paper has blown out in a shallow crown. The dark return edge
    # sits inside the mouth and carries very little reflected light.
    rings=[]
    for h,r,k,w in [(-18.,15.4,'paperred',.5),(-19.1,16.3,'paperred',.14),
         (-36.641,16.39,'paperred',.27),(-42.418,16.7,'leafred',.27),
         (-45.221,16.2,'paperred',.18),(-50.61,17.1,'paperred',.72),
         (-50.711,15.817,'carmine',.72),(-45.,14.411,'carmine',.12),
         (-36.,13.18,'gunblack',.12),(-33.,.47,'gunblack',.0)]:
        row=[]
        flip=len(rings)>=6
        for j in range(24):
            a=j*tau/24.
            d=X*cos(a)+Y*sin(a)
            wave=(cos(a*8.)*.68+sin(a*5.)*.33)*max(.0,(-h-36.)/14.)
            row.append(o.point(p+d*(r+wave*.891)+Z*(h+wave*1.613),-d if flip else d,w,.62 if flip else .94))
        if rings:
            o.mat(k)
            o.connect([row,rings[-1]])
        rings.append(row)
    o.lathe(p,Z,[(-26.,16.39,.214),(-17.7,16.51,.1),(21.72,16.49,.136),(27.31,16.71,.14)],'paperred',18)
    o.rim(p+Z*15.,Z,16.431,.478,'leafred',18,5)
    o.lathe(p,Z,[(22.,16.32,.24,'ochre'),(23.41,16.827,.691),(44.311,16.436,.23),
        (44.82,17.311,.41,'ochre'),(45.44,18.181,.791),(48.716,18.137,.769),
        (49.51,17.371,.631),(49.71,7.59,.316,'ochre'),(49.311,.1,.132,'marina')],'firebrass',20)
    o.rim(p+Z*49.4,Z,7.371,.977,'marina',16,6)
    o.barrel(p+Z*49.,p+Z*49.81,5.97,'nickel',12,lip=.356)
    o.barrel(p+Z*49.71,p+Z*49.84,2.4,'gunblack',9)
    return [short,o,long]

if __name__=="__main__":
    finish("spent",spent(),.018,26)
