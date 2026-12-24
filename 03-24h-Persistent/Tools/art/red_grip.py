"""A leather glove curled around the ferryman's cylindrical pull handle.
The two rows of phalanges open in succession as the player lets go.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from gloves import *
from finish import finish

def atlas():
    reset()
    hand=Part("PullGlove")
    parts=[hand]
    wrist=V((.034,.021,.124))
    # Hand arches over a 62 mm grip. All digits share a centre of
    # curvature until the final knuckle. +Z points towards the wrist.
    contour=[(wrist+Z*.013,.041,.039),
             (wrist,.047,.039),
             ((.026,.03,.095),.051,.039),
             ((.016,.031,.073),.062,.042),
             ((.009,.042,.054),.069,.037),
             ((.003,.049,.036),.068,.027),
             ((.001,.053,.012),.064,.022),
             ((-.003,.052,-.005),.057,.017)]
    hand.sweep(contour,'leather',29,X,shape=leather_warp)
    hand.orb((-.022,.022,.069),(.039,.039,.037),'leather',19,14,spin(Z,.152))
    inset=[((.03,.06,.12),.028,.009),((.02,.067,.095),.036,.01),
           ((.012,.071,.071),.054,.012),((.005,.074,.047),.054,.012),
           ((.003,.072,.036),.052,.008),((.002,.066,.028),.045,.007)]
    hand.sweep(inset,"sole",19,X,shape=leather_warp)
    for s in [-1,1]:
        pts=[V(p)+X*s*w*.947+Y*.006 for p,w,h in inset[1:]]
        hand.path(pts,.0017,"lightleather",7)
        stitches(hand,[p+Y*.00128 for p in pts],5,.000672,'thread')
    for j in range(4):
        t=(j-1.5)/1.5
        a=V((.012+.036*t,.082-.003*t*t,.068))
        b=V((.002+.046*t,.081-.004*t*t,.031))
        hand.path([a,a.lerp(b,.51)+Y*.004,b],.0016,'lightleather',7)
        stitches(hand,[a+Y*.0015,b+Y*.0015],8,.00069)
    for j in range(4):
        t=(j-1.5)/1.5
        width=.0161-.0016*max(0.,t)
        x=.002+t*.046
        joint=V((x,.054-.007*t*t,.004+.011*t))
        p=Part("Clasp"+str(j),joint)
        guard=joint+Y*.012-Z*.004
        p.orb(guard,(.0146,.012,.022),'lightleather',16,10,spin(X,.301))
        p.orb(guard+Y*.009,(.011,.0056,.016),'sole',15,9,spin(X,.322))
        reach=[joint+Z*.019,joint+Z*.005,joint]
        start=.103-.106*t
        end=1.521-.19*t*t+.052*sin(.47*j)
        def phalanx(angle):
            r=.047-.002*t*t
            return V((x-.008*sin(angle),r*cos(angle),-r*sin(angle)))
        for k in range(5):reach.append(phalanx(mix(start,end+.278,k/4)))
        finger(p,reach,width,"leather",False,False)
        anchor=phalanx(end)
        pad=Part("Hook"+str(j),anchor,p)
        tips=[phalanx(mix(end-.279,3.102-.194*t-.346*max(.0,t),k/7)) for k in range(8)]
        finger(pad,tips,width*.984,'leather',False,False)
        for obj,pts in [(p,reach[2:]),(pad,tips[1:])]:
            line=[]
            for g,q in enumerate(pts):
                up=axis(V((0,q.y,q.z)))
                line.append(q+X*(width*.897)+up*width*.424)
                if g in [1,3]:
                    obj.path([q+up*width*(.69+.367*cos(v*pi/2))+X*width*v*.781 for v in [-1,-.5,0,.5,1]],.00139,'lightleather',5)
            obj.path(line,.00113,"lightleather",5)
            stitches(obj,[p+X*.00092 for p in line],3,.00057)
        parts+=[p,pad]
    thumb=Part("LatchThumb",(-.018,.02,.081))
    finger(thumb,[(-.013,.018,.084),(-.029,.018,.072),(-.05,.011,.061),(-.061,-.008,.046),
       (-.073,-.026,.037),(-.079,-.04,.018),(-.072,-.046,-.003),(-.063,-.043,-.021)],.021,'leather',True)
    thumb.orb((-.052,.021,.065),(.019,.011,.021),'sole',13,10,spin(Z,.693))
    arm=Part("PullCuff",wrist)
    sleeve(arm,wrist,wrist+Z*.571,1)
    parts+=[thumb,arm]
    finish("red_grip",parts,.043,38)

if __name__=="__main__":atlas()
