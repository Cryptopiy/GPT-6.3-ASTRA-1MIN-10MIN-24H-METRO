"""Short heaving line stowed at the port bow cleat. All bends are
continuous. Three spun lays follow the rope from whipping to whipping.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from caprail import *
from hawser import rope,rounded_line
Z0=8.409
N,U,T=frame(1,Z0)
BASE=station(1,Z0,0,.0473)
def spot(x,y,z):
    return BASE+T*x+U*y+N*z
def body():
    b=Part("BowCleat")
    # Dovetail foot. The pressure of a turn is borne by both posts.
    frame1=Matrix((T,U,-N)).transposed()
    b.box(spot(0,-.001,0),(.187,.011,.106),RUB,.005,frame1)
    b.box(spot(0,.006,0),(.18,.011,.096),DARK,.004,frame1)
    for i in [-1,1]:
        a=spot(i*.041,.006,0)
        q=spot(i*.047,.071,0)
        b.tube(a,q,.0214,TIN,21,.017,bevel=.004)
        b.torus(a+U*.008,U,.02,.004,FIN,23,7)
        for f in [-1,1]:
            pin=spot(i*.071,.011,f*.03)
            b.tube(pin,pin+U*.0026,.009,DARK,17,.0087,.0007)
            b.tube(pin+U*.002,pin+U*.0093,.0066,FIN,6,.0063,.0013,phase=.179)
    a=spot(-.066,.072,0)
    q=spot(.066,.072,0)
    b.tube(a,q,.0195,TIN,23,bevel=.0028)
    for side in (-1,1):
        p=spot(.061*side,.072,0)
        t=spot(.104*side,.079,0)
        b.tube(p,t,.0194,TIN,23,.0117,.004)
        b.orb(t,(.0121,.0121,.0121),TIN,17,10)
    print("BOW cleat",BASE,N,U,T)
    return b

def bight():
    b=Part("CastingLine")
    # Fore-and-aft turns around the pair of horns, two loose bights
    # supported by the thwart. The line rises back to the horn inboard.
    path=[spot(-.232,-.339,-.16),spot(-.196,-.177,-.143),spot(-.141,-.046,-.131),
          spot(-.136,.014,-.094),spot(-.107,.023,-.067),spot(-.043,.024,-.032)]
    path=rounded_line(path,.049,7)
    for count,h in enumerate([.024,.048]):
        for i in range(22):
            a=math.pi*(i/21-.5)
            path.append(spot(.045+.032*cos(a),h,.032*sin(a)))
        for i in range(22):
            a=math.pi*(i/21+.5)
            yy=h+.012*(i/21) if count==0 else .046
            path.append(spot(-.045+.032*cos(a),yy,.032*sin(a)))
    path+=rounded_line([path[-1],spot(.004,.045,-.045),spot(.044,.018,-.073),
          spot(.078,.015,-.113),spot(.083,-.071,-.147),spot(.068,-.142,-.164)],.044,6)[1:]
    for i in range(1,217):
        f=i/216.
        a=tau*f*3.
        # The bights lie alongside one another, held by a tarred keeper.
        x=.067+(.134+.013*f)*sin(a)*(1.-.491*cos(a))-.034*(1.-cos(a))
        y=-.439+.272*cos(a)-.021*f+.007*sin(a*2)
        z=-.147-.079*f+.009*math.sin(a-.673)
        path.append(spot(x,y,z))
    path+=rounded_line([path[-1],spot(.12,-.205,-.223),spot(.14,-.27,-.217),spot(.131,-.333,-.174),
                     spot(.131,-.553,-.143),spot(.123,-.694,-.132)],.045,7)[1:]
    keeper=[spot(.008,.04,.026),spot(.004,.097,.012),spot(.014,.092,-.041),
            spot(.039,.015,-.094),spot(.045,-.091,-.128),spot(.052,-.164,-.121),
            spot(.061,-.193,-.126),spot(.063,-.209,-.236),spot(.057,-.183,-.263),
            spot(.057,-.127,-.252),spot(.053,-.078,-.219),spot(.031,.01,-.108),spot(.011,.04,-.031)]
    for i in [-1,1]:
        tie=rounded_line([p+T*(i*.006) for p in keeper],.034,5)
        b.path(tie,.0069,TAR,9,T)
    p=spot(.044,.018,-.095)
    d=axis(U-N*.053)
    for i in range(5):b.torus(p+U*i*.0067,d,.018,.0042,TAR,15,6,oval=.779)
    rope(b,path,.0113,7,.134,8.21,CAULK,12)
    for reverse in [False,True]:
        points=path[::-1] if reverse else path
        end=points[0]
        d=axis(points[1]-end)
        for i in range(8):
            b.torus(end+d*(.0032*i+.006),d,.0117,.00183,TAR,13,5)
        for i in range(12):
            u,v=perps(d)
            q=u*.0074*cos(i*2.39)+v*.0087*sin(i*2.39)
            b.tube(end+q,end+q*1.34-d*R.uniform(.012,.036),.00281,CAULK,4,.00076)
    return b

if __name__=="__main__":
    library('casting',[body,bight],.087,29)
