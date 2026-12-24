"""Short porcelain plate beneath the two brass screw heads."""
from ink import *

if __name__=="__main__":
    plate=Paper(768,168,(0,0,0,0))
    warm="#e8d7af"
    charcoal="#203536"
    plate.box(0,0,767,167,warm,"#794625",4.,22)
    plate.box(9,8,758,159,None,charcoal,2.,18)
    plate.label(384,77,"АПТЕЧКА",136,charcoal,'bahnschrift',span=567,outline=2.2)
    for x in [41,727]:
        plate.ring(x,84,21,"#895637",2)
    plate.finish().save(src/"sanitary.png")
