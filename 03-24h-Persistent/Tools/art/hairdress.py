"""On the 087 launch. Hand-shaped cap, enamelled bird, hair and ears.

Head space in millimetres, across X, eye level Y=0, forward Z. Hair UVs
follow each guide root to tip. Knit UVs count the courses of the yarn.
"""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from visage import *
from finish import finish
from fauna import spline,curve

HAT="rowanwool"
LOCKS="chestnut"
WISP="wisp"
PIN="silverpin"
DULL="pewter"
STUD="hematite"
SILK="thistle"
colors.update(rowanwool="7a241e",chestnut="4b2c1f",wisp="46261a",silverpin="e4c798",
              pewter="907965",hematite="211d1a",thistle="564048")

class Fabric(Part):
    def __init__(self,name,*args):
        super().__init__(name,*args)
        self.tex=[]
    def vert(self,p,n=None,edge=.0,ao=1.,extra=.5,uv=None):
        self.tex.append(uv if uv is not None else (p[0],p[1]))
        return super().vert(p,n,edge,ao,extra)
    def stitch(self,pos,uv,shade=1.,edge=.0,dye=.5,normal=None):
        return self.vert(V(pos)*.001,normal,edge,shade,dye,uv)
    def create(self):
        obj=super().create()
        m=obj.data
        uv=m.uv_layers.new(name='Warp')
        index=np.empty(len(m.loops),dtype=np.int32)
        m.loops.foreach_get("vertex_index",index)
        vals=np.asarray(self.tex,dtype=np.float32)
        vals[:,1]=1.-vals[:,1]
        uv.data.foreach_set("uv",vals[index].ravel())
        m.update()
        return obj

def earrings(b):
    for side in (-1,1):
        centre=V((side*62.23,-15.+1.075*side,-2.62))
        facing=axis((.886*side,.039,.461))
        across=axis(facing.cross(Y))*side
        up=axis(across.cross(facing))*side
        def local(dx,dy,depth):
            return centre+across*(dx-.19*dy)+up*dy+facing*(depth+.157*dy-.076*dx)
        sections=[(.129,-2.14),(.24,-1.41),(.322,-.37),(.376,1.31),(.48,2.638),
                  (.551,3.713),(.612,3.36),(.669,2.23),(.741,2.633),(.782,4.36),
                  (.843,5.729),(.912,5.86),(.979,4.741),(1.,2.129),(.976,-.786),
                  (.843,-3.417),(.638,-5.411),(.339,-7.163)]
        rings=[]
        b.mat(EAR)
        for i,(r,h) in enumerate(sections):
            row=[]
            for j in range(56):
                t=tau*j/56.
                c=cos(t);s=sin(t)
                dx=14.75*r*c*(.887+.28*s+.123*g(s,-.83,.24))+.493
                dy=28.771*r*s+1.714*c
                depth=h+(.53*s+1.117*c*c)*r
                depth+=3.113*g(dx,8.,3.)*g(dy,-6.8,5.7)-2.117*g(dx,2.,4.)*g(dy,.0,7.61)
                if i<12:
                    depth+=2.814*g(dy,-19.45,5.541)
                    depth-=1.641*g(dy,-19.25,4.453)*g(r,.67,.127)
                shade=.628+.372*ease(.24,.773,r)
                v=local(dx,dy,depth)
                row.append(b.stitch(v,(t*.131,r),shade,.096,1.-ease(.153,.5,r)))
            rings.append(row)
        b.connect(rings,True,side<0)
        b.face(*(rings[0] if side<0 else rings[0][::-1]))
        b.face(*(rings[-1][::-1] if side<0 else rings[-1]))
        for arc in [[(-7.,-9.,3.8),(-9.,-3.,3.75),(-8.,4.,4.18),(-5.71,7.,4.133),(1.,10.,4.75),(3.,13.,5.02)],
                    [(-7.,3.,3.5),(-8.,10.,3.86),(-6.,15.,3.9),(-3.,17.,3.12)],
                    [(6.,-9.,4.019),(7.,-4.,4.14),(7.,-1.,4.16),(6.,2.,3.12)]]:
            pts=curve([local(*p) for p in arc],4)
            b.sweep([(v*.001,.00184*(.37+.68*sin(pi*j/(len(pts)-1))**.45)) for j,v in enumerate(pts)],EAR,9)
        c=local(.446,-21.94,8.07)*.001
        b.orb(c,(.00205,.00237,.00213),PIN,14,9)
        b.torus(c+facing*.00066,facing,.002106,.00038,DULL,19,6)

