"""Spatial guides for Nadya's hair. All curves in head space, in mm."""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from hairdress import Fabric,LOCKS,WISP,TURN,ANCHOR
INSIDE=TURN.transposed()
from visage import *
from fauna import spline,curve

class Groom(Fabric):
    def __init__(self,name="NapeHair",seed=12847):
        super().__init__(name)
        self.rng=random.Random(seed)
    def stitch(self,pos,*args,**kwargs):
        if self.name=="NapeHair":
            # Hair is compressed under the wool and swept behind the ears.
            p=INSIDE@(V(pos)-ANCHOR)
            h=p.y
            if h>-14.:
                a=ease(-9.,2.2,h)
                w=79.17-4.9*ease(.0,36.,h)-7.*ease(41.,81.,h)
                zmax=(102.419 if p.z>.0 else 109.)-6.64*ease(-3.,29.,h)-10.71*ease(36.,77.,h)
                rho=math.hypot(p.x/w,p.z/zmax)*(1.+.161*ease(58.,94.,h))
                if rho>.972:
                    frac=(rho-.972)*a*.952/rho
                    p.x*=1.-frac
                    p.z*=1.-frac
                    pos=ANCHOR+TURN@p
            x,y,z=pos
            if abs(x)>54. and z<27. and y<5.:
                local=math.hypot((y+22.31)/21.713,(z-1.621-.137*y)/15.746)
                if local<1.46:
                    ear=(1.-ease(.465,1.37,local))*ease(-.4,-12.,y)
                    x=math.copysign(mix(abs(x),min(abs(x),60.31),ear),x)
                    pos=V((x,y,z))
        return super().stitch(pos,*args,**kwargs)
    def lock(self,pts,up=Y,depth=.68,filaments=6,twist=.0,light=.54,taper=1.,
             steps=4,sides=10,loose=2.411,core=True):
        # Rotation-minimising frames. The UV origin is at the root of
        # each clump, never locked to the head transform in the shader.
        rng=self.rng
        n=steps*(len(pts)-1)
        guides=[spline(pts,j/n) for j in range(n+1)]
        last=V(up)
        dist=.0
        frames=[]
        base=rng.uniform(-5.,5.)
        ripple=rng.uniform(-pi,pi)
        phase=rng.random()*tau
        rx=max(p[3] for p in pts)
        for i,k in enumerate(guides):
            tang=axis((guides[min(n,i+1)]-guides[max(0,i-1)]).xyz)
            u,v=perps(tang,last)
            last=u
            rot=spin(tang,(i/n)*twist)
            p=k.xyz
            if i:dist+=(p-guides[i-1].xyz).length
            frames.append((p,rot@u,rot@v,max(.087,k.w),dist))
        if core:
            self.mat(LOCKS)
            rings=[]
            for j,(p,u,v,width,d) in enumerate(frames):
                f=j/n
                row=[]
                for l in range(sides+1):
                    a=tau*l/sides
                    wave=mix(.935,1.127,.5+.28*sin(a*3.+ripple+d*.039)+.213*cos(5.*a+.014*d))
                    normal=axis(u*cos(a)+v*(sin(a)/depth))
                    offset=(u*cos(a)+v*(sin(a)*depth))*width*wave
                    pos=p+offset
                    uv=(base+rx*.215*l/sides,d*.00461+.11*sin(phase))
                    val=light+.086*sin(a*4.+.443)+.13*sin(a*3.+ripple)
                    shade=.611+.369*ease(.0,.13,f)
                    row.append(self.stitch(pos,uv,shade,f*taper,val,normal))
                rings.append(row)
            self.connect(rings,False)
            self.face(*reversed(rings[0][:-1]))
            self.face(*rings[-1][:-1])
        self.mat(WISP)
        for i in range(filaments):
            # Flyaway hairs and narrow locks interleaved with the combed
            # strands. Round cross sections avoid camera-facing ribbons.
            many=i<filaments*.39
            angle=tau*(i+rng.random())/filaments
            spin1=rng.uniform(-.661,.666)
            phase=rng.random()*tau
            colour=rng.uniform(.193,.876)
            start=rng.uniform(.852,1.023)
            size=rng.uniform(.113,.492) if many else rng.uniform(.049,.169)
            scatter=loose*rng.uniform(.13,1.71 if not many else .932)
            end=rng.uniform(-.27,.61)
            root=rng.uniform(.13,.96)
            sections=4 if many else 3
            rings=[]
            for j,(p,u,v,width,d) in enumerate(frames):
                f=j/n
                a=angle+f*spin1+.19*sin(phase+d*.041)
                y=sin(pi*f)
                offset=start*width
                radial=u*math.cos(a)+v*(math.sin(a)*depth)
                pos=p+radial*(offset+scatter*(.71*y+.52*sin(d*.073+phase)+f*end))
                pos+=v*scatter*(.24*cos(phase+d*.106)+.31*f)
                thick=size*max(.093,(1.-f**(2.07*root+.13))**.45)*(.89+.214*y)
                row=[]
                rnd=.431+.29*sin(phase+f)
                for k in range(sections):
                    path=tau*k/sections
                    norm=u*math.cos(path)+v*math.sin(path)
                    val=(norm*.516+radial).normalized()
                    row.append(self.stitch(pos+norm*thick,(base+rnd,d*.01),.936,f,colour,val))
                rings.append(row)
            self.connect(rings)


