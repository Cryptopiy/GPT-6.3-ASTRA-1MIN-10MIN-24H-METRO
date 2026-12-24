"""Broken end bays and the piles of flood trash under the promenade lamps."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from quay import *
from decay import rock,rod_exposed,tuft,ivy,frond,random_vec
def fallaway(s):
    # Local frame at the hitbox, centred on the width of the pavement.
    b=Part("Collapse"+str((s+1)//2))
    n=V((s,.0,.0))
    def pt(x,y,z):
        return x*n+Y*y+Z*z
    # Fallen granite facing, tilted slabs, broken red bricks.
    for i in range(24):
        x=un(.166,2.799)
        z=un(-1.41,1.207)
        y=.131+un(.0,.229)*x
        rot=spin(Y,un(-.7,.67))@spin(Z,un(-.55,.495))
        rock(b,pt(x,y,z),(un(.296,.68),un(.241,.539),un(.194,.66)),choice([WASH,STONE,BASE]),rot,8,.417,.218)
    # Part of the window lintel fell as a unit.
    k=pt(1.11,1.28,-.022)
    v=spin(Z,.346*s)@spin(X,s*.397)
    b.box(k,(1.804,.368,2.041),CORE,.015,v)
    for i in range(16):
        d=un(-.951,.961)
        root=k+v@V((-.895*s,i%2*.167-.094,d))
        rock(b,root,(un(.048,.146),un(.046,.183),un(.058,.17)),choice([CORE,STONE,WASH]),v,7)
        if i%2==0:
            rod_exposed(b,root+n*.166,-n+Y*un(-.23,.467),un(.264,.682),un(.007,.017))
    for j in range(12):
        c=pt(un(.91,2.381),un(1.204,1.757),un(-1.63,1.54))
        rock(b,c,(un(.126,.691),un(.172,.696),un(.221,.536)),choice([CORE,STONE,WASH]),spin(Y,R.random()*2),7)
    for i in range(163):
        x=un(-1.35,1.244)
        z=un(-1.432,1.452)
        r=un(.031,.153)*clamp(1.24+x*.633,.33,1.3)
        y=r*.42+max(.0,x)*.251+.12*math.exp(-5*(z-.64)**2)*clamp(x+.713,.0,1.)
        k=choice([STONE,STONE,CORE,"brokenred","brokenred",WASH])
        rot=spin(Y,un(.0,tau))@spin(X,un(-.532,.586))
        rock(b,pt(x,y,z),(r,.533*r,.724*r),k,rot,6,.436,.136)
    # Broken iron stringer.
    f=pt(.63,.368,-1.557)
    g=pt(.203,1.577,1.181)
    beam(b,f,g,.083,.167,FE,X)
    v=axis(g-f)
    u=axis(v.cross(n))
    for s1 in [-1,1]:
        beam(b,f+u*.083*s1,g+u*.083*s1,.233,.026,CRUST,n)
    for i in range(14):
        knot=f.lerp(g,(i+.321)/14.)-n*.043
        rivet(b,knot,-n,.021,True)
    # Battered cast rail bent out over the water. Three uprights torn away.
    f=pt(.221,.158,-1.196)
    g=pt(1.137,1.272,-2.131)
    beam(b,f,g,.071,.104,ENAMEL)
    across=axis((g-f).cross(n))
    start=f+Y*.736+Z*.044
    end=g+Z*.696+Y*.232
    line(b,bezier(start,pt(.123,1.728,-1.154),end,11),.038,FE,8)
    for j in range(10):
        u=(j+.316)/10
        p=f.lerp(g,u)
        q=start.lerp(end,u)
        if j in [3,5,6]:q=p.lerp(q,un(.212,.636))
        line(b,bezier(p,p.lerp(q,.51)+pt(un(-.217,.092),.14,.111),q,6),.022,ENAMEL,7)
    return b
def sweepings(index):
    b=Part("Sweepings"+str(index))
    for i in range(32):
        r=un(.012,.077)
        if i>17:r*=.534
        q=V((un(-.652,.636),r*.295,un(-.146,.146)))
        rock(b,q,(r,r*.641,r*1.194),choice([CORE,BASE,STONE,"brokenred"]),spin(Y,R.random()*tau),6,.641,.264)
    return b
def vine(index):
    b=Part("Scupper"+str(index))
    for j in range(5):
        c=V((un(-.39,.38),.0,un(-.071,.11)))
        tuft(b,c,Y,un(.465,1.079),18)
        if j%2==0:ivy(b,c,un(.368,.752),.0,.008,un(.713,.948))
    return b
if __name__=="__main__":
    library('spall',[lambda:fallaway(1),lambda:fallaway(-1),
          *(lambda i=i:sweepings(i) for i in range(6)),
          *(lambda i=i:vine(i) for i in range(4))],.32,25)
