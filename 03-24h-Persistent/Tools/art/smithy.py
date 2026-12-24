"""Hand-shaped Zaton view models. Detail paths are in millimetres, Y up,
the camera is on the +Z side. Colours carry abrasion, AO and cloth depth."""
from forge import *
from finish import finish
from math import atan2,exp,acos,radians
colors.update(dict(navy='293744',rib='3d4451',gunblack='191b1d',nickel='787a75',
    ochre='a3743c',firebrass='cb9150',marina='423a32',darkbay='1d2027',strapred='90342a',
    seamred='c35c41',hemred='571f1e',capsule='fb993b',pilotbeam='ffdc7f',cordovan='563825',
    welting='ab7247',hardrubber='211e1a',cool='484c54'))
def mm(p):return V(p)*.001
def polar2(a):return V((cos(a),sin(a)))
def arc(a,b,nsteps):return [a+(b-a)*t/nsteps for t in range(nsteps+1)]
def rounded_profile(l,r,t,b,n=5):
    """clockwise corners viewed in right/up coordinates"""
    out=[]
    for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        rad=b if j>=2 else t
        for a in arc(j*pi*.5,(j+1)*pi*.5,n):
            out.append((sx*(l-rad)+cos(a)*rad,sy*(r-rad)+sin(a)*rad))
    return out

def cubic(a,b,c,d,n):
    a,b,c,d=map(V,[a,b,c,d])
    return [a*(1.-t)**3 + b*3*t*(1.-t)**2 + c*3*t*t*(1.-t) +d*t**3 for t in arc(0.,1.,n)]

def is_ccw(points):
    return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1]))>0

def contour(points,radii=0.,n=4):
    """Fillet a hand-drawn polygon, allowing both inward and outward curves."""
    r=[]
    for i,b in enumerate(points):
        b=V(b)
        prev,after=V(points[i-1])-b,V(points[(i+1)%len(points)])-b
        radius=radii if isinstance(radii,(int,float)) else radii[i]
        radius=min(radius,min(prev.length,after.length)*.487)
        if radius<.0001:
            r.append(b)
        else:
            p=b+prev.normalized()*radius
            q=b+after.normalized()*radius
            r.extend(p*(1-t)**2+2*b*t*(1-t)+q*t*t for t in arc(0.,1.,n))
    if not is_ccw(r):r.reverse()
    return r

