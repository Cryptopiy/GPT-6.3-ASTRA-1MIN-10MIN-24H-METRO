"""Generate wet claw prints directly from contact pads and channels."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
rng=np.random.default_rng(519334)
s=np.linspace(-1.,1.,320)
x,y=np.meshgrid(s,s)

def grain(d):
    w=gaussian_filter(rng.normal(size=x.shape),d)
    return w/max(w.std(),.00001)

def soft(a,b,d):
    k=np.clip((d-a)/(b-a),0.,1.)
    return k*k*(3.-2.*k)

def shape(path):
    w=x*0.+100.
    for p,q in zip(path,path[1:]):
        a,b,r=p
        u,v=q[0]-a,q[1]-b
        t=np.clip(((x-a)*u+(y-b)*v)/max(1.e-7,u*u+v*v),.0,1.)
        w=np.minimum(w,np.hypot(x-a-u*t,y-b-v*t)-r-(q[2]-r)*t)
    return w

def imprint(large):
    broad=grain(21)
    ridge=grain(4)
    ripple=grain(1.37)
    dust=grain(.33)
    lines=grain((14.,1.02))
    pads=[
        [(-.269,.246,.174),(-.143,.311,.214),(.014,.381,.201),(.285,.265,.161)],
        [(-.148,.123,.179),(.131,.126,.163)],
        [(-.021,.441,.241),(-.017,.486,.217)]
    ]
    tips=[]
    for i in range(3 if large else 4):
        k=(i-1.) if large else ((i-1.5)/1.5)
        start=.431*k
        j=rng.uniform(-.041,.032)
        h=-.33+.061*abs(k)+j
        r=.161 if large else .128
        pads.append([(start*.719,h+.138,r*.811),(start,h,r),(start*1.126,h-.137,r*.837)])
        a=start*1.15
        tips.append([(a,h-.224,.012),(a*1.126,h-.334,.041),(a*1.181,h-.576+abs(k)*.107,.008)])
    pad=shape(pads[0])
    for seq in pads[1:]:pad=np.minimum(pad,shape(seq))
    claw=shape(tips[0])
    for seq in tips[1:]:claw=np.minimum(claw,shape(seq))
    d=pad+.019*broad+.012*ridge+.009*ripple+.006*dust
    toes=soft(.071,-.019,d)
    core=soft(.021,-.11,d)
    nails=soft(.017,-.017,claw+.008*lines+.004*dust)
    scuff=soft(.08,-.028,d+.051*lines)*soft(-.041,.249,pad)
    rim=soft(.049,.0,abs(d-.013))
    spray=soft(.17,.067,d)*soft(.84,1.39,ridge*.146+.136*lines+.362*dust+.32*ripple)
    wet=toes*(.686+.147*ridge+.092*lines+.091*dust+.103*ripple)+.274*rim
    a=np.clip(wet+nails+.79*scuff+.743*spray,.0,1.)*soft(1.,.943,np.maximum(abs(x),abs(y)))
    gap=soft(-.97,.012,ripple*.287+ridge*.156+dust*.166+.213)
    a*=.227+gap*.773
    v=1.+.296*ridge+.243*ripple+.237*lines+.171*dust
    color=np.array([32,23,17])[None,None,:]*v[:,:,None]
    color*=1.-core[...,None]*.286
    color+=np.array([84.,56.,29.])[None,None,:]*(rim*.631+spray*.592)[...,None]
    color*=1.-nails[...,None]*.85
    h=-.21*core-.1*toes+.16*rim-.41*nails+.019*ridge+.013*ripple
    dy,dx=np.gradient(gaussian_filter(h,1.34))
    normal=np.stack((-dx*6.2,dy*6.2,np.ones(dx.shape)),-1)
    normal/=np.linalg.norm(normal,axis=-1)[...,None]
    rough=np.clip(.43+.12*ripple+.09*ridge-.218*toes+.17*rim,.071,.695)
    orm=np.dstack((1.-.19*core,rough,0.*rough))
    return np.dstack((color,a*255.)),127.5+127.5*normal,255.*orm

def bake(dir):
    dir.mkdir(exist_ok=True,parents=True)
    for i in range(2):
        data=imprint(not i)
        for img,name in zip(data,["mud","groove","damp"]):
            field=Image.fromarray(np.uint8(np.clip(img,0,255)))
            field.resize((192,192),Image.Resampling.LANCZOS).save(dir/(name+str(i)+".png"))

if __name__=="__main__":
    root=Path(__file__).parent
    bake(root/'silt' if root.name=='QA' else root.parent/'Source'/'materials'/'silt')
