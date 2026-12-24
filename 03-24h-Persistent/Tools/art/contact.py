"""An articulated right-hand grip on the switch knob at the origin."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from gloves import *
from finish import finish

def grasp():
    reset()
    hand=Part('Welt')
    parts=[hand]
    wrist=V((.042,.045,.147))
    # Back of the glove, ball of the thumb, and a circular opening at the cuff.
    path=[(wrist+V((.004,-.009,.026)),.043,.042),(wrist,.052,.045),
        ((.031,.066,.117),.061,.046),((.017,.079,.089),.078,.043),
        ((.014,.098,.061),.081,.041),((.012,.11,.031),.082,.031),
        ((.01,.108,.006),.079,.024),((.009,.104,-.019),.067,.021)]
    hand.sweep(path,"leather",32,X,shape=leather_warp)
    hand.orb((-.017,.067,.088),(.041,.045,.061),'leather',22,13,spin(X,.25))
    # Raised knuckle guards, diamond cloth insert and two lines of worn stitching.
    hand.sweep([((.035,.09,.133),.026,.008),((.029,.11,.106),.046,.009),((.017,.131,.071),.059,.01),((.01,.138,.047),.063,.008),((.012,.141,.029),.053,.005)],'sole',22,X,shape=leather_warp)
    for s in [-1,1]:
        pts=[(.036+.03*s,.089,.133),(.03+.044*s,.117,.099),(.017+.058*s,.132,.069),(.011+.06*s,.139,.043)]
        hand.path(pts,.0017,"lightleather",7)
        stitches(hand,[V(p)+Y*.0019 for p in pts],5,.00081,'thread')
    for j in range(4):
        t=(j-1.5)/1.5
        off=V((.009+t*.055,.13-t*t*.009,.019+.003*t))
        hand.orb(off,(.018,.016,.028),'lightleather',18,10,spin(Y,.052*t))
        stitches(hand,[off+V((-.012,.009,.006)),off+V((0,.016,.009)),off+V((.012,.012,.007))],4,.00076)
    # The tips wrap over the far edge. Each can uncurl about its own knuckle.
    for j in range(4):
        t=(j-1.5)/1.5
        x=.008+t*.036*1.5
        width=.0194-.0011*npow(j)
        y=.114-.018*t*t-.013*t
        z=.014+.01*t
        base=V((x,y,z))
        f=Part("Finger"+str(j),base)
        r=sqrt(max(.0,.115**2-x*x))
        span=1.475+sin(j*1.196)*.216-.335*max(.0,t)
        points=[base+Z*.017,base]
        for k in range(6):
            a=mix(.186,span,k/5)
            points.append(V((x-.008*sin(a),r*cos(a),-r*sin(a))))
        finger(f,points,width,'leather',False,True)
        start=V(points[2])
        f.orb(start+Y*.011,(.016,.009,.026),'sole',12,9,spin(X,-.222))
        for k in [3,5]:
            end=V(points[k])
            normal=axis(V((0,end.y,end.z)))
            f.path([end+normal*width*(.69+.302*cos(q*pi/2))+X*width*q*.78 for q in [-1,-.5,0,.5,1]],.0018,'lightleather',6)
        parts.append(f)
    thumb=Part("Thumb",(-.027,.073,.105))
    finger(thumb,[(-.009,.071,.105),(-.036,.068,.094),(-.061,.043,.082),(-.088,.017,.065),(-.105,-.008,.038),(-.116,-.024,.016),(-.111,-.037,-.014)],.024,'leather',True)
    thumb.orb((-.059,.055,.091),(.032,.025,.02),'sole',16,10,spin(Z,.72))
    parts.append(thumb)
    sleeve_root=Part("Cuff",wrist)
    sleeve(sleeve_root,wrist,wrist+Z*.598,1)
    parts.append(sleeve_root)
    finish("grasp",parts,.044,32)
def npow(j):return j**1.11

if __name__=="__main__":grasp()
