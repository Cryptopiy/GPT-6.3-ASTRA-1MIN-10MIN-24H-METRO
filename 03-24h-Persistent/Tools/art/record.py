"""Right leather glove holding a portrait sheet toward the camera."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from gloves import *
from finish import finish

def record():
    reset()
    hand=Part('Reading')
    wrist=V((.207,-.116,.025))
    # Inner palm behind the right-hand margin. The four fingers hold the back.
    hand.sweep([(wrist+V((.012,-.018,.007)),.034,.03),(wrist,.047,.039),
        ((.178,-.087,.002),.047,.042),((.159,-.066,-.009),.043,.036),
        ((.142,-.047,-.018),.043,.031),((.13,-.032,-.025),.038,.019)],
        "leather",24,X,shape=leather_warp)
    hand.orb((.153,-.046,.009),(.029,.053,.031),'leather',21,15,spin(Z,.484))
    hand.orb((.187,-.077,-.002),(.024,.047,.028),'sole',18,12,spin(Z,.44))
    for j in range(4):
        t=j-1.5
        x=.124+.008*j
        y=-.034-t*.018
        start=V((x,y,-.021))
        pts=[start+V((.028,-.028,.002)),start+V((.014,-.011,.0)),start,start+V((-.016,.011,.002)),start+V((-.044-.008*sin(j),.028,.008)),start+V((-.068+.007*j,.036-.004*j,.009))]
        finger(hand,pts,.0128-j*.00058,'leather',False,True)
        hand.orb(start+V((.01,.002,-.009)),(.016,.012,.014),'sole',14,8,spin(Z,-.125))
    base=V((.157,-.057,.022))
    thumb=Part('FoldThumb',base)
    finger(thumb,[base+V((.023,-.026,-.013)),base+V((.008,-.011,.0)),base,base+V((-.014,.019,.004)),(.123,-.029,.025),(.111,-.019,.02),(.099,-.017,.014),(.092,-.014,.011)],.0166,'leather',True,False)
    thumb.sweep([((.137,-.04,.037),.012,.003),((.123,-.026,.041),.011,.004),((.112,-.018,.036),.01,.004),((.101,-.016,.031),.009,.003)],'lightleather',14,Y)
    for t in [-1,1]:
        pts=[(.163,-.061+.009*t,.04),(.142,-.037+.009*t,.041),(.121,-.023+.009*t,.039),(.107,-.017+.01*t,.032),(.098,-.015+.009*t,.026)]
        thumb.path(pts,.00071,'seam',6)
        stitches(thumb,[V(p)+Z*.00046 for p in pts],5,.00044)
    for i in range(4):
        p=V((.178,-.069,.029))+V((.0055,-.009,.001))*i
        hand.path([p+V((-.013,-.009,.002)),p+V((.001,.002,.003)),p+V((.012,.004,-.007))],.00116,'seam',6)
    cuff=Part('PageCuff',wrist)
    sleeve(cuff,wrist,(.355,-.361,.171),1)
    finish('reading',[hand,thumb,cuff],.042,36)
if __name__=='__main__':record()