# Nape, bulk under the cap, hairline at both temples.
# y, width, centre z, front/back depth, frontal angle, lateral bias
HAIR=[
    (-106.,8.,-54.,13.,1.227,28.46),(-101.,25.,-52.,24.,1.314,22.17),
    (-93.,39.66,-46.7,36.56,1.89,16.3),(-82.,52.71,-34.,56.,2.129,8.64),
    (-72.,58.,-26.,67.12,2.073,5.17),(-62.,62.7,-17.29,78.917,1.822,2.1),
    (-48.,65.35,-12.68,86.471,1.781,.8),(-34.,69.7,-11.052,89.41,1.893,.02),
    (-24.,70.72,-9.6,92.58,1.889,.0),(-13.,71.42,-8.71,94.53,1.908,.0),
    (-8.,71.87,-7.91,95.74,2.047,.0),(.0,72.12,-6.27,96.38,2.232,.0),
    (12.,72.87,-5.64,97.776,2.33,.0),(23.,73.47,-4.232,95.843,2.45,.0),
    (32.,74.33,-5.414,95.37,2.601,.0),(42.,74.12,-6.769,94.126,2.735,.0),
    (51.,73.614,-7.796,93.417,2.98,.0),(57.,73.38,-8.313,93.86,pi,.0),
    (61.,73.24,-9.417,90.88,pi,.0),(76.,70.,-11.074,81.817,pi,.0)]
def cap_surface(y,f):
    w,c,d,limit,offset=[hermite(HAIR,y,i) for i in range(1,6)]
    t=f*limit
    w-=2.781*g(abs(t),1.661,.21)*g(y,-14.4,22.07)
    theta=t+.014*sin(.067*y+f*10.)
    z=c-d*cos(theta)
    x=w*math.copysign(abs(sin(theta))**.916,math.sin(theta))+offset
    return V((x,y,z))
def foundation(b):
    b.mat(LOCKS)
    rings=[]
    for j in range(50):
        row=[]
        y=mix(-106.,76.,j/49.)
        for k in range(97):
            f=k/48.-1.
            p=cap_surface(y,f)
            curved=.874+.081*sin(f*19.+.113*y)
            uv=(7.51*f,-y*.005317)
            ao=(.931-.21*ease(.764,1.,abs(f)))*curved
            row.append(b.stitch(p,uv,ao,.37,.349+.119*cos(19.*f)))
        rings.append(row)
    b.connect(rings,False,True)
    # Parted clumps fan down the occiput into the first turn of the braid.
    rng=b.rng
    for i in range(15):
        f=mix(-.83,.819,(i+rng.random())/15.)
        roots=[]
        for y,fold,r in [(26.,1.,11.),(-6.,1.,14.),(-32.,1.,15.4),(-55.,.98,14.22),
                          (-76.,.919,15.5),(-92.,.844,13.43),(-99.,.717,8.64)]:
            p=cap_surface(y,f*fold)
            if y<-54.:p.x+=4.*sin(f*3.13+y*.066)
            q=p+axis((f*1.41,.0,-1.+abs(f)))*rng.uniform(-1.3,1.93)
            roots.append((*q,r*rng.uniform(.811,1.217)))
        roots.append((39.+12.*f,-101.+11.*f,-63.+13.*f,1.7))
        b.lock(roots,axis((1.-abs(f),.0,1.47*f)),.564,4,-.431,.439,steps=3,sides=8)
