"""Grounded tyres, dented bumper, headlamp buckets, ladders and the stencil box."""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from streetcar import *

def wheel(flat):
    b=Part("Collapsed" if flat else "CityWheel")
    profile=[(-.089,.289,.0,.58),(-.124,.342,.21),(-.137,.408,.0),
             (-.133,.459,.62),(-.097,.513,.42),(-.081,.519),(-.058,.521),(-.048,.506,.0,.5),
             (-.038,.521),(-.013,.522),(-.004,.502,.0,.48),(.006,.521),(.041,.521),(.054,.505,.0,.59),
             (.064,.517),(.089,.518),(.119,.49,.5),(.134,.458,.27),(.138,.441),(.136,.432),
             (.14,.39),(.138,.376,.4),(.138,.341),(.128,.32),(.11,.309),(.092,.293,.03,.623)]
    bands(b,'tyre',X,O,profile,42)
    for r in [.336,.392,.423]:
        b.torus((.139,0,0),X,r,.003,'threaded',39,4)
    for i in range(41):
        a=tau*i/41
        m=spin(X,a)
        for t in [-1,1]:
            c=m@V((t*.083,.512,.004))
            b.box(c,(.106,.018,.047),'threaded',rot=m@spin(Y,-t*.395))
    # Upper sidewalls retain their shape when the inner tube is lost.
    limit=.372 if flat else .472
    for j,(x,ny,y) in enumerate(b.pts):
        d=max(.0,-y-limit)
        s=clamp((-y-limit+.068)/.097,.0,1.)
        x*=1.+s*.123+(d*1.526)
        if flat:
            x+=.021*sin(ny*42.)*s
            y+=.028*sin(ny*25.+x*3.1)*s
        b.pts[j]=(x,ny*(1.+s*.108),max(-limit,y))
    bands(b,'roadiron',X,O,[(-.095,.303,.13),(-.116,.319,.721),(-.119,.33,.32),(.101,.32,.731),(.124,.322,.928),(.139,.314,.53),(.138,.298,.61),(.123,.292),(.064,.284,.03,.661),(.028,.263,.11,.73),(.024,.242,.51,.618),(.039,.213,.141,.763),(.069,.183,.47),(.074,.131,.194)],36)
    b.tube(-X*.099,X*.044,.199,'burned',26)
    b.tube(X*.061,X*.089,.167,'roadiron',30,.173,.005)
    b.tube(X*.081,X*.114,.11,'roadiron',24,.092,.008)
    b.tube(X*.113,X*.145,.072,'wiper',14,.065,.008)
    b.torus(X*.118,X,.082,.008,'chrome',22,5)
    for i in range(10):
        d=spin(X,(i+.02)*tau/10)@Y
        b.tube(X*.029+d*.231,X*.041+d*.231,.034,'burned',10,.031)
        b.tube(X*.04+d*.231,X*.044+d*.231,.028,'gasketcar',9,.026)
        wheel_bolt(b,X*.085+d*.141,X,.022,'wiper')
        if i%2==0:wheel_bolt(b,X*.11+d*.077,X,.013,'roadiron')
    b.tube((.097,.277,.026),(.168,.278,.037),.011,'carhose',7,.006)
    return b

