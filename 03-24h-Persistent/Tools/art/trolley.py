"""Hand-shaped city trolleybus. Exterior shell, roof, vinyl inner liners,
folded steel sills, rounded front screens and apron with rusted-through edges."""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from streetcar import *

def bottoms(z,f):
    margin=near_axle(z)
    lip=.645
    bell=.418+sqrt(max(.0,lip**2-margin**2)) if margin<lip else .311
    if margin>lip:
        bell=.319+.019*cos(4.7*z)+.011*sin(13.71*z)+.041*f
    return bell

def rocker(b,side,start,end,part):
    d=X*side
    # Uneven hem and curved upper edge of the wheel housing.
    zs=[start+(end-start)*i/round((end-start)/.054) for i in range(round((end-start)/.054)+1)]
    for z in AXLES:
        for i in range(25):
            p=z+.645*cos(pi*i/24.)
            if start<p<end:zs.append(p)
    zs=sorted(set(zs))
    def deform(z,q):
        hit=max(.0,1.-abs(z+(1.811 if side>0 else 3.09))/.911)
        hit+=.67*max(.0,1.-abs(z-3.484)/.558)
        return (.026*sin(14.51*z-1.6*q)-.071)*hit*(1.-q)**1.39+.0017*cos(z*5.31)
    # From the curled lower edge up to the orange band.
    controls=[(.007,-.054,.107),(.0,-.013,.891),(.037,.0,.53),(.213,.004,.094),(.641,.003,.0),(.905,.002,.21),(1.,.0,.07)]
    outer=[]
    b.mat('lagoon')
    for index,(q,x,edge) in enumerate(controls):
        row=[]
        for i,z in enumerate(zs):
            f=sin(z*39.92+2.7*side)*cos(z*67.+.63)
            low=bottoms(z,f)
            y=mix(low,1.411,q)
            pit=.133 if q<.1 and near_axle(z)>.657 and (sin(7.52*z)+sin(4.66*z))>1.246 else .0
            x0=x+deform(z,q)
            if pit>0:y+=pit*R.uniform(.057,1.)
            coord=d*(A+x0)+V((0,y,z))
            row.append(b.vert(coord,None,edge,.57+.42*min(1.,q*7.)))
        outer.append(row)
    b.connect(outer,False,side>0)
    # Inner lip above the suspension. Deep backing shows through cracks.
    b.box((side*(A-.061),1.324,(start+end)*.5),(.048,.346,end-start),'panelbus',.009,steps=1)
    b.box((side*(A-.063),1.049,(start+end)*.5),(.044,.334,end-start),'panelbus',.005,steps=1)
    for y,h,op,key in [(1.412,.041,-.015,'transitline'),(1.476,.091,-.021,'cream'),(1.504,.014,.006,'chrome')]:
        b.box((side*(A+op),y,(start+end)*.5),(.041,h,end-start),key,.006,steps=1)
    for i in range(1,int((end-start)/.194)+1):
        p=V((side*(A+.005),1.449,start+i*.194-.074))
        b.tube(p,p+d*.007,.0085,'wiper',6,.0062)
    if end-start>.92:
        for i in range(1,4):
            z=start+(end-start)*i/4
            if near_axle(z)<.91:continue
            if i==2 or i==3 and end-start<1.6:continue
            p=d*(A+.008+deform(z,.37))+V((0,.786,z))
            outline(b,p,-Z*side,Y,.641,.426,.025,.006,'roadiron',3,5)
            b.box(p+Y*.151,(.036,.022,.083),'chrome',.006,steps=1)
    for z in (start+.012,end-.012):
        y0=bottoms(z,0.)
        line(b,[((A+.004+deform(z,i/8))*side,mix(y0,1.404,i/8),z) for i in range(9)],.0046,'roadiron',4)

