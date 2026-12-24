"""Trees grown in metres, with a second UV set for flutter and season.
Trunks retain arc-length UVs around each limb. The red channel is angular
compliance, green stores light access, blue stores the phase of a spray.
"""
import sys,math,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from forge import *
import numpy as np
rng=random.Random(989334)
un=rng.uniform
rf=rng.random
choose=rng.choice
colors.update(dict(bole='56473c',stick='3e3022',salix='db9130',climber='a64c27',rind='c2b9ae'))

def drift(dx=1.,dy=1.,dz=1.):
    return V((un(-dx,dx),un(-dy,dy),un(-dz,dz)))

def horizontal(angle):return X*cos(angle)+Z*sin(angle)
def cubic(a,b,c,d,t):return a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3
def curve(a,b,c,d,n):return [cubic(V(a),V(b),V(c),V(d),j/n) for j in range(n+1)]

def arc(points,t):
    v=clamp(t,0.,1.)*(len(points)-1)
    j=min(int(v),len(points)-2)
    return points[j].lerp(points[j+1],v-j)

def join(points,radii,steps=4,waver=0.):
    path=[];profile=[]
    pts=[V(p) for p in points]
    for i,(p,q) in enumerate(zip(pts,pts[1:])):
        last=pts[i-1] if i>0 else p
        next=pts[i+2] if i+2<len(pts) else q
        a=p+(q-last)/6
        b=q-(next-p)/6
        for j in range(steps):
            t=j/steps
            v=drift(waver,waver*.67,waver) if j else O
            path.append(cubic(p,a,b,q,t)+v)
            profile.append(mix(radii[i],radii[i+1],t))
    return path+[pts[-1]],profile+[radii[-1]]

