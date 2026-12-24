"""Metered expansion offsets of the two district-heating mains.
XY goose-necks and a paired return around the parking bays. Flanges and saddles
are solid. Lagging, torn curved straps and free fabric are distinct meshes.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from patterns import *
from woodland import Botanical,drift,un,rf,choose,rng,arc
colors.update(dict(hotmain='6e4835',zincstrap='806953',wrapping='beb093',jute='9e8d75',clinker='979280',zincblue='326665',oxide='5b3929'))
rng.seed(714629)
YARD=45.
SPAN=17.462
HIGH=5.22
LOW=2.541
LEFT=39.614
RIGHT=51.361
PILLARS=(40.913,50.093)

def elbow(centre,u,v,r,n=13):
    return [V(centre)+r*(V(u)*cos(.5*pi*j/n)+V(v)*sin(.5*pi*j/n)) for j in range(n+1)]

class Run:
    def __init__(self,vertices,up,radius):
        self.pts=[V(v) for v in vertices]
        self.u=V(up)
        self.r=radius
        self.lengths=[.0]
        self.t=[]
        for i,p in enumerate(self.pts):
            q0=self.pts[max(0,i-1)]
            q1=self.pts[min(i+1,len(self.pts)-1)]
            if i:self.lengths.append(self.lengths[-1]+(p-q0).length)
            self.t.append(axis(axis(q1-p)+axis(p-q0)))
        self.total=self.lengths[-1]
    def at(self,x):
        import bisect
        s=clamp(x,.0,self.total)
        k=min(len(self.pts)-2,max(0,bisect.bisect_right(self.lengths,s)-1))
        a,b=self.lengths[k:k+2]
        t=(s-a)/max(b-a,1e-9)
        return self.pts[k].lerp(self.pts[k+1],t),axis(self.t[k].lerp(self.t[k+1],t))
    def skin(self,s,a,offset=0):
        p,d=self.at(s)
        n=self.u*cos(a)+axis(d.cross(self.u))*sin(a)
        return p+n*(self.r+offset),d,n
    def station(self,x): # on horizontal crossing
        return self.lengths[28]+x-self.pts[28].x

def rise(radius=.313,z=.36,reverse=False):
    a=LEFT;b=RIGHT;r=.734
    points=[V((37.727,LOW,z))]
    points+=elbow(V((a-r,LOW+r,z)),-Y,X,r)
    points+=elbow(V((a+r,HIGH-r,z)),-X,Y,r)
    points+=elbow(V((b-r,HIGH-r,z)),Y,X,r)
    points+=elbow(V((b+r,LOW+r,z)),-X,-Y,r)
    points+=[V((53.883,LOW,z))]
    line=Run(points,Z,radius)
    # Index 28 is the tangent at the left shoulder.
    return line

def lateral(radius,z):
    r=.981+z
    hub=V((53.883,LOW,-.981))
    second=V((53.883,LOW,-SPAN+.981))
    return Run(elbow(hub,Z,X,r,15)+elbow(second,X,-Z,r,15),Y,radius)

def flange(b,run,s,bolts=12):
    p,d=run.at(s)
    r=run.r
    u=run.u
    v=axis(d.cross(u))
    b.tube(p-d*.086,p+d*.086,r+.034,'hotmain',32,bevel=.004)
    b.tube(p-d*.018,p+d*.018,r+.072,'plate',36)
    for k in (-1,1):
        a=p+d*(k*.052)
        b.tube(a,a-d*(k*.041),r+.093,'oxide',36,bevel=.005)
        b.tube(a,a+d*(k*.037),r+.019,'hotmain',32,bevel=.009)
    for i in range(bolts):
        angle=i*tau/bolts+.13
        q=p+(u*cos(angle)+v*sin(angle))*(r+.062)
        b.tube(q-d*.087,q+d*.074,.011,'iron',8)
        stud(b,q+d*.052,d,.019)
        stud(b,q-d*.052,-d,.019)

def clip(b,run,s,depth=.014,wide=.067):
    p,d=run.at(s)
    r=run.r+depth
    r1=r+.009
    b.tube(p-d*wide*.5,p+d*wide*.5,r,'zincstrap',32,bevel=.003)
    v=axis(d.cross(run.u))
    for k in (-1,1):
        a=p+d*wide*.376*k
        b.tube(a,a+d*.007*k,r1,'edgeiron',32)
    for side in (-1,1):
        a=p+run.u*r*side
        basis=Matrix((d,-v,run.u)).transposed()
        b.box(a,(wide+.019,.125,.043),'plate',.005,basis,steps=1)
        stud(b,a+run.u*.024*side,side*run.u,.018)

def tube(b,run):
    # Quad mesh with welded elbows and a scored seam every few metres.
    b.sweep([(v,run.r) for v in run.pts],"hotmain",32,up=run.u,caps=False)
    for i in range(1,len(run.pts)-1):
        if i not in (1,14,15,28,29,42,43,56):continue
        pos=run.pts[i]
        n=run.t[i]
        b.tube(pos-n*.012,pos+n*.012,run.r+.008,'oxide',32,bevel=.004)

def lag(b,run,x,width,start,spread,deep=.031,steps=11):
    # Cut torn curved pieces of thermal wrap. Edges creep diagonally from
    # ring to ring while the remaining cloth laps over the adjoining piece.
    b.mat("wrapping")
    phase=rf()
    warp=un(-.16,.22)
    slant=un(-.284,.284)
    jag=un(.11,.41)
    n=max(6,round(spread*5.861))
    sections=[]
    start_cut=[un(-.041,.039)+(i%3)*.008 for i in range(n+1)]
    end_cut=[un(-.072,.061) for i in range(n+1)]
    for j in range(steps+1):
        f=j/steps
        wobble=sin(pi*f*2+phase*6.)*.118
        left=un(-.19,.146)
        right=un(-.238,.073)
        if j==steps//2:right-=jag
        line=[]
        for i in range(n+1):
            t=i/n
            a=start+spread*t+warp*f+wobble+left*(1-t)**9+right*t**9
            edge=un(-.023,.014) if j in (0,steps) else un(-.014,.014)
            station=x+width*f+slant*(t-.5)+edge+start_cut[i]*(1.-f)**5+end_cut[i]*f**5
            ripple=.0137*cos(f*21.+a*1.418+phase*13)+.0063*sin(t*48+f*10.)
            depth=deep+ripple+un(-.0036,.0036)
            if j in (0,steps) or i in (0,n):depth+=un(.003,.031)
            at,d,normal=run.skin(station,a,depth)
            normal=axis(normal+d*(.139*sin(f*21.+a*1.418+phase*13)+un(-.061,.043)))
            light=mix(.627,.986,sin(pi*t)**.4)
            line.append(b.point(at,normal,.0,light,phase,station*.986,(a*run.r+.121*station)*1.253,.0,un(.016,.984)))
        sections.append(line)
    b.connect(sections,False)

def shreds(b,run,s,width,length,angle=1.061):
    # Three jagged tails remain attached to the piping. The upper course is
    # completely stiff. Each descending edge has a separate frayed outline.
    b.mat('jute')
    phase=rf()
    uturn=un(.11,.41)
    count=max(5,round(width/.036))
    cuts=[(1.-(j/count))*rf()*.46+.6+.211*sin(j*4.) for j in range(count+1)]
    for j in range(2,count,5):cuts[j]=min(.61,cuts[j])*.67
    if count>7:cuts[count//2]=.314
    rings=[]
    for i in range(9):
        line=[]
        t=i/8.
        for j in range(count+1):
            v=j/count
            depth=t*length*cuts[j]
            offset=width*(v-.5)+.02*sin(t*11.+2.*v)*t
            a=angle+.13*cos(t*4.631+phase*tau)*sin(v*5.161)
            p,d,n=run.skin(s+offset,a,.035)
            turn=3.1*t+v*7.+phase*tau
            q=p-depth*Y+depth*(.121*sin(turn)-.031)*d+run.u*(.047*sin(v*14.64+t*2.091)*sin(t*pi)+depth*.018)
            normal=axis(n+Y*(.421+.267*cos(turn))*t+d*.56*cos(v*14.64)*t)
            line.append(b.point(q,normal,t**1.41,.63+un(.124,.288),phase,offset+.38,depth*1.073,t,un(.12,.67)))
        rings.append(line)
    b.connect(rings,False,True)
    for k in range(min(count,6)):
        off=un(-.42,.42)*width
        p,d,n=run.skin(s+off,angle,.039)
        b.mat("jute")
        path=[]
        l=un(.4,1.14)*length
        for i in range(8):
            t=i/7.
            q=p-Y*t*l+run.u*.041*t*sin(phase*6+t*7.)+d*.021*t*cos(t*6.)
            path.append([b.point(q+side*d*.0061,n,t**1.31,un(.581,.937),phase,off+.47+side*.007,t*l,t,.731) for side in (-1,1)])
        b.connect(path,False,True)

def cover(shell,b,run,i,j):
    x=un(.061,.381)
    index=0
    while x<run.total-.14:
        index+=1
        width=min(un(.534,1.36),run.total-x-.012)
        if width<.17:break
        q,d=run.at(x+.5*width)
        old=i==1 or j==1
        cover=.613 if old else .874
        if not i and not j and 47.812<q.x<50.913:cover=.291
        if i==2:cover=.343
        if rf()<cover:
            a=un(-4.537,-2.636)
            span=un(3.128,6.34)
            lag(shell,run,x,width,a,span,deep=un(.027,.043))
            if abs(d.y)<.13 and q.y>3.18 and rf()<.733:
                blocked=(i==0 and 42.714<q.x<46.942) or min(abs(q.x-t) for t in PILLARS)<.55
                if not blocked:
                    shreds(shell,run,x+width*.284,un(.162,.651),un(.231,1.051),un(.42,1.46))
            if index%3==1:
                lag(shell,run,x+.113*width,width*.569,-.547,un(.719,2.426),deep=.063,steps=6)
        x+=width*un(.868,.992)
        if x<run.total-.08 and abs(d.y)<.08 and rf()>.27:clip(b,run,x,.051 if old else .066,un(.028,.062))
    if i<2 and j==0:
        shreds(shell,run,run.station(42.323 if i==0 else 44.12),.579,.76)
        shreds(shell,run,run.station(47.256),.327,.577)
        shreds(shell,run,run.station(48.521),.23,.292)
def supply(i):
    b=Part('Main'+str(i))
    shell=Botanical('Insulation'+str(i))
    for j in range(2):
        r=.308 if j==0 else .222
        z=.36 if j==0 else -.411
        run=lateral(r,z) if i==2 else rise(r,z if i==0 else -z)
        tube(b,run)
        cover(shell,b,run,i,j)
        if i<2:
            for x in ([41.74,46.533,49.071] if j==0 else [42.236,45.591,48.83]):
                if i==0 and 43.<x<46.38:continue
                flange(b,run,run.station(x),12 if j==0 else 9)
            # Where the line passes through the rendered facade.
            flange(b,run,.61 if j==0 else .58,11)
            flange(b,run,run.total-.756,12)
        else:
            for k in range(4):flange(b,run,(k+.43)*run.total/4,11)
        print('EXPANSION',i,j,'length',round(run.total,3),'points',len(run.pts))
    return b,shell

def frame(b,base,x,y,z):
    # Rusted channel and the two bolted webs on top of a concrete pier.
    p=V((x,y,z))
    for dy in (-.127,.127):
        b.box(p+Y*dy,(.917,.044,1.934),"oxide",.008)
    for sign in (-1,1):
        a=p+X*(.256*sign)
        b.box(a,(.024,.242,1.831),'hotmain',.003)
        for k in range(4):
            spot=a+Z*((k-1.5)*.49)
            b.box(spot,(.217,.228,.027),'oxide',.005)
            stud(b,spot+X*(sign*.424*.236)+Z*.04+Y*.151,Y,.036)
        for k in range(3):
            site=p+X*(sign*.36)+Z*((k-1)*.706)
            b.tube(site-Y*.193,site+Y*.206,.028,'iron',10)
            stud(b,site+Y*.15,Y,.048)

def saddle(b,p,r):
    n=21
    shape=[]
    for t in range(n):
        angle=tau*t/(n-1)
        shape.append((p+(Y*cos(angle)+Z*sin(angle))*(r+.062),.033))
    b.sweep(shape,'edgeiron',7,up=X,caps=False,closed=True)
    b.tube(p-X*.127,p+X*.127,r+.046,'oxide',32,bevel=.015)
    for sign in (-1,1):
        a=p+Z*(sign*(r+.061))
        b.box(a,(.297,.043,.178),'edgeiron',.007)
        for s in (-1,1):
            hub=a+X*.094*s+Z*sign*.031
            b.tube(hub-Y*.073,hub+Y*.064,.019,'iron',10)
            stud(b,hub+Y*.021,Y,.029)
            stud(b,hub-Y*.021,-Y,.026)
        strut=p+Z*sign*.144-Y*.406
        b.box(strut,(.249,.191,.044),'oxide',.006)
    b.box(p-Y*.482,(.347,.07,.513),'hotmain',.007)

def spalled(b,w,h,d,material,index):
    # Independently worn arrises. Bulging and missing corners reveal the steel
    # cage locally, but the body is still contiguous up to the cap.
    b.mat(material)
    n=42
    w*=.5;d*=.5
    rim=[]
    rows=[]
    for j in range(n):
        t=j/(n-1)
        ring=[]
        y=(h+.29)*t-.29
        for k in range(4):
            sx=1 if k in (0,3) else -1
            sz=1 if k in (0,1) else -1
            scar=clamp(1.-abs(y-[1.223,3.669,2.088,.473][(k+index)%4])*2.643,0.,1.)
            strength=scar*un(.54,1.173)
            damage=un(.013,.05)+.136*strength
            alpha=mix(.41,.944,1.-scar)
            rough=.004+.012*strength
            for i,(u,v) in enumerate([(0,damage),(damage*.24,damage*.36),(damage*.72,damage*.186),(damage,0)]):
                if k%2:u,v=v,u
                at=V((sx*(w-u),y,sz*(d-v)))+drift(rough,.031,rough)
                ring.append(b.vert(at,None,.9 if scar>.633 else un(.11,.81),alpha))
        rows.append(ring)
    b.connect(rows,True,True)
    b.face(*rows[0]);b.face(*rows[-1][::-1])
    for sx in (-1,1):
        for sz in (-1,1):
            p=V((sx*(w-.036),-.091,sz*(d-.032)))
            b.tube(p,p+Y*h,.011,'oxide',9)
            for i in range(13):
                q=p+Y*(.3*i+.227)
                b.tube(q-X*.061*sx,q,.006,'oxide',6)
                b.tube(q,q-Z*.061*sz,.006,'oxide',6)
def pier(j):
    b=Part('Thermal'+str(j))
    spalled(b,.511,4.369,1.249,'clinker',j)
    b.box((0,.121,0),(.788,.521,1.529),'clinker',.037)
    b.box((0,.368,0),(.616,.106,1.389),'clinker',.022)
    b.box((0,4.247,0),(.673,.329,1.473),'clinker',.016)
    frame(b,O,0,4.543,0)
    for k in range(2):
        z=.36 if k==0 else -.411
        r=.308 if k==0 else .222
        saddle(b,V((0,HIGH,z if j==0 else -z)),r)
    for y in [3.97,.684]:
        for side in (-1,1):
            b.box((side*.263,y,0),(.026,.076,1.29),'hotmain',.003)
            b.box((0,y,side*.634),(.531,.076,.027),'oxide',.006)
            stud(b,V((side*.278,y,-.436)),X*side,.026)
            stud(b,V((side*.278,y,.438)),X*side,.026)
    return b
def stay():
    b=Part('EastStay')
    for s in (-1,1):
        pos=V((s*.399,.0,.0))
        b.box(pos,(.378,.416,.476),'clinker',.016)
        b.tube(pos,pos+Y*2.087,.093,'hotmain',16)
        b.tube(pos+Y*.856,pos+Y*.967,.107,'plate',16,bevel=.004)
        b.tube(pos+Y*.176,pos+Y*.409,.141,'oxide',16,bevel=.007)
        for k in range(3):stud(b,pos+Y*.237+horizontal_step(k)*.148,Y,.026)
    for k in (0,1):
        b.box((0,1.976+.107*k,0),(1.837,.034,.331),'hotmain',.006)
    for k in (-1,1):
        b.box((0,2.029,k*.117),(1.783,.107,.026),'edgeiron',.003)
    b.tube((-.393,1.518,0),(.383,1.146,0),.036,'oxide',9)
    b.tube((-.38,.609,0),(.37,.88,0),.036,'oxide',9)
    for k in [0,1]:
        r=.309 if k==0 else .221
        x=.36 if k==0 else -.411
        p=V((x,LOW,.0))
        b.tube(p-Z*.129,p+Z*.129,r+.067,'oxide',32,bevel=.014)
        b.box((x,2.169,0),(.164,.231,.185),'hotmain',.021)
        b.box((x,2.088,0),(.326,.038,.291),'edgeiron',.006)
    return b
def horizontal_step(k):
    return X*cos(tau*k/3)+Z*sin(tau*k/3)
if __name__=="__main__":
    reset()
    shapes=[]
    for i in range(3):
        main,clothing=supply(i)
        main.create()
        clothing.create()
        bake([main],.246,22)
        shapes.extend([main,clothing])
    for maker in (lambda:pier(0),lambda:pier(1),stay):
        p=maker()
        p.create()
        bake([p],.28,27)
        shapes.append(p)
    export("pipeline",shapes)
