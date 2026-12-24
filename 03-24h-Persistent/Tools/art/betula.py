"""Late October. Gnarled riverside silver birches, rose rowans and coppice.
Each tree exports the bole, fine branch silhouette and leaf set separately.
A second export describes the near-ground trunk axes used by walking collision.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from woodland import *
import json
colors.update(dict(birchskin="c8c0aa",burr="3a3023",lenticel="413b32",kink="45392b",
                  birchleaf="dfa627",rowanleaf="e76e17",withered="b79142",
                  rowanwood="65523b",fruitwood="422d18",fruit="c74215",endgrain='e3b571'))

def saw(b,at,direction,r,n,material="endgrain",height=.033,hue=.31):
    # A branch that broke last winter left a scalloped plane inside a torn ring.
    d=axis(direction)
    u,v=perps(d)
    row=[]
    mid=b.point(at+d*height*.43,d,.0,.913,.0,.51,.5)
    b.mat(material)
    for i in range(n):
        a=i*tau/n
        q=u*cos(a)+v*sin(a)
        site=at+q*r*un(.77,.964)+d*height*un(.13,1.36)
        vert=b.point(site,axis(d+q*.067),.0,un(.68,.967),.0,.507+.493*cos(a),.487+.49*sin(a))
        row.append(vert)
    for i in range(n):b.face(mid,row[i],row[(i+1)%n])
    b.mat("burr")
    ring=[]
    for i in range(n):
        a=i*tau/n
        q=u*cos(a)+v*sin(a)
        site=at+q*r*un(.963,1.044)-d*un(.008,.028)
        ring.append(b.point(site,q,.0,un(.411,.713),.0,i/n,.0))
    b.connect([ring,row])

def scar(b,origin,d,radius,height,at,t):
    # Low, dark rims around the old pruning and branch-shedding scars.
    n=11
    outward=horizontal(at)
    normal=axis(outward+d*.143)
    side=axis(outward.cross(d))
    upper=axis(side.cross(outward))
    wid=un(.11,.41)*radius
    rings=[]
    pos=origin+outward*radius*.954
    b.mat("lenticel")
    for j in range(4):
        r=[1.49,1.111,.832,.26][j]
        delta=[-.14,.211,.317,.193][j]*wid
        ring=[]
        for i in range(n):
            a=tau*i/n
            u,v=cos(a),sin(a)
            local=side*(wid*u)+upper*(height*(.73+.26*v)*v+u*wid*.296)
            tip=pos+local*r+outward*delta
            nrm=axis(normal+axis(local)*(.63 if j<2 else -.269))
            ring.append(b.point(tip,nrm,t,[.183,.773,.82,.263][j],.0,i/n,j/3.))
        rings.append(ring)
    b.connect(rings,True,True)
    b.face(*rings[-1][::-1])

def foot(b,r,k,material):
    for i in range(k):
        d=horizontal((i+un(-.139,.139))*tau/k)
        v=axis(d.cross(Y))
        w=un(.183,.418)*r
        length=un(2.07,5.63)*r
        base=d*r*.476
        path,rad=join([base+Y*r*1.961,d*r*.851+Y*r*.874,
                 d*length*.49+v*un(-.091,.081)+Y*.132,
                 d*length*.786+Y*.037+v*un(-.113,.081),
                 d*length+v*un(-.127,.081)-Y*.136],
                 [w*1.4,w*1.24,w*.716,w*.449,w*.118],2,.015)
        b.limb(path,rad,8,paint=material,flex=(0.,.0),luma=(.681,.38),twist=.91,rough=.264)

def paper(b,p,d,rad,face,w):
    # Papery bark curls back from a dark edge. Curl follows the local
    # circumference so the skyline breaks even on a bare trunk.
    direction=horizontal(face)
    tangent=axis(d.cross(direction))
    roll=un(1.48,4.42)
    alpha=un(.1,.43)
    length=un(.129,.398)
    begin=un(.93,1.07)*rad
    phase=rf()
    rows=[]
    b.mat("birchskin")
    for i in range(6):
        t=i/5
        a=t*roll*.348
        n=axis(tangent*sin(a)+direction*cos(a))
        chord=direction*begin+direction*length*(1.-cos(roll*t))/roll+tangent*length*sin(roll*t)/roll
        line=[]
        for edge in (-1,1):
            site=p+chord+d*(edge*w*(.52-.26*t)*un(.84,1.196)+alpha*t*length)
            line.append(b.point(site,n,.004,un(.591,.911),phase,.38+t*.326,.62+edge*w*.87))
        rows.append(line)
    b.connect(rows,False,True)

class Stand:
    def __init__(self,id):
        self.bole=Botanical(id+'Trunk')
        self.wands=Botanical(id+'Sprays')
        self.leaves=Botanical(id+'Leaves')
        self.axes=[]
        self.key=id
    def branch(self,path,radius,paint,sections,flex,phase,primary=False):
        b=self.bole if primary else self.wands
        b.limb(path,radius,sections,paint,flex,phase,luma=(.563,.891),twist=.43,rough=.132)
    def walk(self,path,rad):
        # The walker uses a segmented low-poly envelope. Ballistics can pass
        # through all the forks and shoot the actual splintered wood.
        last=0
        for i,pt in enumerate(path[1:],1):
            p=path[last]
            if p.y>2.116:break
            if (pt-p).length<.63 and i<len(path)-1:continue
            block=[*list(p),*list(pt),.94*(rad[i]+rad[last])*.5]
            self.axes.append([round(v,5) for v in block])
            last=i
    def items(self):return [b for b in (self.bole,self.wands,self.leaves) if b.pts]

def bend(path,noise):
    for k in range(1,len(path)-1):path[k]+=drift(noise,noise*.91,noise)
    return path

def leaf_set(g,stem,age,phase,flex,load,material='birchleaf',shape=1):
    if load<.05:return
    q=un(0,tau)
    total=max(1,round(load*un(8.81,15.92)))
    luma=un(.636,.993)
    for k in range(total):
        t=.137+.863*(k+rf())/total
        angle=q+k*2.39
        stem_at=arc(stem,t)
        leaf=axis(horizontal(angle)*un(.469,1.)+Y*un(-1.396,.413))
        side=axis(leaf.cross(Y)+drift(.219,.394,.211))
        length=un(.063,.148)*(.76+.24*sin(t*pi))
        g.leaves.blade(stem_at,leaf,side,length,length*un(.289,.432),shape,material,
                      mix(flex[0],flex[1],t),luma,phase,clamp(age+un(-.16,.19),.0,.993))

def plume(g,start,tangent,reach,fall,base,age,phase,load):
    # The upper crown still reaches up. Lower sprays carry the wind down.
    outward=horizontal(un(0,tau))
    d=axis(tangent+outward*.43)
    p=start+d*(reach*.47)
    end=start+d*(reach*.781)+outward*reach*.17-Y*fall
    q=end+Y*fall*.457+outward*.073
    path=bend(curve(start,p,q,end,5),.031)
    flex=(base,min(.966,base+un(.298,.581)))
    g.wands.twig(path,un(.0057,.0108),3,'kink',flex,phase,.223)
    leaf_set(g,path,age,phase,flex,load)
    if rf()<.74:
        t=un(.382,.736)
        root=arc(path,t)
        lateral=horizontal(un(0,tau))
        tip=root+lateral*un(.133,.418)-Y*un(.081,.611)
        p=[root,root.lerp(tip,.429)+lateral*.102+Y*.037,tip]
        flex=(mix(*flex,t),min(.969,flex[1]+.097))
        g.wands.twig(p,un(.0036,.0072),3,'kink',flex,phase,.19)
        leaf_set(g,p,age,phase,flex,load*.819)

def taper(r,count,tip=.07):
    return [r*mix(1.,tip,i/(count-1))**.81 for i in range(count)]

def birch_branch(g,root,tangent,reach,thick,rise,base,age,load):
    d=axis(tangent)
    arm=axis(Y.cross(d))
    phase=rf()
    pos=root+d*reach
    pos+=Y*rise+arm*un(-.436,.47)
    start=root+axis(d+Y*un(.19,1.671))*reach*.367
    mid=pos-d*.47+arm*.186+Y*un(-.316,.351)
    path=bend(curve(root,start,mid,pos,8),.085)
    g.branch(path,taper(thick,len(path)),('birchskin' if thick>.053 else 'burr'),8 if thick>.051 else 5,(base,.229),phase,True)
    whorls=rng.randint(4,6)
    for j in range(whorls):
        t=.172+.826*(j+rf())/whorls
        side=arm*(1 if j%2==0 else -1)
        p=arc(path,t)
        vec=axis(d*.56+side*un(.183,1.33)+Y*un(-.281,1.394))
        length=un(.817,1.638)*(.69+.24*min(1.46,reach))
        tip=p+vec*length-Y*un(.166,.813)
        crook=p+vec*(length*.763)+d*un(-.178,.186)+Y*un(.016,.313)
        twig=bend(curve(p,p+vec*.452,crook,tip,6),.061)
        stem_flex=mix(base,.229,t)
        g.wands.twig(twig,un(.012,.029),5,'kink',(stem_flex,.473),phase,.233)
        vitality=clamp(load*un(.116,1.86),.0,1.327)
        for k in range(rng.randint(3,5)):
            r=.34+.658*(k+.62)/5
            long=un(.216,.717)
            v=axis(vec+side*un(-.47,.661)+d*un(-.28,.6)+drift(.281,.27,.39))
            plume(g,arc(twig,r),v,long,un(.171,.961),mix(stem_flex,.473,r),age,phase,vitality*un(.04,1.123))
        plume(g,tip,vec,.317,un(.56,1.636),.473,age,phase,vitality)
        if rf()<.686:
            bend1=arc(twig,.43)
            limb=axis(d+side*un(-.88,-.41)+Y*.42)
            limb2=bend1+limb*un(.49,.897)+Y*.153
            v=curve(bend1,bend1+limb*.338,limb2+Y*.128,limb2,3)
            g.wands.twig(v,.0131,4,'kink',(mix(stem_flex,.473,.43),.56),phase,.19)
            plume(g,limb2,limb,.431,un(.391,.786),.56,age,phase,vitality*.46)

def birch_head(g,p,r,n,at,age,load):
    for j in range(n):
        t=at+(1.-at)*(j+rf()*.857)/n
        origin=arc(p,t)
        d=horizontal(j*2.392+un(-.419,.387))
        power=sin(pi*(t-.047))**.726
        thickness=un(.297,.574)*r*mix(1.,.276,t)
        upward=un(.431,1.893)*(.761+t)
        length=un(1.323,3.911)*power
        burst=clamp(un(-.33,.68)+load,0,1.17)
        birch_branch(g,origin,d,length,thickness,upward,t*.121,clamp(age+un(-.211,.216),.016,.983),burst)

def birch(index):
    rng.seed(71493+index*491)
    g=Stand("B"+str(index))
    r=[.244,.179,.217,.279][index]
    h=[11.721,9.44,14.61,8.361][index]
    lean=[X*.817+Z*.26,-X*1.173+Z*.627,Z*1.784-X*1.301,X*1.722-Z*.163][index]
    age=[.66,.47,.851,.371][index]
    load=[.397,.661,.183,.026][index]
    start=O-Y*.226
    knots=[start,Y*.134,Y*1.83+drift(.09,.0,.09),
           Y*(.327*h)+lean*.23+drift(.187,.141,.32),
           Y*(.469*h)+lean*.629+drift(.237,.098,.212),
           Y*(.633*h)+lean*.728+drift(.319,.171,.224),
           Y*(.826*h)+lean*.989+drift(.228,.091,.384),Y*h+lean]
    p,rad=join(knots,[r*v for v in [1.731,1.113,.961,.781,.721,.558,.344,.124 if index!=3 else .25]],5,.0173)
    g.bole.limb(p,rad,18,'birchskin',(0.,.137),.47,twist=.437,rough=.126)
    g.walk(p,rad)
    foot(g.bole,r,11,'burr')
    for j in range(21):
        i=rng.randint(5,24)
        t=rf();a=p[i].lerp(p[i+1],t)
        d=axis(p[i+1]-p[i])
        phi=un(0,tau)
        if j%3==2:
            paper(g.bole,a,d,rad[i],phi,un(.027,.121))
        else:
            scar(g.bole,a,d,rad[i],un(.018,.062),phi,.014)
    for j in range(5+index*2):
        t=un(.327,.851)
        q=arc(p,t)
        d=horizontal(j*2.327)+Y*un(.176,1.187)
        length=un(.181,.587)
        size=un(.026,.058)
        a=q+axis(d)*length
        g.bole.twig([q,q.lerp(a,.496)+drift(.021,.017,.024),a],size,9,'burr',(t*.123,t*.141),.47,.48)
        saw(g.bole,a,axis(d),size*.624,7,height=.022)
    birch_head(g,p,r,[15,15,21,6][index],.397 if index!=3 else .472,age,load)
    if index in (0,1):
        split=arc(p,.447 if index==0 else .359)
        axis1=axis(horizontal(2.729-index*2.365)*2.913+Y*h*.491)
        fork=split+axis1*(h*.617)
        stem=bend(curve(split,split+axis1*(.263*h),fork-Y*2.163,fork,16),.081)
        g.bole.twig(stem,r*.611,12,'birchskin',(.046,.131),.617,.13)
        birch_head(g,stem,r*.623,7,.217,age,.369)
    if index==3:saw(g.bole,p[-1],axis(p[-1]-p[-2]),rad[-1],13,height=.157)
    return g

def save_wood(name,trees):
    reset()
    shapes=[];walk={}
    for tree in trees:
        walk[tree.key]=tree.axes
        for b in tree.items():
            shapes.append(b)
            print(b.name,len(b.pts),'verts',sum(len(p)-2 for p in b.polys),'faces')
    export(name,shapes)
    file=root/'Source'/'graphics'/(name+'.gd')
    file.write_text('extends RefCounted\n# Rounded trunk axes. Generated with the matching mesh library.\nconst SEGMENTS='+json.dumps(walk,indent=1)+'\n','utf8')

if __name__=="__main__":
    save_wood('betula',[birch(i) for i in range(4)])