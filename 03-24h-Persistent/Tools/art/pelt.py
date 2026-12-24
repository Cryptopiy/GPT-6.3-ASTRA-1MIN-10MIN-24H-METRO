"""Generate periodic scalar fields for the hide of the river predators.
R stores height, G pigments and occlusion, B a keratin mask and A moisture.
Run with ordinary Python 3 and NumPy / SciPy / OpenCV.
"""
from pathlib import Path
import cv2 as cv
import numpy as np
from scipy.spatial import cKDTree
root=Path(__file__).resolve().parents[2]
side=1024
Y,X=np.mgrid[:side,:side].astype('float32')/side
rng=np.random.default_rng(128444)
def per(n,m=None):
    k=m or n
    field=rng.standard_normal((k,n),dtype='float32')
    return cv.remap(field,X*n,Y*k,cv.INTER_CUBIC,borderMode=cv.BORDER_WRAP)
def sat(x):
    return np.clip(x,0.,1.)
def smooth(a,b,t):
    t=sat((t-a)/(b-a))
    return t*t*(3.-2.*t)
def gate(x,width):
    return np.exp(-x*x/(width*width))
def nearest(u,v,n):
    sites=rng.random((n,2))
    tile=np.stack((u.ravel(),v.ravel()),-1)
    d,idx=cKDTree(sites,boxsize=1.).query(tile,k=2,workers=4)
    shape=u.shape
    return d[:,0].reshape(shape).astype('float32'),d[:,1].reshape(shape).astype('float32'),idx[:,0].reshape(shape)
def distort():
    return .0125*per(6)+.00367*per(17)+.00126*per(46)+.00044*per(121)
def knobs(u,v,n=520):
    # Horny papillae vary from fresh smooth beads to old hollow rims.
    d,_,idx=nearest(u,v,n)
    size=(.0037+.015*rng.random(n)**2.41)[idx]
    f=d/size
    exposed=rng.random(n)[idx]>.411
    relief=rng.uniform(.39,1.,n)[idx]
    fringe=gate(f-.89,.17)
    tip=gate(f,.411)
    scar=gate(f-.323,.128)*exposed
    width=gate(f,.724)
    raised=relief*(width+.217*scar-.124*fringe-.717*exposed*tip)
    color=relief*(.169*width-.466*fringe+.214*scar-.473*tip)
    return raised,color,width
def skin():
    u=X+distort()
    v=Y+distort()*.913
    # Small irregular scutes clipped by the shortest Voronoi bisector.
    d,d2,idx=nearest(u,v,4650)
    d*=68.
    delta=(d2*68.-d)
    gate_ridge=smooth(.008,.296+.05*per(8),delta)
    dome=gate(d,.594)
    flake=(.32+.49*dome)*gate_ridge
    pigment=rng.uniform(-1.,1.,4650)[idx]
    bumps,col,tip=knobs(X+distort()*.38,Y+distort()*.42,636)
    pore=per(329)
    fine=per(559)
    cavities=smooth(1.088,1.774,pore+.424*fine+.21*per(43))
    grit=per(137)
    fracture=.58*per(5)+.26*per(14)+.13*per(29)+.046*per(81)
    crack=gate(fracture,.054)*smooth(-.41,.63,per(6))
    wave=gate(np.sin((u*2.+v*11.)*np.pi+.655*per(9)),.196)
    wrinkle=(.273*wave+.75*crack)*(1.-tip)
    grain=.64*grit+.29*pore+.277*fine
    factor=smooth(-1.48,.779,per(4)+.417*per(14))*.73+.27
    relief=.34+.253*(flake-.321)*factor+.026*grain+.516*bumps-.092*cavities-.139*wrinkle
    coloration=.51+.239*(flake-.39)*factor+.16*pigment*gate_ridge*factor+.279*col+.047*grain-.261*cavities-.251*wrinkle+.091*per(6)
    keratin=.117+.871*tip+.441*col+.136*grit+.21*dome*factor
    moisture=.496+.19*per(14)+.1*grit+.036*grain+.26*tip+.068*per(4)-.16*wrinkle
    fields=np.stack([relief,coloration,keratin,moisture],axis=2)
    print("CORNIFIED",np.percentile(fields,[1,50,95,99],axis=(0,1)))
    return (sat(fields)*255+.5).astype('uint8')
if __name__=="__main__":
    path=root/"Source/materials/epidermis.png"
    data=cv.cvtColor(skin(),cv.COLOR_RGBA2BGRA)
    ok,encoded=cv.imencode(".png",data)
    if not ok: raise IOError(str(path))
    encoded.tofile(path)
