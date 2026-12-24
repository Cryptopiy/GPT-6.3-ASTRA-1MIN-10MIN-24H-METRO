"""Print plates for the lamp, bridge and returning swallow. All paths use
the same Co-ordinate system as the full-HD canvas in launch.gd."""
from ink import Paper, typeface
from pathlib import Path
import numpy as np
from random import Random
from math import *
from PIL import Image,ImageFilter,ImageDraw
import bowsign
from functools import lru_cache

src=Path(__file__).resolve().parents[2]/'Source'
W,H=1920,1080
cx,cy=960,372
paper='#101a1e'
fg='#e8dfc7'
rust='#c68a4d'
rng=Random(708)
ink='#0d1517'

def broken(b,x,y,width,tilt,span=10,h=41):
    def pt(i,j=0):
        return x+width*i/span, y+i*tilt/span-j
    b.line([pt(0,h),pt(span,h)],ink,4)
    for i in range(span+1):
        a=h if i%2==0 else 0
        if i>0:
            b.line([end,pt(i,a)],ink,3.8)
            b.line([pt(i-1,a),pt(i,h-a)],ink,1.3)
            b.line([pt(i-.5,h/2),pt(i-.5)],ink,1.6)
        end=pt(i,a)
        b.line([pt(i),pt(i,h)],ink,2.1)
        if i%2==0:b.line([pt(i),pt(i,h+5)],ink,2.5)
        if i%4==0:b.line([pt(i),pt(i,h+14)],ink,2.5)
    b.line([pt(0,4),pt(span,4)],ink,2)
    b.line([pt(.3,h-5),pt(span-.1,h-5)],ink,1.2)
    b.line([pt(0),pt(span)],ink,6)
    b.line([pt(0,-6),pt(span,-6)],ink,1.7)
    for i in range(span*2):
        b.line([pt(i*.5),pt(i*.5,-6)],ink,1)
    for i in range(0,span,4):
        b.line([pt(i,h+12),pt(i+.5,h+12)],ink,2)
        b.line([pt(i-.45,h+9),pt(i+.45,h+9)],ink,1.1)

def emblem():
    side=400
    p=Paper(side,side,(0,0,0,0))
    d=ImageDraw.Draw(p.im)
    for ix in range(700):
        s=(ix-20)/660
        ratio=min(1.,max(0.,(s-.328)*1.61))
        r=255-59*ratio
        g=201-139*ratio
        b=110-72*ratio
        d.line([(0,ix),(800,ix)],fill=(round(r),round(g),round(b),255))
    # distant loading cranes, abandoned grain silos and cable poles
    for _ in range(53):
        x=rng.uniform(35,372)
        high=237-rng.uniform(1,17)*(1-abs(sin((x-140)*.017)))
        p.box(x,high,x+rng.uniform(2,14),249,'#a54929')
    for x,h in ((300,31),(315,46),(319,60),(340,39),(360,20)):
        p.line([(x,239),(x,239-h)],'#aa512e',3.3)
        p.line([(x-4,239-h+.1),(x+2,239-h+.1)],'#aa512e',1.)
    p.poly([(112,209),(134,207),(140,232),(144,257),(108,257)],ink)
    p.box(108,210,138,219,ink)
    p.poly([(267,211),(289,214),(294,257),(261,257)],ink)
    p.box(260,211,294,219,ink)
    p.box(269,218,272,252,'#e17d3d')
    p.box(114,221,117,242,'#e87a36')
    broken(p,22,207,144,0,6,36)
    broken(p,243,216,150,-30,6,38)
    p.line([(141,175),(184,179),(213,214)],ink,3.2)
    p.line([(140,201),(188,208),(209,226)],ink,4)
    p.line([(160,206),(179,181),(191,200),(173,222)],ink,2.4)
    p.line([(166,211),(176,230),(175,217)],ink,1.9)
    p.line([(181,181),(186,151),(187,198)],ink,1.9)
    p.line([(180,178),(182,200),(186,206)],ink,1.5)
    p.line([(167,172),(188,165),(208,189)],ink,1.3)
    p.line([(230,238),(249,203),(254,185),(267,172),(265,207)],ink,2.7)
    p.line([(217,216),(255,169),(268,167)],ink,2.2)
    p.line([(213,236),(224,214),(245,219),(265,209)],ink,3.5)
    p.line([(250,202),(257,231)],ink,2.1)
    p.line([(238,219),(240,226),(239,242)],ink,1.2)
    for u,v,w in ((134,155,183),(227,264,172),(43,167,155),(268,373,148),(170,246,174)):
        p.line([(u+(v-u)*t/22,w+sin(pi*t/22)*(v-u)*.112) for t in range(23)],ink,1.3)
    # River print. Displaced broken reflections in the waves.
    p.box(0,246,400,400,ink)
    for i in range(183):
        x=rng.gauss(206,65)
        y=rng.uniform(249,376)
        p.line([(x,y),(x+rng.uniform(1,52),y)],'#df6d35' if y<305 else '#d24d30',rng.uniform(.48,2.84))
    for j in range(9):
        x=rng.gauss(199,14)
        y=248+j*6.8
        p.line([(x-41/(1+j*.2),y),(x+41/(1+j*.2),y)],'#efae62',2.4)
    # Mirrored bird from the hand-painted ferry pennant.
    bowsign.cream=ink
    bowsign.green='#efac53'
    bowsign.emblem(p,208,104,75)
    mask=Image.new("L",p.im.size)
    m=ImageDraw.Draw(mask)
    m.ellipse((75,75,725,725),fill=255)
    p.im.putalpha(mask)
    p.ring(200,200,163,rust,2)
    p.ring(200,200,172,'#7c613e',.86)
    for j in range(120):
        r=180 if j%10==0 else (176 if j%5==0 else 174)
        a=j*pi/60
        p.line([(200+u*cos(a),200+u*sin(a)) for u in [171,r]],'#8f724f',1.8 if j%5==0 else .9)
    for j in range(4):
        a=j*pi/2
        p.line([(200+u*cos(a),200+u*sin(a)) for u in [169,187]],'#e4b574',3)
    return p.finish()

