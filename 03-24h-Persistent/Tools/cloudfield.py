"""Numerically integrate light in two layers of turbulent maritime stratus.
A square azimuthal map stores opacity and two premultiplied irradiance terms.
No scene captures, downloaded maps, neural model weights or source textures.
"""
from pathlib import Path
import math,sys,time
import torch as t
import torch.nn.functional as F
import numpy as np
from PIL import Image

BASE=Path(__file__).resolve().parents[1]
DEST=BASE/'Source'/'materials'
device='cuda' if t.cuda.is_available() else 'cpu'
def grid(n):
    w=(t.arange(n,device=device,dtype=t.float32)+.5)/n
    y,x=t.meshgrid(w,w,indexing='ij')
    return x,y
def tile(image,x,y):
    # Periodic bilinear sampling with a single shared edge row.
    border=F.pad(image.unsqueeze(0),(1,1,1,1),mode='circular')
    gain=image.shape[-1]/(image.shape[-1]+2.)
    coord=t.stack((x,y),dim=-1).unsqueeze(0)
    coord=(t.remainder(coord,1.)-.5)*(2.*gain)
    return F.grid_sample(border,coord,mode='bilinear',align_corners=False)[0]
def field(size):
    return t.randn(size,size,device=device)*.693
class Octave:
    def __init__(self,n,depth):
        self.depth=depth
        self.n=n
        self.knots=t.randn(math.ceil(depth)+2,n,n,device=device)
    def __call__(self,x,y,height):
        pos=height*self.depth
        i=int(pos)
        a=pos-i
        im=self.knots[i].lerp(self.knots[i+1],a*a*(3.-2.*a))
        s=t.stack((x,y),dim=0)
        uv=s*self.n-.5
        u=uv-t.floor(uv)
        uv=(uv+u*u*(3.-2.*u)-u+.5)/self.n
        return tile(im.unsqueeze(0),uv[0],uv[1])[0]
def curve(v):
    u=t.clamp(v,0.,1.)
    return u*u*(3.-2.*u)
def prepare(N):
    x,z=grid(N)
    base=t.stack([field(5),field(5)])
    disp=tile(base,x,z)*.048
    wind=tile(t.stack([field(12),field(12)]),x,z)*.0196
    channels=[]
    for d in (5,10,19,37,71,143,291,539):
        channels.append(Octave(d,max(1.9,d*.149)))
    return x,z,disp,wind,channels
def sample(prep,h):
    x,z,disp,wind,channels=prep
    eddy=disp*(.29+h*.61)+wind*(.87-h*.53)
    u=x+.048*h+eddy[0]
    v=z+.018*h+eddy[1]
    core=channels[0](u,v,h)*.463+channels[1](u,v,h)*.363
    warp=channels[2](u,v,h)
    noise=core+.307*warp
    a=u+.0063*noise
    b=v+.0059*warp
    for i,weight in enumerate([.289,.224,.145,.096,.061]):
        q=channels[3+i](a,b,h)
        # Eroded cauliflower edges and smoother interior vapour.
        noise+=weight*(.71-abs(q+.436))+.04*q
    top=.817+.167*core
    bottom=.208-.059*core+.064*warp
    layers=curve((h-bottom)*7.26)*curve((top-h)*6.7)
    return curve((noise+.452)*1.612-2.98*(1.-layers))

def bake(N=1024,output=2304,slices=88):
    print(device,N,output,slices,flush=True)
    t.manual_seed(374826)
    prep=prepare(N)
    sun=math.radians(19.)
    elev=math.radians(17.)
    levels=.108
    step=levels/slices
    x,z=grid(N)
    a=x+math.sin(sun)*step/math.tan(elev)
    b=z-math.cos(sun)*step/math.tan(elev)
    viewx,viewz=grid(output)
    viewx=viewx*2.-1.
    viewz=viewz*2.-1.
    radius=t.sqrt(viewx*viewx+viewz*viewz)
    tilt=t.clamp(radius,max=1.)*math.pi*.5
    steep=t.sqrt(t.cos(tilt)**2+.0137)
    spread=t.sin(tilt)/(steep*radius.clamp_min(.0001))
    u,v=viewx*spread,viewz*spread
    shaft=t.zeros_like(x)
    sky=t.zeros_like(x)
    alpha=t.zeros_like(viewx)
    illumination=t.zeros_like(viewx)
    cloudlight=t.zeros_like(viewx)
    thickness=7.283/slices
    started=time.perf_counter()
    for j in range(slices):
        h=1.-(j+.5)/slices
        particles=sample(prep,h)*thickness
        shaft=tile(shaft.unsqueeze(0),a,b)[0]
        optical=shaft+particles*(.5/math.sin(elev))
        spot=t.exp(-optical)+.39*t.exp(-.238*optical)
        sky_top=t.exp(-.478*(sky+.49*particles))
        # Isotropic skylight from above and a second bounce off the terrain.
        fill=.811*sky_top+.189*(.421+abs(h-.5))
        shaft+=particles/math.sin(elev)
        sky+=particles
        channels=t.stack((particles,spot*.721,fill))
        dist=.179+levels*h
        beam=tile(channels,u*dist+.497,v*dist+.253)
        coverage=1.-t.exp(-beam[0]/steep)
        illumination=illumination.lerp(beam[1],coverage)
        cloudlight=cloudlight.lerp(beam[2],coverage)
        alpha=alpha.lerp(t.ones_like(alpha),coverage)
        if j%16==0:print(j,time.perf_counter()-started,flush=True)
    values=t.stack((alpha,illumination,cloudlight),dim=-1)
    image=values.clamp(0,1).mul(255).round().byte().cpu().numpy()
    print('mean',image.mean(axis=(0,1)),flush=True)
    return image

if __name__=="__main__":
    test="--proof" in sys.argv
    with t.inference_mode():
        image=bake(640,1056,72) if test else bake(1280,2816,131)
    out=BASE/'QA'/'stratus_v2.png' if test else DEST/'stratus.png'
    Image.fromarray(image).save(out)