TURN=spin(Z,-.044)@spin(Y,-.068)@spin(X,-.459)
ANCHOR=V((.309,4.32,.293))
def power(x,n=.878):
    return math.copysign(abs(x)**n,x)
def beanie(a,h,width,front,back,knee,waver=.0):
    c=cos(a);s=sin(a)
    rounded=ease(37.,113.,h)
    x=power(s,mix(.931,1.,rounded))
    z=power(c,mix(.878,1.,rounded))
    uneven=sin(3.*a-.341)*.813+sin(7.*a+1.941)*.557+sin(12.*a-.329)*.233
    rib=cos(48.*a+.187*sin(4.*a)+h*.0023)
    ridge=(rib-.19*cos(2.*48.*a+.374*sin(4.*a)+h*.0046))*knee
    fold=sin(5.*a+.711+waver)+.488*sin(8.*a-.177-1.11*waver)+.33*sin(13.*a+1.932+.318*waver)
    roll=uneven*.824+ridge+fold*(.447+1.117*rounded)
    if h>57.:
        roll-=rounded*(1.677+3.717*ease(67.,132.,h))*max(0.,cos(5.*a+1.7+.17*sin(a*8.)+.0091*h))**4
    x=x*(width+roll)+5.216*rounded
    z=z*((front if c>=.0 else back)+roll)+5.366*rounded
    y=h+(1.228+rounded*1.613)*uneven+1.896*sin(a+1.319)
    return ANCHOR+TURN@V((x,y,z))
def cap(b):
    b.mat(HAT)
    # From the inside hem over the fold, around the return and up the
    # five pleats gathered at the crown. Each course has a fixed length.
    rolled=[
        (27.,70.,91.,105.,.26),(13.,69.6,92.,104.,.41),(5.,70.3,92.4,104.,.55),
        (.22,72.42,94.9,105.5,.71),(-2.11,75.2,97.3,107.8,.89),
        (-3.15,78.4,101.,111.1,1.11),(-2.33,81.1,104.2,114.4,1.24),
        (.196,83.62,106.27,116.8,1.391),(3.72,84.73,107.2,117.16,1.412),
        (10.4,85.14,107.43,117.8,1.416),(19.,85.08,107.13,117.67,1.44),
        (26.,84.53,106.56,116.71,1.411),(35.,83.1,105.52,115.76,1.378),
        (38.83,82.04,104.47,114.3,1.362),(40.17,80.8,102.91,112.79,1.17),
        (40.56,79.7,101.27,111.22,1.07),(39.69,78.,99.45,109.36,1.043),
        (37.44,77.13,98.78,108.1,.877),(29.7,76.4,97.77,107.46,.75)]
    crown=[
        (18.,75.13,96.92,106.75,.4),(30.,76.17,97.4,107.,.899),
        (38.,75.32,97.07,106.38,1.),(42.,75.76,96.76,105.95,1.),
        (49.,75.93,96.14,104.25,1.1),(56.,75.62,95.3,101.93,1.14),
        (63.,75.19,93.25,99.65,1.211),(73.,74.33,90.01,96.,1.227),
        (83.,72.55,85.56,91.37,1.254),(93.,69.83,79.41,85.21,1.284),
        (103.,64.93,72.35,77.45,1.191),(111.,59.86,64.57,69.28,1.121),
        (118.,52.711,56.44,61.16,1.037),(123.,46.64,50.7,54.,1.023),
        (127.,41.,44.12,47.41,.907),(131.,33.117,37.63,39.913,.843),
        (134.,25.7,30.42,32.33,.719),(136.3,18.75,22.633,24.33,.614),
        (137.9,13.,16.,17.227,.483),(138.41,7.17,9.532,10.32,.293)]
    for ii,shape in enumerate([rolled,crown]):
        rings=[]
        v=0.
        for r,(h,w,front,back,k) in enumerate(shape):
            if r:
                prev=shape[r-1]
                v-=math.hypot(w-prev[1],h-prev[0])/41.6
            count=288
            row=[]
            for i in range(count+1):
                a=tau*(i/count-.5)
                p=beanie(a,h,w,front,back,k,h*.046)
                uv=(12.*i/count+.0038*sin(a*7.+h*.024),v+.026*sin(2.*a-h*.0123))
                ao=1.-.094*max(.0,-cos(48.*a))
                if ii:ao*=.731+.269*ease(39.,53.,h)
                dye=.464+.136*sin(7.*a-h*.061)+.117*cos(13.*a+h*.077)
                row.append(b.stitch(p,uv,ao,.37 if ii else .638,dye))
            rings.append(row)
        b.connect(rings,False)
        if ii:b.face(*rings[-1][:-1])
    return rolled


