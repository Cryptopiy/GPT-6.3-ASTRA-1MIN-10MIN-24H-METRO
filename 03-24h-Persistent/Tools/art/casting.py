"""Shadow casters and shallow water silhouettes for the insulated pipes."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from pipeline import *
def simple(i):
    b=Part("Outline"+str(i))
    for j in range(2):
        r=.308 if j==0 else .222
        z=.36 if j==0 else -.411
        run=lateral(r,z) if i==2 else rise(r,z if i==0 else -z)
        b.sweep([(v,r+.008) for v in run.pts],"hotmain",11,up=run.u,caps=False)
        if i<2:
            flanges=[run.station(x) for x in ([41.74,46.533,49.071] if j==0 else [42.236,45.591,48.83])]+[.6,run.total-.756]
        else:
            flanges=[(k+.43)*run.total/4 for k in range(4)]
        for t in flanges:
            p,d=run.at(t)
            b.tube(p-d*.056,p+d*.056,r+.091,"hotmain",10)
    return b
if __name__=="__main__":
    reset()
    export('heat_outline',[simple(i) for i in range(3)])
