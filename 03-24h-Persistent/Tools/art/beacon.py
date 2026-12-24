"""A tapered iron buoy with an open bronze bell and separate tongue and lens.
All moving pieces are authored around their physical pivots.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from coachworks import *
from harbor import beam
RED='bloodorange'
IRON='coupler'
DARK='washer'
BELL='bellmetal'
LIGHT='number'
WET='rime'
PATINA='greencopper'
CHAIN='jumper'
COLORS='bronzerim'
colors.update(dict(bellmetal='aa824f',bloodorange='ad3124',greencopper='45594a',number='deceac',bronzerim='b78648',coupler='482d22'))
def course(a):return X*sin(a)+Z*cos(a)
def rivet(b,p,n,r=.024,k=IRON):
    b.tube(p-n*.021,p+n*.007,r*1.285,k,8)
    b.tube(p,p+n*(.641*r),r,k,6,r*.843,phase=R.random())
def digit(b,theta):
    # The stencilled 3 is projected around the cylinder.
    def p(a,y):
        return course(theta+a/1.188)*1.187+Y*y
    def mark(u,v):
        x1,h1=u;x2,h2=v
        length=math.hypot(x1-x2,h1-h2)
        dx=(h1-h2)*.032/length
        dy=(x2-x1)*.032/length
        polygon(b,[p(x1+dx,h1+dy),p(x1-dx,h1-dy),p(x2-dx,h2-dy),p(x2+dx,h2+dy)],course(theta),LIGHT)
    for y,sgn in [(.401,1),(.38,-1)]:
        path=[(.0,y),(.071,y+.016*sgn),(.099,y+.048*sgn),(.099,y+.116*sgn),
              (.056,y+.158*sgn),(.002,y+.158*sgn),(-.066,y+.158*sgn),(-.104,y+.12*sgn),(-.104,y+.073*sgn)]
        for a,c in zip(path,path[1:]):mark(a,c)
def chain(b,phi,arc):
    def point(v):
        return course(phi+arc*v)*(1.271+.031*sin(pi*v))+Y*(.652-.244*sin(pi*v))
    for j in range(19):
        t=(j+.37)/19.
        p=point(t)
        along=(point(t+.001)-point(t-.001)).normalized()
        radial=course(phi+t*arc)
        perp=along.cross(radial).normalized()
        cross=perp if j%2 else along.cross(perp).normalized()
        path=[]
        for k in range(11):
            a=tau*k/10
            path.append(p+along*(.052*cos(a))+cross*(.026*sin(a)))
        b.sweep([(v,.0126) for v in path],CHAIN,5,up=along.cross(cross),caps=False,closed=True)
def tank(b):
    bands(b,RED,Y,O,[(-.83,.788),(-.54,1.083),(-.312,1.182),(.0,1.182,.07,.718),(.644,1.182),(.712,1.136),(.876,.693),(.971,.397),(.974,.007)],56)
    bands(b,DARK,Y,O,[(.603,1.182),(.615,1.221),(.641,1.255),(.714,1.255),(.753,1.216),(.756,1.141)],56)
    b.tube(Y*.93,Y*.971,.413,RED,32,.409)
    b.tube(Y*.967,Y*.994,.352,IRON,28)
    b.tube(Y*.993,Y*1.016,.12,RED,12)
    for i in range(16):
        d=course(tau*i/16.)
        rivet(b,d*.396+Y*.977,Y,.019)
    for k in range(3):
        q=k*tau/3.
        digit(b,q)
        grid(b,LIGHT,33,1,lambda u,v:course(q+.171+u*(tau/3.-.345))*1.186+Y*(.281+.066*v),course(q+pi/3.))
    for i in range(6):
        a=(i-.5)*pi/3.
        v=course(a);side=Y.cross(v)
        mtx=spin(Y,a)
        p=v*1.251+Y*.682
        b.box(p-v*.036,(.117,.179,.104),IRON,.017,mtx,steps=1)
        b.box(p-v*.065-Y*.093,(.117,.197,.038),RED,.009,mtx,steps=1)
        rivet(b,p+v*.013,v)
        rivet(b,p-Y*.163-v*.044,v,.019)
        b.torus(p-Y*.057+v*.011,side,.059,.014,IRON,10,5)
        chain(b,a,pi/3.)
        # Bent lifting handle welded to the side of the crown.
        p=course(a+.19)*.983+Y*.791
        t=Y.cross(course(a+.19))
        lift=Y*.143+v*.056
        line(b,rounded_line([p-t*.107-Y*.041,p-t*.107+lift,p+t*.107+lift,p+t*.107-Y*.041],.036,3),.023,RED)
        for k in [-1,1]:
            x=p+t*(k*.107)
            b.tube(x-Y*.047,x+Y*.028,.052,IRON,8)
    for s in (-1,1):
        p=Z*s*.83+Y*.824
        d=(Y+.37*Z*s).normalized()
        b.tube(p-d*.03,p+d*.027,.187,RED,18,.177)
        for j in range(8):
            k=j*pi*.25
            rivet(b,p+d*.029+.151*(X*cos(k)+d.cross(X)*sin(k)),d,.014)

def framework(b):
    for s in (-1,1):
        for j in (-1,1):
            leg=V((s,.0,j))
            base=leg*.614+Y*.793
            cap=leg*.313+Y*2.293
            beam(b,base,cap,.119,.039,RED,Z)
            beam(b,base-X*.043*s,cap-X*.043*s,.031,.101,RED,Z)
            b.box(base,(.219,.061,.214),RED,rot=spin(X,j*-.203)@spin(Z,.213*s))
            for t in [-1,1]:
                rivet(b,base+.031*Y+X*.069*t,Y,.023)
            for x in [.055,.593,.98]:
                pos=base.lerp(cap,x)+Z*.025*j
                rivet(b,pos,j*Z)
            b.box(cap,(.137,.134,.129),RED,.011,steps=1)
        beam(b,(-.331,2.284,.318*s),(.329,2.284,.318*s),.113,.046,RED,Z)
        beam(b,(.321*s,2.284,-.338),(.321*s,2.284,.338),.113,.054,RED,X)
        beam(b,(.451*s,1.663,-.455),(.451*s,1.663,.455),.071,.041,IRON,X)
        b.box((s*.371,2.11,0),(.067,.254,.181),IRON)
        b.tube((s*.241,2.061,.0),(s*.423,2.061,.0),.079,IRON,10)
        b.box((s*.301,2.266,.0),(.069,.051,.63),IRON)
    b.tube(-X*.319+Y*2.061,X*.317+Y*2.061,.033,IRON,12)
    b.tube(Y*2.295,Y*2.36,.346,RED,18)
    b.tube(Y*2.33,Y*2.411,.215,IRON,24,.196)
    b.tube(Y*2.364,Y*2.409,.163,COLORS,16)
    for j in range(6):
        v=course(j*tau/6.)
        line(b,[p for p in (v*.166+Y*2.373,v*.166+Y*2.648,v*.156+Y*2.71,v*.119+Y*2.764,Y*2.813)],.011,IRON)
    for y in [2.414,2.553,2.673]:
        b.torus(Y*y,Y,.17,.011,IRON,18,5)
    b.tube(Y*2.643,Y*2.691,.139,IRON,18)
    b.orb(Y*2.681,(.114,.101,.114),IRON,12,6)
    b.orb(Y*2.813,(.029,.026,.029),IRON,9,5)

def buoy():
    b=Part('Buoy')
    tank(b)
    framework(b)
    return b


def toll():
    b=Part('Toll')
    for s in (-1,1):
        p=X*.076*s
        b.torus(p,X,.063,.029,COLORS,14,7)
        b.box(p-Y*.071,(.047,.119,.078),BELL,.009,steps=1)
    profile=[(-.659,.314,.161,.638),(-.658,.377,.781),(-.633,.391,.61),(-.601,.38,.46),
             (-.556,.326),(-.514,.29,.232),(-.483,.271),(-.412,.247),(-.346,.234),
             (-.256,.221),(-.198,.219,.246),(-.177,.209),(-.157,.19,.437),
             (-.131,.124,.631),(-.126,.091,.2),(-.126,.0,.0,.674),
             (-.183,.0,.0,.271),(-.183,.126,.0,.257),(-.208,.156,.0,.311),
             (-.271,.16,.0,.247),(-.321,.171,.0,.287),(-.393,.179,.0,.261),
             (-.483,.209,.0,.387),(-.56,.258,.0,.468),(-.604,.29,.0,.518),(-.659,.314,.161,.638)]
    bands(b,BELL,Y,O,profile,32)
    for h,r,k in [(-.651,.38,COLORS),(-.522,.297,COLORS),(-.497,.281,PATINA),
                  (-.279,.226,COLORS),(-.244,.223,PATINA),(-.191,.22,COLORS)]:
        b.torus(Y*h,Y,r,.0084,k,32,5)
    b.tube(-Y*.216,-Y*.146,.049,IRON,9)
    return b

def tongue():
    b=Part('Tongue')
    b.tube(-Y*.62,O,.017,IRON,8)
    b.torus(O,X,.042,.016,IRON,10,5)
    b.orb(-Y*.541,(.068,.078,.068),BELL,12,8)
    b.tube(-Y*.644,-Y*.617,.031,CHAIN,8)
    b.orb(-Y*.667,(.03,.026,.03),IRON,10,5)
    return b

def fresnel():
    b=Part('Fresnel')
    b.tube(-Y*.139,Y*.139,.111,'lens',16)
    for i in range(-5,6):
        b.torus(Y*(i*.021),Y,.114,.013,'lens',18,5)
    return b

if __name__=="__main__":
    library('beacon',[buoy,toll,tongue,fresnel],.147,19)
