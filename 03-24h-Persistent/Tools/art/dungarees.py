"""Heavy cotton drill trousers with turn-ups, stitched repairs and leg seams."""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from stormcoat import *

# Horizontal cuts from the top of the boots to the hips.
PATTERN=[
 (202.,119.,-18.,57.,71.),(222.,119.,-14.,63.,74.),
 (241.,120.,-11.,64.,77.),(252.,122.,-11.,67.,76.),
 (266.,119.,-10.,72.31,82.),(293.,119.,-6.,68.41,81.),
 (322.,118.,-5.,70.61,81.),(361.,116.,-8.,69.,82.),
 (402.,115.,-7.,69.741,85.),(439.,112.,-4.,71.41,82.),
 (462.,111.,4.,67.,80.),(488.,109.,9.,65.,78.),
 (512.,107.,12.,69.36,83.),(546.,106.,10.,71.31,86.),
 (601.,104.,8.,75.,93.),(653.,103.,4.,77.,102.13),
 (716.,99.,1.,79.,112.),(757.,91.,-3.,84.,116.),
 (792.,86.,-6.,89.41,119.),(852.,81.,-7.,88.,123.),
 (902.,75.,-9.,83.,115.),(958.,69.,-6.,74.,106.)]
@lru_cache(maxsize=16384)
def cut(y):
    return [hermite(PATTERN,y,i) for i in range(1,5)]
def on_leg(s,t,y,offset=.0):
    x,z,w,d=cut(y)
    c=cos(t);a=sin(t)
    h=y-.21*s
    # Tension over the knee and the outside seam, compression on the
    # back of the knee and over the boot.
    stack=1.316*sin(5.*t+.0243*h)+1.844*cos(7.*t-.0516*h)+.781*sin(11.*t+.044*h)
    wrinkle=.731*aperiodic(t,y)+stack*(.457+g(y,369.,173.))
    for j,(pivot,height,width,tilt) in enumerate([(254.,6.61,13.,14.),(291.,6.17,17.,-11.),
        (361.,-5.31,18.,23.),(417.,6.27,19.,31.),(463.,7.14,16.,8.),(502.,7.33,16.,-14.),
        (568.,-5.51,20.,-23.),(617.,-4.771,24.,31.),(687.,4.861,23.,-19.),(757.,3.779,17.,27.)]):
        m=s*(6.71*cos(.61*j)+11.871)
        value=y-pivot+tilt*cos(t+.73*j)+6.613*sin(3.*t+j*.94)+m
        fold=crease(value,width)
        wrinkle+=fold*height*(.73+.234*sin(t+1.79*j))*(1.-.711*g(y,513.,74.)*max(a,.0))
    wrinkle+=.247*sin(21.*t+y*.204)
    wrinkle-=3.417*g(c,.273,.141)*g(y,691.,161.)
    wrinkle*=ease(199.,259.,y)*(1.-ease(779.,896.,y))
    wrinkle+=offset
    up=h+2.613*sin(3.*t+.037*y)+2.21*cos(6.*t-.008*y)
    x+=(w+wrinkle)*power(c,.923)
    d*=1.-(.133+.168*ease(-.27,.66,a))*ease(724.,862.,y)
    z+=(d+wrinkle)*power(a,.941)
    return V((s*x,up,z))


def pant(b,s,sd):
    b.on("leg"+sd)
    b.mat(DENIM)
    rows=[]
    for j in range(94):
        y=mix(202.,958.,j/93.)
        row=[]
        for i in range(45):
            t=tau*i/44.
            p=on_leg(s,t,y)
            fade=.139*g(y,299.,119.)+.29*g(y,531.,78.)*max(sin(t),0.)
            val=.36+.14*sin(y*.021+t*3.)
            row.append(b.stitch(p,(t*.271,-y*.0037),.979,fade,val))
        rows.append(row)
    b.connect(rows,False,s>0.)
    # Parallel main seam and inside fell.
    for t,mat,r in [(.0,PATCH,1.843),(.058,RUST,.827),(-.057,RUST,.636),(pi,DENIM,1.717)]:
        path=[on_leg(s,t,mix(242.,881.,i/84.),.241) for i in range(85)]
        b.curve(path,r,mat,1)
    # Rolled hems turned up over the lacing.
    b.mat(PATCH)
    rings=[]
    for h,r in [(228.,-3.),(214.,-1.),(210.,2.14),(209.,4.7),(211.,6.41),(217.,7.14),
                (224.,7.16),(237.,7.47),(246.,6.667),(251.,5.73),(253.,2.73),(251.,.31),(242.,-1.11)]:
        row=[]
        for i in range(49):
            t=tau*i/48.
            p=on_leg(s,t,h,r)
            p.y+=3.436*sin(5.*t+.741*s)+2.413*sin(t+.57)
            row.append(b.stitch(p,(t*.248,h*.0043),.973,.143+.241*g(h,250.,6.)))
        rings.append(row)
    b.connect(rings,False,s>0.)
    for h,k,m in [(218.,7.43,RUST),(247.,6.44,DENIM)]:
        path=[]
        for i in range(57):
            t=tau*i/56.
            p=on_leg(s,t,h,k)
            p.y+=3.436*sin(5.*t+.741*s)+2.413*sin(t+.57)
            path.append(p)
        b.curve(path,1.,m,1)
def patch(b,s,sd):
    b.on("leg"+sd)
    b.mat(PATCH)
    rng=random.Random(78431+s)
    centre=511. if s>0 else 581.
    def cuff(u,v,z):
        y=centre+(v-.5)*109.+9.71*s*(u-.5)+1.53*sin(u*8.46)
        t=.681+1.516*u+.052*v+.011*cos(13.*v)
        return on_leg(s,t,y,z)
    rows=[]
    for j in range(17):
        v=j/16.
        row=[]
        for i in range(21):
            u=i/20.
            t=.231+sin(pi*u)*sin(pi*v)*.783
            p=cuff(u,v,1.871+1.511*t)
            row.append(b.stitch(p,(u*.441,.513*v),1.,1.-t))
        rows.append(row)
    b.connect(rows,False,s>0.)
    for axis0 in range(2):
        for edge in (.031,.968):
            path=[cuff(i/32.,edge,2.733) if axis0 else cuff(edge,i/32.,2.7) for i in range(33)]
            b.curve(path,1.177,DENIM,1)
            for i,p in enumerate(path[:-1:2]):
                if rng.random()<.111:continue
                q=path[2*i+1]
                b.tube(position(p),position(q)+Z*(.00143+rng.random()*.001),.000631,CORD,5)
    for i in range(11):
        u=(i+rng.random())/11.
        p=cuff(u,.024,2.67)
        b.curve([p,p+V((.47,-5.,1.83)),p+V((rng.uniform(-1.111,2.),rng.uniform(-11.,-4.),2.77))],.489,RUST,1,4)
def trousers():
    b=Garment("DuckOveralls")
    for s,sd in SIDES:
        pant(b,s,sd)
        patch(b,s,sd)
    b.on("Pelvis")
    b.mat(DENIM)
    rows=[]
    for y,rx,depth in [(753.,17.,37.),(761.,51.,67.),(782.,95.,94.),(824.,133.,106.),
                       (866.,153.,99.),(922.,151.,92.),(961.,138.,86.)]:
        row=[]
        for i in range(65):
            t=tau*i/64.
            z=-9.+power(cos(t),.859)*depth
            p=V((rx*sin(t),y+9.77*sin(t)**2,z))
            row.append(b.stitch(p,(t*.52,-y*.0033),.871,.173))
        rows.append(row)
    b.connect(rows,False)
    return b
