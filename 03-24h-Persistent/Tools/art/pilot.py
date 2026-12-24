"""The signalman's sidearm. The geometry follows the blue cast skin,
winged anchor, narrow port lights and tied red bands of study 25."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from smithy import *

# z, half width, top, lower edge, vertical shoulder radius
FORM=[(-249.,34.,59.,8.,12.5),(-248.6,35.9,60.9,7.,12.8),(-247.1,37.5,62.6,5.94,12.9),
      (-244.9,38.341,63.74,5.72,13.07),(-241.,38.67,64.12,5.62,13.22),
      (-225.,38.67,64.12,5.62,13.22),(-207.,38.71,64.27,5.54,13.27),
      (-194.,38.79,64.39,5.4,13.49),(-166,38.94,64.5,5.2,13.5),
      (-127.,39.,64.5,5.2,13.5),(-110.,39.,64.5,5.2,13.5),(-95.,39.,64.5,5.2,13.5),
      (-88.,39.,64.5,4.7,13.5),(-84.,39.,64.5,3.8,13.5),(-81.,39.,64.5,2.1,13.5),
      (-78.,39.,64.5,-1.7,13.5),(-75.,39.,64.5,-4.7,13.5),(-71.,39.,64.5,-5.7,13.5),
      (-63.,39.,64.5,-5.7,13.5),(-52.,39.,64.5,-5.7,13.5),(-42.,39.,64.5,-5.7,13.5),
      (-36.,39.,64.5,-5.7,13.5),(-24.,39.,64.5,-5.7,13.5),(-12.,39.,64.5,-5.7,13.5),
      (0.,39.,64.5,-5.7,13.5),(12.,39.,64.5,-5.7,13.5),(24.,39.,64.5,-5.7,13.5),
      (30.,38.87,64.,-5.7,13.4),(36.,38.75,62.5,-5.7,13.2),(43.,38.34,59.15,-5.7,12.73),
      (48.,37.91,55.25,-5.7,12.43),(52.,37.44,50.737,-5.7,11.44),
      (55.,36.892,45.536,-5.7,10.82),(57.1,36.211,39.625,-5.651,9.163),
      (58.2,35.211,36.548,-5.25,8.284),(59.17,33.871,34.822,-4.55,7.99),
      (59.62,32.313,33.568,-3.18,7.14),(59.88,30.612,32.73,-1.72,6.53)]

def cross(w,t,b,r):
    # Constant sample count. Two vertical strips remain planar at the vents.
    pts=[]
    for j in range(4):
        sx=1 if j in (0,3) else -1
        sy=1 if j in (0,1) else -1
        rad=r if sy>0 else 3.8
        bottom=b if sy<0 else t
        for f in arc(0.,1.,7):
            a=pi*.5*(f+j)
            worn=sin(f*pi)**1.11*(.566 if sy>0 else .927)
            pts.append((sx*(w-rad)+cos(a)*rad,bottom-sy*rad+sin(a)*rad,worn))
    return pts

def side_vents(obj,s,z1,z2):
    # A strip with a real blind opening. The centre wall is 5.2 mm below
    # the surface. The two radii make the inside a little tighter.
    u=-s*Z
    v=Y
    d=X*s
    c=d*39+Z*((z1+z2)*.5)+Y*24.55
    section=[(6.,26.45,0.,0.,.01,1.,'navy'),(4.23,21.5,4.23,.0,.0,1.,'navy'),
             (3.77,21.04,3.77,-.009,.284,1.,'navy'),(3.21,20.411,3.21,-.19,.84,.991,'navy'),
             (2.841,20.03,2.841,-.629,.36,.867,'navy'),(2.784,19.96,2.784,-2.61,.0,.64,'darkbay'),
             (2.776,19.94,2.776,-5.21,.0,.41,'gunblack')]
    prev=None
    for hx,hy,r,depth,w,ao,k in section:
        # Rounded ends have one shared vertex at their top and bottom.
        row=[]
        for i in [0,1]:
            sign=1 if i==0 else -1
            for j in range(17):
                a=j*pi/16+i*pi
                if r:
                    x=cos(a)*r;y=sign*(hy-r)+sin(a)*r
                else:
                    # Sample the boundary of each rectangular bay.
                    x=hx*clamp((8-j)/4.,-1.,1.)*sign
                    y=sign*hy*clamp(min(j,16-j)*.25,.04,1.)
                radial=cos(a)*u+sin(a)*v
                n=d if depth>=-.01 else axis(d*.93-radial*(.71 if depth>-.5 else 2.5)) if depth>-.79 else -radial
                row.append(obj.point(c+u*x+v*y+d*depth,n,w,ao))
        if prev is not None:
            obj.mat(k)
            obj.connect([prev,row])
        prev=row
    obj.mat('gunblack')
    cap=[obj.point(c+cos(a)*u*2.777+v*((17.164 if j==0 else -17.164)+sin(a)*2.777)-d*5.201,d,.0,.335)
         for j in (0,1) for a in arc(j*pi,j*pi+pi,16)]
    obj.face(*cap)

def skin(obj):
    layout=[cross(w,t,b,r) for z,w,t,b,r in FORM]
    obj.mat("navy")
    def point(i,j):
        i=max(0,min(i,len(FORM)-1))
        x,y,_=layout[i][j%32]
        return V((x,y,FORM[i][0]))
    rows=[]
    for i,ring in enumerate(layout):
        row=[]
        for j,(x,y,e) in enumerate(ring):
            p=point(i,j)
            u=axis(p-point(i,j-1))+axis(point(i,j+1)-p)
            v=axis(p-point(i-1,j))+axis(point(i+1,j)-p)
            normal=axis(u.cross(v))
            wear=max(e,.673 if i in (0,1,2,len(layout)-3,len(layout)-2) else .0)
            row.append(obj.point(p,normal,wear))
        rows.append(row)
        if i>0:
            vent=-36<FORM[i][0]<=24
            for j in range(32):
                l=(j+1)%32
                if vent and j in [15,31]:continue
                obj.face(rows[i-1][j],rows[i-1][l],row[l],row[j])
    # Extruded strips terminate in a fine soft seam.
    for i,normal in [(0,-Z),(len(layout)-1,Z)]:
        cap=[]
        for j in range(32):
            cap.append(obj.point(point(i,j),normal,.097))
        obj.face(*(cap if i else cap[::-1]))
    for s in (-1,1):
        for slot in range(5):side_vents(obj,s,-36.+slot*12,-24.+slot*12)
        # Fine beading over the pressed bottom lip.
        guide=[V((s*(w-.691),b+1.904,z)) for z,w,t,b,r in FORM]
        obj.trail(guide,1.262,'ochre',10,Y)
        obj.trail([v+Y*1.989-X*s*.063 for v in guide],.456,'gunblack',7,Y)
        obj.trail([V((s*(w-1.42),b+.467,z)) for z,w,t,b,r in FORM],.428,'nickel',6,Y)
        for z in [-225.3,-188.,-128.,-57.]:
            obj.fastener((s*38.927,12.71 if z<-120. else 4.318,z),s*X,2.194,'rib')
        for z in [-219.,-176.,-114.,-49.,13.]:
            p=V((s*34.54,61.25,z))
            n=axis(X*s+Y*.923)
            obj.fastener(p-n*.34,n,1.574,'rib',flange=False)
    # Joints on the top and side panels follow the moulded cross section.
    for index in (6,10,26):
        line=[point(index,j) for j in range(16)]
        obj.trail(line,.487,'darkbay',6)
        obj.trail([p-Z*.672 for p in line],.268,'rib',5)
        for s in (-1,1):
            z,w,t,b,r=FORM[index]
            if z<0:
                obj.trail([(s*w,t-r,z),(s*w,b+4,z)],.411,'darkbay',7)
    for s in (-1,1):
        # Polished witness line above the back plate.
        c=V((s*25.,51.172,50.11))
        obj.fastener(c,axis(X*s*.14+Y*.691+Z*.73),2.72,'nickel')

def spine(obj):
    # Fine blue-black dovetail strip continuing down over the breech.
    pts=[V((0,y,z)) for z,y in [
        (-243.1,63.4),(-241.9,64.7),(-224.,65.1),(-193.,65.4),(-148.,65.64),(-87.,65.64),
        (-39.,65.64),(-8.,65.64),(21.,65.64),(29.8,65.201),(36.62,63.52),(43.32,60.12),
        (49.,55.815),(53.2,50.933),(56.34,45.212),(58.612,38.56),(60.5,34.2),(60.85,23.18)]]
    obj.mat("rib")
    rows=[]
    for i,o in enumerate(pts):
        tangent=axis(axis(o-pts[max(i-1,0)])+axis(pts[min(i+1,len(pts)-1)]-o))
        n=tangent.cross(X)
        row=[]
        for a,b,w,q in [(-11.29,-2.83,.1,-1.),(-11.24,-.728,.27,-.861),(-10.52,-.094,.817,-.471),(-9.57,.14,.133,.0),(-2,.33,.0,.0),(2,.33,.0,.0),(9.57,.14,.133,.0),(10.52,-.094,.817,.471),(11.24,-.728,.27,.861),(11.29,-2.83,.1,1.)]:
            row.append(obj.point(o+X*a+n*b,n*sqrt(max(.0,1.-q*q))+X*q,w))
        rows.append(row)
    obj.connect(rows,False,True)
    for s in [-1,1]:
        obj.trail([v+X*s*11.228-Y*.714 for v in pts[:-1]],.41,'gunblack',6)
    for z in (-202.,-122.,-72.,-21.,18.):
        obj.fastener((0,65.91,z),Y,2.231,'marina',angle=pi/2)


def mark(obj,origin,d,right,width):
    """The anchor seal is made of raised wings, pin, flukes and stock."""
    s=width/40.
    c=V(origin)
    u,v=perps(d,right)
    def pt(x,y,h):return c+s*(x*u+y*v+h*d)
    obj.rim(pt(0,7.23,1.08),d,1.93*s,.632*s,'ochre',24)
    obj.barrel(pt(0,5.64,1.07),pt(0,-7.77,1.07),.74*s,'ochre',12,.93*s,lip=.25*s)
    obj.barrel(pt(-4.3,3.98,1.13),pt(4.3,3.98,1.13),.624*s,'firebrass',12,lip=.21*s)
    obj.bead(pt(0,-8.44,1.),(1.46*s,1.64*s,1.31*s),'ochre',13,9)
    for side in (-1,1):
        a,b=pt(.13*side,-8.41,.84),pt(6.39*side,-2.61,.84)
        obj.trail(cubic(a,a+u*5.3*side*s,b-v*3.1*s,b,12),.877*s,'ochre',10)
        def seal(pts,key,height):
            obj.face2(pt(.0,.0,height),d,u,[(x*side*s,y*s) for x,y in pts],key,height*s,.126*s,.397*s)
        seal([(4.3,-4.32),(6.07,-1.34),(8.64,-3.87),(6.56,-3.62)],'firebrass',1.731)
        seal([(1.,-1.),(1.,.452),(3.92,.8),(6.81,4.632),(13.28,4.376),(19.75,5.03),(17.92,1.183),(13.614,-2.486),(8.1,-3.721),(5.15,-1.88)],'marina',.85)
        for j in range(4):
            q=4.34-j*1.72;m=20.1-j*2.347
            inset=6.273+j*1.263
            path=[(inset-.81,q-.89),(inset,q+.34),(m-6.221,q+.32),(m,q+1.062),(m-1.837,q-.441),(m-4.852,q-.917)]
            seal(path,'firebrass' if j==0 else 'ochre',1.343)
        seal([(1.,-1.23),(1.,.861),(3.86,1.04),(6.632,4.254),(7.941,3.32),(5.99,.034),(4.36,-1.123)],'ochre',1.627)

def sights(s):
    # Notched backsight and luminous hooded front blade meet at y=86.
    s.block((0,66.11,-8.),(51.7,7.994,40.),'rib',2.621)
    s.block((0,69.,-7.),(47.,6.,32.),'gunblack',1.776)
    s.block((0,72.,-5.),(50.,9.,24.),'ochre',2.211,steps=3)
    s.block((0,74.77,4.94),(41.,4.7,6.12),'marina',1.239)
    for side in (-1,1):
        q=side*16.28
        s.block((q,80.14,-2.147),(17.981,18.79,22.731),'ochre',3.244,steps=4)
        s.block((q,83.712,-2.147),(15.761,12.351,19.231),'rib',2.731)
        for k in range(5):
            s.block((q,89.87,-8.6+k*3.11),(11.427,.672,1.624),'marina',.247,wear=.64,steps=1)
        s.barrel((q,81.79,7.91),(q,81.79,9.719),4.794,'marina',24,lip=.71,ao=.65)
        s.fastener((q,81.79,9.883),Z,2.77,'ochre',angle=.134,flange=False)
        s.barrel((side*11.,86.09,8.231),(side*11.,86.09,9.801),1.277,'capsule',14,lip=.42)
        s.fastener((side*25.39,77.37,1.337),X*side,2.521,'marina')
        for z in (-189.,-71.):
            s.block((side*11.,66.61,z),(5.,4.38,29.),'rib',1.37)
    s.block((0,67.087,-208.),(22.,6.121,55.),'rib',1.748)
    s.block((0,70.218,-217.413),(29.,6.,32.),'gunblack',2.781)
    s.block((0,69.69,-187.),(19.,7.14,18.11),'ochre',2.28)
    s.fastener((.0,70.41,-177.7),Z,1.84,'marina')
    s.lathe((0,86,-219.),Z,[(-6.481,10.8,.251),(-6.418,12.8,.71),(-5.65,13.757,.934),
      (-4.414,14.,.5),(4.26,14.,.04),(5.68,13.77,.481),(6.06,13.33,.931),(6.35,12.88,.43),
      (6.34,11.44,.14),(6.11,10.47,.85),(5.18,10.11,.16),(2.81,10.03,.0,'gunblack'),
      (-4.393,10.034,.0,'gunblack')],'rib',44,closed=True)
    s.rim((0,86,-212.744),Z,11.147,.54,'nickel',40,6)
    s.block((0,77.31,-216.41),(4.873,17.886,11.162),'gunblack',1.13)
    s.gem((0,86.,-210.74),Z,2.734,'ochre','capsule','pilotbeam',22)
    # Lower deck, right side, separate polished spring cover.
    s.face2((12.83,65.08,-71.07),Y,X,[(-11,26.),(10.21,26.),(13.71,17.),(13.71,-18.),(9.64,-25.),(-11.,-25.)],"gunblack",3.,.731,3.25)
    s.block((13.91,65.374,-71.761),(18.772,4.41,40.122),'nickel',2.11,steps=3)
    s.block((16.38,67.682,-71.761),(8.648,1.121,34.761),'marina',.48)
    for j in range(4):
        s.block((14.984,68.121,-82.019+2.519*j),(7.816,.538,.951),'rib',.27,steps=1)

def transom(s):
    # The lights sit behind amber glass at the base of the curved cap.
    c=V((0,11.0,62.773))
    cover=[(-21.,-15.),(-21.,10.),(-17.22,17.451),(16.43,17.451),(21.,11.),(21.,-15.),(8.33,-15.),(6.11,-9.6),(-6.11,-9.6),(-8.33,-15.)]
    s.face2(c-Z*2.,Z,X,[(x*1.061,y*1.039) for x,y in cover],'gunblack',5.21,.469,3.2)
    s.face2(c,Z,X,cover,'ochre',4.24,.879,4.83,edge=.724)
    s.face2(c+Z*.438,Z,X,[(x*.942,y*.932) for x,y in cover],'marina',1.26,.461,3.7,edge=.622)
    for side in (-1,1):
        s.gem((side*10.627,14.18,63.457),Z,5.381,'firebrass')
        s.fastener((side*15.419,1.419,63.289),Z,1.417,'ochre')
        s.fastener((side*26.694,19.773,59.861),Z,1.84,'rib',flange=False)
    s.block((0,8.42,63.354),(1.72,10.831,1.366),'gunblack',.576)
    s.block((0,20.07,63.023),(1.46,7.456,.774),'rib',.336)


def handle(r,m):
    r.block((0,-75.,7.1),(49.926,159.,66.2),'rib',11.77,spin(X,-.162),steps=4)
    r.block((0,-141.,17.8),(54.6,42.,72.539),'navy',6.452,spin(X,-.12),steps=3)
    for s in (-1,1):
        a,b=X*s,-Z*s
        # Cordovan grips. The ribs turn around at the base.
        r.block((23.2*s,-87.,10.12),(11.8,121.,61.),'cordovan',4.441,spin(X,-.17),steps=3)
        for i in range(-4,5):
            z=11.+4.741*i
            r.trail([(29.21*s,-57.,z-6.427),(29.36*s,-103.,z+1.516),(29.27*s,-132.,z+6.977)],.831,'marina',6)
        for j in range(20):
            y=-132.+j*4.642
            z=12.-(y+86)*.17
            r.barrel((s*29.31,y,z-21.),(s*29.31,y+4.374,z+21.),.403,'cordovan',5,caps=False)
        r.fastener((s*29.6,-112.,15.),a,3.8,'ochre')
        r.fastener((s*29.6,-50.,4.),a,3.6,'marina')
        r.face2((s*29.68,-144.,18.),a,b,[(-30,-6.),(29.,-6.),(29.,.0),(18.,4.),(-19.,4.),(-30.,1.)],'marina',5.31,.987,2.52)
    # Profiled curved trigger guard blends into the moving finger.
    outline=[(-11.,-12.),(-10.2,-26.73),(-20.4,-32.87),(-40.61,-38.57),(-44.4,-52.7),
      (-51.14,-57.7),(-64.89,-58.72),(-75.82,-56.73),(-80.249,-46.12),(-81.71,-18.95),
      (-91.351,-19.76),(-90.7,-47.66),(-87.16,-57.691),(-81.1,-63.17),(-69.433,-65.86),
      (-39.13,-65.92),(-20.37,-61.04),(-14.63,-73.91),(1.3,-91.13),(12.47,-11.67)]
    r.face2((-12.,.0,.0),-X,Z,outline,'rib',24.,1.736,4.14,n=6)
    r.face2((-5.93,.0,.0),-X,Z,[(-46.,-7.),(-62.,-7.),(-59.2,-23.),
      (-52.663,-33.16),(-51.,-40.19),(-56.91,-49.67),(-62.8,-51.8),(-62.43,-54.4),
      (-55.,-53.81),(-45.8,-49.14),(-41.23,-39.34),(-42.29,-28.11)],'marina',11.86,1.533,3.8,n=7)
    for j in range(4):r.barrel((-5.822,-28.24-j*2.881,-52.),(5.822,-28.24-j*2.881,-52.),.56,'nickel',6)
    # Magazine heel, rounded steel crimp and two pins.
    m.block((0,-109.,11.),(44.,144.,55.),"gunblack",5.,spin(X,-.165))
    m.block((0,-164.,20.),(61.68,12.917,79.8),"ochre",4.132,spin(X,-.06),steps=3)
    m.block((0,-170.132,20.),(54.797,7.344,73.43),"marina",2.434)
    m.block((0,-173.8,20.),(35.,4.72,59.42),"gunblack",1.687)
    for side in (-1,1):
        m.fastener((side*21.247,-173.02,36.),-Y,2.144,'rib')
        for i in range(4):
            m.block((side*30.742,-163.44,15.+i*5.),(.85,5.51,2.3),'marina',.28,steps=1)

def rails(r):
    # Bridge between the pistol frame and its cast shell.
    r.block((0,-7.41,-86.),(61.392,29.872,265.),'rib',7.29,steps=4)
    r.block((0,-14.53,-151.),(53.,23.418,151.),'gunblack',6.34,steps=4)
    r.block((0,-13.77,7.934),(66.473,32.91,94.712),'darkbay',8.37,steps=4)
    r.block((0,-12.452,33.767),(70.746,26.721,45.41),'rib',7.091,steps=4)
    r.block((0,-19.437,52.413),(63.873,20.659,24.071),'marina',8.403,steps=4)
    r.lathe((0,27,-243.),-Z,[(-23,19.73,.11),(4.,19.91,.039),(9.312,20.11,.61),
          (10.,19.31,.81),(10.,14.201,.041),(10.461,13.114,.74),(10.41,10.8,.51),
          (10.,9.651,.472),(8.031,9.341,.32),(-19.,9.341,.0,'gunblack')],'rib',44,closed=True)
    r.rim((0,27,-253.41),Z,12.2,.519,'nickel',38,7)
    r.barrel((0,-10.699,-219.),(0,-10.699,-241.),13.584,'rib',22,lip=2.174)
    for j in range(5):r.rim((0,-10.699,-228.-j*2.37),Z,13.12,.969,'nickel',23,6)
    r.barrel((0,-10.699,-239.),(0,-10.699,-244.),11.17,'marina',21,lip=1.258)
    # Hinged plate, safety detent and extractor screws.
    line=[(-215.,5.272),(-95.,5.272),(-85.,4.181),(-78.,-2.24),(-72.,-5.67),(-58.293,-6.8),
          (47.74,-6.741),(55.11,-9.6),(59.17,-14.668),(60.132,-19.34),(56.31,-22.971),
          (4.651,-25.234),(-26.94,-42.181),(-46.942,-35.162),(-61.451,-34.127),(-66.492,-28.476),
          (-76.173,-22.81),(-113.841,-17.916),(-203.4,-15.31),(-217.4,-11.716)]
    for s in (-1,1):
        d=X*s;u=-s*Z
        r.face2(d*34.376,d,u,[(-s*z,y) for z,y in line],"navy",9.67,1.391,4.639,n=4)
        r.trail([d*34.7+Z*z+Y*y for z,y in [(-209,-10.771),(-114,-14.154),(-89,-16.887),
            (-74,-19.34),(-66,-20.71),(-62,-25.865),(-59,-30.986),(-38.1,-31.12)]],.784,'ochre',9)
        r.face2(d*37.18,d,u,[(-s*z,y) for z,y in [(-118.,.451),(-91.181,-.33),(-84.,-4.1),
            (-55.,-6.181),(-44.,-9.71),(-40.391,-23.041),(-49.768,-30.863),(-60.13,-30.743),
            (-66.981,-18.47),(-100.4,-13.94),(-117.34,-10.91)]],"marina",4.766,1.313,2.448,n=4)
        r.fastener((s*37.5,-17.619,-55.384),d,7.381,'ochre')
        r.fastener((s*37.779,-6.6,-94.6),d,3.854,'rib')
        r.fastener((s*34.746,-16.,-31.),d,3.262,'marina')
        r.fastener((s*34.746,-13.816,36.21),d,3.784,'ochre')
        for z in (-128.,-201.):
            r.fastener((s*34.509,-5.27,z),d,3.16,'marina')
        r.block((s*35.4,-12.,3.92),(4.118,9.469,46.84),'rib',1.939,spin(X,.04))
        for j in range(8):
            r.block((s*37.491,-12.363+j*.152,-13.+j*3.016),(1.973,8.94,1.523),'nickel',.673,spin(X,-.27),steps=1)

def cock(h):
    h.face2((-8.192,.0,.0),-X,Z,[(35.,-5.871),(50.,-5.674),(64.124,-6.112),(72.519,-2.163),
          (78.131,-2.518),(82.473,-7.372),(79.24,-14.633),(68.413,-22.13),
          (55.13,-28.438),(42.17,-25.517)],'marina',16.384,1.135,2.414)
    c=V((0,-8.314,73.178))
    h.barrel(c-X*11.873,c+X*11.873,9.71,'ochre',32,lip=1.473)
    for j in range(5):
        h.rim(c+X*(3.74*(j-2)),X,9.28,.741,'marina',34,7)
    for j in range(22):
        w=Z*cos(j*tau/22)+Y*sin(j*tau/22)
        p=c+w*9.711
        h.barrel(p-X*10.15,p+X*10.15,.851,'ochre',7,lip=.173)
    for s in (-1,1):
        h.barrel(c+s*X*10.11,c+s*X*12.628,7.1,'marina',26,lip=1.124)
        h.fastener(c+X*(s*12.64),X*s,3.571,'ochre')


def wrap(s,j):
    # The folds start on the upper surface and compress into a lapped knot.
    z0=[-153.,-143.,-147.,-155.][j]
    angle=[-.223,.173,.263,-.181][j]
    thick=[.751,1.948,3.151,4.36][j]
    span=[31.,23.78,16.44,11.043][j]
    outline=[]
    for i,(x,y) in enumerate([(41.,16.),(41.,48.),(40.2,54.1),(38.72,59.64),(34.5,64.12),
        (29.22,66.296),(22.443,67.43),(10.,68.12),(.0,68.12),(-11.,68.12),(-22.,67.21),
        (-28.,66.64),(-35.28,62.561),(-39.1,57.68),(-40.82,51.13),
        (-41.,38.327),(-41.51,29.61),(-42.12,19.1),(-43.036,12.95),(-42.011,5.1),
        (-39.21,-6.11),(-35.04,-13.21),(-29.14,-19.09),(-23.3,-24.28),(-16.1,-27.9),
        (-7.35,-29.4),(.0,-29.6),(10.345,-28.912),(19.87,-26.814),(27.136,-22.763),
        (33.4,-16.),(37.19,-9.421),(40.41,-.126)]):
        outline.append(V((x,y,.0)))
    line=[]
    for i,p in enumerate(outline):
        q=outline[(i+1)%len(outline)]
        n=math.ceil((p-q).length/4.)
        line.extend(p.lerp(q,r/n) for r in range(n))
    def loc(i,a):
        i=i%len(line)
        o=line[i]
        t=axis(line[(i+1)%len(line)]-line[i-1])
        d=t.cross(Z)
        w=i*tau/len(line)
        rise=1.+.117*sin(w*3+j+.71)+.071*cos(w*5-j*.56)
        hump=1.439*abs(2*a-1)**2+.68*sin(a*16+j*.36+sin(w*4))
        wrinkle=.588*sin(w*6+a*4.83)+.207*cos(w*22+j*.71+a*2)
        hem=thick+hump+wrinkle
        lo=z0+angle*(o.x+o.y*.48)+(a-.5)*span*rise+sin(w*3+.97*j)*2.381+.71*sin(w*11.+7.41)
        return o+d*hem+Z*lo
    ranges=[0,.029,.061,.12,.19,.276,.358,.522,.623,.711,.871,.941,.974,1.]
    s.mat('strapred')
    rows=[]
    for i in range(len(line)+1):
        row=[]
        for a in ranges:
            n=axis((loc(i+1,a)-loc(i-1,a)).cross(loc(i,a+.013)-loc(i,a-.013)))
            row.append(s.point(loc(i,a),n,.415 if a<.061 or a>.919 else .06,.976,.43+.316*a))
        rows.append(row)
    s.connect(rows,False,True)
    for a in (.017,.966):
        path=[loc(i,a) for i in range(len(line)+1)]
        s.trail(path,.723,'hemred' if j==1 else 'strapred',7)
        for i in range(1,len(path)-2,2):
            s.barrel(path[i],path[i].lerp(path[i+2],.619),.49,'seamred',5,caps=False)
        for _ in range(17):
            i=R.randrange(len(line))
            o=loc(i,a)
            spread=axis(V((o.x,o.y-18.,0)))
            p=o+Z*(-1 if a<.5 else 1)*R.uniform(.517,2.911)+spread*R.uniform(.61,1.717)
            s.trail([o,p,p+R.uniform(-1.3,1.7)*Y+spread*R.uniform(.31,2.72)],R.uniform(.082,.221),'seamred',4,caps=False)

def streamers(s,h):
    # A slipped knot. The tails retain their own pivot on the slide.
    c=V((-45.,11.25,-150.))
    s.bead(c,(9.67,15.139,14.35),'hemred',23,16,spin(X,.61))
    for j in range(4):
        tangent=axis(Y+Z*(.67-.081*j))
        m=spin(X,.42)
        s.rim(c+tangent*(j-1.6)*4.3,tangent,11.419+1.123*sin(j*3),3.893,'strapred',27,10,oval=.691)
    for j in (0,1):
        path=cubic(c,c+V((-18.,-23.,1.-j*13.)),c+V((-12.,-47.,12.-j*25.)),c+V((-32.+12.1*j,-86.+j*24.,22.382-j*38.)),27)
        def loc(i,a):
            t=i/(len(path)-1)
            p=path[i]
            flap=sin(t*7.41+.343+j*2.)
            u=axis(Z+X*(flap*.21+.237)+Y*(flap*.359+.094))
            f=axis(path[min(i+1,len(path)-1)]-path[max(0,i-1)])
            v=axis(f.cross(u))
            wrinkle=sin(14.8*a+t*8.15+sin(t*5.))*1.441+cos(a*8-t*5.11)*.824
            width=22.3*(.918+.12*sin(4*t)+.18*flap)*(.67 if j else 1.)
            rag=max(.0,t-.86)/.14*(-8.61+5.*sin(4.79*a)+2.36*cos(17.92*a)+3.71*sin(43.2*a))
            return p+f*rag+u*((a-.5)*width)+v*(wrinkle+flap*2.)
        rows=[]
        h.mat("strapred")
        # Double-sided strip with both faces following the real folds.
        for inside in (False,True):
            rows=[]
            for i in range(len(path)):
                row=[]
                for l in range(19):
                    a=l/18.
                    tang=loc(min(i+1,len(path)-1),a)-loc(max(0,i-1),a)
                    n=axis(tang.cross(loc(i,a+.02)-loc(i,a-.02)))
                    if inside:n=-n
                    row.append(h.point(loc(i,a)+n*.376,n,.36 if l in [0,18] else .03,.964))
                rows.append(row)
            h.connect(rows,False,not inside)
        for a in [.0,.127,.91,1.]:
            line=[loc(i,a) for i in range(len(path))]
            h.trail(line,.51 if a in [.0,1.] else .32,'seamred' if a in [.127,.91] else 'strapred',6)
        for l in range(24):
            a=R.random()
            p=loc(27,a)
            length=R.uniform(2.74,13.07)*(.78 if j else 1.)
            u=axis(loc(27,a)-loc(25,a))
            v=V((R.uniform(-.341,.14),.0,R.uniform(-.222,.222)))
            sign=R.uniform(2.71,7.)
            line=[p+Y*1.+(u+v)*length*t+X*sin(t*sign+l)*.821+Z*cos(t*sign-l)*.851 for t in arc(.0,1.,6)]
            h.trail(line,R.uniform(.144,.447),R.choice(['seamred','strapred','hemred']),5)
    for i in range(4):wrap(s,i)

def build():
    reset()
    R.seed(11027)
    frame=Metal("Frame")
    mag=Metal("Magazine")
    s=Metal("Action")
    h=Metal("Hammer",(0,-16.,44.))
    ribbon=Metal("Knot",(-45.,11.25,-150.))
    handle(frame,mag)
    rails(frame)
    cock(h)
    skin(s)
    spine(s)
    mark(s,(-39.,28.821,-78.),-X,Z,43.)
    sights(s)
    transom(s)
    streamers(s,ribbon)
    from loading_lips import finish_magazine
    return [frame,s,mag,h,ribbon]+finish_magazine(mag)

if __name__=="__main__":
    finish("lotsman",build(),.034,64)
