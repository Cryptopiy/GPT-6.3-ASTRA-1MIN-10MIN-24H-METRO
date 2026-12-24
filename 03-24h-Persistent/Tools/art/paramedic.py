"""Ferryman's right glove around a 41 mm pressure tube.
Separate articulated index, thumb and three curved supporting fingers.
The wrist shares the gauntlet and the same leather cut as the pilot grip.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from deckhand import *

def assemble():
    reset()
    R.seed(13721)
    hand=Metal('Medic')
    palm_knots=[(93.,-53.,87.,34.,32.),(78.,-31.,71.,43.,35.5),
        (61.,-8.,51.,50.,36.),(54.,12.,32.,55.,27.1),
        (52.,23.,13.,57.,26.5),(48.,23.,-2.,56.,22.9),(46.,18.,-12.,46.,16.),(41.,20.,-17.,29.71,12.41)]
    body=palm(hand,palm_knots,Y,.53)
    for i,a in enumerate((.161,1.314,2.371,-1.47)):
        body.seam(hand,a,2,25,'harness_dark','linenwax' if i in (0,1) else 'welt',.941,.389,.136)
    heel=palm(hand,[(86.,-33.,79.,32.,33.),(69.,-23.,66.,39.,31.),
        (53.,-9.,55.,39.5,31.),(39.,7.,44.2,32.,25.),(23.,26.,41.31,26.,21.),
        (16.,40.,38.,20.,17.),(9.46,45.46,38.94,15.,12.)],Y,-.683)
    heel.seam(hand,-.68,6,None,'harness_dark','braided',1.73,.431,.11)
    heel.seam(hand,1.41,1,None,'harness_dark','welt',1.012,.471,.088)
    for i in range(3):
        at=V((63.,33.-i*26.,2.34*i))
        hand.bead(at,(11.,15.,20.),'harness_dark',18,12,spin(X,-.084*i))
    fingers=[]
    for i in range(3):
        y=31.-i*26.44
        z=-14.+i*2.841
        start=V((42.,y,z))
        f=Metal("Loop"+str(i),start,hand)
        fingers.append(f)
        pts=[(44.,y+4.,z+12.),(37.,y+1.,z-6.),(22.,y+.381,z-16.71),
            (2.,y-1.11,-34.86),( -16.711,y-3.74,-30.41),(-29.,y-6.1,-19.74),
            (-32.991,y-8.3,-7.3),(-33.86,y-9.83,-.0),(-32.71,y-10.07,5.34)]
        phalanx(f,pts,13.21-i*.613,Y,accent=i==0,exposed=i in (0,2),shift=.861*i)
    index=Metal("Push",(46.,54.,2.),hand)
    # Index pad sits just above the upper orange button before it depresses.
    tip=[(47.,47.,4.),(43.,62.,-10.),(31.,84.,-20.),(16.,98.,-19.48),
        (1.63,103.21,-8.93),(-4.3,103.61,4.78),(-5.71,102.713,11.31),
        (-6.14,100.95,17.386),(-6.43,99.41,20.18)]
    phalanx(index,tip,13.38,(.7,-.71,.09),accent=True,exposed=True,reverse=True,shift=1.433)
    thumb=Metal("Opposed",(41.,5.,49.),hand)
    ridge=[(58.,-6.,51.),(42.,7.,49.),(28.,24.,47.),(9.3,34.4,39.61),
        (-8.7,40.31,35.27),(-22.514,45.731,29.),(-26.11,48.923,24.79),
        (-28.73,49.94,19.77),(-30.174,51.181,16.371)]
    phalanx(thumb,ridge,17.43,Y,True,True,True,False,.5)
    cuff=gauntlet(0)[0]
    cuff.origin=mm((80.,-32.,74.))
    # The loose canvas bellows stretch toward the elbow. Do not scale
    # the leather cuff or the hardware at the wrist along with the sleeve.
    from grip_shapes import shape
    direction=axis(ELBOW[0]-RP)
    def reach(p):
        t=(p-cuff.origin).dot(direction)
        raw=clamp((t-.129)/(.361-.129),0.,1.)
        w=raw*raw*(2.-raw)
        return p+direction*(w*1.135)
    shape(cuff,"Reach",reach)
    finish("paramedic",[hand,*fingers,index,thumb,cuff],.03,45)

if __name__=="__main__":assemble()
