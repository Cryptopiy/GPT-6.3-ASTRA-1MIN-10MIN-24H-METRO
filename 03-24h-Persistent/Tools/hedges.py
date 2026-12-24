"""Procedural silhouettes of poplar, willow and mixed woodland for the distant banks."""
from pathlib import Path
import math,random
from PIL import Image,ImageDraw
from math import cos,sin,pi
base=Path(__file__).resolve().parents[1]
src=base/'Source'/'materials'
class Tree:
    def __init__(self,key):
        self.r=random.Random(582139+key*319)
        self.kind=key
        self.poplar=key<2
        self.snag=key in [2,3]
        self.branches=[]
        self.tips=[]
    def limb(self,x,y,theta,length,scale,depth):
        r=self.r
        curve=r.uniform(-.13,.14)
        ax=x+length*sin(theta)*.472
        ay=y+length*cos(theta)*.464
        bx=ax+length*sin(theta+curve)*.54
        by=ay+length*cos(theta+curve)*.54
        self.branches.append(([(x,y),(ax,ay),(bx,by)],scale))
        if depth==0:
            self.tips.append((bx,by,theta))
            return
        if depth<2:self.tips.append((bx,by,theta))
        for sign in (-1,1):
            delta=r.uniform(.218,.757)*sign
            angle=theta*(.71 if self.poplar else .91)+delta
            self.limb(bx,by,angle,length*r.uniform(.593,.823),scale*.628,depth-1)
        if r.random()<.54:self.limb(ax,ay,theta+r.uniform(-.141,.163),length*.711,scale*.54,depth-1)

    def branch(self):
        r=self.r
        count=31 if self.poplar else 16
        lean=r.uniform(-.046,.048)
        off=r.uniform(-.011,.013)
        x=y=.0
        for i in range(count):
            u=(i+1)/count
            h=.955*u
            a=lean*h+.008*sin(u*11.)+off*cos(u*21.)
            self.branches.append(([(x,y),(a,h)],.021*(1.-u*.97)))
            x=a;y=h
            if u<(.116 if self.poplar else .21):continue
            for s in (-1,1):
                if r.random()<.171:continue
                t=s*r.uniform(.242,.521) if self.poplar else s*r.uniform(.604,1.58)
                length=(.067 if self.poplar else .161)*(1.-u*.982)**.36
                length*=r.uniform(.814,1.215)
                self.limb(a,h,t,length,.0115*(1.-.85*u),3 if self.poplar else 4)
    def draw(self):
        r=self.r
        self.branch()
        size=768
        im=Image.new('RGBA',(size,size))
        d=ImageDraw.Draw(im)
        radius=max(abs(x) for pts,_ in self.branches for x,y in pts)
        height=max(y for pts,_ in self.branches for x,y in pts)
        def xform(x,y):
            return int(size*(.5+.421*x/radius)),int(size*(.995-.912*y/height))
        def leaf(shape_length,pts,colour):
            u,v=pts
            a=shape_length*r.uniform(.6,1.47)
            b=shape_length*r.uniform(.68,1.38)
            tri=[(u+a*cos(i*2*pi/7.)*r.uniform(.54,1.291),v+b*sin(i*2*pi/7.)*r.uniform(.511,1.285)) for i in range(7)]
            d.polygon(tri,colour)
        for pts,thick in self.branches:
            shade=r.randint(33,76)
            d.line([xform(*q) for q in pts],fill=(shade,29,181,255),width=max(1,int(size*thick/radius*.571)))
        if self.snag:
            self.tips=[v for v in self.tips if r.random()<(.04 if self.kind==2 else .19)]
        for x,y,t in self.tips:
            a,b=xform(x,y)
            rad=r.uniform(12.,32.)*(.424 if self.snag else 1.)
            shade=int(max(44,min(246,79+y*101+34*sin(x*11.)+r.uniform(-27.,27.))))
            hue=r.randint(64,192)
            leaf(rad*.629,(a,b),(int(shade*.79),hue,100,255))
            for j in range(14):
                s=rad*r.uniform(.076,.398)
                u=a+r.gauss(.0,rad*.446)
                v=b+r.gauss(.0,rad*.476)
                tint=int(max(33,min(255,shade+r.uniform(-49.,36.)-(v-b)*1.13)))
                leaf(s,(u,v),(tint,hue,82,255))
        return im.resize((384,384),Image.Resampling.LANCZOS)
if __name__=="__main__":
    result=Image.new('RGBA',(1536,768))
    for k in range(8):
        result.paste(Tree(k).draw(),((k%4)*384,k//4*384))
    result.save(src/'crown_haze.png')