def reflect(pts,sign):
    return [(x*sign,y,z,r) for x,y,z,r in pts]
def temples(b):
    for side in (-1,1):
        # Tucked behind the helix.
        b.lock(reflect([(37.,52.,64.,8.),(51.,37.,56.,16.),(65.,19.,42.,16.8),
            (73.,6.,21.,17.3),(76.,-.4,2.,14.6),(74.2,-4.,-16.,14.),
            (65.,-25.,-37.,13.4),(58.,-49.,-49.,11.),(47.,-73.,-42.,3.)],side),
            Y,.631,11,.27*side,.415,steps=3,loose=4.4)
        b.lock(reflect([(57.,31.,45.,12.),(62.,18.,39.,13.),(67.,1.,32.,12.66),
            (68.5,-11.,22.,11.18),(67.,-24.,14.,7.11),(62.,-37.,12.,.81)],side),
            Z,.691,9,-.173,.448,steps=4,loose=4.)
        b.lock(reflect([(61.,16.,31.,9.),(70.,4.,14.,14.),(73.66,-4.,-1.,9.85),
            (74.7,-12.,-22.,11.9),(73.13,-28.,-40.,9.4),(63.4,-59.,-44.3,8.97),
            (45.,-81.,-36.,4.)],side),Y,.884,8,.743,.572,steps=3,loose=4.)
        b.lock(reflect([(55.,18.,-38.,12.),(70.,-14.,-36.,13.),(66.,-37.,-31.,14.33),
            (61.,-55.,-27.,13.13),(50.,-69.,-23.,9.8),(32.,-82.,-27.,3.)],side),
            Z,.764,8,.411*side,.473,steps=4,loose=3.967)
        b.lock(reflect([(59.,31.,53.,9.),(61.,21.,52.,6.),(64.4,7.,45.,7.8),
            (71.,-6.,36.,5.72),(70.,-16.,26.,3.881),(66.,-26.,21.,2.),(60.6,-40.,23.,.167)],side),
            Z,.584,7,.872,.5,loose=3.6)
        b.lock(reflect([(65.,17.,38.,2.8),(69.,-3.,31.,2.17),(74.,-21.,29.,1.98),
            (75.,-33.,32.,1.42),(70.,-52.,25.,1.07),(69.,-63.,18.,.161)],side),Z,.688,6,.193,.559,
            steps=5,sides=6,loose=6.9)
        b.lock(reflect([(67.,5.,39.,1.781),(82.,-9.,21.,1.33),(90.,-22.,11.,1.164),
            (92.,-41.,.0,.647),(89.,-56.,-5.,.527),(80.,-67.,.0,.19)],side),
            Z,.57,5,.301,.591,steps=4,loose=5.1,core=False)
        b.lock(reflect([(69.,-16.,-21.,1.8),(80.,-38.,-19.,1.233),(86.,-56.,-17.,.97),
            (84.,-87.,-9.,.73),(70.,-92.,-31.,.4)],side),X,.71,5,-.51,.59,
            steps=5,loose=7.6,core=False)