class Botanical(Part):
    def __init__(self,name):
        super().__init__(name)
        self.uv=[]
        self.weather=[]
    def point(self,p,n,compliance,light,phase,s,t,flutter=0.,hue=.5):
        self.uv.append((s,1.-t))
        self.weather.append((flutter,1.-hue))
        return super().vert(p,n,compliance,light,phase)
    def create(self):
        obj=super().create()
        m=obj.data
        inds=np.empty(len(m.loops),dtype=np.int32)
        m.loops.foreach_get('vertex_index',inds)
        for label,seq in [('Unwrap',self.uv),('Season',self.weather)]:
            data=np.asarray(seq,dtype=np.float32)[inds].ravel()
            attr=m.uv_layers.new(name=label)
            attr.data.foreach_set('uv',data)
        m.update()
        return obj

    def limb(self,path,radius,n,paint='bole',flex=(0.,.03),phase=.0,luma=(.71,.931),twist=.164,rough=.121,caps=False):
        self.mat(paint)
        verts=[]
        u0=None;dist=0.
        p0=path[0];seed=un(-7,7)
        offset=rf()
        # Whole number of repeats around large diameter portions.
        wraps=max(1,round(tau*radius[0]/.787))
        for i,p in enumerate(path):
            t=i/(len(path)-1)
            dist+=(p-p0).length;p0=p
            d=axis(path[min(i+1,len(path)-1)]-path[max(0,i-1)])
            u,v=perps(d,u0);u0=u
            line=[]
            for j in range(n+1):
                a=tau*j/n+t*twist
                normal=axis(u*cos(a)+v*sin(a))
                ridges=.56*sin(5*a+seed+t*.6)+.33*sin(8*a-seed+t)+.113*cos(19*a+.24*i)
                g=radius[i]*(1.+ridges*rough)
                at=p+normal*g
                light=mix(*luma,t)*(.944+.056*ridges)
                line.append(self.point(at,normal,mix(*flex,t),light,phase,wraps*j/n+offset,-dist*.94+offset,.0,rf() if j==0 else .5))
            verts.append(line)
        self.connect(verts,False)
        if caps:
            self.face(*verts[0][:-1][::-1])
            self.face(*verts[-1][:-1])
        return path

    def twig(self,path,r,n=5,paint='stick',flex=(.01,.31),phase=0.,tip=.09):
        rad=[r*mix(1.,tip,j/(len(path)-1))**.81 for j in range(len(path))]
        return self.limb(path,rad,n,paint,flex,phase,twist=.13,rough=.086)


    def blade(self,at,direction,side,length,width,pattern,material,flex,light,phase,hue=.5,smooth=False):
        self.mat(material)
        d=axis(direction)
        u=axis(side-d*V(side).dot(d))
        v=axis(d.cross(u))
        # Tightly fit the transparent region, especially the narrow willow.
        du=[.459,.339,.368,.143][pattern]
        cell_x=.5*(pattern%2)+.252
        cell_y=.5*(pattern//2)
        wobble=un(-.16,.16)*length
        bow=un(.052,.185)*length
        points=[0.,.39,.746,1.] if smooth else [0.,.496,1.]
        cols=[-1.,0.,1.] if smooth else [-1.,1.]
        rings=[]
        twist=un(-.674,.674)
        for t in points:
            line=[]
            c=at+d*(t*length)+u*(t*t*wobble)+v*(sin(pi*t)*bow)
            local=u*cos(twist*t)+v*sin(twist*t)
            rib=axis(d.cross(local))
            for s in cols:
                normal=axis(rib-u*(s*.214)-d*(cos(t*pi)*.391))
                pos=c+local*(s*width)+rib*(.15*(1.-abs(s))*width)
                line.append(self.point(pos,normal,flex,light*(.733+.259*t),phase,cell_x+.5*du*s,cell_y+.485-.483*t,t,hue))
            rings.append(line)
        self.connect(rings,False,True)

def roots(b,radius=.395,count=9):
    for i in range(count):
        u=horizontal((i+un(-.23,.26))*tau/count);v=axis(u.cross(Y))
        length=un(.86,1.724)*radius*2.83
        a=radius*un(.17,.341)
        path,rad=join([u*(radius*.326)+Y*radius*1.52,u*radius*.82+Y*radius*.72,
                       u*length*.397+Y*radius*.31+v*un(-.09,.09),
                       u*length*.617+Y*.018+v*un(-.186,.153),
                       u*length-Y*.133+v*un(-.27,.276)],
                        [1.32*a,1.217*a,.855*a,.343*a,.196*a],3,.0186)
        b.limb(path,rad,9,flex=(0.,0.),twist=.726,rough=.193,luma=(.737,.482))

def willow_spray(b,origin,d,length,phase,flex,season,thick=False):
    a=origin
    f=axis(d+drift(.176,.191,.176))
    pitch=horizontal(un(0,tau))
    p=a+f*min(.227,length*.161)
    q=p-Y*length*.532+pitch*length*.06
    end=a+f*min(.363,length*.118)-Y*length+pitch*length*.128+drift(.079,.074,.079)
    stem=curve(a,p,q,end,max(5,int(length/.171)))
    for i in range(1,len(stem)-1):stem[i]+=drift(.019,.007,.018)
    b.twig(stem,un(.005,.0091),4,flex=(flex,min(.982,flex+.7)),phase=phase,tip=.23)
    count=int(length*un(15.,21.))
    angle=un(0,tau)
    base_ao=un(.573,.964)
    for k in range(count):
        t=(k+rf())/count
        if rf()<(0.081 if thick else .224):continue
        pos=arc(stem,t)
        angle+=2.382+un(-.086,.096)
        stalk=horizontal(angle)
        d=axis(stalk*un(.491,.98)-Y*un(.51,1.328)+pitch*.19)
        width=axis(stalk.cross(Y)+drift(.451,.161,.471))
        l=un(.121,.24)*(.877+.218*sin(t*pi))
        b.blade(pos,d,width,l,l*un(.112,.177),3,'salix',mix(flex,min(.982,flex+.7),t),base_ao,phase,clamp(season+un(-.21,.17),0.,1.))

def willow_branch(b,base,end,tangent,width,count=4,cascade=1.5,focus=False):
    d0=axis(tangent)
    delta=end-base
    # The branch rises from a fork and crooks as it takes the weight of the spray.
    path=curve(base,base+d0*delta.length*.469,end-delta*.331+Y*.61,end,10)
    path=[v+(drift(.067,.071,.071)*sin(pi*i/10)) for i,v in enumerate(path)]
    b.twig(path,width,9 if width>.058 else 6,'bole',(.026,.191),.01,.102)
    for k in range(count):
        t=.247+.741*(k+rf())/count
        p=arc(path,t)
        d=axis((end-p)*.498+drift(.91,.423,.872)+Y*.233)
        tip=p+d*un(.456,1.362)-Y*un(.031,.357)
        q=curve(p,p+d*.347,tip+Y*un(.247,.488),tip,6)
        phase=rf()
        b.twig(q,width*un(.22,.476),5,'stick',(.026+.165*t,.281),phase,.119)
        m=rng.randint(3,5) if focus else rng.randint(2,4)
        for i in range(m):
            h=.267+.73*(i+rf())/m
            a=arc(q,h)
            fall=min(max(.19,a.y-(2.038 if a.z< -1.99 and abs(a.x)<2.78 else .46)),cascade*un(.46,1.56))
            if a.x< -2.91 and a.z> -1.15:continue
            willow_spray(b,a,d,fall,phase,.13+.14*h,un(.243,.96),focus)


def willow():
    b=Botanical("Osier")
    p,r=join([(0,-.31,0),(.011,.142,.006),(-.048,.617,-.115),(.053,1.116,-.249),
              (.167,1.526,-.514),(.229,2.067,-.774),(.415,2.734,-.872),
              (.64,3.376,-.751),(.954,4.236,-.593),(1.041,5.267,-.443),
              (.767,6.182,-.628),(1.133,7.37,-.302),(1.483,8.118,-.434)],
              [.497,.391,.334,.328,.307,.294,.237,.21,.172,.143,.115,.071,.021],4,.021)
    b.limb(p,r,23,flex=(0.,.079),twist=1.173,rough=.172,luma=(.713,.974))
    roots(b,.413,12)
    limb,rad=join([(.071,1.557,-.331),(.181,2.246,-.784),(-.028,2.767,-1.288),
                   (-.191,3.239,-1.99),(.103,3.773,-2.671),(.12,4.345,-3.228),
                   (-.329,4.729,-4.002),(-.554,4.832,-4.931),(-.878,4.511,-5.911)],
                   [.225,.213,.186,.166,.133,.097,.077,.046,.023],3,.032)
    b.limb(limb,rad,13,flex=(0.,.086),twist=.744,rough=.152)
    for i in range(10):
        t=.247+.749*(i+rf())/10
        a=arc(limb,t)
        sign=1 if i%2 else -1
        u=axis(X*un(.461,.931)*sign+Y*un(.174,.977)-Z*un(.613,1.263))
        end=a+u*un(1.09,2.226)
        willow_branch(b,a,end,u+Y*.197,un(.034,.079),rng.randint(3,5),un(1.27,2.28),True)
    # Secondary leader and two snapped stumps.
    for j in range(18):
        t=.307+.684*(j+rf())/18
        a=arc(p,t)
        d=horizontal(j*2.399+un(-.29,.29))
        d.y=un(.11,.524)
        extent=un(2.316,4.414)*(1.-max(.0,t-.65)*1.59)
        h=un(1.381,2.517)*(1.-t*.537)
        end=a+d*extent+Y*h
        end.x=max(-2.817,end.x)
        point=a+d*extent*.37+Y*h*.72
        path,rad=join([a,(a+point)*.5+drift(.183,.189,.186),point,(point+end)*.5+Y*.29,end],
                    [.149*(1.332-t),.109*(1.473-t),.077,.041,.016],3,.031)
        b.limb(path,rad,8,flex=(t*.051,.133),twist=.416,rough=.127)
        for k in range(3):
            s=.341+.645*(k+rf())/3.
            base=arc(path,s)
            r=axis(d+drift(.831,.33,.911))
            branch_end=base+r*un(.856,1.677)+Y*un(.147,.687)
            willow_branch(b,base,branch_end,r+Y*.417,un(.03,.057),rng.randint(2,4),un(1.202,2.571))
    for j in range(3):
        q=arc(p,.212+.133*j)
        d=horizontal(2.216*j+2.662)*.529+Y*.543
        b.limb([q,q+d*.43,q+d],[.141,.089,.057],9,caps=True)
    return b

def creeper(j):
    b=Botanical("Climber"+str(j))
    for k in range(4):
        phase=rf()
        a=X*un(-.31,.31)
        length=un(.749,1.971)
        along=X*un(-.299,.299)
        n=round(length*13)
        p=[a]
        for i in range(1,n):
            t=i/(n-1)
            p.append(a+along*t-Y*t*length+Z*(.06+.041*sin(t*9.628+phase*tau))+drift(.019,.024,.021)+X*(sin(t*16.1+phase*tau)*.091))
        b.twig(p,un(.008,.015),6,'stick',(.006,.078),phase,.119)
        for i in range(n*2):
            t=rf()
            if rf()<.212:continue
            base=arc(p,t)
            side=-1. if i%2==0 else 1.
            out=axis(X*un(.18,1.)*side-Y*un(.256,.971)+Z*un(.113,.617))
            l=un(.072,.153)
            pattern=choose([0,1,1,2])
            b.blade(base,out,X+.21*Z,l,l*.427,pattern,'climber',.006+.074*t,un(.64,.99),phase,rf(),True)
    return b

if __name__=="__main__":
    reset()
    export('woodland',[willow(),creeper(0),creeper(1),creeper(2)])
