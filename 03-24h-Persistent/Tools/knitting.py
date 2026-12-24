"""Parametric rib stitch for the deck mechanic's hat, scarf and cuffs.

Values are tangent slopes in RG, wool/alpaca yarn value in B, impression of
the loop in A. All four fields repeat every 16 stitches by 16 courses.
"""
from pathlib import Path
import math
import numpy as np
from scipy.interpolate import CubicSpline
import cv2
root=Path(__file__).resolve().parents[1]
cv2.setNumThreads(5)
s=64
n=16*s
v,u=np.mgrid[:n,:n].astype(np.float32)
rng=np.random.default_rng(763414)
def sample(field,x,y):
    return cv2.remap(field,x.astype(np.float32),y.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
def noise(nu,nv):
    raw=rng.standard_normal((nv,nu)).astype(np.float32)
    return sample(raw,u*nu/n,v*nv/n)
def soften(z,d):
    k=int(math.ceil(3*d))
    w=2*k+1
    return cv2.GaussianBlur(np.pad(z,k,'wrap'),(w,w),d)[k:-k,k:-k]
def cloth():
    # A strand rises through the previous course, loops behind the top
    # of the stitch and returns between the legs of its neighbours.
    p=np.asarray([(-.5,-.32,-.13),(-.28,-.262,-.082),(-.166,-.044,.0),
        (-.236,.221,.067),(-.295,.485,.08),(-.372,.846,.028),(-.318,1.121,-.077),
        (-.141,1.249,-.147),(.131,1.252,-.136),(.324,1.124,-.051),
        (.357,.794,.037),(.283,.516,.082),(.212,.214,.083),(.143,-.052,.005),
        (.261,-.263,-.112),(.5,-.32,-.13)])
    length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    a=np.linspace(0,length[-1],174)
    c=CubicSpline(length,p)(a)
    # Calculate knit and purl height fields at the same time. The repeat
    # is tessellated by the shader-compatible 2 knit / 2 purl rib below.
    W=4*s
    y,x=(np.mgrid[:s,:W].astype(np.float32)+.5)/s
    high=np.full_like(x,-.4)
    fibers=high.copy()
    for stitch in range(4):
        back=stitch in (2,3)
        ground=-.068 if back else .01
        for j,(cx,cy,cz) in enumerate(c):
            d=c[min(j+1,len(c)-1)]-c[max(0,j-1)]
            size=.191+.009*math.cos(19*a[j])
            dx=(x-(stitch+.5+cx)+2.)%4.-2.
            dy=(y-cy+.5)%1.-.5
            z2=size*size-dx**2-(dy*.794)**2
            top=np.sqrt(np.clip(z2,.0,None))
            offset=(d[0]*dy-d[1]*dx)/max(.0001,np.linalg.norm(d[:2]))
            twist=np.cos(4.*(np.arctan2(offset,top)+a[j]*3.57))
            z=top+ground+(-cz if back else cz)+twist*.009
            valid=(z2>=0.)&(z>high)
            high[valid]=z[valid]
            fibers[valid]=twist[valid]
    zz=np.tile(high,(16,4))
    ff=np.tile(fibers,(16,4))
    x=u+noise(17,12)*2.47+noise(32,32)*.918+noise(91,92)*.416
    y=v+noise(12,21)*3.226+noise(33,34)*1.162+noise(79,98)*.584
    yarn=sample(ff,x,y)
    wool=sample(zz,x,y)
    frizz=noise(612,152)*.641+noise(467,512)*.346+noise(n,n)*.571
    wool=soften(np.maximum(-.18,wool),1.041)
    bump=soften(wool+.013*frizz,1.034)
    dx=(np.roll(bump,-1,1)-np.roll(bump,1,1))*s*.367
    dy=(np.roll(bump,-1,0)-np.roll(bump,1,0))*s*.367
    norm=1./np.sqrt(1.+dx*dx+dy*dy)
    dye=.516+.146*wool+.117*frizz+.164*noise(38,51)+.047*yarn+.077*noise(118,129)
    # Single pale fibres in the spun wool.
    line=(noise(383,138)+.74*noise(349,361))*.47
    dye+=np.clip(line-.647,.0,.34)
    pic=np.stack((.5-.5*dx*norm,.5-.5*dy*norm,dye,.322+1.972*wool),axis=-1)
    return np.round(pic*255.).clip(0,255).astype(np.uint8)
if __name__=="__main__":
    field=cloth()
    path=root/'Source'/'materials'/'stockinette.png'
    cv2.imwrite(str(path),cv2.cvtColor(field,cv2.COLOR_RGBA2BGRA))
    print(path,field.mean(axis=(0,1)))