class Metal(Part):
    def __init__(self,name,center=O,parent=None):
        super().__init__(name,mm(center),parent)
    def point(self,p,n=None,w=0.,ao=1.,extra=.5):
        return self.vert(mm(p),n,w,ao,extra)
    def block(self,p,size,k,rad=.0,m=None,wear=.94,steps=2,ao=1.):
        self.box(mm(p),mm(size),k,rad*.001,m,ao,wear,steps)
    def barrel(self,a,b,r,k,n=24,r2=None,lip=0.,ao=1.,wear=.91,**kw):
        self.tube(mm(a),mm(b),r*.001,k,n,r2=None if r2 is None else .001*r2,bevel=lip*.001,ao=ao,edge=wear,**kw)
    def rim(self,p,d,r,h,k,n=28,sides=8,**kw):
        self.torus(mm(p),d,r*.001,h*.001,k,n,sides,**kw)
    def bead(self,p,size,k,n=18,lats=10,m=None,ao=1.):
        self.orb(mm(p),mm(size),k,n,lats,m,ao)
    def trail(self,path,r,k,n=8,up=None,caps=True):
        self.path([mm(p) for p in path],r*.001,k,n,up,caps)
    def lathe(self,p,d,section,k,n=32,up=None,closed=False):
        """One section comprises [height, radius, wear, surface, occlusion].
        Height follows the axis. Increasing height winds the outside surface."""
        p,d=V(p),axis(d);u,v=perps(d,up)
        if closed:section=section+[section[0]]
        last=None
        for index,h in enumerate(section):
            w,r=h[:2]
            wear=h[2] if len(h)>2 else .0
            c=h[3] if len(h)>3 else k
            ao=h[4] if len(h)>4 else 1.
            b=section[index-1] if index>0 else (section[-2] if closed else h)
            a=section[index+1] if index<len(section)-1 else (section[1] if closed else h)
            g=V((a[0]-w,a[1]-r)).normalized()+V((w-b[0],r-b[1])).normalized()
            ids=[]
            for j in range(n):
                unit=u*cos(tau*j/n)+v*sin(tau*j/n)
                ids.append(self.point(p+d*w+unit*r,g.x*unit-g.y*d,wear,ao))
            if last:
                self.mat(c)
                self.connect([last,ids])
            last=ids
    def fastener(self,p,d,r=3.1,k='ochre',slot='gunblack',angle=None,flange=True):
        """A narrow cut in the head with two polished lips and a recessed collar."""
        p=V(p);d=axis(d)
        if flange:
            self.barrel(p-d*r*.36,p+d*r*.085,r*1.35,'gunblack',18,lip=.11*r,ao=.64)
            self.rim(p+d*.07*r,d,r*1.174,.117*r,k,21,6,ao=.77)
        self.barrel(p-d*r*.18,p+d*r*.38,r,k,24,lip=r*.194,ao=.92,wear=.85)
        u,v=perps(d)
        a=R.random()*pi if angle is None else angle
        tangent=u*cos(a)+v*sin(a)
        side=d.cross(tangent)
        m=Matrix([tangent,side,d]).transposed()
        self.block(p+d*r*.374,(r*1.881,r*.266,.123*r),slot,r*.05,m,.03,1,.21)
        for s in (-1,1):
            o=p+d*r*.385+side*(s*.154*r)
            self.barrel(o-tangent*.839*r,o+tangent*.839*r,r*.041,k,6,caps=False)
    def face2(self,p,d,right,pts,k,thick=1.,b=.21,radii=.0,n=4,edge=.82,ao=1.):
        """Thin rounded relief panel, one polygon extruded along its normal."""
        if not isinstance(pts,list):pts=list(pts)
        coords=contour(pts,radii,n)
        p,d=V(p),axis(d);u,v=perps(d,right)
        b=min(b,thick*.47)
        self.mat(k)
        ring=[]
        normals=[]
        for i,a in enumerate(coords):
            prev=(a-coords[i-1]).normalized()
            nextv=(coords[(i+1)%len(coords)]-a).normalized()
            t=(prev+nextv).normalized()
            outer=axis(t.y*u-t.x*v)
            normals.append((outer,max(.316,nextv.dot(t))))
        loops=[(-thick,0.,0.,.04),(-b,0.,0.,.12*edge),(-.24*b,.3*b,.76,edge),(0,b,1.,.31*edge),(0,b*1.291,1.,0.)]
        for h,inset,w,g in loops:
            ids=[]
            for a,(o,shrink) in zip(coords,normals):
                normal=axis(o*sqrt(max(.0,1.-w*w))+d*w)
                ids.append(self.point(p+a.x*u+a.y*v+h*d-o*(inset/shrink),normal,g,ao))
            ring.append(ids)
        self.connect(ring)
        self.face(*ring[-1])
        self.face(*ring[0][::-1])
    def inset(self,p,d,right,width,height,r,k,depth=3.,plate='gunblack'):
        """Pressed narrow oval recess and bone-deep rim on a flat plane."""
        p,d=V(p),axis(d)
        u,v=perps(d,right)
        prev=None
        for extra,lift,w,ao,key in [(1.26,-.37,.0,1.,k),(.86,.43,.21,1.,k),(.28,.564,.756,1.,k),(.0,.211,.19,.81,k),(-.167,.098,.0,.253,plate)]:
            row=[]
            for j,(x,y) in enumerate(rounded_profile(width*.5+extra,height*.5+extra,r+extra,r+extra,4)):
                row.append(self.point(p+d*lift+x*u+y*v,d,w,ao))
            if prev:
                self.mat(key)
                self.connect([prev,row])
            prev=row
        self.face(*prev)
    def gem(self,p,d,r=4.,brass='ochre',glass='capsule',core='pilotbeam',n=32):
        p=V(p);d=axis(d)
        self.barrel(p-d*.86*r,p+d*.39*r,r*1.371,'gunblack',n,lip=r*.19,ao=.61)
        scale=[(-.36,1.272,.13),(.23,1.286,.42),(.37,1.217,.776),(.4,1.083,.154),(.277,.963,.3),(-.31,.953,.0)]
        self.lathe(p,d,[(a*r,b*r,w) for a,b,w in scale],brass,n,closed=True)
        self.rim(p+d*r*.354,d,r*.91,r*.097,'marina',n,7,ao=.73)
        u,v=perps(d)
        m=Matrix([u,v,d]).transposed()
        self.bead(p+d*r*.149,(r*.889,r*.889,r*.526),glass,n,15,m)
        self.bead(p+d*r*.596,(r*.49,r*.49,r*.184),core,n,8,m)
