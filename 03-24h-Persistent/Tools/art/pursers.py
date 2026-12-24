"""Objects seen through the glowing panes of Launch 087."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from bulkheads import *
CASE='trunk'
LEAF='ficus'
CLOTH='oat'
colors.update(dict(trunk='654331',ficus='486232',oat='d3b889'))
def seat():
    b=Part("SwallowSeat")
    for x in [-.611,.611]:
        for z in [-.174,.174]:
            b.tube((x,.004,z),(x,.392,z),.028,SHADOW,9)
            b.tube((x,-.01,z),(x,.037,z),.051,TIN,10,.041)
        p=X*x
        line(b,rounded_line([p+V((0,.441,.214)),p+V((0,.628,.216)),p+V((0,.638,-.223)),p+V((0,.38,-.228))],.11),.017,GOLD,9)
        b.box((x,.638,.0),(.066,.046,.314),WOOD,.018,steps=1)
    rolled(b,(.0,.384,.0),X,-Z,1.321,.453,.038,.054,WOOD,steps=3)
    rolled(b,(.0,.439,.018),X,-Z,1.316,.446,.052,.086,OXIDE,steps=4)
    back=V((.0,.704,-.236))
    v=spin(X,-.129)@Y
    n=X.cross(v)
    rolled(b,back,X,v,1.315,.648,.074,.073,WOOD,steps=4)
    rolled(b,back+n*.04,X,v,1.262,.589,.05,.077,OXIDE,steps=4)
    outline(b,back+n*.069,X,v,1.257,.59,.049,.008,WOOD,4,6)
    for x in [-.363,.363]:
        b.tube(back+X*x+v*.317,back+X*x+v*.38,.015,GOLD,9)
    b.tube(back-X*.38+v*.374,back+X*.38+v*.374,.021,GOLD,10,bevel=.004)
    b.tube(back-X*.281+v*.374,back+X*.281+v*.374,.026,WOOD,12,bevel=.008)
    return b

def drape(i):
    # Origin at the centre of one aperture. Top edge hangs from a rod.
    b=Part("Drape"+str(i))
    b.tube((-.481,.819,-.122),(.481,.819,-.122),.012,GOLD,10)
    for s in [-1,1]:
        gather=un(-.177,.088)
        width=un(.243,.387)
        if i==1 and s>0:width=.48
        if i==2:width*=.714
        pulse=un(.0,tau)
        bias=un(.017,.041)
        def fabric(u,v):
            y=mix(-.829,.814,v)
            f=(y-gather)
            opening=width*pow(min(1.,abs(f)+.059),1.46)
            w=.074+opening*(.836 if f<0 else 1.)
            seam=.452-w*(1.-u)+.027*math.cos(3.1*y)
            d=sin(u*17.64+.81*y+pulse)
            n=-.156+bias*d+.018*sin(u*39.-.95*y)
            return V((s*seam,y-.053*(1.-v)**4*(sin(4.01*u)+.38*d),n))
        grid(b,FELT,17,9,fabric,Z,lambda u,v:.826+.153*sin(14.8*u+pulse))
        grid(b,FELT,17,9,lambda u,v:fabric(u,v)-Z*.0016,-Z,lambda u,v:.826+.153*sin(14.8*u+pulse))
        for t in [.0,.937]:line(b,[fabric(t,j/10.)+Z*.004 for j in range(11)],.007,GOLD,6)
        c=fabric(.5,(gather+.829)/1.643)
        b.torus(c,Y,.051,.016,GOLD,12,5,oval=1.11)
        line(b,[c+Z*.04,c-Y*.139+Z*.053,c-Y*.23+Z*.039],.011,GOLD,6)
        b.tube(c-Y*.216+Z*.039,c-Y*.309+Z*.041,.014,GOLD,8,.029)
        for j in range(5):b.torus(fabric((j+.316)/5.,1.),X,.039,.006,GOLD,9,5)
    return b

def plant():
    b=Part("PotPlant")
    b.tube(O,Y*.243,.086,FELT,18,.158,bevel=.012)
    b.tube(Y*.19,Y*.267,.157,WOOD,18,.17,bevel=.007)
    b.tube(Y*.265,Y*.277,.147,TAR,18)
    line(b,[(0,.251,0),(.023,.561,.017),(-.016,.724,-.007),(.03,.891,.046)],.014,WOOD,7,3)
    for j in range(15):
        a=j*2.381
        h=un(.361,.842)
        d=V((cos(a),.0,sin(a)))
        p=Y*h
        q=p+d*un(.137,.26)+Y*un(.043,.21)
        c=q+d*un(.08,.127)-Y*un(.071,.147)
        line(b,[p,p.lerp(q,.414),q],.008,WOOD,6)
        u=axis(Y.cross(d))
        def leaf(s,t):
            w=.031+.969*sin(pi*s)**.621
            f=t*2.-1.
            y=(1.-abs(f))*.019*w+.012*w
            return p.lerp(q,.39)*(1.-s)**2+q*2*s*(1.-s)+c*s*s+Y*y+u*.098*w*f
        grid(b,LEAF,6,4,leaf,Y)
        grid(b,LEAF,6,4,lambda s,t:leaf(s,t)-Y*.00096,-Y)
    return b

def baggage():
    b=Part("Parcel")
    rolled(b,(0.,.133,.0),X,Y,.651,.356,.076,.326,CASE,steps=4)
    for s in [-1,1]:
        x=s*.197
        outline(b,(x,.135,.0),Y,Z,.353,.331,.049,.018,WOOD,5,7)
        b.box((x,.204,.17),(.058,.096,.035),GOLD,.01,steps=1)
    b.path(rounded_line([(-.109,.296,.057),(-.088,.395,.039),(.107,.395,.039),(.11,.292,.039)],.064),.019,TAR,9)
    b.box((.065,.271,.16),(.124,.236,.009),CLOTH,.006,spin(Z,.152))
    return b

def cabinetry():
    b=Part("SwallowCabin")
    for s in [-1,1]:
        p=V((s*1.902,1.864,-.253))
        b.box(p,(.437,.072,8.483),WOOD,.021,steps=1)
        b.box(p-X*.208*s,(.039,.094,8.49),GOLD,.012,steps=1)
        for z in WINDOWS:
            b.box((s*2.075,2.733,z-.521),(.074,1.914,.072),WOOD,.013,steps=1)
        for z in [3.575,-3.381,1.194,-1.041]:
            b.box((s*1.576,1.855,z),(.736,.133,.336),WOOD,.031,steps=1)
            b.box((s*1.582,1.931,z),(.798,.037,.394),CLOTH,.017,steps=1)
        for y in [1.50,1.63,1.76]:
            b.tube((s*2.061,y,4.027),(s*2.061,y,-4.23),.038,TIN,10)
        for z in [1.38,-1.67,-3.84]:
            p=V((s*1.185,3.319,z))
            b.box(p,(1.381,.046,.097),WOOD,.017,steps=1)
            b.tube(p-X*.674*s,p-X*.674*s+Y*.336,.017,GOLD,9)
    return b

if __name__=="__main__":
    library("pursers",[seat,lambda:drape(0),lambda:drape(1),lambda:drape(2),plant,baggage,cabinetry],.253,24)