def bumper(b,s):
    mid=Z*s*(B+.069)+Y*.543
    def surf(u,v):
        x=mix(-1.183,1.183,u)
        d=clamp((abs(x)-1.)/.2,.0,1.)
        dent=clamp(1.-abs(x-.71)/.461,.0,1.) if s<0 else clamp(1.-abs(x+.914)/.219,.0,1.)
        drop=.042*sin(27*u+v*1.17)*dent-.103*dent
        return mid+V((x,(v-.5)*.216+drop,s*(.092-.117*d*d+.019*sin(v*pi)-.121*dent**2-.026*sin(u*51)*dent)))
    grid(b,'roughtin',46,7,surf,Z*s,lambda u,v:.6+.4*sin(pi*v)**.5,lambda u,v:.8 if v<.01 or v>.99 else .0)
    for v in [0.,1.]:
        grid(b,'roadiron',46,1,lambda u,t:surf(u,v)-Z*s*t*.121,Y*(2*v-1.))
        line(b,[surf(i/39,v) for i in range(40)],.014,'chrome',5)
    for t in [0.,1.]:
        grid(b,'roadiron',3,2,lambda u,v:surf(t,v)-Z*s*u*.121,X*(t*2-1.))
    for x in [-.624,-.396,.389,.611]:
        p=surf((x+1.183)/2.366,.5)
        wheel_bolt(b,p,Z*s,.023,'wiper')
    for t in (-1,1):
        p=mid+X*t*.483
        b.box(p,(.098,.273,.242),'roadiron',.026,steps=1)
        b.box(p-Z*s*.122,(.083,.161,.344),'burned',.016,steps=1)
    rolled(b,mid+Z*s*.133,X*s,Y,.486,.137,.012,.033,'roadiron',steps=3)

def wiper_arm(b,p,s):
    tip=p+V((s*.316,.449 if s<0 else .293,-.027))
    v=V((s*.423,.713 if s<0 else .244,0)).normalized()
    line(b,[p-Z*.048,p+Y*.064-Z*.061,tip-Z*.021,tip],.011,'wiper',6)
    b.tube(tip-v*.37,tip+v*.407,.012,'gasketcar',7,.009)
    for t in [-1,1]:
        b.tube(tip-Z*.031,tip+v*t*.23,.012,'chrome',6,.009)

def blade():
    b=Part("ScreenBlade")
    wiper_arm(b,V((0,0,0)),1)
    return b

def nose():
    b=Part("NoseTrim")
    bumper(b,-1)
    origin=V((0,.963,-B))
    rolled(b,origin-Z*.013,-X,Y,1.123,.337,.078,.073,'burned')
    outline(b,origin-Z*.047,-X,Y,1.133,.349,.071,.016,'chrome',6,7)
    for i in range(8):
        y=.137-i*.039
        width=1.106-.057*pow(abs(y)/.137,4)
        b.box(origin+Y*y-Z*.061,(width,.015,.038),'wiper' if i in (0,7) else 'chrome',.004,spin(X,-.203),steps=1)
    for i in (-1,0,1):
        b.box(origin+X*i*.39-Z*.054,(.012,.331,.023),'gasketcar')
    for s in (-1,1):
        d=-Z
        p=origin+X*s*.804+Y*.037
        bands(b,'cream',d,p,[(-.013,.199,.132),(.027,.199,.418),(.087,.174,.541),(.091,.153,.326),(.082,.136,.07)],28)
        bands(b,'chrome',d,p,[(.073,.176),(.098,.181,.92),(.12,.172,.72),(.123,.158,.516),(.102,.144)],32)
        bands(b,'reflector',d,p,[(.113,.145,.75),(.068,.137,.428),(.037,.099,.087),(.01,.041,.09,.734)],24)
        b.tube(p,p+d*.031,.042,'wiper',11)
        b.orb(p+d*.057,(.024,.026,.037),'headlight',12,6)
        for i in range(3):
            q=p+d*.122+spin(d,(i+.363)*tau/3)@(X*.166)
            b.tube(q,q+d*.009,.011,'roadiron',7)
        p=origin+X*s*1.079+Y*.186
        b.tube(p+Z*.02,p-Z*.042,.051,'chrome',14,.049,.004)
        b.orb(p-Z*.04,(.041,.039,.037),'blinker',12,6)
        # One wiper slipped across the cracked screen.
        p=V((s*.277,1.509,-B-.031))
        b.tube(p+Z*.057,p-Z*.059,.031,'roadiron',12,.027,.005)
        if s<0:wiper_arm(b,p,s)
    # The front display sits proud of the dome, outside of the glass.
    c=V((0,2.966,-B+.018))
    rolled(b,c,-X,Y,1.795,.318,.08,.23,'cream')
    for x,w in [(.587,.361),(-.186,1.122)]:
        p=c+X*x-Z*.123
        rolled(b,p,-X,Y,w+.042,.27,.046,.048,'gasketcar')
        outline(b,p-Z*.024,-X,Y,w+.016,.246,.039,.008,'chrome',5,6)
    return b

