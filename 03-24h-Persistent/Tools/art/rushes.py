"""Dry Phragmites, cattail and bent sedge. All silhouettes are real geometry.
Red vertex channel is the wind compliance, green is light access and blue
is constant per shoot. The second UV layer stores flutter and leaf age.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from woodland import *
from patterns import library
colors.update(dict(blade='996336',panicle='c59760',pole='9b6535',bullrush='633821'))
def leaf(b,o,d,normal,rise,l,w,weight,phase,season,k='blade',fold=True,n=7):
    # A thin open ribbon around a drooping cubic spine. Twist the midrib
    # independently of the direction in which the growing shoot leans.
    a=o
    j=horizontal(tau*rf())
    c=a+(normal*rise+d*un(.436,.619))*l*.717
    q=a+(d*un(.519,.891)+normal*(rise-.261))*l+drift(.096,.042,.093)*l
    end=a+d*l*un(.438,.914)+normal*(rise-un(.461,1.281))*l+drift(.118,.067,.117)*l
    if rise>1.:
        c=a+(d*un(.136,.314)+normal*.391)*l
        q=a+(d*un(.357,.471)+normal*.811)*l
        end=a+(d*un(.311,.537)+normal*un(.962,1.143))*l
    path=curve(a,c,q,end,n)
    stages=[]
    angle=un(-.372,.561)
    start=un(-.19,.347)
    b.mat(k)
    for i,where in enumerate(path):
        span=i/n
        tangent=axis(path[min(n,i+1)]-path[max(0,i-1)])
        transverse=axis(d.cross(normal))
        side=spin(tangent,angle*span+start)@transverse
        out=axis(tangent.cross(side))
        g=(.51+.91*span)*(1.-span)**.638*w+.0003
        row=[]
        for t in ([-1,0,1] if fold else [-1,1]):
            point=where+side*g*t+out*g*.372*(1.-abs(t))
            norm=axis(out*.813+side*.348*t+Y*.326)
            flex=mix(weight,min(.996,weight+.416),span**1.352)
            access=.733+.177*span+.09*abs(t)
            row.append(b.point(point,norm,flex,access,phase,t*.5+.5,span,span*.811,season))
        stages.append(row)
    b.connect(stages,False,True)

def plume(b,o,tangent,d,phase,angle):
    length=un(.243,.418)
    curve_up=axis(tangent+Y*.36)
    p=o+curve_up*length*.4
    q=p+curve_up*length*.29+d*length*.34
    end=q+curve_up*length*un(-.32,.16)+d*length*.355
    center=curve(o,p,q,end,9)
    b.twig(center,.0037,4,'panicle',(.815,.971),phase,.35)
    for j in range(18):
        theta=angle+j*2.39
        f=(j+rf())/18.
        direction=axis(arc(center,min(1.,f+.11))-arc(center,max(.0,f-.07)))
        step=arc(center,f)
        local=horizontal(theta)
        size=un(.066,.142)*(1.12-.351*f)
        v=axis(direction*.77+.513*local-Y*f*.29)
        finish=step+v*size
        cp=step+direction*size*.61+.35*size*local
        path=[step,step.lerp(cp,.711),cp,finish]
        width=un(.0051,.0097)
        off=axis(Y.cross(local))
        b.mat('panicle')
        for side in [off,axis(off.cross(v))]:
            rows=[]
            for k,pt in enumerate(path):
                w=width*[.061,.879,1.,.04][k]
                row=[]
                for s in [-1,1]:
                    at=pt+side*s*w
                    normal=axis(side*.441*s+v*.339+Y)
                    row.append(b.point(at,normal,.815+f*.156,.841+k*.053,phase,.5+.5*s,k/3,k*.076,.462+f*.421))
                rows.append(row)
            b.connect(rows,False,True)

def cattail(b,o,tangent,phase):
    stem=un(.214,.297)
    stem_top=o+tangent*stem
    ring=un(.018,.029)
    pts=[o+tangent*stem*t for t in [.0,.06,.12,.87,.949,1.]]
    b.limb(pts,[.009,ring*.957,ring,ring*.893,ring*.869,.007],7,'bullrush',(.857,.978),
           phase,luma=(.933,.82),caps=True)
    b.twig([stem_top,stem_top+tangent*.109],.004,4,'pole',(.978,.989),phase,tip=.364)

def cane(b,root,h,d,angle,kind,lod):
    phase=rf()
    season=un(.18,.991)
    curve_scale=un(.027,.43) if kind!='rush' else un(.016,.14)
    if kind=='snap':curve_scale=.712
    end=root+Y*h+d*h*curve_scale
    p=root+Y*h*.423
    q=root+Y*h*.84+d*h*curve_scale*.346
    path=curve(root,p,q,end,9 if not lod else 5)
    b.twig(path,un(.009,.016),5 if not lod else 3,'pole',(.0,.815),phase,tip=.551)
    if kind=='plume' and not lod:plume(b,end,axis(end-q),d,phase,angle)
    if kind=='rush':cattail(b,end,axis(end-q),phase)
    count=R.randrange(6,10) if not lod else 4
    for j in range(count):
        theta=j*pi+angle+un(-.391,.391)
        level=.16+.72*(j+rf())/count
        o=arc(path,level)
        f=horizontal(theta)
        l=un(.396,.821)*mix(1.,.671,level)
        w=un(.026,.05)*(.87+1.-level)
        leaf(b,o,f,Y,un(.29,1.11),l,w,.815*level,phase,season,fold=not lod,n=7 if not lod else 4)

def plant(category,i,lod=False):
    key=category+str(i)
    def create():
        b=Botanical(key)
        angle=rf()*tau
        if category=='Sedge':
            for j in range(R.randrange(21,33)):
                t=angle+j*2.419
                f=horizontal(t)
                s=j/28
                length=un(.561,1.391)*(.776+.396*s)
                pos=drift(.168,.0,.163)
                leaf(b,pos,f,Y,un(.51,1.329),length,un(.017,.041),.026,rf(),rf(),fold=True)
        else:
            count=R.randint(5,9) if lod else R.randint(3,5)
            if category=='Rush':count=3
            for j in range(count):
                theta=angle+un(-1.336,1.372)
                f=horizontal(theta)
                at=drift(.238,.0,.256)
                h=un(1.386,2.369)
                if category=='Rush':
                    kind='rush'
                    h*=.84
                elif category=='Tussock':
                    kind='snap' if j%2==0 else 'broken'
                    h*=.61
                else:
                    kind='plume' if j==0 or rf()<.531 else 'cane'
                cane(b,at,h,f,theta,kind,lod)
        return b
    return create
if __name__=="__main__":
    library('rushes',[plant('Marsh',i) for i in range(5)]+[plant('Rush',i) for i in range(2)]+
            [plant('Tussock',i) for i in range(3)]+[plant('Sedge',i) for i in range(4)]+
            [plant('Brown',i,True) for i in range(3)],.0)
