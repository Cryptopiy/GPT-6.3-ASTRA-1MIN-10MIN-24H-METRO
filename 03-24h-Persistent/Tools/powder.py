"""A periodic 64^3 density and curl field for short-lived gas effects.
Lay out 8 x 8 slices with a one texel wrapped border. Red is a rolled-up
large eddy, green turbulence, blue a smooth low frequency warp.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates

N=64
root=Path(__file__).resolve().parents[1]
rng=np.random.default_rng(128741)

def field(s):
    v=rng.standard_normal((N,N,N)).astype('f')
    a=gaussian_filter(v,s,mode="wrap")
    return (a-a.mean())/a.std()

def roll():
    v=[field(4.31) for _ in range(3)]
    def grad(x,d):return np.roll(x,1,d)-np.roll(x,-1,d)
    c=np.array([grad(v[1],2)-grad(v[2],1),
                grad(v[2],0)-grad(v[0],2),
                grad(v[0],1)-grad(v[1],0)])
    return c/np.std(c)

def pack(o):
    return np.clip(.5+(o-o.mean())/o.std()*.194,.0,1.)

def density():
    large=field(4.21)
    flow=roll()
    grid=np.indices(large.shape).astype('f')
    pressure=map_coordinates(large,grid+flow*2.761,order=3,mode="grid-wrap")
    rough=.931*field(2.11)+.574*field(.94)+.282*field(.42)
    noise=map_coordinates(rough,grid+flow*1.52,order=3,mode="grid-wrap")
    return np.stack((pack(pressure+.154*noise),pack(noise),pack(field(6.831))),-1)

def bake(dest):
    v=density()
    tiles=np.pad(v,[(0,0),(1,1),(1,1),(0,0)],mode="wrap")
    w=N+2
    img=tiles.reshape(8,8,w,w,3).transpose(0,2,1,3,4).reshape(w*8,w*8,3)
    Image.fromarray(np.round(img*255.).astype('uint8')).save(dest)
    print(dest,img.shape, "channel ranges",v.std((0,1,2)))

if __name__=="__main__":
    bake(Path(__file__).parent/"eddies.png" if Path(__file__).parent.name=="QA" else root/"Source"/"materials"/"eddies.png")