def letters(p,y,w=90,h=113):
    def draw(k,l,sign=fg):
        x0=960+(k-2)*131-w*.5
        p.poly([(x0+u/100*w,y+v/125*h) for u,v in l],sign)
    draw(0,[(2,12),(21,0),(78,0),(96,13),(96,49),(83,58),(98,73),(98,110),(81,125),
      (21,125),(1,113),(1,83),(30,83),(30,95),(36,100),(64,100),(69,96),(69,78),(62,73),(36,73),
      (36,49),(62,49),(68,44),(68,28),(63,24),(36,24),(30,29),(30,39),(2,39)])
    draw(1,[(-4,125),(25,0),(75,0),(104,125),(71,125),(67,101),(32,101),(28,125)])
    draw(1,[(39,77),(49,24),(52,24),(62,77)],ink)
    draw(2,[(-4,0),(104,0),(104,29),(66,29),(66,125),(34,125),(34,29),(-4,29)])
    draw(3,[(0,17),(18,0),(81,0),(99,17),(99,107),(81,125),(18,125),(0,107)])
    draw(3,[(31,31),(36,26),(62,26),(68,31),(68,94),(62,99),(36,99),(31,94)],ink)
    draw(4,[(0,0),(31,0),(31,47),(68,47),(68,0),(99,0),(99,125),(68,125),(68,75),(31,75),(31,125),(0,125)])
    for i in range(5):
        d=960+(i-2)*131-w*.5
        p.line([(d+28,y-7),(d+43,y+124)],ink,1.37)


gen=np.random.default_rng(3753226)
def noise(step):
    z=gen.normal(0,1,(ceil(H/step),ceil(W/step))).astype('f')
    if step==1:return z
    return np.asarray(Image.fromarray(z).resize((W,H),Image.Resampling.BICUBIC))

def printed(mark):
    y,x=np.mgrid[:H,:W].astype('f')
    x-=cx
    y-=cy
    dist=np.hypot(x,y)
    # Hydrographer's sounding lines. No photographic layer.
    topo=noise(389)*1.7+noise(107)*.21+noise(27)*.034+noise(8)*.005
    topo+=np.sin(.003*y)+x*.001
    topo*=3.2
    dy,dx=np.gradient(topo)
    slope=np.hypot(dx,dy)+.005
    inkleg=np.maximum(.0,1.-np.abs(np.rint(topo)-topo)/slope)
    base=np.array([9.,16.,19.],dtype='f')
    a=1.-np.clip(np.hypot(x/W,(y-103)/H)*1.73,0.,1.)
    halo=np.exp(-dist/231)
    light=1.+halo*.47+a*.32
    n1=noise(1)
    n2=noise(2.6)
    n3=noise(13)
    n4=noise(73)
    fib=1.38*n1+.84*n2+.56*n3+1.33*n4
    glow=halo**2.5
    bg=base*light[...,None]+(glow*37)[...,None]*np.array([1.,.51,.19],dtype='f')
    bg+=fib[...,None]*.71
    zone=np.clip((np.abs(x)-354)*.0043,0.,1.)*(.46+.47*a)
    bg+=((inkleg*13.+1.2*np.sin(topo*2))*zone)[...,None]
    coat=np.asarray(mark,dtype='f')
    decay=(n1*.81+n2*.61+n3*.623+n4*.358)
    vig=np.clip((1.32-decay)*.029,0,.33)+np.clip((decay-1.59)*.66,0,.97)
    strength=np.clip(coat[...,3]/255.,0.,1.)*(1.-vig)
    layer=np.maximum(coat[...,:3]+fib[...,None]*3.,0)
    out=bg*(1.-strength[...,None])+layer*strength[...,None]
    return Image.fromarray(np.clip(out,0,255).astype('uint8'))

def mark():
    p=Paper(W,H,(0,0,0,0))
    letters(p,584,93,112)
    title="ПОСЛЕДНИЙ РЕЙС"
    for j,c in enumerate(title):
        p.label(960+31*(j-(len(title)-1)*.5),749,c,27,'#f3bf80','bahnschrift')
    for s in (-1,1):
        p.line([(960+s*239,750),(960+s*306,750)],rust,1.58)
    e=emblem()
    f=p.finish()
    f.alpha_composite(e,(cx-200,cy-200))
    printed(f).save(src/'beacon.png')
    e.save(src/'port.png')
if __name__=="__main__":
    mark()
