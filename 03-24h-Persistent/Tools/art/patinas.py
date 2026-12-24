"""Generate four tileable scalar fields for the surface shaders.
R is a warped fissure network, G an erosion field, B seepage and A fine grunge.
No source images. Coordinates repeat every 2048 samples on both axes.
"""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image
D=2048
real=np.float32
rng=np.random.default_rng(143799)
Y,X=np.indices((D,D),dtype=real)/D
def norm(im):
    x=im-im.mean()
    return x/(x.std()+1.e-6)
def noise(x,y=None,q=None):
    if y is None:y=x
    samples=rng.standard_normal((y,x),dtype=real)
    u,v=q if q is not None else (X,Y)
    vals=map_coordinates(samples,[v*y,u*x],mode='grid-wrap',order=3)
    return norm(vals)
def fbm(freq,n,decay=.5,q=None):
    return norm(sum(noise(*[a*2**i for a in freq],q=q)*decay**i for i in range(n)))
def worley(u,v,count):
    seeds=rng.random((count,count,2),dtype=real)*.88+.06
    iu=np.floor(u*count).astype('int32')
    iv=np.floor(v*count).astype('int32')
    fu, fv= u*count-iu, v*count-iv
    near=np.full((D,D),1e4,dtype=real)
    other=near.copy()
    for i in [-1,0,1]:
        for j in [-1,0,1]:
            x,y=seeds[(iv+j)%count,(iu+i)%count].transpose(2,0,1)
            dist=(fu-i-x)**2+(fv-j-y)**2
            other=np.minimum(other,np.maximum(near,dist))
            near=np.minimum(dist,near)
    return np.sqrt(other)-np.sqrt(near)
def pack(arr):
    return np.clip(.5+norm(arr)*.181,.0,1.)
def sat(x):return np.clip(x,.0,1.)

def generate():
    ux=X+.011*fbm((19,19),6,.55)
    uy=Y+.009*fbm((17,17),6,.51)
    w=worley(ux,uy,9)
    w2=worley(.77*ux+.23*X,.77*uy+.23*Y,21)
    chips=fbm((21,16),7,.721)
    grain=rng.standard_normal((D,D),dtype=real)
    quality=fbm((66,66),4,.72)
    fine=fbm((387,384),3,.77)
    erosion=pack(.451*chips+.14*grain+.292*quality+.244*fine)
    printing=sat(1.03-w*104.+chips*.17)*sat(noise(19)*.36+.44)
    printing+=sat(.91-w2*68.+fine*.166)*sat(noise(23)*.173+.19)
    bleeding=np.exp(-w*17.)*sat(.33+chips*.12)
    scars=sat(printing+bleeding+.17*gaussian_filter(printing,1.3,mode='wrap'))
    seep=X+.0022*fbm((33,11),5,.51)
    runoff=fbm((73,4),5,.631,q=(seep,Y))
    stripes=fbm((269,18),3,.684,q=(seep,Y))
    seepage=pack(.66*runoff+.303*stripes+.187*quality+.429*noise(13,5)+.113*grain)
    grunge=pack(.41*fine+.178*grain+.28*noise(133)+.269*noise(57)+.27*noise(11))
    fields=np.stack([scars,erosion,seepage,grunge],axis=2)
    root=Path(__file__).resolve().parents[2]
    dest=root/'Source'/'materials'/'patina.png'
    Image.fromarray((fields*255).astype('uint8')).save(dest)
    print(dest.name,fields.shape,dest.stat().st_size)
if __name__=="__main__":generate()