def fringe(b):
    # Larger parting above her right eyebrow.
    b.lock([(21.,58.,72.,11.),(3.,56.,82.,11.),(-16.,48.731,82.431,12.41),
        (-39.,38.,75.,14.47),(-53.,25.,64.13,13.71),(-61.,11.,50.2,12.3),
        (-71.,-2.,35.,12.11),(-76.,-7.,11.,9.2),(-74.,-6.,-5.,3.)],Y,.566,14,-.121,.411,steps=4)
    b.lock([(13.,55.,81.,4.),(-8.,46.5,85.,6.57),(-20.,41.,85.,6.031),
        (-39.,35.,79.,7.6),(-58.,20.,60.,9.5),(-65.,8.,52.,6.),(-74.,-.3,44.,3.),
        (-89.,-9.,37.,.32)],Y,.629,11,-.721,.569,steps=4,loose=4.753)
    b.lock([(-22.,43.,81.,6.),(-34.,35.,79.,7.131),(-49.,25.,68.,7.49),
        (-57.,11.,58.,6.6),(-64.,-.36,48.62,4.14),(-68.1,-19.,40.,1.63),
        (-75.,-24.,29.,.186)],Y,.617,7,.38,.536,steps=4,loose=3.12)
    # Thin curls breaking away across the forehead.
    b.lock([(7.,54.,82.,1.7),(-8.,41.,87.7,1.314),(-19.,36.5,88.6,1.491),
        (-31.,23.,83.,1.16),(-40.,16.,78.,1.013),(-54.,4.,67.,.873),
        (-61.,-13.,62.,.147)],Y,.533,5,.314,.54,steps=5,loose=3.127)
    b.lock([(22.,55.,79.,1.6),(10.,44.,87.,1.44),(-2.,39.,89.,1.134),
        (-15.,28.,87.,1.477),(-24.,23.,85.2,1.194),(-34.,9.,81.,.744),
        (-48.,1.,73.,.414),(-55.,-6.,71.,.08)],Y,.719,4,-.418,.569,steps=5,loose=3.86,core=False)
    b.lock([(-36.,35.,77.,3.98),(-44.,26.,75.,2.16),(-53.,10.,66.,1.66),
        (-56.,-9.,62.,1.8),(-64.,-27.,48.,1.43),(-70.,-44.,47.,.877),
        (-69.,-58.,42.,.097)],X,.87,6,.487,.633,steps=5,loose=4.17)
    b.lock([(-51.,23.,63.,1.51),(-70.,9.,48.,1.1),(-80.,-5.,45.,1.34),
        (-97.,-6.,42.,.681),(-111.,-13.,49.,.414),(-116.,-22.,53.,.041)],Y,.471,4,.6,.51,steps=5,loose=6.,core=False)
    b.lock([(17.,59.,72.,12.),(25.,52.,79.,11.4),(39.,42.6,75.2,13.43),
        (52.,29.,64.,13.),(64.,16.,48.,11.8),(71.,5.,34.,12.7),
        (79.,-.633,16.,8.),(77.,-1.,-5.,3.81)],Y,.687,12,.521,.491,steps=4,loose=3.69)
    b.lock([(23.,61.,74.,6.47),(30.,49.,80.,6.12),(38.,34.,78.,6.6),
        (46.,25.,73.,5.11),(57.,16.,62.,5.4),(65.,5.,53.,4.11),
        (74.,-4.,31.,3.),(89.,-6.,11.,.11)],Y,.527,9,.311,.581,steps=4,loose=3.42)
    b.lock([(18.,56.,81.,2.3),(25.,42.,84.,1.92),(29.,31.,83.,1.73),
        (40.,21.,77.,1.1),(50.,15.,71.,.718),(56.,.0,66.,.26)],X,.58,4,.311,.47,steps=5,loose=3.1)
    b.lock([(41.,36.,77.,4.),(47.,26.,74.,3.12),(51.,17.,69.,3.28),
        (58.,6.,58.,2.11),(60.,-11.,54.,1.64),(64.3,-32.,42.,1.14),
        (62.,-49.,41.,.93),(61.,-61.,38.,.678),(64.,-76.,35.,.133)],X,.611,8,-.321,.537,steps=4,loose=4.934)
    b.lock([(64.,5.,51.,1.8),(76.,-7.,37.,1.6),(83.,-21.,29.,1.4),
        (79.,-47.,24.,.8),(83.,-65.,19.,.5),(87.,-77.,18.,.097)],Z,.67,4,.47,.619,
        steps=5,loose=9.7,core=False)

def make():
    reset()
    b=Groom()
    foundation(b)
    temples(b)
    fringe(b)
    from finish import finish
    finish("tresses",[b],.026,32)
if __name__=="__main__":make()
