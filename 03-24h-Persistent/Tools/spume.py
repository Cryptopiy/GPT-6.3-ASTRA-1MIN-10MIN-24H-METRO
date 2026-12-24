"""Periodic dye advection and two scales of air cells in propeller foam.
The four numeric fields have a repeat length of 7.24 metres on the surface.
"""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import cv2
root=Path(__file__).resolve().parents[1]
cv2.setNumThreads(5)
rng=np.random.default_rng(16726)
n=1024
v,u=np.mgrid[:n,:n].astype(np.float32)
def pull(a,x,y):
    return cv2.remap(a,x.astype(np.float32),y.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
def noise(k):
    src=rng.standard_normal((k,k)).astype(np.float32)
    return pull(src,u*k/n,v*k/n)
def standard(d):
    return (d-np.mean(d))/max(np.std(d),1e-6)
def current(psi):
    # Curl of a periodic stream function.
    dx=np.roll(psi,1,axis=0)-np.roll(psi,-1,axis=0)
    dy=np.roll(psi,-1,axis=1)-np.roll(psi,1,axis=1)
    return dx/dx.std(),dy/dy.std()

def roll():
    x,y=u.copy(),v.copy()
    for radius,k in [(51,6),(26,13),(12,26),(5.5,53),(2.3,96)]:
        dx,dy=current(noise(k))
        for i in range(7):
            mx=pull(dx,x,y)*(radius/14)
            my=pull(dy,x,y)*(radius/14)
            a,b=x+mx,y+my
            x+=pull(dx,a,b)*(radius/7)
            y+=pull(dy,a,b)*(radius/7)
    return x,y

def froth(k,x,y):
    anchors=rng.uniform(0.,n,(k*k,2))
    t=cKDTree(anchors,boxsize=(float(n),float(n)))
    query=np.stack((x%n,y%n),axis=-1).astype(np.float64)
    dist,_=t.query(query,k=2,workers=4)
    gap=(dist[:,:,1]-dist[:,:,0])*(k/n)
    return np.exp(-gap**1.6*32.).astype(np.float32)
def main():
    x,y=roll()
    dye=standard(.793*noise(7)+.561*noise(14)+.44*noise(24)+.31*noise(47)+.25*noise(97)+.139*noise(246))
    plume=standard(pull(dye,x,y))
    curl=np.clip(.511+.263*plume,.0,1.)
    seam=np.exp(-(plume+.023)**2*4.771)
    x2=u+3.173*noise(62)+8.97*noise(23)
    y2=v+3.173*noise(62)+8.97*noise(23)
    cells=froth(53,x2,y2)
    holes=froth(151,u+1.264*noise(163),v+1.264*noise(163))
    fine=noise(471)*.124
    clumps=np.clip(.566*seam+.148*plume+.44*cells+.35*holes+.147*fine,.0,1.)
    pic=np.stack([curl,clumps,.673*holes+.327*cells,np.clip(.4+.311*seam+fine+.123*noise(34),.0,1.)],axis=-1)
    field=np.round(pic*255.).clip(0,255).astype(np.uint8)
    path=root/'Source'/'materials'/'spume.png'
    cv2.imwrite(str(path),cv2.cvtColor(field,cv2.COLOR_RGBA2BGRA))
    print(path,field.mean(axis=(0,1)))
if __name__=="__main__":main()