def pin(b):
    def surf(a):
        return beanie(a,20.47,85.04,107.21,117.57,0.,.9)
    theta=.814
    p=surf(theta)
    u=axis(surf(theta+.052)-surf(theta-.052))
    z=axis(u.cross(TURN@Y))
    y=axis(z.cross(u))
    # Small compensating bend in the brooch's back plate.
    def place(x,h,d=0.):
        return (p+u*(x-.077*h)+y*(h+.077*x)+z*(2.312+d-.00446*x*x-.003*h*h))*.001
    def line(items,mat,n=10):
        b.sweep([(place(*pos[:3]),pos[3]*.001,pos[4]*.001) for pos in items],mat,n,z)
    for h in [-1,1]:
        line([(h*2.15,h*1.7,-1.,.51,.7),(h*4.74,h*1.9,-1.7,.74,.75),
            (h*6.79,h*1.14,-3.,.5,.51)],DULL)
    # Repousse wings with four engraved flight feathers each.
    for sign in (-1,1):
        wing=[]
        for i in range(19):
            f=i/18.
            leading=-5.32+4.41*f+10.66*f*f
            trailing=1.871+3.517*f+4.13*f*f
            if sign<0.:
                leading+=3.479*f;trailing+=4.14*f
            h=(.13+12.113*math.sin(1.717*f))*sign
            chord=mix(leading,trailing,.57)
            height=1.712+1.116*f
            if sign<0.:height-=.812
            depth=.32+1.211*sin(pi*f)**.51
            span=max(.146,(trailing-leading)*.584)
            wing.append((chord,h,height,depth,span))
        line(wing,DULL,16)
        for j in range(4):
            path=[]
            for i,(cx,h,d,r,w) in enumerate(wing):
                f=i/18.
                chord=-.86+.44*j+.21*f
                off=math.sqrt(max(.0,1.-chord**2))
                width=(.131+(1.-f)*.468)*(.73+.59*off)
                path.append((cx+w*chord,h+sign*(1.297-.361*j)*f,d+off*r*.921,
                             width*.46,width))
            line(path,PIN,7)
    line([(-11.634,2.1,1.,1.014,.99),(-8.628,1.049,1.838,2.831,2.41),
        (-6.7,.172,2.364,2.972,3.54),(-4.123,-.43,2.38,3.184,3.54),
        (-1.6,-.83,2.229,2.611,3.212),(1.4,-1.137,2.176,2.131,2.784),
        (4.363,-1.366,2.09,1.637,2.03),(7.932,-1.417,1.836,1.157,1.294),
        (10.99,-1.294,1.4,.546,.744)],PIN,18)
    line([(-17.111,3.319,.87,.13,.067),(-15.27,3.318,1.12,.467,.484),
           (-14.284,3.06,1.34,.836,1.),(-12.316,2.431,1.58,1.19,1.371)],DULL,9)
    b.orb(place(-10.52,2.496,1.886),(.00311,.00287,.00271),PIN,20,13)
    b.orb(place(-11.736,3.162,4.217),(.000733,.000736,.000784),STUD,14,9)
    for side in (-1.,1.):
        line([(6.886,-1.241,1.517,1.176,1.42),(8.899,-1.6+.591*side,1.727,1.216,1.179),
              (12.147,-2.131+1.076*side,1.945,.84,1.317),(15.1,-2.51+1.71*side,1.71,.56,.817),
              (19.372,-3.417+3.081*side,1.193,.153,.127)],PIN)
    return p

def make():
    reset()
    b=Fabric("RibbedCap")
    cap(b)
    pin(b)
    earrings(b)
    parts=[b]
    finish("hairdress",parts,.043,38)

if __name__=="__main__":make()
