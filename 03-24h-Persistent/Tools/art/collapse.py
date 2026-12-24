"""Two asymmetric failed spans, cut leaves of web plate, broken rails and sleepers."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from spanwork import *

def cubic(a,b,c,d,steps=12):
    a,b,c,d=V(a),V(b),V(c),V(d)
    return [a*(1.-t)**3+b*3.*t*(1.-t)**2+c*3.*t*t*(1.-t)+d*t**3 for t in (i/steps for i in range(steps+1))]
def smoothline(pts,r=.553):
    return rounded_line([V(p) for p in pts],r,4)

class Failure(Assembly):
    def __init__(self,right):
        super().__init__(0)
        self.right=right
        self.s=-1 if right else 1
        self.new='South' if right else 'North'
        self.rr=random.Random(41654 if right else 2974)
        self.b=Part('Break'+self.new)
        self.fast=Part('Heads'+self.new)

    def swept_section(self,centres,outline,mat,roll=.0,shred=.0,guide=Z):
        """Transport a polygonal cross section over the bent neutral axis.
        Every leaf ends on a slightly different tear plane."""
        b=self.b
        length=len(centres)
        shifts=[self.rr.uniform(-shred,shred) for v in outline]
        frames=[]
        for i,p in enumerate(centres):
            t=i/(length-1)
            u,v,d,_=self.basis(centres[max(0,i-1)],centres[min(length-1,i+1)],guide)
            m=spin(u,roll*t**2)
            v=m@v;d=m@d
            frames.append((u,v,d))
        # One strip per flange/web face keeps the crease when exporting.
        for j,(s1,t1) in enumerate(outline):
            k=(j+1)%len(outline)
            s2,t2=outline[k]
            verts=[]
            b.mat(mat)
            for i,p in enumerate(centres):
                u,v,d=frames[i]
                tangent=(s2-s1)*v+(t2-t1)*d
                normal=tangent.cross(u).normalized()
                start=shifts[j] if i==length-1 else .0
                end=shifts[k] if i==length-1 else .0
                a=b.vert(p+v*s1+d*t1+u*start,normal,.412)
                c=b.vert(p+v*s2+d*t2+u*end,normal,.412)
                verts.append([a,c])
            b.connect(verts,False)
        b.mat('nickel' if shred else mat)
        for i,phase in [(0,-1),(-1,1)]:
            p=centres[i]
            u,v,d=frames[i]
            ids=[b.vert(p+v*s+d*t+u*(shifts[j] if i==-1 else .0),u*phase,.52) for j,(s,t) in enumerate(outline)]
            b.face(*ids[::phase])
        return frames

    def crack(self,path,height,gauge,mat='steelbeam',roll=.0,leaves=True,guide=Z):
        h=height*.5;w=gauge*.5
        a=.748*h;c=.267*w
        # (height, web offset), orthogonal to the path.
        outline=[(h,-w),(h,w),(a,w),(a,c),(-a,c),(-a,w),(-h,w),(-h,-w),(-a,-w),(-a,-c),(a,-c),(a,-w)]
        rr=self.rr
        frames=self.swept_section(path,outline,mat,roll,height*.469,guide)
        if leaves:
            u,v,d=frames[-1]
            for j in range(rr.randint(3,6)):
                y=rr.uniform(-.88,.88)
                a=path[-1]+v*h*y+d*w*rr.uniform(-.233,.233)-u*height*.374
                k=height*rr.uniform(.44,1.67)
                b=a+u*k*.624+d*k*.107
                c=a+u*k+v*k*rr.uniform(-.41,.56)+d*k*rr.uniform(-.49,.53)
                tip=c+u*k*rr.uniform(.039,.552)-Y*.14
                leaf=[(-.089*h,-.247*w),(.191*h,-.247*w),(.191*h,.213*w),(-.089*h,.213*w)]
                self.swept_section([a,b,c,tip],leaf,rr.choice(['foundry','flange','steelbeam']),rr.uniform(-1.3,1.3),height*.17,guide)

    def beam_path(self,pts,h,w,k,roll=.0,leaves=True):
        self.crack(smoothline([V((x*self.s,y,z)) for x,y,z in pts]),h,w,k,roll,leaves)
    def girder(self,x,y,z):
        j=1. if self.right else .0
        # The lower chord buckled at a floor beam. The downstream truss has
        # rolled out and down, lending the opening a distinct silhouette.
        crawl=max(.0,x-(5.392 if self.right else 6.676))
        curve=crawl*(1.22 if self.right else 1.)
        delta=max(.0,x-3.816)*.071
        drop=(.017*curve*curve+.061*crawl+delta)*(.782+.057*z+.057*j)
        yaw=.0051*curve*curve*(.66 if z<0 else 1.)*(-1 if self.right else 1)
        return V((self.s*(x-.181*drop),y-drop,z+yaw+.041*delta))
    def half(self):
        for k in (-1,1):
            z=k*FOOT
            side=k
            span=([15.786,14.861] if self.right else [11.77,17.425])[int(k>0)]
            heel=self.girder(.167,LOW,z)
            apex=V((GAP*self.s,HIGH-.14 if not self.right else HIGH-.423,z+.229*k))
            self.I(heel,apex,.858,.741,'redlead',fasten=k>0)
            self.shoe(heel,k,False,True)
            self.shoe(apex,k,True,True)
            q=self.girder(GAP,LOW,z)
            self.shoe(q,k)
            self.I(q,apex,.557,.615,'redlead',fasten=k>0)
            punch=self.girder(GAP*2.,LOW,z)
            self.shoe(punch,k)
            self.lattice(apex,punch,.591,.558,scale=.117)
            for j in range(2):
                points=[]
                n=24
                for i in range(n+1):
                    x=.161+(span-.161)*i/n
                    points.append(self.girder(x,12.858 if j==0 else LOW,z))
                if j==0 and k>0 and not self.right:
                    last=points[-1]
                    points+=smoothline([last,last+V((.647,-.59,.316)),last+V((1.576,-2.613,.546)),last+V((2.394,-4.731,1.204))])[1:]
                self.crack(points,1.332 if j==0 else .707,.735,'foundry' if j==0 else 'flange',(1. if j>0 else -.73)*(.923 if k>0 else .583))
            for j in range(1,6):
                x=GAP*.5*j
                if x>span-.182:break
                p=self.girder(x,12.991,z)
                self.b.box(p,(.179,1.229,.834),'flange',rot=spin(Z,-.026*max(x-6.,0.)*self.s))


            h=HIGH-.413 if self.right else HIGH-.14
            if self.right:
                if k<0:
                    last=(17.176,16.865,z-1.189)
                    curve=[(GAP,h,z+side*.229),(11.79,22.731,z-.962),(14.967,20.459,z-1.944),last]
                else:
                    last=(14.671,20.662,z-.776)
                    curve=[(GAP,h,z+side*.229),(12.181,23.844,z+.028),(13.711,22.957,z-.267),last]
            else:
                if k<0:
                    last=(16.831,21.955,z-.419)
                    curve=[(GAP,h,z+side*.229),(11.911,h,z),(14.851,23.651,z-1.041),last]
                else:
                    last=(19.926,18.632,z+1.692)
                    curve=[(GAP,h,z+side*.229),(11.43,h,z+.414),(16.496,22.794,z+.676),(19.121,20.719,z+1.094),last]
            self.beam_path(curve,.712,.744,'redlead',.321*k)
            node=V((curve[1][0]*self.s,curve[1][1],curve[1][2]))
            self.shoe(node,k,True)
            if k>0 and not self.right:
                self.lattice(punch,node,.612,.586,scale=.13)
            else:
                self.crack(smoothline([node,node-Y*2.381,node+V((.614*self.s,-4.468,.553*k)),node+V((2.771*self.s,-5.496,-.634*k))]),.551,.513,'redlead',.84*k)
                self.crack(smoothline([punch,punch+Y*.643,punch+V((-.537*self.s,2.786,.474*k))]),.537,.46,'foundry',-.931*k)
            if not self.right and k>0:
                q=V((16.496,22.794,z+.676))
                self.lattice(punch,q,.486,.421,scale=.122)
                self.shoe(q,1,True)
                self.beam_path([(16.496,22.794,z+.676),(16.524,18.413,z+.284),(17.078,16.431,z-.376)],.394,.391,'steelbeam',-.431,False)
            elif self.right and k<0:
                q=V((-14.967,20.459,z-1.944))
                self.lattice(punch,q,.495,.392,scale=.117)
            if self.right and k>0:
                # The last triangular panel folded almost vertically through
                # the lower chord. A remaining diagonal catches its weight.
                arm=V((-20.341,3.588,z-1.811))
                q=self.girder(14.55,LOW,z)
                self.lattice(q,arm,.626,.661,scale=.157)
                self.shoe(arm,1,True)
                self.crack(smoothline([arm,arm+V((-.853,-.551,.334)),arm+V((-1.117,-2.116,.982))]),.514,.527,'flange',1.112)
                self.beam_path([(13.711,22.957,z-.267),(17.488,17.386,z-.907),(19.32,13.111,z-1.094)],.541,.473,'steelbeam',.947)
        a=V((GAP*self.s,HIGH-.274,0))
        self.I(a-FRONT-Z*.229,a+FRONT+Z*.229,.551,.517,'steelbeam',X)
        self.I(a-Y*.836-FRONT,a-Y*.836+FRONT,.312,.401,'redlead',X)
        for k in (-1,1):
            self.rod(a+FRONT*k-Y*2.241,a+FRONT*k-Z*2.449*k,.221,.291,'steelbeam',X)
            self.rod(a+FRONT*k,a-FRONT*k+X*self.s*GAP-Y*(.127 if k>0 else 1.029),.181,.123,'foundry',Y)


    def deck(self):
        rr=self.rr
        for j in range(6):
            x=.32 if j==0 else GAP*.5*j
            if j<5 or self.right:
                a=self.girder(x,12.933,-FOOT)
                c=self.girder(x,12.933,FOOT)
                self.I(a,c,1.116 if j%2==0 else .786,.513,'foundry',X)
                if j%2==0:
                    q=self.girder(x-GAP,12.289,-FOOT)
                    if j>0:self.rod(c-Y*.644,q,.134,.159,'metalroad',Y)
            else:
                q=self.girder(x,12.933,FOOT)
                self.crack(smoothline([q,q-Z*2.381,q+V((.141,-.861,-3.483)),q+V((.661,-4.829,-5.063))]),.791,.39,'steelbeam',.826,guide=X)
        for k in (-1,1):
            track=2.02*k
            length=([12.476,15.46] if self.right else [14.41,17.33])[int(k>0)]
            for side in (-1,1):
                z=track+side*.758
                h=14.092
                distance=length+rr.uniform(-1.551,.861)
                points=[self.girder(.138+(distance-.138)*i/18.,13.394,z) for i in range(19)]
                self.crack(points,.633,.374,'foundry',rr.uniform(-.857,.998),False)
                points=[self.girder(length*i/31.,h,z) for i in range(32)]
                q=points[-1]
                width=rr.uniform(-.582,.311)
                end_x=rr.uniform(2.84,4.677) if self.right else rr.uniform(3.43,5.417)
                end_y=rr.uniform(4.137,7.344)
                arc=cubic(q,q+V((self.s*2.1,-.971,width)),q+V((self.s*end_x,-3.133,width*2.)),q+V((self.s*(end_x+.489),-end_y,width*2.748)),15)
                points+=arc[1:]
                self.crack(points,.214,.166,'metalroad',-.491*k,.0)
                c=[p+Y*.102 for p in points[:-2]]
                self.swept_section(c,[(-.031,-.108),(.031,-.108),(.031,.108),(-.031,.108)],'nickel',-.4*k,.117)
            for i in range(32):
                x=.32+.64*i
                if x>length:break
                if x>11.8 and rr.random()<.232:continue
                a=self.girder(x,13.859,track-.0)
                rot=spin(X,-.0121*x)*spin(Z,-.0331*max(x-5.988,.0)*self.s)
                if x>12.:rot=rot@spin(Y,rr.uniform(-.214,.244))
                self.b.box(a,(.283,.214,2.964),'tracktie',rot=rot)
            last=self.girder(length,13.871,track)
            for j in range(3 if k==1 else 2):
                x=1.173+j*.879
                q=last+V((self.s*x,-x*(.629+j*.0875),.181))
                frame=spin(Z,-.792*self.s)@spin(Y,rr.uniform(-.154,.154))@spin(X,rr.uniform(-.23,.29))
                self.b.box(q,(.288,.216,2.963 if j==0 else 2.317),'tracktie',rot=frame)
        # One loose timber wedged between the bent bottom chord and rail.
        a=self.girder(13.46,12.646,3.271)
        self.b.box(a,(.31,.29,3.193),'tracktie',rot=spin(X,1.348)@spin(Y,1.036))
        self.rod(a-Z*1.14,a+V((-.867,1.371,-.91)),.081,.075,'metalroad',X)
    def toe_path(self):
        for k in (-1,1):
            end=(14.991 if self.right else 18.274) if k>0 else 12.97
            z=(FOOT+1.085)*k
            height=13.181
            for y in (.0,.497,1.113):
                line=[self.girder(x*end/24.,height+y,z) for x in range(25)]
                if y>.12:
                    q=line[-1]
                    line.extend([q+V((.791*self.s,-.142,.374)),q+V((1.951*self.s,-.638,-.214)),q+V((2.546*self.s,-2.636,.078))])
                    self.b.path(line,.046 if y>1. else .03,'strut',6,Z)
                else:self.crack(line,.201,.163,'redlead',1.125,False)
            for i in range(11):
                x=GAP/3.*i
                if x>end:break
                a=self.girder(x,height,z)
                b=self.girder(x,height+1.1,z)
                if x>12.:b+=V((.169*self.s,.017,k*.184))
                self.rod(a,b,.076,.073,'redlead')
                self.rod(a,a-Y*.113-Z*1.143*k,.116,.147,'steelbeam',X)
                self.rod(a-Y*.103,a-Y*.831-Z*1.024*k,.133,.119,'foundry',X)
                if x+.9<end:
                    self.rod(a-Z*.39*k,self.girder(x+GAP/3.,height,z)-Z*.38*k,.07,.813,'metalroad')
    def build(self):
        self.half()
        self.deck()
        self.toe_path()
        return [self.b,self.fast]
if __name__=="__main__":
    library('collapse',[lambda:Failure(False).build(),lambda:Failure(True).build()],.421,23)
