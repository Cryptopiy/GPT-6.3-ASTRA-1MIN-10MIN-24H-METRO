"""Seed heads, field dock, wild parsnip and thorny dog-rose.

All stems live in the same shader. In the second UV set x is flutter and y
addresses the warmth of each stem, folded leaf, achene, hip and calyx.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from woodland import *
rng.seed(738881)
colors.update(dict(herbs='886438'))
# Wood, dry seed stem, green, yellow, copper, bud, red, black.
WOOD,HAY,GREEN,GOLD,COPPER,BUD,RED,BLACK=range(8)
class Shrub(Botanical):
    def __init__(self,name):
        super().__init__(name)
        self.mat('herbs')
    def graft(self,p,n,flex,light,phase,s,t,col,tint=.5,ripple=0.):
        return self.point(p,n,flex,light,phase,s,t,ripple,(col+clamp(tint,.04,.96))*.125)
    def cane(self,path,r,flex,phase,colour=HAY,sides=4,fade=.25,luma=.88):
        rings=[];last=None
        shade=rf()
        for k,pos in enumerate(path):
            d=axis(path[min(k+1,len(path)-1)]-path[max(0,k-1)])
            u,v=perps(d,last);last=u
            t=k/(len(path)-1)
            line=[]
            for j in range(sides):
                a=tau*(j/sides+.052*t)
                edge=u*cos(a)+v*sin(a)
                w=r*mix(1.,fade,t)
                light=luma*(.81+.17*t+un(-.08,.08))
                line.append(self.graft(pos+edge*w,edge,mix(*flex,t),light,phase,j/sides,t,colour,shade))
            rings.append(line)
        self.connect(rings)
        return path
    def leaf(self,base,aim,side,length,width,shade,flex,phase,pigment,n=4,serrated=.0):
        d=axis(aim)
        u=axis(side-d*side.dot(d))
        v=axis(u.cross(d))
        if v.dot(Y)<0:
            v*=-1;u*=-1
        fold=un(-.52,.261)
        lift=un(.052,.227)
        curl=un(.03,.392)
        twist=un(-.73,.781)
        fleck=un(.16,.961)
        rows=[]
        for i in range(n+1):
            t=i/n
            spine=base+d*(t*length)+v*(length*(lift*sin(t*pi)-curl*t**3))
            mid=u*cos(twist*t)+v*sin(twist*t)
            crest=axis(mid.cross(d))
            profile=width*pow(max(0,sin(pi*t)),.639)*(.997-.28*t)
            if i%2==1:profile*=1.+serrated
            line=[]
            for j in [-1,0,1]:
                grain=1.+un(-.211,.219) if j else 1.
                delta=(mid*j+crest*abs(j)*fold)*profile*grain
                normal=axis(crest-j*mid*fold-d*(lift*cos(t*pi)*pi-curl*3*t*t))
                light=shade*(.727+.273*t)*(.976 if j else .81)
                line.append(self.graft(spine+delta,normal,flex,light,phase,j*.5+.5,t,pigment,fleck,t*.83))
            rows.append(line)
        self.connect(rows,False)
    def fruit(self,at,direction,width,length,flex,phase,kind=RED,slim=False):
        d=axis(direction)
        u,v=perps(d)
        n=4 if slim else 7
        rings=[]
        tint=rf()
        for off,width_at in ([(0,.16),(.61,1.),(1.,.04)] if slim else [(0,.12),(.297,.831),(.612,1.),(.862,.781),(1.,.31)]):
            row=[]
            for i in range(n):
                e=u*cos(tau*i/n)+v*sin(tau*i/n)
                p=at+off*d*length+e*(width*width_at)
                normal=axis(e+d*(off-.46)*2.87)
                row.append(self.graft(p,normal,flex,.743+.215*off,phase,i/n,off,kind,tint))
            rings.append(row)
        self.connect(rings)
        if not slim:
            self.cane([at+d*(length*.942),at+d*(1.215*length)],width*.431,(flex,flex),phase,BLACK,5,.219)
    def umbel(self,c,d,r,flex,phase,stems):
        u,v=perps(d)
        for i in range(stems):
            a=i*2.399
            t=((i+.617)/stems)**.58
            outward=axis(u*cos(a)+v*sin(a))
            edge=outward*r*t
            top=c+edge+d*(r*(1.31-.53*t*t+un(-.171,.119)))
            self.cane([c,top],.00198,(flex,flex),phase,HAY,3,.651)
            p=un(.009,.021)
            for k in range(3):
                tip=top+horizontal(k*2.094+a)*(.634*p)
                high=tip+d*(p*un(.746,1.128))
                self.cane([top,high],.0015,(flex,flex),phase,HAY,3,.712)
                self.fruit(high,axis(high-top),.00513,un(.006,.013),flex,phase,BUD,True)
def dill(index):
    plant=Shrub('Umbel'+str(index))
    for k in range(2 if index else 1):
        height=un(.927,1.271) if k==0 else un(.439,.783)
        d=horizontal(index*1.41+k*2.718)
        phase=rf()
        n=phase*.18+.214
        base=horizontal(k*2.827)*(.1*k)-Y*.056
        top=base+Y*height+d*un(.064,.418)
        path=curve(base,base+Y*height*.3,top-Y*height*.31+d*.092,top,7)
        plant.cane(path,.0081,(0.,n),phase,HAY,5,.327)
        plant.umbel(top,axis(top-path[-2]),un(.061,.099),n,phase,13)
        for j in range(2+index):
            t=.454+.413*rf()
            split=arc(path,t)
            side=horizontal(j*2.356)
            tuft=split+side*un(.086,.193)+Y*un(.11,.281)
            plant.cane([split,split.lerp(tuft,.56)+side*.023,tuft],.00386,(n*t,n),phase,HAY,4,.26)
            plant.umbel(tuft,axis(tuft-split),un(.031,.063),n,phase,7)
        for j in range(6):
            pos=arc(path,.25+j*.084)
            side=horizontal(j*2.263)
            plant.leaf(pos,side+Y*un(-1.217,.62),axis(Y.cross(side)),un(.043,.142),.011,.86,n*(.25+j*.084),phase,choose([HAY,COPPER]),4,.24)
    return plant

def dock(index):
    plant=Shrub('Dock'+str(index))
    phase=rf()
    base=O-Y*.046
    for j in range(9+index):
        d=horizontal(2.396*j)
        angle=un(.19,.769)
        col=choose([GREEN,GREEN,COPPER]) if index==0 else choose([GREEN,COPPER,GOLD])
        tip=base+d*un(.051,.133)+Y*un(.093,.183)
        plant.cane([base,tip],.0068,(.0,.021),phase,GREEN,4,.33)
        plant.leaf(tip,d+Y*angle,axis(Y.cross(d)),un(.187,.362),un(.036,.086),un(.491,.733),.021,phase,col,10,.302)
    for k in range(2+index):
        d=horizontal(k*2.683+1.)
        s=axis(Y.cross(d))
        height=un(.459,.987)
        end=base+Y*height+d*un(.12,.425)
        p=curve(base,base+Y*height*.426,end-Y*height*.369+s*.074,end,6)
        plant.cane(p,.00768,(.0,.172),phase,COPPER,5,.238)
        for j in range(12):
            t=.62+.38*j/12.
            a=arc(p,t)
            v=horizontal(j*2.04+phase)
            z=a+v*un(.023,.055)+Y*un(.041,.093)
            plant.cane([a,z],.00261,(t*.172,.172),phase,COPPER,3,.44)
            for off in (.36,.68,1.):
                plant.fruit(a.lerp(z,off),axis(z-a)+drift(.183,.091,.092),un(.006,.012),un(.016,.03),.172,phase,COPPER,True)
    return plant

def dogrose(index):
    plant=Shrub('Hip'+str(index))
    for k in range(8+index):
        phase=rf()
        d=horizontal(k*2.39+phase*.614)
        side=axis(d.cross(Y))
        base=d*un(.067,.234)-Y*.081
        height=un(.811,1.813)
        length=un(.173,.916)
        top=base+Y*height+d*length
        p=curve(base,base+Y*(height*.58)+d*length*.04,top+Y*un(.09,.623)-d*.356,top,9)
        n=un(.107,.193)
        plant.cane(p,un(.013,.026),(0,n),phase,WOOD,6,.174,.854)
        for t in [.241,.353,.411,.588,.761]:
            thorn=arc(p,t)
            end=thorn+horizontal(un(0,tau))*.023-Y*.018
            plant.cane([thorn,end],.006,(n*t,n*t),phase,WOOD,4,.034)
        for j in range(6):
            t=.282+.7*(j+rf()*.85)/6.
            a=arc(p,t)
            sign=1 if (j+k)%2 else -1
            shoot=side*sign+d*un(-.16,1.13)
            b=a+shoot*un(.11,.364)+Y*un(-.036,.319)
            mid=a.lerp(b,.47)+Y*un(-.048,.067)
            branch=plant.cane([a,mid,b],.00676,(n*t,n),phase,WOOD,4,.174)
            # Uneven sprays of paired compound leaves.
            pigment=choose([GREEN,GOLD,GOLD,COPPER]) if index==0 else choose([GREEN,COPPER,WOOD])
            if rf()>.194:
                for q in range(5):
                    s=.187+(q//2)*.379
                    leaf=arc(branch,s)
                    axis2=axis((Y*un(.037,.439)+d*un(.376,.687)*(1 if q%2 else -1))+shoot*(1. if q==4 else .244))
                    blade=un(.071,.147)
                    plant.leaf(leaf,axis2,axis(Y.cross(axis2)),blade,blade*un(.261,.417),un(.653,1.),mix(n*t,n,s),phase,pigment,5,.184)
            if rf()>.481:
                for l in range(1+int(rf()>.37)+int(rf()>.78)):
                    drop=axis(shoot*.71+drift(.693,.43,.711)-Y*un(.247,.81))
                    c=b+drop*un(.022,.058)
                    plant.cane([b,c],.0022,(n,n),phase,WOOD,3,.68)
                    plant.fruit(c,drop,un(.013,.02),un(.027,.051),n,phase)
    return plant

def sowthistle(index):
    plant=Shrub('Thistle'+str(index))
    for k in range(2+index):
        phase=rf()
        d=horizontal(k*2.3+phase)
        side=axis(d.cross(Y))
        base=d*un(.051,.143)-Y*.044
        top=base+Y*un(.46,.79)+d*un(.03,.38)
        p=curve(base,base+Y*.42,top-Y*.26,top,6)
        plant.cane(p,.007,(0,.163),phase,GREEN,4,.396)
        for i in range(9):
            t=.17+.719*i/9.
            u=horizontal(i*2.47)
            col=choose([GREEN,COPPER,HAY]) if rf()<t else GREEN
            plant.leaf(arc(p,t),u+Y*un(-.31,.762),axis(u.cross(Y)),un(.125,.24)*(1.-.6*t),.032*(1.-t*.779),.372+.527*t,.163*t,phase,col,7,.716)
        for i in range(3):
            s=.69+.144*i
            a=arc(p,s)
            b=top+horizontal(i*2.396)*un(.067,.114)+Y*un(-.113,.036)
            plant.cane([a,a.lerp(b,.5)-Y*.034,b],.0042,(.163*s,.163),phase,HAY,4,.813)
            plant.fruit(b,Y,.026,.057,.163,phase,BUD,True)
            for j in range(8):
                out=horizontal(j*2.497)
                plant.leaf(b+Y*.033,out*.817+Y*un(.47,1.776),axis(out.cross(Y)),un(.014,.053),.0077,.95,.163,phase,choose([BUD,GOLD,HAY]),3)
    return plant

if __name__=="__main__":
    reset()
    stems=[]
    for fn in [dill,dock,dogrose,sowthistle]:
        for i in range(2):
            stem=fn(i)
            print(stem.name,sum(len(p)-2 for p in stem.polys))
            stems.append(stem)
    export("briar",stems)