def lens():
    b=Part("LampGlass")
    def spot(u,v):
        phi=tau*u
        return V((.146*v*cos(phi),.146*v*sin(phi),-.106-.033*(1.-v*v)))
    grid(b,'headlight',24,6,spot,-Z,lambda u,v:.986-.211*v*v)
    for i in range(-9,10):
        y=i*.014
        w=sqrt(.145**2-y*y)
        line(b,[(x,y,-.106-.033*(1.-(x*x+y*y)/.146**2)) for x in (mix(-w,w,j/8) for j in range(9))],.0023,'reflector',4)
    return b

def tail():
    b=Part("TailTrim")
    bumper(b,1)
    for s in [-1,1]:
        p=V((s*.964,1.023,B+.022))
        rolled(b,p,X,Y,.169,.403,.024,.056,'gasketcar',steps=4)
        for i,k in enumerate(['taillamp','blinker','taillamp']):
            rolled(b,p+Y*(1-i)*.122+Z*.04,X,Y,.146,.11,.018,.044,k,steps=3)
        p=V((s*.361,1.132,B+.063))
        b.tube(p-Z*.073,p+Z*.009,.129,'roadiron',20,.148,.014)
        b.torus(p+Z*.012,Z,.119,.018,'chrome',18,6)
        b.tube(p+Z*.014,p+Z*.071,.058,'wiper',14,.044,.008)
        b.box(p+Y*.218,(.043,.193,.038),'roadiron',.006,steps=1)
        line(b,[p+Y*.102,p+Y*.321,(-.318 if s<0 else .318,2.767,B+.079),(.321*s,3.124,B+.126),(.331*s,3.381,5.431)],.009,'carhose',6,3)
    for x in (-.917,-.527):
        path=rounded_line([(x,1.321,B+.036),(x,1.369,B+.207),(x,3.153,B+.207),(x,3.351,5.58),(x,3.351,5.361),(x,3.088,5.219)],.124)
        line(b,path,.023,'roadiron',7)
        b.tube((x,1.317,B-.03),(x,1.321,B+.064),.047,'chrome',9)
    for i in range(7):
        y=1.481+i*.273
        b.tube((-.936,y,B+.213),(-.51,y,B+.213),.019,'chrome',8)
    return b

def mirrors():
    b=Part("Mirrors")
    for s in (-1,1):
        path=[(s*1.218,2.519,-5.631),(s*1.339,2.553,-5.697),(s*1.517,2.554,-5.817),
            (s*1.548,2.458,-5.837),(s*1.546,2.274,-5.835)]
        line(b,path,.016,'roadiron',8,3)
        b.box(path[0],(.103,.118,.089),'cream',.012,steps=1)
        c=V(path[-1])-Y*.093
        u=spin(Y,s*-.337)@X
        d=u.cross(Y)
        rolled(b,c,u,Y,.174,.28,.036,.068,'gasketcar',steps=4)
        rolled(b,c+d*.037,u,Y,.149,.256,.03,.012,'reflector',steps=4)
        outline(b,c+d*.039,u,Y,.174,.272,.038,.007,'chrome',4,6)
        b.tube(c+Y*.091,c+Y*.19,.027,'wiper',8,.023)
    return b

if __name__=="__main__":
    library('trolleytrim',[lambda:wheel(False),lambda:wheel(True),nose,tail,mirrors,lens,blade],.211,27)
