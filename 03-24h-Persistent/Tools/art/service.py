"""Foundry parts, pressure machinery and electric lamps of the gallery."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from power import *
from finish import finish
colors.update(dict(opaque='5a6e6b',opal='faf1da',lightglass='ffd281',amber='ffa345',duct='393b3b',gang='505448',pump='566562',valve='9f3f21',hoses='39302f'))
def turned(part,c,profile,key,n=36,d=Y,caps=False):
    part.sweep([(V(c)+d*h,r) for h,r in profile],key,n,caps=caps)
def ceiling():
    reset()
    b=Part("Pendant")
    # Soft convex pressed steel shade with a double rolled lip.
    turned(b,O,[(-.032,.367),(-.019,.389),(.003,.394),(.027,.385),(.044,.358),(.077,.347),(.124,.312),(.185,.251),(.206,.206),(.227,.144),(.256,.117),(.303,.105)],'pump',48)
    turned(b,O,[(-.029,.365),(-.016,.375),(.026,.342),(.054,.332),(.099,.293),(.164,.231),(.206,.146),(.226,.057)][::-1],'tin',48)
    for h,r,g,key in [(.005,.388,.013,'edgeiron'),(.042,.358,.009,'copper'),(.182,.238,.012,'nut'),(.283,.109,.008,'brass'),(-.024,.373,.009,'nut')]:
        b.torus(Y*h,Y,r,g,key,48,7)
    for i in range(12):
        t=tau*i/12
        u=V((cos(t),0,sin(t)))
        b.path([u*.379+Y*.037,u*.354+Y*.056,u*.314+Y*.127,u*.251+Y*.178,u*.216+Y*.2,u*.149+Y*.223],.0042,'edgeiron',6)
        if i%2==0:
            fixing(b,u*.39+Y*.006,u,.017,'nut')
    turned(b,O,[(.242,.109),(.304,.128),(.329,.126),(.331,.154),(.36,.153),(.374,.111),(.397,.098),(.411,.061)],'edgeiron',24,caps=True)
    b.tube(Y*.394,Y*.472,.058,'nut',8,bevel=.004)
    b.torus(Y*.495,Z,.054,.013,'cage',20,7)
    # The safety cage follows the glass curvature, with two circumferential hoops.
    for i in range(8):
        t=tau*i/8
        u=V((cos(t),0,sin(t)))
        prof=[(.001,.322),(-.051,.309),(-.126,.285),(-.194,.229),(-.233,.166),(-.262,.113),(-.267,.044)]
        b.path([Y*q[0]+u*q[1] for q in prof],.009,'cage',7)
        b.tube(u*.315+Y*.003,u*.368+Y*.003,.011,'copper',6)
    b.torus(-Y*.135,Y,.278,.011,'edgeiron',36,7)
    b.torus(-Y*.239,Y,.159,.009,'cage',32,7)
    b.tube(-Y*.286,-Y*.263,.057,'nut',18,bevel=.007)
    b.screw(-Y*.283,-Y,.021,'nut','pureblack')
    b.tube(Y*.074,Y*.108,.27,'edgeiron',32)
    lens=Part('Porcelain')
    lens.orb(Y*.007,(.293,.261,.293),'opal',42,17)
    finish('pendant',[b,lens],.174,32)

def caged():
    reset()
    b=Part('Bracket')
    # Cast wall mount and a wire cradle.
    b.box((0,.0,-.013),(.303,.649,.127),'pump',.051,steps=3)
    b.box((0,.0,.042),(.259,.598,.096),'cage',.042,steps=3)
    for s in [-1,1]:
        b.box((0,s*.276,.11),(.311,.074,.241),'pump',.018)
        b.tube((0,s*.244,.151),(0,s*.313,.151),.149,'edgeiron',22,bevel=.009)
        b.torus((0,s*.221,.151),Y,.128,.014,'nut',28,7)
        b.tube((0,s*.307,.151),(0,s*.353,.151),.086,'copper',16,bevel=.009)
        b.tube((0,s*.341,.151),(0,s*.383,.151),.056,'nut',8,bevel=.007)
        for t in [-1,1]:
            fixing(b,(t*.131,.277*s,.231),Z,.018)
    for j in range(5):
        a=pi*j/4
        c=V((.141*cos(a),0,.136+.166*sin(a)))
        b.path([c-Y*.268-Z*.06,c-Y*.211,c+Y*.211,c+Y*.268-Z*.06],.0104,'cage',8)
    for h in [-.121,0,.121]:
        b.path([V((.149*cos(a),h,.136+.166*sin(a))) for a in [pi*i/15 for i in range(16)]],.0098,"nut",7)
    lens=Part("Porcelain")
    turned(lens,Z*.151,[(-.249,.063),(-.217,.104),(-.161,.12),(.159,.12),(.207,.109),(.244,.069)],'lightglass',32,caps=True)
    finish("caged_light",[b,lens],.12,26)




def flange(b,c,normal,r,count=10):
    p=V(c);n=axis(normal);u,v=perps(n)
    for s in [-1,1]:
        b.tube(p+n*s*r*.024,p+n*s*r*.212,r*1.319,'duct',28,bevel=.015)
        b.tube(p+n*s*r*.189,p+n*s*r*.252,r*1.092,'edgeiron',24,bevel=.011)
    b.tube(p-n*r*.044,p+n*r*.044,r*1.321,'cage',32)
    for j in range(count):
        theta=tau*(j+.5)/count
        off=(u*cos(theta)+v*sin(theta))*r*1.167
        for sign in [1,-1]:
            fixing(b,p+off+n*sign*r*.204,n*sign,r*.097,'nut',False)

def spindle(b,p,n,r,rotor=None):
    n=axis(n);c=V(p)
    u,v=perps(n)
    b.tube(c,c+n*.26*r,.26*r,'nut',16,bevel=.021*r)
    b.tube(c+n*.17*r,c+n*.46*r,.17*r,'edgeiron',6,bevel=.028*r)
    b.tube(c+n*.37*r,c+n*1.35*r,.074*r,'brass',16,bevel=.015*r)
    for i in range(13):
        b.torus(c+n*r*(.49+i*.035),n,.076*r,.008*r,'nut',10,5)
    b.tube(c+n*.8*r,c+n*1.01*r,.202*r,'duct',14,bevel=.019*r)
    # Only the handwheel and nut rotate on the horizontal spindle.
    if rotor:b=rotor
    b.tube(c+n*.89*r,c+n*1.179*r,.164*r,'valve',16,bevel=.027*r)
    b.tube(c+n*1.14*r,c+n*1.284*r,.128*r,'nut',6,bevel=.022*r)
    b.torus(c+n*1.19*r,n,r,r*.084,'valve',48,10)
    for j in range(6):
        dir=u*cos(tau*j/6)+v*sin(tau*j/6)
        b.sweep([(c+(n*h+dir*d)*r,w*r) for h,d,w in [(.96,.116,.079),(.96,.264,.063),(1.061,.451,.052),(1.149,.672,.058),(1.187,.92,.061),(1.187,.971,.091)]],'valve',7)
        b.orb(c+(n*1.187+dir*.956)*r,(r*.096,)*3,'valve',8,5)

def pump():
    reset()
    b=Part("Sluice")
    # Axis runs with the water main, a handwheel faces the walking path.
    r=.314
    profile=[(-.68,r),(-.521,r),(-.358,r*1.05),(-.248,r*1.151),(-.134,r*1.216),(.134,r*1.216),(.248,r*1.151),(.358,r*1.05),(.521,r),(.68,r)]
    turned(b,O,profile,'pump',32,Z)
    for z in [-.637,.637]:flange(b,Z*z,Z,r,10)
    for j in range(8):
        s=V((cos(pi*j/4),sin(pi*j/4),0))
        b.path([Z*z+s*(radius-.012) for z,radius in profile],.022,'duct',7)
    turned(b,O,[(.026,.304),(.239,.305),(.351,.255),(.426,.235),(.553,.223),(.589,.173),(.651,.163),(.708,.117)],'pump',24,Y,True)
    flange(b,Y*.484,Y,.227,9)
    b.tube(Y*.696,Y*.824,.091,'nut',8,bevel=.012)
    b.tube(Y*.8,Y*.927,.063,'copper',16,bevel=.017)
    b.torus(Y*.81,Y,.085,.011,'brass',20,7)
    b.orb((0,.963,0),(.085,.124,.085),'valve',16,9)
    for s in [-1,1]:
        b.box((s*.211,.291,0),(.038,.396,.083),'pump',.009,spin(Z,.382*s))
    b.tube(-X*.278,-X*.398,.196,'duct',24,bevel=.023)
    b.tube(-X*.316,-X*.414,.211,'edgeiron',24,bevel=.009)
    for i in range(7):
        a=tau*i/7
        fixing(b,V((-.411,.169*cos(a),.169*sin(a))),-X,.021,'nut',False)
    wheel=Part("Handwheel")
    spindle(b,-X*.398,-X,.337,wheel)
    b.tube((0,-.256,0),(0,-.51,0),.198,'duct',21,bevel=.021)
    b.box((0,-.491,0),(.533,.074,.556),'pump',.024)
    for side in [-1,1]:
        for q in [-1,1]:fixing(b,(side*.194,-.46,.198*q),Y,.023)
    finish("sluice",[b,wheel],.19,32)


def riser():
    reset()
    b=Part("Riser")
    r=.158
    # Inlet from the service bore in the wall, quarter bend and pipe clamps.
    pts=[V((0,.15,0)),V((0,.53,0)),V((0,1.219,0))]
    for i in range(13):
        t=i/12*pi*.5
        pts.append(V((.407*(1.-cos(t)),1.484+.407*sin(t),0)))
    pts.extend([V((.744,1.891,0)),V((1.411,1.891,0))])
    b.path(pts,r,'duct',28)
    for h in [.455,1.203]:flange(b,Y*h,Y,r,7)
    for h in [1.414,1.503]:
        b.torus(Y*h,Y,r,.008,'nut',24,6)
    b.tube(Y*.164,Y*.312,.217,'pump',21,bevel=.014)
    b.tube(Y*.279,Y*.357,.193,'cage',21,bevel=.013)
    b.tube((.744,1.891,0),(.862,1.891,0),.196,'edgeiron',24,bevel=.009)
    b.tube((.774,1.891,0),(1.256,1.891,0),.206,'pump',22,bevel=.019)
    b.tube((.995,1.891,0),(1.137,1.891,0),.327,'cage',24,bevel=.022)
    for j in range(8):
        t=j*pi/4
        fixing(b,(.994,1.891+.266*sin(t),.266*cos(t)),-X,.024)
    p=Y*.856
    b.tube(p-X*.097,p-X*.19,.093,'pump',18,bevel=.009)
    spindle(b,p-X*.189,-X,.196)
    finish('riser',[b],.169,28)
if __name__=="__main__":
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if not args or 'lights' in args:
        ceiling()
        caged()
    if not args or 'pumps' in args or 'sluice' in args:
        pump()
    if not args or 'pumps' in args or 'riser' in args:
        riser()