def sidewall(side):
    b=Part("Pavement" if side==1 else "Driverside")
    u=-Z*side
    d=X*side
    for i,(start,end) in enumerate(side_bays(side)):
        if side>0 and (start,end) in DOORS:continue
        rocker(b,side,start,end,i)
        if end-start<.51:
            b.box(((A-.034)*side,(TOP+SILL)*.5,(start+end)*.5),(.071,TOP-SILL,end-start),'cream',.011,steps=1)
            continue
        w=end-start-.148;h=PANE1-PANE0
        center=V((A*side,(PANE1+PANE0)*.5,(start+end)*.5))
        rim(b,center,u,Y,w,h)
        glass_coords(('Right' if side>0 else 'Left')+str(i),center,u,Y,w+.012,h+.009)
        for z in (start+.0325,end-.0325):
            b.box(((A-.038)*side,2.139,z),(.078,1.333,.066),'cream',.009,steps=1)
        # Horizontal vent rail, latch and out-of-register upper sash.
        rail=center-Y*.0-d*.033+Y*(h*.5-.271)
        b.box(rail,(.061,.035,w+.019),'chrome',.006,steps=1)
        b.box(rail+Y*.019,(.031,.016,w-.032),'gasketcar')
        move=.243*sin(.942*i)
        b.box(rail+Y*.135+u*move,(.047,.25,.026),'chrome',.005,steps=1)
        b.box(rail-Y*.009+u*(move-.142)-d*.037,(.071,.041,.087),'wiper',.005,steps=1)
        b.box(center-Y*.617-d*.08,(.11,.073,w+.124),'panelbus',.009,steps=1)
        b.box(center+Y*.614-d*.031,(.073,.052,w+.131),'cream',.008,steps=1)
        b.box(center-Y*.592-d*.087,(.089,.012,w+.094),'chrome',.004,steps=1)
        if side<0 and i==0:continue
        b.tube(center-u*(w*.5+.054)-d*.093-Y*.413,center+u*(w*.5+.054)-d*.093-Y*.413,.014,'chrome',8)
        for s in [-1,1]:
            q=center+u*s*(w*.5+.051)-Y*.413
            b.tube(q-d*.057,q-d*.108,.024,'roadiron',8)
    if side==1:
        b.box((A-.04,1.574,-5.529),(.084,2.459,.114),'cream',.01)
        for start,end in DOORS:
            for z in (start,end):
                b.box((A-.039,1.557,z),(.086,2.501,.058),'gasketcar',.006,steps=1)
                b.box((A-.066,1.54,z),(.174,2.476,.047),'cream',.009,steps=1)
            b.box((A-.051,2.795,(start+end)*.5),(.158,.065,end-start),'cream',.021,steps=1)
    return b

def sills(b,fore):
    d=Z*fore;u=X*fore
    for step in (0,1):
        k=1 if step==1 else -1
        # The four rounded pillars turn front and rear into the side panelling.
        c=V(((A-RAD)*k,0,fore*END))
        for low,high,paint in [(.352,1.396,'lagoon'),(1.395,1.435,'transitline'),(1.434,TOP+.027,'cream')]:
            def section(s,t):
                r=RAD
                return c+V((r*k*cos(s*pi*.5),mix(low,high,t),fore*r*sin(s*pi*.5)))
            grid(b,paint,9,3,section,V((k,0,fore)))
            grid(b,'panelbus',8,2,lambda s,t:section(s,t)-V((k*cos(s*pi*.5),0,fore*sin(s*pi*.5)))*.07,V((-k,0,-fore)))
        line(b,[c+V(((RAD+.012)*k*cos(s*pi*.05),1.509,(RAD+.012)*fore*sin(s*pi*.05))) for s in range(11)],.009,'chrome')
    w=(A-RAD)*2
    for y,h,extra,paint in [(.875,1.044,-.066,'lagoon'),(1.417,.043,-.063,'transitline'),(1.478,.086,-.066,'cream'),(1.513,.018,.004,'chrome')]:
        b.box(d*(B+extra)+Y*y,(w,h,.133 if extra<0 else .03),paint,.007,steps=1)
    b.box(d*(B-.061)+Y*2.813,(w+.024,.081,.127),'cream',.008,steps=1)
    if fore<0:
        b.box((0,2.159,-B+.044),(.058,1.312,.117),'cream',.014)
        for side in (-1,1):
            c=d*B+Y*2.157+X*side*.552
            rim(b,c,u,Y,1.011,1.218,.128)
            glass_coords("Screen"+("Port" if side<0 else "Kerb"),c,u,Y,1.021,1.224)
    else:
        c=d*B+Y*2.148
        rim(b,c,u,Y,2.134,1.194,.153)
        glass_coords("Rear",c,u,Y,2.14,1.203)
    # Steel jambs behind the gaskets.
    for s in (-1,1):
        b.box((s*1.092,2.142,fore*(B-.049)),(.043,1.299,.097),'cream',.006,steps=1)
    b.box(d*(B-.069)+Y*1.53,(w,.058,.114),'panelbus',.011,steps=1)

def endcaps():
    b=Part("EndCaps")
    for s in (-1,1):sills(b,s)
    return b

