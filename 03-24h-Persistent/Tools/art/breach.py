"""Broken roof and vegetation at the breach over the down line."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from decay import *
def vault_point(t,depth,z):
    a=pi*(9.91+13.18*t)/36
    return V((1.09+(4.46+depth)*cos(a),3.7+(3.46+depth)*sin(a),z))
def vault_n(t):
    return axis(vault_point(t,.1,.0)-vault_point(t,.0,.0))
def crown():
    reset()
    b=Part("Vault")
    stones=Part("BrokenAggregate")
    wires=Part("Bars")
    plants=Part("HangingGarden")
    n=72
    for side in (-1,1):
        grooves=[]
        edge=[]
        for i in range(n+1):
            t=i/n
            spread=sin(pi*t)**.492
            z0=-3.482+side*(2.95+.201*sin(18.61*t)+.079*cos(47.06*t+side))*spread
            if i in (0,n):z0-=side*.123
            z=z0+jitter(-.247,.151)
            tb=t+jitter(-.0038,.0038)
            grooves.append((tb,z))
            edge.append(vault_point(tb,-.223,z))
        b.mat('arch_mortar')
        line_groups=[]
        for depth in [.0,.127,.352,.759,1.19,2.38,4.,7.,11.,14.6,17.4,22.]:
            line=[]
            for i,(tb,z) in enumerate(grooves):
                t=i/n
                damage=clamp(1.-depth/.58,.0,1.)
                shade=clamp(.992-depth*.061,.5,.98)
                shade=clamp(.873+damage*.126,.71,1.)
                f=clamp((depth-.18)/2.37,0.,1.)
                span=(-3.476+side*3.017)*f+z*(1.-f)+side*depth
                p=vault_point(t*(1.-damage)+tb*damage,-.225+damage*jitter(-.041,.048),span)
                if i in [0,n]:p.y-=.036
                k=b.vert(p,-vault_n(t),damage*.48,shade,.5)
                line.append(k)
                if depth==.0:edge[i]=p
            line_groups.append(line)
        b.connect(line_groups,False,side>0)
        # Exposed layers: smeared cement, dark base aggregate, bitumen, moss cap.
        prev=edge
        for j,(amount,delta_z,k) in enumerate([(-.17,.071,'chalk'),(-.104,.097,'granite'),(.122,.061,'grout'),(.217,-.025,'granite'),(.244,-.015,'silt'),(.309,.018,'lichen'),(.39,.65,'lichen')]):
            line=[]
            for i,(tb,z) in enumerate(grooves):
                t=i/n
                p=vault_point(tb+jitter(-.00214,.00214),amount+jitter(-.022,.025),z+side*(delta_z+jitter(-.046,.048)))
                line.append(p)
            b.mat(k)
            rows=[[b.vert(p,None,jitter(.0,.63),.47+j/12.) for p in raw] for raw in [prev,line]]
            poly_triangles(b,rows,side<0,False)
            prev=line
        for i in range(1,n):
            tb,z=grooves[i]
            p=edge[i]
            if R.random()>.33:
                q=p+vault_n(tb)*.153
                r=jitter(.059,.283)
                rock(stones,q,(r*jitter(.49,1.13),r*.711,r*.787),pick(['granite','grout','chalk']),spin(Y,jitter(.0,2.28))@spin(Z,jitter(-.41,.4)),n=6)
            if R.random()>.51:
                q=vault_point(tb,jitter(-.164,.036),z+side*.19)
                direction=axis((jitter(-.28,.28),jitter(-.15,.22),-side))
                length=jitter(.338,1.396)
                rod_exposed(wires,q,direction,length,jitter(.006,.019))
                if i%7==2:
                    t2=grooves[i+1]
                    wires.tube(q+direction*.448,vault_point(t2[0],-.15,t2[1])-side*Z*.289,.011,'rebar',7)
            if i%3==0:
                q=vault_point(tb,.29,z+side*.021)
                for j in range(4):
                    size=jitter(.074,.224)
                    rock(stones,q+random_vec(.129,.038,.057),(size,size*.531,size*1.17),'lichen',spin(Y,jitter(-.19,1.7)),6,.71,.256,False)
            if i%4==0:
                q=vault_point(tb,.26,z+side*.06)
                tuft(plants,q,axis(vault_n(tb)-Z*side*.769),jitter(.919,1.61),17)
        for t in ([.088,.188,.281,.387,.611,.756,.94] if side<0 else [.023,.272,.475,.817,.928]):
            q,z=grooves[round(t*n)]
            p=vault_point(q,.23,z+.13*side)
            scrub(plants,p,jitter(.365,1.075))
            for j in range(4):
                anchor=p+random_vec(.196,.021,.131)-Z*side*.117
                ivy(plants,anchor,jitter(.318,2.43 if t<.24 or t>.72 else .97),scale=jitter(.641,1.07))
    # Extra crumbling lips at the two tangent edges where the opening narrows.
    for sign in [-1,1]:
        t=.019 if sign==1 else .982
        for i in range(23):
            p=vault_point(t,.011,-5.514+i*.197)
            size=jitter(.103,.39)
            rock(stones,p,(size,.68*size,size*1.185),pick(['chalk','grout','granite']),spin(Y,jitter(-.723,.531)),7)
            if R.random()<.329:
                ivy(plants,p+Y*.151,jitter(.624,1.93),scale=jitter(.657,1.146))
        for j in range(6):
            p=vault_point(t,.064,-4.46+j*.422)
            rod_exposed(wires,p,axis((-sign,.086,jitter(-.24,.19))),jitter(.419,1.176),.015)
    finish('breach',[b,stones,wires,plants],.363,28)
if __name__=="__main__":crown()
