"""Dial for the ferryman's wrist monitor. Angles also appear in manometer.gd."""
from math import *
from random import Random
from ink import Paper, src
from PIL import Image,ImageFilter
import numpy as np

def gauge():
    size=640
    c=size/2
    ivory='#e0c393'
    zinc='#ead5ae'
    ink='#24201f'
    tar='#302723'
    vermilion='#a92a1b'
    blue='#2f4745'
    oxide='#764622'
    p=Paper(size,size,ivory)
    p.ring(c,c,309,tar,4,'#e5cda3')
    p.ring(c,c,298,ink,2)
    point=lambda a,r:(c+cos(a)*r,c-sin(a)*r)
    a0=1.27*pi
    run=-1.54*pi
    at=lambda hp,r:point(a0+run*hp/100.,r)
    def arc(low,hi,r,color,w):
        p.line([at(x,r) for x in np.linspace(low,hi,round(hi-low)*4+2)],color,w)
    arc(-.5,100.5,286,ink,2.4)
    arc(-.17,25.,278,vermilion,16)
    arc(25.,100,277,tar,2.5)
    arc(0.,100.,238,tar,1.87)
    for i in range(101):
        major=i%10==0
        mid=i%5==0
        pt=249 if mid else 271
        col=ink if i>25 or not major else '#8b211d'
        p.line([at(i,227 if major else pt),at(i,286)],col,7.36 if major else (4.71 if mid else 2.23))
        if i%20==0 or i==50:
            p.label(*at(i,192 if i<100 else 185),str(i),42 if i%20==0 else 31,col,'bahnschrift',outline=.327)
        elif major:
            x,y=at(i,208)
            p.ring(x,y,5.46,col,2,col)
    # Manufacturer's small letterpress stamp.
    p.label(c,213,'ПУЛЬС',31,blue,'bahnschrift',outline=.36)
    p.line([(255,240),(385,240)],blue,2.4)
    p.label(c,260,'МК–4',21,blue,'bahnschrift')
    p.ring(c,c,50,oxide,2)
    p.ring(c,c,42,ink,3)
    p.ring(c,c,36,tar,6,'#ac804c')
    for s in (-1,1):
        p.ring(c+s*106,c+49,8,tar,3,oxide)
        p.line([(c+s*106-6,c+49+4*s),(c+s*106+6,c+49-4*s)],ink,2.1)
    # Faded heart, broken by a thin pulse line.
    lobe=[(320,477),(265,426),(262,410),(267,396),(277,389),
          (293,384),(308,388),(320,400)]
    p.poly(lobe+[(640-x,y) for x,y in reversed(lobe)],vermilion)
    p.line([(238,424),(292,424),(304,414),(314,440),(327,400),(337,424),(402,424)],zinc,6.41)
    p.label(c,507,'№ 07136',24,tar,'consolab')
    p.label(c,542,'З А Т О Н',19,ink,'arialbd')
    for d in [568,575]:
        p.line([(258,d),(309,d),(315,d-5),(320,d),(325,d-5),(331,d),(382,d)],blue,2.1)
    # A thin brown deposit near the seam. Wear varies across the entire dial.
    rng=Random(464047)
    for _ in range(950):
        a=rng.uniform(-pi,pi)
        r=310-rng.random()**2*304
        b=rng.random()**7*2.7+.335
        x,y=point(a,r)
        col=rng.choice([zinc,oxide,'#af783a','#89542c',ivory,ivory])
        p.ring(x,y,b,col,1,col)
    for _ in range(57):
        a=rng.uniform(-pi,pi)
        r=rng.uniform(100,301)
        x,y=point(a,r)
        d=rng.uniform(0,tau)
        len0=rng.random()**2*73+2
        p.line([(x,y),(x+len0*cos(d),y+len0*sin(d))],rng.choice([zinc,oxide,ivory]),rng.uniform(.32,.93))
    rgb=np.asarray(p.finish().convert("RGB"),np.float32)
    rand=np.random.default_rng(81598)
    y,x=np.mgrid[:size,:size]/320.-1
    r=np.sqrt(x*x+y*y)
    def noise(n):
        seed=Image.fromarray(rand.normal(0.,1.,(n,n)).astype(np.float32))
        return np.asarray(seed.resize((size,size),Image.Resampling.BICUBIC))
    bloom=noise(34)*.036+noise(90)*.033+noise(5)*.021+noise(320)*.052+noise(570)*.03
    rim=np.clip((r-.665)/.316,0,1)
    rust=np.clip(.713*rim**3+.052*noise(17)+.086*noise(40)+.082*noise(151),0,1)
    rust*=np.clip(.751+noise(23)*.45,0,1)
    gold=np.array([.32,.46,.58])
    surface=rgb*((1.+bloom[:,:,None])*(1.-gold*rust[:,:,None]))
    surface+=3.8*rand.normal(0.,1.,surface.shape)
    surface=np.clip(surface,0,255).astype('uint8')
    im=Image.fromarray(surface,'RGB')
    im.save(src/'lifeline.png',optimize=True)

if __name__=='__main__':
    gauge()
