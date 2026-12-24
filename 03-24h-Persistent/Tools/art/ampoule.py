"""Interchangeable ceramic cartridge for the old diver's pressure cuff."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from smithy import *
colors.update(dict(capsafety='d24a16',capwhite='dfcba2',capblack='201d1a',
                   capclear='9f4e0a',serum='ffac28',spruce='124a4e'))

def make():
    reset()
    R.seed(23339)
    p=Metal("Ampoule")
    knob=Metal("Plunger",(0.,77.,0.),p)
    level=Metal("Dose",(0.,-37.,20.83),p)
    # A stepped bake-lite cap and spring-loaded central button.
    p.barrel(-Y*68.,Y*64.,19.418,'capwhite',56,r2=19.751,lip=2.1)
    p.lathe(O,Y,[(53.,19.743),(56.,20.21,.837),(58.,20.1,.419),(72.,20.11,.064),
        (74.,19.967,.176),(75.499,18.483,.743),(76.382,16.42,.836),(76.691,15.,.26),
        (76.747,11.,.11),(76.71,10.,.642),(76.,9.26,.312),(75.,9.178,.0),
        (69.412,9.24,.0,'capblack'),(69.,17.42,.0,'capblack')],'capwhite',50,closed=True)
    p.rim(Y*72.,Y,19.721,.513,'marina',54,6)
    p.barrel(Y*66.,Y*75.,9.381,'capblack',25,lip=.91)
    knob.barrel(Y*66.,Y*87.,7.498,'marina',27,lip=1.1)
    knob.barrel(Y*82.94,Y*90.74,11.331,'capsafety',36,r2=11.981,lip=2.216)
    knob.rim(Y*90.118,Y,8.312,.719,'capsafety',42,6)
    knob.block(Y*90.48,(10.6,1.3,2.1),'capwhite',.527)
    knob.block(Y*90.49,(2.1,1.34,10.6),'capwhite',.53)
    # Pressure seal, blunt locating spindle with three ribs.
    p.barrel(-Y*76.,-Y*66.,13.172,'capwhite',32,r2=18.41,lip=1.378)
    p.rim(-Y*74.91,Y,13.787,.721,'marina',32)
    p.barrel(-Y*91.,-Y*74.,9.845,'capblack',32,r2=11.946,lip=1.31)
    for i in range(3):p.rim(-Y*(78.21+4.14*i),Y,11.229-.414*i,1.272,'capblack',32)
    p.barrel(-Y*91.5,-Y*88.,6.284,'nickel',28,lip=.67)
    p.barrel(-Y*92.1,-Y*90.,4.037,'gunblack',19,lip=.38)
    p.lathe(O,Y,[(-55.34,19.1),(-54.711,20.23,.587),(-54.286,20.619,.923),(-53.,20.77,.613),
        (-51.77,20.61,.14),(48.119,20.76,.241),(49.191,20.86,.607),(50.718,20.322,.728),
        (51.46,19.88,.432),(51.548,18.47,.183),(48.714,18.318,.0),(-54.,18.7,.0)],'capsafety',61,closed=True)
    p.rim(-Y*53.,Y,20.71,.434,'ochre',48)
    p.rim(Y*49.,Y,20.86,.391,'ochre',48)
    # Recessed amber window, inner piston and graduations. Dose is a
    # separate drawable with its pivot at the bottom of the glass.
    p.inset((0.,-16.5,20.163),Z,X,11.2,46.,5.,'firebrass',plate='capblack')
    p.block((0.,-16.3,20.344),(9.,44.2,.842),'capclear',.382)
    level.block((0.,-17.,20.87),(7.391,40.,.514),'serum',.237)
    level.bead((.0,2.7,20.932),(3.691,1.463,.42),'speck',17,7)
    for i in range(7):
        y=-35.+i*6.216
        length=5.1 if i%3==0 else 2.67
        start=.284
        a,b=start,start+.05*length
        p.trail([(20.84*sin(k),y,20.84*cos(k)) for k in arc(a,b,5)],.422,'capwhite',6)
    for side in (-1,1):
        for i in range(9):
            at=1.571*side+.109*(i-4.)
            p.barrel((20.16*sin(at),11.,20.16*cos(at)),(20.37*sin(at),39.,20.37*cos(at)),
                     1.012,'capsafety',7,r2=1.127,lip=.65)
    finish("ampoule",[p,knob,level],.018,54)

if __name__=="__main__":make()
