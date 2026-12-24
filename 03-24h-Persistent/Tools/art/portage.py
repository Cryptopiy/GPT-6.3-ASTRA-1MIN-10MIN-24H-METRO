"""Hand luggage and field dressings left in the passenger compartment."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from coach import *
def case():
    b=Part("OvernightCase")
    # Two-part shell, stitched piping, edge protectors, wooden stiffeners and brass closures.
    # Lays flat on a seat, handle faces camera (+Z).
    for pos,w,d,h,k in [(.063,.635,.358,.124,'carcase'),(.128,.642,.362,.024,'carband'),(.164,.642,.362,.063,'carcase')]:
        rolled(b,(0,pos,0),X,-Z,w,d,.039,h,k,.889,7)
    for h in [.014,.113,.132,.187]:
        outline(b,(0,h,0),X,-Z,.634,.356,.04,.004,'carband',5,6)
    for side in (-1,1):
        for back in [-1,1]:
            x=side*.282;z=back*.144
            angle0=pi*.5*([1,-1].index(side) if back==1 else 3-[1,-1].index(side))
            for top in [0,1]:
                y=.138 if top else .0
                pts=[]
                for i in range(8):
                    a=angle0+i*pi/14
                    pts.append(V((x+cos(a)*.042,y,z+sin(a)*.042)))
                b.mat('edgeiron')
                rows=[]
                for height in [.0,.004,.046,.054]:
                    fac=.93 if height in [.0,.054] else 1.
                    line=[]
                    for q in pts:
                        p=V((x,y,z))
                        line.append(b.vert((q-p)*fac+p+Y*height,axis(q-p),.861 if fac==.93 else .522))
                    rows.append(line)
                b.connect(rows,False,True)
                if top:
                    b.box((x,.197,z),(.054,.006,.054),'edgeiron',.002,spin(Y,.29*side*back),steps=1)
                    stud(b,(x,.2,z),Y,.006)
                for n in [V((side,0,0)),V((0,0,back))]:
                    stud(b,V((x,y+.025,z))+n*.041,n,.005)
        # Riveted leather straps wrap the case. Note the real gaps below the buckles.
        x=.211*side
        path=rounded_path((x,.101,0),Z,Y,.377,.204,.023,6)
        b.sweep([(v,.022,.005) for v in path],'carband',8,X,False,closed=True)
        for sx in [-1,1]:
            b.path([(x+sx*.017,.206,z) for z in [-.15,-.081,.0,.08,.15]],.0011,'carbrim',5)
        rounded_c=V((x,.118,.194))
        outline(b,rounded_c,X,Y,.049,.052,.006,.0044,'brass',4,7)
        b.tube(rounded_c-Y*.027,rounded_c+Y*.006,.0033,'nut',7)
        for y in [.049,.076,.109,.143,.169]:b.tube((x,y,.192),(x,y,.196),.0029,'black',6)
        # Lock
        p=V((.141*side,.112,.187))
        rolled(b,p,X,Y,.061,.099,.009,.009,'carbrim',.99,4)
        rolled(b,p+Y*.018+Z*.009,X,Y,.036,.055,.006,.016,'brass',.93,4)
        b.tube(p-Y*.023+Z*.007,p-Y*.023+Z*.014,.007,'black',10)
        for t in [-1,1]:stud(b,p+Y*.033*t+X*.023*side+Z*.006,Z,.0035,'nut',8)
        stud(b,(x,.09,-.191),-Z,.009)
        # Hand grip pivots
        b.box((side*.086,.079,.186),(.052,.031,.011),'edgeiron',.004,steps=1)
        b.torus((side*.086,.081,.201),X,.017,.0054,'brass',14,7)
        stud(b,(side*.102,.079,.193),Z,.005)
    b.path(rounded_line([(-.086,.082,.211),(-.081,.048,.231),(.083,.048,.231),(.086,.082,.211)],.025),.012,'carband',10)
    for side in [-1,1]:
        b.tube((.054*side,.048,.231),(.067*side,.048,.231),.014,'brass',12)
    return b

def medic_case():
    b=Part("FirstAid")
    # Wall mounted white box, front faces local +Z, reference point at centre back.
    rolled(b,(0,0,.063),X,Y,.319,.344,.039,.127,'cardull')
    rolled(b,(0,0,.104),X,Y,.326,.349,.039,.013,'edgeiron')
    rolled(b,(0,0,.132),X,Y,.324,.349,.04,.042,'insulator',.81)
    pressed(b,(0,0,.153),X,Y,.283,.298,.022,[(.008,-.004,.19),(.002,.003,.98),(-.006,.002,.21),(-.012,-.002)],'cardull')
    for s in (-1,1):
        b.tube((s*.083-.021,.171,.112),(s*.083+.021,.171,.112),.012,'carband',12)
        for dy in [-1,1]:
            x=s*.133;y=dy*.14
            stud(b,(x,y,.156),Z,.0068,'edgeiron')
        b.torus((s*.109,-.191,.046),Z,.019,.004,'edgeiron',16,6)
        b.torus((s*.109,-.219,.053),X,.019,.003,'brass',16,6)
        b.tube((s*.109,-.141,.053),(s*.109,-.189,.048),.005,'brass',8)
    rolled(b,(0,-.157,.159),X,Y,.049,.066,.009,.012,'edgeiron')
    b.tube((-.029,-.183,.135),(.029,-.183,.135),.012,'nut',11)
    b.box((.0,.016,.155),(.17,.057,.006),'lever',.002)
    b.box((.0,.016,.156),(.057,.172,.006),'lever',.002)
    for s in [-1,1]:
        b.box((s*.169,0,.017),(.036,.257,.038),'edgeiron',.005,steps=1)
        for h in [-.116,.116]:stud(b,(s*.172,h,.037),Z,.007,'nut')
    return b

def cloth_patch(part,m,n,func,mat,thickness=.005,hems=True,hem_k='carband',reverse=False):
    """Two-sided cloth with doubled selvage. Tangents are estimated after deformation."""
    coords=[[V(func(i/m,j/n)) for i in range(m+1)] for j in range(n+1)]
    delta=thickness*.5
    normal=[]
    for j in range(n+1):
        row=[]
        for i in range(m+1):
            u=coords[j][min(i+1,m)]-coords[j][max(0,i-1)]
            v=coords[min(n,j+1)][i]-coords[max(0,j-1)][i]
            row.append(u.cross(v).normalized()*(-1 if reverse else 1))
        normal.append(row)
    part.mat(mat)
    sides=[]
    for s in [1,-1]:
        rings=[]
        for j in range(n+1):
            line=[]
            for i in range(m+1):
                norm=normal[j][i]*s
                line.append(part.vert(coords[j][i]+norm*delta,norm,.0,.889+.101*cos(i*.97+j*.222)))
            rings.append(line)
        part.connect(rings,False,reverse!=(s<0))
        sides.append(rings)
    def loop(matrix):
        return matrix[0][:-1]+[row[-1] for row in matrix[:-1]]+matrix[-1][:0:-1]+[row[0] for row in matrix[:0:-1]]
    part.connect([loop(sides[0]),loop(sides[1])],True,not reverse)
    if hems:
        edge=loop(coords)
        part.sweep([(q,delta*1.25) for q in edge+[edge[0]]],hem_k,6,caps=False,closed=True)
    return coords

def stretcher():
    b=Part("Stretcher")
    # Folded litter trapped between two spring clips. Origin central against wall.
    outline(b,(0,0,.091),X,Y,.504,1.087,.078,.021,'carpipe',8,12)
    for side in [-1,1]:
        for h in [-.419,.0,.419]:
            p=V((side*.25,h,.091))
            b.tube(p-Z*.084,p-Z*.018,.028,'edgeiron',12)
            b.box(p-Z*.077,(.133,.059,.028),'edgeiron',.007,steps=1)
            for s in [-1,1]:stud(b,p+X*s*.046-Z*.064,Z,.008,'nut')
            b.tube(p-Y*.023,p+Y*.023,.027,'carband',14)
            b.tube(p-Y*.016,p+Y*.016,.0273,'edgeiron',14)
        b.tube((side*.163,.543,.094),(side*.147,.543,.094),.028,'brass',14)
        b.tube((side*.148,-.543,.093),(side*.163,-.543,.093),.028,'brass',14)
    def body(u,v):
        x=(u-.5)*.436
        y=(v-.5)*.902+.008*cos(x*14)
        z=.096+.0045*sin(46*x-7*v)+.0041*cos(84*x-3*v)+sin(pi*v)*.014-.007*cos(y*31+x*13)+.004*sin(63*y+8*x)
        return x,y,z
    cloth_patch(b,28,44,body,'carcanvas',.011,True,'carband')
    for h in [.119,-.128]:
        for side in [-1,1]:
            q=V((side*.239,h,.09))
            b.sweep([(q-Y*.03,.033,.036),(q+Y*.028,.031,.037)],'carcanvas',12,X)
    for j in [0,1]:
        h=.414 if j else -.414
        for sign in (-1,1):
            b.box((sign*.144,h,.103),(.045,.148,.029),'carband',.009,steps=1)
            stud(b,(sign*.144,h,.125),Z,.009)
    # Folded orange blanket rolled around the frame.
    wool_roll(b,(.0,.044,.225),.186,.104,'carwool',True)
    for offset in [-.073,.164]:
        path=rounded_path((offset,.047,.154),Z,Y,.35,.258,.108,8)
        b.sweep([(q,.018,.0057) for q in path],'carband',8,X,False,closed=True)
        outline(b,(offset,.002,.332),X,Y,.059,.044,.009,.0046,'brass',4,7)
        stud(b,(offset,-.019,.334),Z,.005)
    return b

def wool_roll(b,origin,half,r,key,band=False):
    c=V(origin)
    def surface(x,a):
        scale=1.+.037*cos(x*12+a*2.)+.046*sin(a*7.+x*3.)+.026*cos(a*3.1-x*18.)
        return c+X*(half*x+.002*cos(a*5.+4*x))+(Y*cos(a)+Z*sin(a))*r*scale
    b.mat(key)
    rows=[]
    for i in range(24):
        x=-1.+i*2/23
        rows.append([b.vert(surface(x,tau*j/36)) for j in range(36)])
    b.connect(rows)
    for sign in (-1,1):
        b.face(*rows[0 if sign<0 else -1][::sign])
        spiral=[]
        for j in range(99):
            t=j/98
            a=t*tau*3.12
            spiral.append(c+(Y*cos(a)+Z*sin(a))*r*t+X*sign*(half+.003+.003*cos(9.*a)))
        b.path(spiral,.007,'carband',6)
    if band:
        for i in [-.586,.0,.092]:
            points=[]
            for j in range(37):
                a=tau*j/36
                p=surface(i,a)+(Y*cos(a)+Z*sin(a))*.003
                points.append((p,.004,.0021))
            b.sweep(points,'cardull',6,X,False,closed=True)


def throw():
    # Wool throw hanging over the left bench. Folds follow the three planes of the seat.
    b=Part("WoolThrow")
    course=[(-1.233,.754),(-1.21,.854),(-1.131,.902),(-1.046,.875),(-1.021,.716),(-.999,.496),(-.819,.505),(-.733,.524),(-.661,.483),(-.649,.336),(-.656,.161),(-.618,.034),(-.568,.023)]
    pts=[]
    for j in range(len(course)-1):
        p,q=V(course[j]),V(course[j+1])
        a=V(course[max(j-1,0)])
        r=V(course[min(len(course)-1,j+2)])
        for k in range(5):
            t=k/5
            v=p+t*(q-a)*.5+t*t*(2*a-5*p+4*q-r)*.5+t**3*(3*p-a-3*q+r)*.5
            pts.append(v)
    pts.append(V(course[-1]))
    def body(u,v):
        j=round(v*(len(pts)-1))
        x,y=pts[j]
        tangent=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
        z=(u-.5)*(.704+.084*sin(v*8)+.124*v)-.178*v+.043*sin(v*4+u*5)
        fray=(.011*cos(13.71*u)+.003*sin(61*u)+.018*cos(9.*u)+.007*cos(45.1*u))*(1.9*v**7+.26)
        phase=44*u+2.36*v+.88*sin(v*4)
        drape=.032*sin(phase)+.014*cos(1.63*phase-6*v)+.023*sin(14.55*u+3.46*v)+.004*sin(3.13*phase+3.)
        movement=drape*(.683+v*.54)+.029
        x+=-tangent.y*movement+tangent.x*fray
        y+=tangent.x*movement+tangent.y*fray
        return x,max(.021,y),z
    coords=cloth_patch(b,54,len(pts)-1,body,'carcloth',.007,True,'carcanvas')
    for j in [2,-4,-7]:
        b.path(coords[j],.0042,'carcanvas',6)
    for i,p in enumerate(coords[-1]):
        if i%2:continue
        b.path([p,p+V((.016,.005,.006)),p+V((.041+R.uniform(-.01,.012),-.006,.008))],.0023,'carcloth',5)
    return b

def satchel():
    b=Part("CanvasBag")
    # Soft rectangular holdall, buckles and irregular tied leather handles.
    def sp(x,k=.39):
        return math.copysign(abs(x)**k,x)
    b.mat("carcanvas")
    lines=[]
    for j in range(26):
        a=(j/25-.5)*pi*.993
        line=[]
        for i in range(64):
            t=tau*i/64
            bend=.005*sin(4*t+12*a)+.0065*cos(t*16.1-3*a)+.008*sin(t*7+a*2.)
            x=(.248+bend)*sp(cos(t)*cos(a))
            z=(.134+bend)*sp(sin(t)*cos(a))
            y=.142+(.142+bend)*sp(sin(a))
            line.append(b.vert((x,y,z)))
        lines.append(line)
    b.connect(lines,True,True)
    b.face(*lines[-1][::-1])
    b.face(*lines[0])
    for s in (-1,1):
        path=rounded_path((s*.143,.138,.0),Z,Y,.296,.298,.078,8)
        b.sweep([(v,.014,.006) for v in path],'carband',8,X,False,closed=True)
        for k in [-1,1]:
            outline(b,(s*.143,.182,k*.153),X,Y,.036,.055,.006,.0037,'brass',4,7)
            stud(b,(s*.143,.157,k*.154),Z*k,.004)
        b.path(rounded_line([(-.146,.223,.142*s),(-.116,.339,.062*s),(-.065,.392,.054*s),(.084,.373,.049*s),(.142,.245,.144*s)],.078),.008,'carband',9)
        b.tube((-.073,.391,.055*s),(.072,.377,.051*s),.013,'carband',11)
    outline(b,(0,.131,.147),X,Y,.211,.17,.029,.008,'carcanvas',7)
    b.box((0,.126,.151),(.204,.15,.036),'carcanvas',.018)
    b.box((0,.18,.17),(.211,.075,.026),'carcloth',.011,spin(X,.11))
    stud(b,(0,.153,.187),Z,.012,'brass')
    b.path([(-.217,.264,.021),(-.18,.282,.022),(.0,.292,.0),(.161,.286,.0),(.222,.259,-.012)],.006,'carband',7)
    return b
if __name__=="__main__":
    library('infirmary',[case,medic_case,stretcher,throw,satchel],.154,38)
