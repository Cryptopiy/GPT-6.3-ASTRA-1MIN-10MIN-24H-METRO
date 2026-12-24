"""Hand built Warren river spans in three levels of detail.
The spaces in the diagonals, maintenance gallery and portal frames are real.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from viaduct import *
colors.update(dict(tracktie='544136',flange='763925',sleeve='493f38',bolt='bf6241',metalroad='483f3c',nickel='998570'))
FRONT=Z*FOOT
W=FOOT*2.
class Assembly:
    def __init__(self,lod,prefix='Span'):
        self.lod=lod
        self.b=Part(prefix+str(lod))
        self.fast=Part(prefix+'Rivets'+str(lod))
        self.rr=random.Random(47932)

    @staticmethod
    def basis(a,c,normal):
        u=(c-a).normalized()
        v=normal.cross(u).normalized()
        w=u.cross(v)
        return u,v,w,Matrix((u,v,w)).transposed()

    def pin(self,p,u,v,d,r=.054,key='bolt'):
        if self.lod>0:return
        f=self.fast
        f.mat(key)
        head=f.vert(p+d*(r*.54),d,.06)
        rim=[]
        for i in range(6):
            t=tau*i/6.
            normal=u*cos(t)+v*sin(t)
            rim.append(f.vert(p+r*normal,d*.38+normal,.37))
        for i in range(6):
            f.face(head,rim[i],rim[(i+1)%6])

    def rod(self,a,c,h,z,key='steelbeam',normal=Z,shade=1.,margin=.0):
        a,c=V(a),V(c)
        self.b.box(a.lerp(c,.5),((c-a).length+margin*2,h,z),key,rot=self.basis(a,c,normal)[3],ao=shade)

    def I(self,a,c,h,z,key='steelbeam',normal=Z,shade=1.,margin=.0,fasten=False):
        a,c=V(a),V(c)
        u,v,w,orient=self.basis(a,c,normal)
        p=a.lerp(c,.5)
        length=(c-a).length+margin*2
        if self.lod>0:
            self.b.box(p,(length,h,z),key,rot=orient,ao=shade)
            return
        flange=min(.127,h*.141)
        self.b.box(p,(length,h-.934*flange,z*.311),key,rot=orient,ao=shade*.78)
        for k in (-1,1):
            self.b.box(p+v*((h-flange)*.5*k),(length,flange,z),'flange' if key!='foundry' else key,rot=orient,ao=shade)
        if fasten and normal==Z:
            p0=a+w*(z*.156+.002)
            n=max(1,int((c-a).length/.348))
            for j in range(1,n):
                q=p0.lerp(p0+(c-a),j/n)
                for k in (-1,1):
                    self.pin(q+v*(h*.248*k),u,v,w,.043)
    def lattice(self,a,c,width,deep,face=Z,scale=.117,steel='redlead'):
        a,c=V(a),V(c)
        if self.lod>0:
            return self.rod(a,c,width*.837,deep,steel,normal=face)
        u,v,w,m=self.basis(a,c,face)
        for s in (-1,1):
            q=v*((width-scale)*.5*s)
            self.rod(a+q,c+q,scale,deep,steel,normal=w,margin=.027)
        d=(c-a).length
        n=2*max(2,round(d/(width*1.52)))
        # Spot-welded flat bars run along the outside, the narrow returns
        # on the channel keep the underside in shadow.
        side=(deep-.032)*.5
        for i in range(n):
            x1=d*i/n
            x2=d*(i+1)/n
            across=v*(width*.5-scale*.49)*(1 if i%2==0 else -1)
            p=a+u*x1+across
            q=a+u*x2-across
            self.rod(p+w*side,q+w*side,.066,.049,'flange',w,.853,.024)
            if i%2==0:
                self.pin(p+w*(side+.031),u,v,w,.046)
        for s in (-1,1):
            q=v*(width*.5-scale*.753)*s-w*side
            self.rod(a+q,c+q,scale*1.474,.062,'flange',w,.87)

    def plate(self,p,u,v,outline,key='redlead',t=.087):
        b=self.b
        d=u.cross(v)
        b.mat(key)
        verts=[p+u*x+v*y for x,y in outline]
        b.face(*[b.vert(q,d,.22) for q in verts])
        b.face(*[b.vert(q-d*t,-d,.09) for q in reversed(verts)])
        for i,q in enumerate(verts):
            r=verts[(i+1)%len(verts)]
            n=(r-q).cross(d).normalized()
            b.face(*[b.vert(z,n,.51) for z in [q,q-d*t,r-d*t,r]])
    def shoe(self,p,side=1,top=False,portal=False):
        if self.lod>=2:return
        if self.lod==1:
            self.b.box(p,(1.573,1.204,.793),'steelbeam')
            return
        # Thick overlapping end plates carry riveted seams at each panel point.
        width=1.36 if portal else 1.046
        y=-1. if top else 1.
        points=[(-width,-.439),(width,-.439),(width,.293),(.614,.959),(.39,1.261),(-.39,1.261),(-.614,.959),(-width,.293)]
        if y<0:points=[(x,-z) for x,z in reversed(points)]
        for s in [side,-side]:
            q=p+Z*(.443*s)
            self.plate(q,X*s,Y,points,'redlead' if side==s else 'steelbeam',.108)
            # Rivets only on the outward plates on the lower chord.
            if s!=1:continue
            for row in [-.302,-.073,.164]:
                for j in range(8):
                    self.pin(q+X*(width-.13)*(2*j/7.-1.)+Y*row*y,X,Y,Z,.058)
            for x in [-.331,-.112,.112,.331]:
                for j in range(3):
                    self.pin(q+X*x+Y*(.449+.269*j)*y,X,Y,Z,.061)
            for k in [-1,1]:
                for j in range(3):
                    self.pin(q+X*k*(.885-.144*j)+Y*y*(.289+.238*j),X,Y,Z,.051)


    def lower(self):
        for s in (-1,1):
            rail=Z*FOOT*s
            self.I(rail+V((.129,12.858,0)),rail+V((SPAN-.129,12.858,0)),1.336,.749,'foundry',fasten=s==1)
            self.I(rail+V((.129,LOW,0)),rail+V((SPAN-.129,LOW,0)),.717,.71,'redlead',fasten=s==1)
            for x in [j*GAP for j in range(1,BEAMS)]:
                self.b.box(rail+V((x,12.895,0)),(.181,1.278,.826),'flange')
        if self.lod>=2:
            self.b.box((SPAN*.5,13.366,.0),(SPAN,.611,W),'foundry')
            return
        for j in range(BEAMS*2+1):
            x=.329+j*(SPAN-.658)/(BEAMS*2)
            a=V((x,12.993,0))
            self.I(a-FRONT,a+FRONT,1.126 if j%2==0 else .798,.514,'foundry',X)
            if j%2==0:
                for s in (-1,1):
                    q=a+Z*(FOOT-.835)*s
                    self.rod(q,q+Z*.814*s+Y*.643,.314,.273,'foundry',X)
        if self.lod==1:
            self.b.box((SPAN*.5,13.614,.0),(SPAN,.419,6.789),'foundry')
            return
        for z in [s*(2.02+t*.758) for s in [-1,1] for t in [-1,1]]:
            self.I(V((.182,13.419,z)),V((SPAN-.182,13.419,z)),.642,.376,'foundry')
        for j in range(BEAMS):
            a=V((GAP*j,12.213,0))
            b=a+X*GAP
            self.rod(a-FRONT,b+FRONT,.117,.168,'metalroad',Y)
            self.rod(a+FRONT,b-FRONT,.117,.168,'metalroad',Y)

    def framework(self):
        for s in (-1,1):
            rail=Z*FOOT*s
            for i in range(BEAMS+1):
                at=rail+X*(GAP*i)
                self.shoe(at+Y*LOW,s,False,i==0 or i==BEAMS)
                if 0<i<BEAMS:
                    self.shoe(at+Y*HIGH,s,True,i in [1,BEAMS-1])
                    if i==1 or i==BEAMS-1 or i==6:
                        self.I(at+Y*LOW,at+Y*HIGH,.633,.637,'redlead',fasten=s==1)
                    else:
                        self.lattice(at+Y*LOW,at+Y*HIGH,.576,.574,scale=.117)
                if i<BEAMS:
                    a=at+Y*(LOW if i%2==0 else HIGH)
                    b=at+X*GAP+Y*(HIGH if i%2==0 else LOW)
                    if i in [0,BEAMS-1]:
                        self.I(a,b,.863,.749,'redlead',fasten=s==1)
                    elif i in [1,4,7,10]:
                        self.I(a,b,.491,.541,'steelbeam',fasten=s==1)
                    else:
                        self.lattice(a,b,.598,.533,scale=.139)
            self.I(rail+V((GAP,HIGH,0)),rail+V((SPAN-GAP,HIGH,0)),.691,.713,'redlead',fasten=s==1)
            if self.lod==0:
                for i in range(1,BEAMS):
                    q=rail+V((i*GAP,HIGH,0))
                    self.b.box(q+Y*.361,(1.61,.102,.794),'redlead')
        # Cross-frame at every node. The four corners of each open portal
        # are haunched; all diagonal checks pass above the contact system.
        for i in range(1,BEAMS):
            q=V((GAP*i,HIGH-.07,0))
            self.I(q-FRONT,q+FRONT,.469,.472,'steelbeam',X)
            if self.lod>=2:continue
            for k in (-1,1):
                a=q+Z*FOOT*k
                self.I(a-Y*2.35,a-Z*1.683*k,.328,.318,'steelbeam',X)
                if i!=BEAMS-1:
                    self.rod(a,a+X*GAP-Z*W*k,.174,.134,'steelbeam',Y)
                if i in [1,BEAMS-1]:
                    self.rod(a-Y*.699,a-Z*3.1*k,.233,.267,'redlead',X)
                    self.rod(a-Y*.211,a-Y*.759-Z*3.1*k,.168,.184,'steelbeam',X)
            if i in [1,BEAMS-1]:
                a=q-Y*.731
                self.I(a-FRONT,a+FRONT,.312,.401,'redlead',X)
                for k in range(14):
                    p=a+Z*(k*W/14.-FOOT)
                    self.rod(p,p+Z*(W/28.)+Y*.722,.106,.114,'redlead',X)
                    self.rod(p+Z*(W/28.)+Y*.722,p+Z*(W/14.),.106,.114,'redlead',X)
    def sleepers(self):
        if self.lod>=2:return
        for s in (-1,1):
            offset=2.02*s
            for k in (-1,1):
                z=offset+.758*k
                self.b.box((SPAN/2,14.055,z),(SPAN,.197,.159),'metalroad')
                if self.lod==0:
                    self.b.box((SPAN/2,14.156,z),(SPAN,.043,.203),'nickel')
                self.b.box((SPAN/2,14.061,z-.264*k),(SPAN,.167,.136),'foundry')
            if self.lod==0:
                count=107
                for i in range(count):
                    x=SPAN*(i+.5)/count
                    self.b.box((x,13.854,offset),(.287,.227,2.964),'tracktie')
    def walk(self):
        if self.lod>=2:return
        for s in (-1,1):
            bottom=13.181
            depth=FOOT+1.085
            self.b.box((SPAN*.5,bottom-.052,s*depth),(SPAN-.076,.172,.158),'steelbeam')
            self.b.box((SPAN*.5,bottom,s*(depth-.357)),(SPAN-.084,.063,.862),'metalroad')
            self.b.box((SPAN*.5,bottom+1.086,s*depth),(SPAN,.062,.065),'strut')
            if self.lod==0:self.b.box((SPAN*.5,bottom+.513,s*depth),(SPAN,.041,.046),'steelbeam')
            for j in range(BEAMS*(2 if self.lod else 3)+1):
                x=j*GAP/(2 if self.lod else 3)
                q=V((x,bottom,depth*s))
                self.b.box(q+Y*.518,(.068,1.174,.072),'redlead')
                if self.lod==0:
                    self.b.box(q-Y*.097-Z*.47*s,(.153,.146,1.167),'steelbeam')
                    self.rod(q-Y*.129,q-Z*.994*s-Y*.94,.119,.133,'steelbeam',X)
                    for k in [-.067,.067]:
                        self.pin(q-Z*(-.046*s)+Y*k,X*s,Y,Z*s,.041)
    def build(self):
        self.lower()
        self.framework()
        self.sleepers()
        self.walk()
        return [self.b,self.fast] if self.fast.pts else self.b
def full_span():return Assembly(0).build()
def middle_span():return Assembly(1).build()
def far_span():return Assembly(2).build()
if __name__=="__main__":
    library('spanwork',[full_span,middle_span,far_span],.533,22)
