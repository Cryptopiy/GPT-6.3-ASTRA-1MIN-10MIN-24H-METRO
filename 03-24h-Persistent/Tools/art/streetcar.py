"""Trolleybus 7, city depot at the river terminal.
Coordinates in metres. -Z to headsign, +X towards pavement and entrances.
All access panels, glass, door hinges and steps share these dimensions.
"""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from coachworks import *
A=1.267
B=5.728
RAD=.161
END=B-RAD
GAP=.088
DECK=.86
EDGE=.318
SILL=1.488
TOP=2.799
PANE0=SILL+.068
PANE1=TOP-.056
AXLES=[-2.932,2.597]
BREAKS=[-END,-4.027,-2.163,-.451,.994,2.517,3.825,5.27,END]
DOORS=[(-5.472,-4.027),(-.451,.994),(3.825,5.27)]
PANES={}
def near_axle(z):
    return min(abs(z-q) for q in AXLES)

def side_bays(side):
    entries=list(BREAKS)
    if side==1:entries[0]=DOORS[0][0]
    else:entries.pop(-2)
    return list(zip(entries,entries[1:]))

def rim(b,p,u,v,w,h,r=.123,proud=.0):
    """Steel rabbet, rubber packing and round inner return."""
    d=u.cross(v)
    p=V(p)
    pressed(b,p,u,v,w,h,r,[(.051,-.039,.23,.7),(.046,-.003,.51),(.04,.007,.94),(.034,.009,.29),(.017,.004,.72),(.013,-.009,.35)],'cream',5)
    pressed(b,p,u,v,w,h,r,[(.028,-.074,.12,.65),(.023,-.082,.22),(.009,-.082,.77),(.003,-.076,.36),(.0,-.013,.217),(.004,.006,.136),(.013,.014,.61),(.019,.011,.4),(.021,.0,.06,.65)],'gasketcar',5)
    outline(b,p+d*.009,u,v,w+.052,h+.052,r+.026,.0048,'chrome',4,5)
    # The shaped fillets also close the corners in the passenger compartment.
    for a in range(4):
        sx=1 if a in (0,3) else -1
        sy=1 if a<2 else -1
        mid=p+u*sx*(w*.5-r)+v*sy*(h*.5-r)
        cut=[mid+(u*cos(t)+v*sin(t))*(r+.012) for t in (pi*.5*(a+i/6) for i in range(7))]
        corner=mid+u*sx*(r+.046)+v*sy*(r+.046)
        for depth,s in [(-.009,1),(-.067,-1)]:
            polygon(b,[q+d*depth for q in [corner]+cut],s*d,'cream',.83)
    return d

def glass_coords(name,p,u,v,w,h,inset=.031):
    c=V(p)-u.cross(v)*inset
    PANES[name]=[c+u*x*w*.5+v*y*h*.5 for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]

def publish_coords():
    def vec(p):
        return "Vector3("+",".join(f"{i:.5f}" for i in p)+")"
    s="extends RefCounted\n# Generated from Tools/art/trolley.py. Local -Z is forward.\n"
    s+=f"const FLOOR_Y:={DECK}\nconst AXLES:={AXLES}\n"
    s+="const OPENINGS:=["+','.join(f"Vector2({a},{b})" for a,b in DOORS)+"]\n"
    s+="const GLASS:={\n"
    for name,corners in PANES.items():
        s+='\t"'+name+'":['+','.join(vec(p) for p in corners)+'],\n'
    s+='}\n'
    (root/'Source'/'graphics'/'line7.gd').write_text(s,encoding="utf-8")
