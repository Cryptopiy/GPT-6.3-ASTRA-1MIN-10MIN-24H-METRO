"""Generate the game's small projected bullet pocks and the normals of
their raised lips. Formulae are in decal coordinates, x transverse to grain.
This is pure procedural texture authoring without photographic inputs.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
import math
N=384
grid=(np.arange(N)+.5)*(2./N)-1.
x,y=np.meshgrid(grid,grid)
rng=np.random.default_rng(35872)

def soft(lo,hi,v):
    t=np.clip((v-lo)/(hi-lo),0.,1.)
    return t*t*(3.-2.*t)

def grain(s):
    f=gaussian_filter(rng.normal(size=x.shape),s)
    return (f-f.mean())/f.std()

def direction(k,u,v):
    return u*np.cos(k)+v*np.sin(k),v*np.cos(k)-u*np.sin(k)

def mix(first,second,a):
    a=np.clip(a,.0,1.)[...,None]
    return np.asarray(first)*(1.-a)+np.asarray(second)*a

def shade(kind):
    wide=grain(16.)
    folds=grain(4.)
    scratches=grain(1.46)
    speck=grain(.46)
    a=np.arctan2(y,x)
    rr=np.hypot(x,y)
    r=rr+.028*wide+.012*folds+.009*scratches+.002*speck
    soot=soft(.879,.238,r)
    edge=soft(.457,.179,r)
    dark=[26,19,17]
    epsilon=1.e-5
    cracks=x*.0
    glints=x*.0
    fissures=x*.0
    if kind=='stone':
        pits=grain(1.387)
        stain=.159*soot+.153*edge
        outer=.536+.067*wide+.052*folds+.021*scratches
        inner=.22+.028*folds+.011*speck
        ring=soft(outer,outer-.066,r)
        crater=soft(inner,inner-.039,r)
        smoke=soft(.798,.438,r+.044*pits)
        base=mix([39,35,32],[174,163,148],ring)
        points=rng.uniform(-.478,.478,size=(27,2))
        d1=d2=x*0.+100.
        for u,v in points:
            dist=np.hypot(x+.012*folds-u,y+.009*wide-v)
            d1,d2=np.minimum(d1,dist),np.minimum(d2,np.maximum(d1,dist))
        seam=soft(.027,.001,d2-d1)
        for j in range(13):
            turn=rng.uniform(-math.pi,math.pi)
            h,w=direction(turn,x,y)
            band=np.abs(w+.018*folds+.012*wide+.006*scratches)
            length=rng.uniform(.441,.984)
            crack=soft(.016,.0001,band)*soft(.16,.29,h)*soft(length,.423,h)
            cracks=np.maximum(cracks,crack)
        shadow=(.47*seam+.331*cracks)*ring
        noise=(wide*.117+folds*.131+speck*.09+scratches*.111)
        base=base*(1.-shadow+noise)[...,None]
        base=mix(base,dark,cracks*.87)
        base=mix(base,[39,34,32],soft(inner+.136,inner,r))
        base=mix(base,[11,8,7],crater)
        alpha=np.maximum(.34*smoke+.68*ring,.876*cracks)+stain
        z=.072*ring-.063*seam*ring-.421*crater-.097*cracks+noise*.16*ring
    elif kind=='steel':
        burr=soft(.301,.24,r)
        acid=soft(.466,.148,r)
        dent=soft(.213,.079,r)
        tear=soft(.127,.083,r)
        chip=soft(.199,.142,r)*(1.-tear)
        for j in range(19):
            u,v=direction(rng.uniform(-math.pi,math.pi),x,y)
            length=rng.uniform(.287,.887)
            thick=rng.uniform(.0028,.0141)
            g=soft(thick,.0,abs(v+.007*scratches+.006*folds))*soft(.122,.196,u)*soft(length,.212,u)
            glints=np.maximum(glints,g)
        noise=wide*.071+scratches*.109+speck*.122
        base=mix([31,25,24],[99,96,88],burr)
        base=mix(base,[218,203,177],chip)
        base=mix(base,[211,197,174],glints)
        base=base*(1.+noise)[...,None]
        base=mix(base,[5,6,7],tear)
        alpha=np.maximum(soot*.617+acid*.434+chip,glints)
        z=-.257*dent-.237*tear+.113*chip+.03*burr+.042*glints+noise*.113*burr
    else:
        fiber=grain((14.,1.02))
        wood=grain((42.,2.7))
        path=x+.01*folds+.014*wide
        shatter=np.hypot(path,y*.72)+.014*speck+.016*fiber+.036*wood
        ring=soft(.437,.377,shatter)
        hole=soft(.231,.138,shatter)
        split=np.abs(path+.053*wood)
        cracks=soft(.011,.001,split)*soft(.936,.25,abs(y))
        for j in range(17):
            offset=rng.uniform(-.293,.293)
            peak=rng.uniform(.341,.957)
            w=rng.uniform(.005,.046)
            q=soft(w,.0,abs(path+offset))*soft(peak,.269,abs(y))
            fissures=np.maximum(fissures,q)
        base=mix([67,42,19],[185,135,81],ring)
        noise=np.clip(wood*.076+fiber*.193+scratches*.064+speck*.071,-.672,.384)
        base=base*(1.+noise)[...,None]
        base=mix(base,[198,162,94],fissures)
        base=mix(base,[21,11,7],np.maximum(hole,cracks))
        alpha=np.maximum(soot*.38+ring*.791,np.maximum(cracks,fissures))
        z=.114*ring+noise*.154*ring-.44*hole-.073*cracks+.089*fissures
    alpha=np.clip(alpha*soft(.99,.901,rr),.0,1.)
    return base,alpha,z

def bake(dest):
    dest.mkdir(parents=True,exist_ok=True)
    for k in ['stone','steel','wood']:
        for j in range(2):
            c,alpha,z=shade(k)
            h=gaussian_filter(z,1.39)
            dy,dx=np.gradient(h)
            normals=np.stack((-dx*31.7,dy*31.7,np.ones(dx.shape)),-1)
            normals/=np.linalg.norm(normals,axis=-1)[...,None]
            rgb=np.dstack((c,alpha*255.))
            name=k+str(j)
            im=Image.fromarray(np.uint8(np.clip(rgb,0.,255.)))
            normal=Image.fromarray(np.uint8(np.clip(127.5+normals*127.5,0.,255.)))
            for key,source in [(name,im),(name+'_n',normal)]:
                source.resize((192,192),Image.Resampling.LANCZOS).save(dest/(key+'.png'))
            print(name,round(np.mean(alpha),4))

if __name__=="__main__":
    root=Path(__file__).parent
    bake(root/'strikes' if root.name=="QA" else root.parent/'Source'/'materials'/'strikes')
