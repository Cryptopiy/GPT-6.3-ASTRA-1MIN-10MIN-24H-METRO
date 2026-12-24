"""Original ink drawings for the industrial labels, dial faces and notices.
Run with system Python, from the project directory. Artwork is drawn in pixels
at double resolution, then printed into a tightly packed texture atlas.
"""
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
from math import *
from random import Random
import numpy as np,sys,json
from functools import lru_cache

root=Path(__file__).resolve().parents[2]
src=root/'Source'/'graphics'
rng=Random(4647)
FAC=2
ivory="#f5e1b4"; soot="#2b241f";patina="#47655d";red="#9c3025";dark="#322721"
class Paper:
    def __init__(self,w,h,bg):
        self.w=w;self.h=h;self.bg=bg
        self.im=Image.new("RGBA",(w*FAC,h*FAC),bg)
        self.d=ImageDraw.Draw(self.im)
    def xy(self,pts):
        return [(round(x*FAC),round(y*FAC)) for x,y in pts]
    def finish(self):
        return self.im.resize((self.w,self.h),Image.Resampling.LANCZOS)
    def line(self,pts,ink=soot,width=2):
        self.d.line(self.xy(pts),ink,width=max(1,round(width*FAC)),joint="curve")
    def poly(self,pts,col=soot,border=None,width=1):
        self.d.polygon(self.xy(pts),fill=col,outline=border,width=round(width*FAC))
    def ring(self,x,y,r,border=soot,width=2,fill=None):
        self.d.ellipse(self.xy([(x-r,y-r),(x+r,y+r)]),outline=border,width=round(width*FAC),fill=fill)
    def arc(self,x,y,r,a,b,c=soot,w=2):
        self.d.arc(self.xy([(x-r,y-r),(x+r,y+r)]),a,b,c,width=round(w*FAC))
    def box(self,x,y,a,b,fill=None,border=None,width=2,r=0):
        self.d.rounded_rectangle(self.xy([(x,y),(a,b)]),radius=round(r*FAC),fill=fill,outline=border,width=max(1,round(width*FAC)))
    def label(self,x,y,text,height,ink=soot,font="arialbd",anchor="mm",span=None,outline=0):
        size=round(height*FAC)
        ft=typeface(font,size)
        if span:
            size=min(size,int(size*FAC*span/ft.getlength(text)))
            ft=typeface(font,max(1,size))
        self.d.text((round(x*FAC),round(y*FAC)),text,ink,font=ft,anchor=anchor,stroke_width=round(FAC*outline))
    def border(self,col=ivory,edge=7,width=5,rounding=10):
        self.box(edge,edge,self.w-edge,self.h-edge,None,col,width,rounding)

@lru_cache(maxsize=256)
def typeface(font,size):
    return ImageFont.truetype("C:/Windows/Fonts/"+font+".ttf",size)

def clock_point(origin,a,r):
    return (origin[0]+r*cos(radians(a)),origin[1]+r*sin(radians(a)))

