"""Slanted pilothouse, wheel, mast, steam horn, and brass lookout lamp."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from bulkheads import *
from harbor import cable
PILOT_H=3.97
TOP=5.485
RIDGE=5.642
LENGTH=3.261
WIDTH0=3.025
FRONT0=3.827
BACK=FRONT0-LENGTH
MID=(FRONT0+BACK)/2
RAKE=.177
STARBOARD='starboardlight'
PORT='portnav'
REFLECTOR='condenser'
SWALLOW='chimneystar'
colors.update(dict(starboardlight='38f58d',portnav='ff1d0a',condenser='ffd79a',chimneystar='fce4a1'))
PANE='shipglass'
def slanted():
    b=Part("SwallowHelm")
    lite=Part("HelmGlass")
    # At the head the front and back faces turn in by RAKE metres. The
    # sides are vertical, with gussets just outside their last pane.
    for f in [-1,1]:
        d=Z*f
        u=X*f
        v=axis(Y*(TOP-PILOT_H)-d*RAKE)
        w=u.cross(v)
        c=V((.0,(PILOT_H+TOP)/2,MID+f*(LENGTH-RAKE)/2))
        period=WIDTH0/3
        for i in [-1,0,1]:
            q=c+u*period*i
            m=hole(b,q,u,v,period+.002,(TOP-PILOT_H)/Y.dot(v)+.028,(.842,1.15,.011),.103,PALE,.071,inner=SHELL)
            sheet(lite,m-w*.026,u,v,.842,1.15,.103,PANE)
            for s in [-1,1]:
                y=v*.681*s
                brass(b,q+u*.396+y,w,.012)
                brass(b,q-u*.396+y,w,.012)
            if f>0 and i in [0,1]:
                rot=un(-.7,.76)
                q2=q+v*.642+w*.048
                end=q2+u*(.21+rot*.073)-v*.69
                b.tube(q2-w*.047,q2+w*.024,.043,DARK,13,bevel=.008)
                b.tube(q2,end,.018,GRAY,9)
                axis1=axis(v+u*.09)
                b.tube(end-axis1*.336,end+axis1*.253,.021,RUB,11,bevel=.007)
        for s in [-1,1]:
            a=V((s*WIDTH0*.5,PILOT_H,MID+f*LENGTH*.5))
            v1=Y*(TOP-PILOT_H)-f*Z*RAKE
            b.tube(a,a+v1,.048,PALE,13)
            b.tube(a-Y*.014,a+v1*.061,.056,TIN,11,.041)
    for s in [-1,1]:
        d=X*s
        u=-Z*s
        c=V((WIDTH0*.5*s,(PILOT_H+TOP)/2,MID))
        width=LENGTH-2.*RAKE
        for i in [-1,0,1]:
            p=c+Z*(width/3*i)
            win=(.781,1.124,.016)
            if i<0:win=(.533,.741,.034)
            m=hole(b,p,u,Y,width/3+.003,TOP-PILOT_H+.018,win,.091,PALE,.083,inner=SHELL)
            sheet(lite,m-d*.023,u,Y,*win[:2],.091,PANE)
            if i<0:
                outline(b,p+d*.019,u,Y,.854,1.416,.068,.017,TIN)
                b.tube(p-Y*.423+Z*.313,p-Y*.423+Z*.16,.024,GOLD,14)
            else:
                outline(b,m+d*.019,u,Y,.827,1.17,.102,.008,TIN)
        for t in [-1,1]:
            corner=c+Z*t*width*.5
            tri=[corner-Y*.5*(TOP-PILOT_H),corner+Y*.5*(TOP-PILOT_H),corner+Z*t*RAKE-Y*.5*(TOP-PILOT_H)]
            polygon(b,tri,d,PALE)
            polygon(b,[p-d*.076 for p in tri],-d,SHELL)
    p=V((.0,TOP+.059,MID))
    rolled(b,p,X,-Z,3.519,3.414,.419,.171,PALE,steps=10)
    outline(b,p-Y*.073,X,-Z,3.529,3.409,.42,.037,TIN,8,9)
    rolled(b,p+Y*.093,X,-Z,3.494,3.367,.411,.052,SEA,steps=10)
    for i in range(5):
        h=p+Y*.133+Z*(i-2)*.58
        b.box(h,(3.307,.043,.084),SEA,.011,steps=1)
    return b,lite

def wheel():
    b=Part("SwallowWheel")
    c=V((.0,4.466,2.973))
    d=axis((.0,.243,-1.))
    u,v=perps(d,Y)
    b.tube(c+Z*.311,c,.069,GOLD,18,bevel=.009)
    b.torus(c,d,.337,.026,WOOD,36,9)
    b.torus(c,d,.31,.014,GOLD,36,8)
    b.tube(c-d*.054,c+d*.054,.089,GOLD,17,bevel=.014)
    for j in range(8):
        t=tau*j/8
        n=cos(t)*u+sin(t)*v
        b.tube(c+n*.065,c+n*.366,.019,WOOD,10)
        b.tube(c+n*.314,c+n*.406,.032,WOOD,11,.021,bevel=.014)
    b.box((0.,4.236,3.397),(2.817,.492,.526),WOOD,.046)
    for x in [-1.214,-.93,-.62,.534,.917]:
        p=V((x,4.493,3.344))
        b.tube(p-Y*.027,p+Y*.091,.108,GOLD,15,.096,bevel=.011)
        b.tube(p+Y*.093,p+Y*.117,.084,GLASS,14,bevel=.008)
    for s in [-1,1]:
        c=V((s*.832,4.46,3.22))
        b.tube(c,c+Y*.235,.022,GOLD,10)
        b.orb(c+Y*.239,(.044,.051,.043),RED if s<0 else DARK,13,8)
    p=V((-.419,5.342,2.573))
    b.tube(p+Y*.206,p,.071,WOOD,13,.131,bevel=.014)
    b.orb(p-Y*.048,(.124,.127,.123),DIFFUSE,17,9)
    # Back of the pilot chair.
    b.box((.0,4.313,2.078),(.571,.123,.497),OXIDE,.043)
    b.box((.0,4.537,1.838),(.519,.552,.147),OXIDE,.051,spin(X,-.143))
    b.tube((0,3.946,2.078),(0,4.308,2.078),.08,TIN,14,bevel=.011)
    return b


HEAD=V((.0,6.127,3.376))
MAST=V((.0,3.977,-.152))
CHIM=V((.0,3.965,-3.491))
def lightbase():
    b=Part("SwallowNav")
    for s in [-1,1]:
        p=V((s*1.548,5.646,3.477))
        b.tube(p-Y*.01,p+Y*.056,.164,DARK,17,bevel=.014)
        b.tube(p+Y*.047,p+Y*.252,.13,PORT if s>0 else STARBOARD,17,.115,bevel=.018)
        b.tube(p+Y*.229,p+Y*.271,.14,GOLD,14,.118,bevel=.009)
        for j in range(5):b.torus(p+Y*(.069+.033*j),Y,.123,.009,PORT if s>0 else STARBOARD,18,6)
        for j in range(4):
            q=p+spin(Y,tau*(j+.5)/4)@Z*.138
            b.tube(q+Y*.036,q+Y*.254,.011,TIN,8)
    q=HEAD-Y*.466
    b.tube(q-Y*.04,q+Y*.132,.276,SEA,24,.168,bevel=.011)
    b.tube(q+Y*.113,q+Y*.212,.164,GOLD,18,.116,bevel=.018)
    b.path(rounded_line([HEAD-X*.362,HEAD-X*.374-Y*.306,HEAD+X*.374-Y*.306,HEAD+X*.362],.107),.031,TIN,11)
    b.tube(HEAD-X*.412,HEAD+X*.412,.061,DARK,13,bevel=.019)
    for s in [-1,1]:
        b.tube(HEAD+X*.369*s,HEAD+X*.413*s,.082,GOLD,8,.071,bevel=.009)
    path=[HEAD+X*.317,HEAD+X*.454-Y*.076,HEAD+X*.491-Y*.411,HEAD+X*.541-Y*.49]
    line(b,path,.017,BLACK,8,4)
    for i in [0,1]:
        p=V((-1.119,5.877,2.967-i*.486))
        b.tube(p-Y*.23,p,.038,TIN,9)
        profile=[(-.213,.072),(-.157,.081,.217),(-.151,.074),(-.113,.046),(-.079,.039),
             (.182,.041,.134),(.283,.067),(.319,.088),(.371,.124,.173),(.383,.151,.612),(.41,.148,.711),(.415,.131)]
        bands(b,GOLD,Z,p,profile,24)
        bands(b,DARK,Z,p,[(.415,.132),(.327,.077,.022,.719),(.277,.042,.0,.367),(.087,.029,.0,.217)],21)
        b.tube(p-Z*.224,p-Z*.201,.071,GOLD,19,bevel=.006)
    return b

def lamp():
    b=Part("SearchLamp")
    b.tube((0,0,-.339),(0,0,.269),.263,SEA,32,.314,bevel=.047)
    b.torus(Z*.209,Z,.303,.023,GOLD,34,8)
    b.torus(Z*.276,Z,.298,.032,DARK,34,9)
    b.torus(Z*.3,Z,.291,.021,GOLD,32,8)
    b.orb(Z*.273,(.279,.279,.059),REFLECTOR,32,13)
    for j in range(12):
        t=tau*j/12.
        brass(b,Z*.292+(X*cos(t)+Y*sin(t))*.307,Z,.015)
    for s in [-1,1]:
        b.tube(Y*.131*s+Z*.329-X*.259,Y*.131*s+Z*.329+X*.259,.009,GOLD,8)
        b.tube(X*.132*s+Z*.33-Y*.265,X*.132*s+Z*.33+Y*.265,.008,GOLD,8)
    b.path(rounded_line([(-.11,.253,-.171),(-.081,.336,-.181),(.081,.336,-.181),(.11,.253,-.171)],.047),.017,GOLD,8)
    return b

def heat():
    b=Part("SwallowStack")
    # Two black bands around a dried vermilion stripe. The mouth is open.
    p=CHIM
    b.tube(p-Y*.047,p+Y*.162,.718,DARK,37,.623,bevel=.032)
    bands(b,BLACK,Y,p,[(.096,.64),(.247,.615,.14),(.413,.591),(1.323,.535,.243),(1.373,.524)],38)
    bands(b,RED,Y,p,[(.886,.586,.251),(.914,.586,.192),(1.396,.542,.097),(1.45,.54,.381)],38)
    bands(b,BLACK,Y,p,[(1.412,.538),(1.466,.533,.719),(1.783,.511),(1.836,.524,.43),
        (1.869,.529,.713),(1.907,.49,.549),(1.917,.421,.22),(1.811,.406,.0,.413),(.345,.406,.0,.208)],38)
    for h,r,k in [(.218,.628,DARK),(.872,.572,TIN),(.914,.585,RED),(1.434,.54,DARK),(1.879,.519,TIN)]:
        b.torus(p+Y*h,Y,r,.017,k,38,7)
    for i in range(14):
        n=spin(Y,tau*i/14.)@Z
        brass(b,p+n*.623+Y*.136,Y,.024)
        brass(b,p+n*.537+Y*1.401,n,.013)
    # Steam pipe and two air intakes.
    for s in [-1,1]:
        q=p+X*.517*s-Z*.762
        b.path(rounded_line([q-Y*.062,q+Y*.737,q+Y*.733+Z*.417],.23),.118,SEA,15)
        b.tube(q+Y*.432,q+Y*.499,.154,DARK,14,bevel=.021)
        b.tube(q+Y*.728+Z*.21,q+Y*.728+Z*.417,.123,RED,17,.159,bevel=.012)
        b.tube(q+Y*.728+Z*.416,q+Y*.728+Z*.421,.136,BLACK,14)
    return b

def rigging():
    b=Part("SwallowMast")
    p=MAST
    b.tube(p-Y*.071,p+Y*4.347,.081,WOOD,16,.044,bevel=.011)
    for h in [.0,.28,1.377,1.74,2.82,3.114,4.117]:
        b.tube(p+Y*h,p+Y*(h+.134),.119 if h<.3 else .089,GRAY,10,.087 if h<.4 else .076,bevel=.014)
    for h,r in [(2.381,1.238),(4.017,.412)]:
        q=p+Y*h
        b.tube(q-X*r,q+X*r,.032,GOLD,12,bevel=.008)
        for s in [-1,1]:
            end=q+X*r*s
            b.torus(end,Y,.061,.012,TIN,14,7)
            line(b,[p+Y*h*.69,end],.014,TIN,6)
            a=V((s*2.293,4.233,-1.482 if r>1 else -5.816))
            cable(b,end,a,.074,.009,DARK,16)
            l=end.lerp(a,.734)
            k=end.lerp(a,.82)
            b.tube(l,k,.028,GOLD,10,bevel=.005)
            if r>1:
                b.tube(end,V((s*1.44,5.651,2.14)),.009,DARK,7)
                b.tube(end,p+X*.342*s,.008,WEAVE,7)
    b.orb(p+Y*4.367,(.083,.112,.083),DIFFUSE,14,9)
    b.torus(p+Y*4.285,Y,.076,.02,TIN,12,6)
    b.tube(p+Y*4.461,p+Y*4.502,.076,GOLD,12,.046,bevel=.008)
    for s in [-1,1]:
        c=p+X*1.978*s-Z*1.173
        line(b,[c,p+Y*2.841],.013,TIN,7)
        b.tube(c-Y*.073,c+Y*.157,.063,GRAY,10,.022)
    return b
if __name__=="__main__":
    library("wheelhouse",[slanted,wheel,lightbase,lamp,heat,rigging],.298,29)