def roof():
    b=Part("Vault")
    def course(inner):
        layer=.066 if inner else .0
        rings=[]
        b.mat("panelbus" if inner else "cream")
        for i in range(13):
            t=pi*.5*(i/12)
            r=.34-layer
            height=2.794+r*sin(t)
            width=A-.34+r*cos(t)
            length=B-.208+(.208-layer)*cos(t)
            radi=RAD-.054*(1.-cos(t))
            pts=rounded_path(Y*height,X,-Z,width*2,length*2,radi,9,False)
            rings.append([b.vert(v,None,.157 if i in (0,11) else .0,.967 if not inner else .784) for v in pts])
        b.connect(rings,True,inner)
        polygon(b,pts,Y if not inner else -Y,"panelbus" if inner else "cream",.92 if not inner else .79)
    for inner in [False,True]:course(inner)
    outline(b,Y*2.821,X,-Z,A*2+.024,B*2+.026,RAD+.019,.015,"chrome",8,8)
    outline(b,Y*2.799,X,-Z,A*2+.013,B*2+.009,RAD+.011,.008,"gasketcar",8,6)
    for i,z in enumerate([-5.301,-4.034,-2.163,-.451,.994,2.517,3.825,5.27]):
        for inner in (0,1):
            r=.344 if not inner else .268
            path=[V(((A-.34+r*cos(t*pi/16))*s,2.795+r*sin(t*pi/16),z)) for s in (-1,1) for t in (range(9) if s<0 else reversed(range(9)))]
            line(b,path,.007 if not inner else .017,"chrome" if not inner else "roughtin",6)
    for x in (-.803,.803):
        b.box((x,3.144,0),(.051,.031,10.59),'roughtin',.009,steps=1)
    # Ventilation hatches with rolled corners.
    for z in (-3.119,.228,3.109):
        rolled(b,(0,3.132,z),X,-Z,1.204,.671,.061,.071,'gasketcar',steps=3)
        rolled(b,(0,3.176,z),X,-Z,1.227,.692,.055,.057,'cream',steps=3)
        rolled(b,(0,3.09,z),X,-Z,1.081,.611,.054,.084,'panelbus',steps=3)
        for t in (-1,1):
            b.tube((-.284,3.039,z+t*.117),(.284,3.039,z+t*.117),.021,'wiper',7)
    return b

def footboard():
    b=Part('LowerDeck')
    # Planks and service hatches.
    b.box((-.353,DECK-.074,0),(1.691,.128,11.21),'roadiron',.016,steps=1)
    b.box((-.353,DECK-.011,0),(1.692,.021,11.217),'busrubber')
    for s in [-1,1]:
        b.box((s*.301,DECK-.003,0),(.027,.011,11.15),'chrome')
        b.box((s*.427,.611,-.041),(.099,.209,10.831),'burned')
    for x in range(-15,16):
        b.box((x*.0175,DECK+.002,0),(.006,.006,11.147),'threaded')
    a=-5.615
    for start,end in DOORS+[(5.615,5.615)]:
        length=start-a;z=(start+a)*.5
        b.box((.835,DECK-.082,z),(.698,.135,length),'roadiron',.007,steps=1)
        b.box((.835,DECK-.014,z),(.703,.029,length),'busrubber')
        a=end
    for start,end in DOORS:
        mid=(start+end)*.5;wide=end-start
        for i in range(3):
            y=(i+1)*DECK/3
            x=1.267-.294*i
            b.box((x-.093,y-.04,mid),(.351,.082,wide-.029),'roadiron',.012,steps=1)
            b.box((x-.114,y-.008,mid),(.245,.023,wide-.038),'busrubber')
            if i>0:b.box((x+.036,y-.164,mid),(.046,.249,wide-.041),'roughtin',.007,steps=1)
            b.box((x+.069,y-.018,mid),(.049,.044,wide-.031),'chrome',.006,steps=1)
            for j in range(8):
                b.box((x-.021*j,y+.004,mid),(.009,.009,wide-.057),'threaded')
        for s in (-1,1):
            b.box((.832,.563,mid+s*(wide*.5-.015)),(.859,.609,.051),'panelbus',.011,steps=1)
        b.box((1.29,.226,mid),(.117,.079,wide),'lagoon',.013,steps=1)
    for z in AXLES:
        b.tube((-1.139,.467,z),(1.139,.467,z),.087,'burned',10)
        b.orb((0,.456,z),(.237,.228,.319),'roadiron',12,6)
        for s in [-1,1]:
            c=V((s*.931,0,z))
            # The wheel box is visible under the seat.
            def tunnel(u,t):
                return c+X*s*(u-.5)*.484+Y*(.423+.593*sin(pi*t))+Z*(.593*cos(pi*t))
            grid(b,'panelbus',3,19,tunnel,Y)
            polygon(b,[tunnel(0,t/17) for t in range(18)],-X*s,'roadiron',.682)
            line(b,[(s*(A+.012),.414+.65*sin(pi*t/32),z+.65*cos(pi*t/32)) for t in range(33)],.018,'roadiron',7)
            b.box((s*1.013,.346,z+.671),(.419,.461,.037),'carhose',.011,spin(X,-.143),steps=1)
    for z in (-3.92,-.776,2.278,5.081):
        rolled(b,(0,DECK+.002,z),X,-Z,.522,.717,.038,.011,'roadiron',steps=3)
        rolled(b,(0,DECK+.009,z),X,-Z,.487,.676,.03,.008,'busrubber',steps=3)
        b.box((0,DECK+.013,z-.248),(.143,.015,.031),'chrome',.005,steps=1)
    b.tube((0,.521,-2.913),(0,.521,2.587),.071,'roadiron',8)
    b.box((0,.617,-.6),(1.296,.271,6.1),'burned',.038,steps=1)
    return b

def shell():
    parts=[sidewall(-1),sidewall(1),endcaps(),roof(),footboard()]
    publish_coords()
    return parts

if __name__=='__main__':library("trolley",[shell],.338,30)