def round_meter(unit,marks,number,title):
    p=Paper(480,480,(0,0,0,0))
    p.ring(240,240,239,soot,3,"#e1caa0")
    p.ring(240,240,218,"#715131",2)
    p.arc(240,240,196,141,399,soot,3)
    p.arc(240,240,211,329,399,red,9)
    for i in range(61):
        angle=141+258*i/60
        major=i%6==0
        minor=i%3==0
        ink=soot if i<=45 else red
        a=clock_point((240,240),angle,202)
        b=clock_point((240,240),angle,169 if major else (179 if minor else 186))
        p.line([a,b],ink,4 if major else (2.65 if minor else 1.8))
        if major:
            point=clock_point((240,240),angle,137)
            p.label(*point,str((i//6)*marks),28,ink,"bahnschrift",span=58)
    p.label(240,181,unit,58,soot,"bahnschrift",span=146)
    p.ring(240,240,17,soot,3)
    p.label(240,296,"Электромера",17,soot,"ariali")
    p.label(240,321,title,19,soot,"arialbd")
    p.label(240,345,"1,5   ~    кл. II",15,soot,"consolab")
    p.label(240,374,"№ "+str(number)+"   79 г.",18,soot,"consolab")
    p.box(166,401,314,455,soot,r=18)
    return p.finish()

def rect_meter(unit,num):
    p=Paper(320,220,"#e5cda9")
    p.arc(160,226,194,225,315,soot,3)
    for j in range(31):
        a=225+j*3
        point=clock_point((160,226),a,188 if j%5 else 178)
        tip=clock_point((160,226),a,202)
        color=red if j>24 else soot
        p.line([point,tip],color,3 if j%5 else 4)
        if j%5==0:
            p.label(*clock_point((160,226),a,154),str(j),21,color,'bahnschrift')
    p.label(161,136,unit,41,soot)
    p.label(258,175,num,17,soot,"consolab")
    p.label(58,175,"КЛ. 2",14,soot,"consolab")
    p.box(113,183,207,249,soot,r=20)
    p.border(soot,3,3,2)
    return p.finish()


def bolt():
    p=Paper(320,304,(0,0,0,0))
    p.poly([(160,6),(314,288),(6,288)],"#f1a019","#201e19",16)
    p.poly([(164,88),(208,88),(163,169),(193,158),(125,251),(142,192),(116,201)],soot)
    return p.finish()

def nameplate(w,h,text,col=patina,ink=ivory,font="bahnschrift",size=.73,border=4):
    p=Paper(w,h,col)
    if border:p.border(ink,border*2,border,border*2)
    p.label(w*.5,h*.507,text,h*size,ink,font,span=w-border*6-18)
    return p.finish()

def controls():
    return {
        "volts":round_meter("V",50,37604,"Э 531"),
        "amperes":round_meter("А",20,41981,"Э 335"),
        "pressure":round_meter("кгс/см²",1,77012,"ДМ-50"),
        "safety":rect_meter("А","М-15"),
        "coil":rect_meter("кВ","М-26"),
        "hazard":bolt(),
        "relay":nameplate(800,112,"РП–06   •   ВЫХОД НА ПОВЕРХНОСТЬ","#233533",ivory),
        "breaker":nameplate(480,104,"РУБИЛЬНИК",red),
        "signal":nameplate(384,80,"СЕТЬ  380 В",soot),
        "inventory":nameplate(624,78,"ЗАТОНСКАЯ  № 07-136  •  1979",ivory,soot,"consolab"),
        "on":nameplate(192,96,"ВКЛ",patina),
        "off":nameplate(192,96,"ОТКЛ",soot),
    }


def atlas(name,tiles,width=2048,height=1024,margin=7):
    out=Image.new("RGBA",(width,height),(0,0,0,0))
    rects={}
    shelves=[]
    for key,im in sorted(tiles.items(),key=lambda item:-item[1].height):
        w,h=im.size
        for shelf in shelves:
            if shelf[0]+w+margin<=width and shelf[2]>=h+margin*2: break
        else:
            shelf=[margin,margin+sum(s[2] for s in shelves),h+margin*2]
            shelves.append(shelf)
        x,y=shelf[:2]
        if y+h+margin>height:raise ValueError(f"{name} atlas overflow {y+h+margin}")
        out.paste(im,(x,y))
        # Dilate margins into the gutters to protect small printed letters at a distance.
        out.paste(im.crop((0,0,w,1)).resize((w,margin)),(x,y-margin))
        out.paste(im.crop((0,h-1,w,h)).resize((w,margin)),(x,y+h))
        out.paste(im.crop((0,0,1,h)).resize((margin,h)),(x-margin,y))
        out.paste(im.crop((w-1,0,w,h)).resize((margin,h)),(x+w,y))
        rects[key]=(x,y,w,h)
        shelf[0]+=w+2*margin
    out.save(src/(name+'.png'))
    gd='extends RefCounted\n# Generated from the project drawings in Tools/art/ink.py\n'
    gd+=f'const Sheet=preload("res://graphics/{name}.png")\nconst RECTS={{\n'
    for k,v in sorted(rects.items()):gd+=f'\t"{k}":Vector4({v[0]},{v[1]},{v[2]},{v[3]}),\n'
    (src/(name+'.gd')).write_text(gd+"}\n",encoding='utf8')
    print(name,len(tiles),'used height',max(x[1]+x[3] for x in rects.values()),height)
if __name__=="__main__":
    atlas("instruments",controls())
