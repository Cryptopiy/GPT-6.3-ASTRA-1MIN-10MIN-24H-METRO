"""Height, edge gradient and density fields for the impact on the lens.

The two sheets have different source distributions. A rake throws liquid
along the swipe, a bite spits two short radial clusters. No asset inputs.
"""
from pathlib import Path
import math
import sys
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image

W, H = 1536, 480
rng = np.random.default_rng(7638523)
rand = rng.uniform

def noise(scale):
    m = gaussian_filter(rng.normal(size=(H,W)).astype(np.float32),scale)
    return m / max(1e-6, m.std())

def smooth(a,b,v):
    a = np.clip((v-a)/(b-a),0.,1.)
    return (3.-2.*a)*a*a

def pattern(bite):
    h = np.zeros((H,W),np.float32)
    y,x = np.mgrid[:H,:W].astype(np.float32)
    def drop(px,py,r,aspect=1.,theta=0.):
        # Render only the bounding square, with a bias to the trailing end.
        radius = int(2.4*r*max(1.,aspect))+4
        x0,y0 = max(0,int(px)-radius),max(0,int(py)-radius)
        x1,y1 = min(W,int(px)+radius),min(H,int(py)+radius)
        if x1<=x0 or y1<=y0:return
        u = (x[y0:y1,x0:x1]-px)/r
        v = (y[y0:y1,x0:x1]-py)/r
        a,b = math.cos(theta),math.sin(theta)
        along = (u*a+v*b)/aspect
        over = v*a-u*b
        k = rand(.0,.065)+.17*min(aspect-1.,1.)
        width = np.clip(1.-along*k,.3,1.3)
        d2 = along*along + (over/width)**2
        q = h[y0:y1,x0:x1]
        height = np.sqrt(np.maximum(.0,1.-d2))
        d = height * np.clip(.25+r*.046,.355,.99)
        q[:]=np.sqrt(q*q+d*d)
    if bite:
        jets = [(504,17,.4,125,13.),(681,37,1.03,123,7.),(798,7,1.46,136,9.),(937,38,2.,108,18.),(990,9,2.52,191,10.)]
    else:
        jets = [(285,0,.331,287,8.),(614,8,.576,200,11.),(744,2,.646,188,7.),
                (877,9,.691,299,14.),(1098,-4,1.071,131,5.),(1186,9,1.707,121,4.)]
    for px,py,angle,length,limit in jets:
        width = rand(.24,.56)
        for i in range(33):
            t = rand(.0,1.4)**1.39
            a = angle+rng.normal(0.,width)
            r = limit*rand(.34,1.49)/(1.+t*1.28)
            cx=px+t*length*math.cos(a)+rng.normal(0.,11.)
            cy=py+33.+t*length*math.sin(a)+rng.normal(0.,12.)
            stretch = 1.+(1.34 if not bite else .61)*(t+.1)*rand(.2,1.59)
            drop(cx,cy,r,stretch,a)
            # Secondary droplets form groups around a single trajectory.
            for j in range(int(rand(2.,11.))):
                offset = rng.normal(.0,22.)
                off = rng.normal(.0,9.)
                drop(cx+offset*math.cos(a)-off*math.sin(a),cy+offset*math.sin(a)+off*math.cos(a),
                     rand(.041,.319)*r+.44,rand(1.,1.+.68*stretch),a+rand(-.31,.31))
    for j in range(147):
        px=rng.normal(W*.532,W*.205)
        py=rng.exponential(.287*H)
        drop(px,py,rand(.89,2.744),rand(1.,1.649),rand(.29,2.7))
    grain = noise(2.)*.068+noise(.64)*.079+noise(7.)*.053
    h = gaussian_filter(h*(1.+grain),.91)
    film = gaussian_filter(h,6.)+gaussian_filter(h,15.)*.45
    warp = (noise(28.)*.177+noise(10.)*.127+noise(4.)*.054+grain*.322)
    plume = np.exp(-((x/W-.5)**2*8.46+(y/H+.08+warp*.142)**2*13.47))
    density = np.clip((.46+.566*warp)*.87*plume+film*.529,0.,1.)
    # Offset sheen lives on the edge, never in the middle of a drop.
    gy,gx = np.gradient(h)
    light = np.clip(((gx*.375+gy*.927)*2.65+.08)*smooth(.0,.31,h),0.,1.)
    mask = smooth(.003,.073,x/W)*smooth(.999,.921,x/W)*smooth(.986,.891,y/H)
    field = np.stack((h*.873+film*.237,light,density),axis=-1)*mask[...,None]
    return np.clip(field*255.+.5,0.,255.).astype('uint8')

if __name__=="__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/"Source/materials/spindrift.png"
    pixels = np.concatenate([pattern(False),pattern(True)],axis=0)
    Image.fromarray(pixels).save(path)
    print(path,pixels.shape, pixels.mean(axis=(0,1)))
