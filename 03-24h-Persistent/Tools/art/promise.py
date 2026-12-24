"""A handwritten letter, drawn on both sides of a piece of ruled stock."""
from sheets import *
from booking_labels import path

W,H=1136,1456
blue="#354466"
faint="#848478"
navy="#23395b"
scarlet="#af3d24"
letterpaper="#efdebc"
rand=Random(1379)
def nib(p,points,w=2,c=blue,rough=1.09,second=.0):
    # Slight pressure variations and the odd wet spot near the end of a stroke.
    trail=[]
    for a,b in zip(points,points[1:]):
        x0,y0=a
        x1,y1=b
        n=1+int(hypot(x1-x0,y1-y0)/7)
        for k in range(n):
            t=k/n
            trail.append((x0+(x1-x0)*t+rand.uniform(-rough,rough),y0+(y1-y0)*t+rand.uniform(-rough,rough)))
    trail.append(b)
    p.line(trail,c,w)
    if second>0:p.line([(x+rand.uniform(-2,3),y+rand.uniform(-1,4)) for x,y in trail],c,second)

def pen(p,x,y,text,height,ink=blue,span=920,tilt=-.021,font="segoesc"):
    face=typeface(font,round(height*FAC))
    height=min(height,height*span*FAC/face.getlength(text))
    face=typeface(font,round(height*FAC))
    dx=0.
    for ch in text:
        dy=sin(.009*dx)*3.1+sin(.034*dx)*1.44+rand.uniform(-1.,1.)
        f=face if rand.randrange(8) else typeface(font,round(height*FAC*.963))
        p.d.text(((x+dx)*FAC,(y+dy+tilt*dx)*FAC),ch,ink,font=f,anchor="ls")
        dx+=face.getlength(ch)/FAC*rand.uniform(.972,1.022)

def cranes(p,point,unit=1.,colour=navy):
    def curve(points,w):
        nib(p,[(point[0]+x*unit,point[1]+y*unit) for x,y in points],w*unit,colour,.712)
    curve([(-29,13),(-17,5),(0,3),(18,5),(31,3),(38,-3),(43,0)],3.7)
    curve([(-6,4),(-18,-12),(-46,-18),(-57,-18),(-65,-25)],4.3)
    curve([(-5,5),(13,-11),(37,-13),(43,-21)],3.6)
    curve([(-22,10),(0,8),(17,6),(26,4)],3.2)
    curve([(-29,13),(-8,9),(3,3)],1.9)
    curve([(-33,11),(-4,7)],2.1)

def quay_drawing(p):
    def ink(points,w=2,col=blue,r=1.6):
        nib(p,points,w,col,r)
    # A railway crossing sketched from her childhood memory.
    ink([(51,292),(162,277),(300,296),(503,283),(846,300),(1054,296)],2.1,faint)
    for x in range(610,1039,7):
        y=rand.randrange(238,289)+cos(x/53)*12
        ink([(x,284),(x+4,y),(x+11,283)],1.6,faint,1.1)
    for x in [423,728,1026]:
        ink([(x-26,204),(x-28,219),(x-21,228),(x-27,281),(x+18,284),(x+16,226),(x+24,218),(x+22,202)],3.)
        for k in range(7):
            ink([(x-18,233+k*7),(x-3,236+k*6)],1.7)
    for j in [423,728]:
        ink([(j,207),(j+81,141),(j+225,137),(j+300,207)],3.1)
        for v in range(9):
            mid=min(v,8-v)
            high=[207,171,141,139][min(mid,3)]
            x=j+v*37.5
            ink([(x,205),(x,high)],2.)
            if v<8:
                ink([(x,high if v%2==0 else 205),(x+37.5,205 if v%2==0 else high)],2.3)
    ink([(362,204),(1066,205)],3.7)
    ink([(384,213),(856,215),(1069,214)],2.2)
    ink([(868,240),(868,168),(894,159),(921,170),(919,215)],2.1)
    for x in range(871,914,12):ink([(x,176),(x,193)],2.)
    for j in range(107):
        x=rand.uniform(75,1013)
        y=rand.uniform(299,369)
        if x<466 and y<343:continue
        ink([(x,y),(x+rand.uniform(8,67),y+rand.uniform(-6,4))],rand.uniform(1.,2.2),blue)
    # A little ferry. The forward cabin windows and the wind pennant are red.
    ink([(92,259),(215,261),(348,252),(489,243),(434,318),(152,329),(109,305),(91,258)],3.9)
    ink([(110,279),(304,275),(470,256)],3.1)
    for j in range(32):
        x=146+j*9
        ink([(x,318),(x+21,296)],1.8)
    ink([(142,256),(145,206),(345,202),(348,249)],3.4)
    for x in [158,194,228,267,304]:
        ink([(x,217),(x+24,217),(x+23,241),(x,241),(x,216)],2.4)
    ink([(134,205),(388,198)],4.2)
    ink([(227,205),(223,159),(336,154),(350,199)],3.3)
    for x in [238,273,308]:
        ink([(x,169),(x+18,167),(x+19,190),(x,192),(x,168)],3.2,scarlet)
    ink([(202,159),(362,151)],2.5)
    ink([(205,200),(197,126),(195,96)],3.6)
    p.poly([(194,99),(160,109),(122,103),(131,117),(118,136),(173,134),(194,129)],scarlet)
    ink([(208,120),(363,195)],1.55)
    for x in (347,375,406,437):
        ink([(x,248),(x-1,225)],1.8)
    ink([(337,229),(451,222)],2.)
    p.ring(369,253,15,scarlet,5)
    for x,y,u in [(471,103,1.04),(546,74,.826),(629,53,.569),(559,115,.619),(649,103,.507),(710,84,.394)]:
        cranes(p,(x,y),u,blue)

def rulings(p):
    for y in range(58,H,53):p.line([(5,y),(W-5,y)],"#acb6aa",1.24)
    p.line([(65,1),(65,H)],"#d49d8a",1.7)
    p.line([(69,1),(69,H)],"#d49d8a",.78)
    for y in [318,H-318]:
        p.line([(0,y),(571,y+3),(W,y-1)],"#d3bc98",4.4)
        p.line([(0,y+3),(578,y+6),(W,y+2)],"#f9eacf",3.1)

def inside():
    p=Paper(W,H,letterpaper)
    rulings(p)
    quay_drawing(p)
    pen(p,157,493,"Пап,",109,navy)
    pen(p,99,609,"ты всегда ждал на пристани,",73,navy)
    pen(p,105,719,"пока я не помашу тебе",77,navy,829,-.012)
    pen(p,109,827,"из окна парома.",79,navy,767,-.008)
    pen(p,104,993,"Теперь моя очередь ждать.",76,navy,948,-.024)
    pen(p,115,1113,"Дай красный.",87,scarlet,720,-.019)
    nib(p,[(105,1137),(421,1134),(687,1124)],3.5,scarlet,2.)
    pen(p,716,1344,"Надя",94,navy,337,-.046)
    for x,y,u in [(228,1318,1.42),(356,1265,.971),(474,1234,.65),(370,1362,.821),(467,1378,.582)]:
        cranes(p,(x,y),u,blue)
    nib(p,[(686,1372),(921,1361),(991,1350),(1053,1363)],2.3)
    return distress(p.finish(),109)


def outside():
    p=Paper(W,H,"#e7d0a6")
    rulings(p)
    pen(p,274,236,"Папе",197,scarlet,582,-.058)
    nib(p,[(247,265),(679,234),(836,231)],5.4,scarlet,1.3,1.3)
    for x,y,u in [(769,103,1.11),(602,70,.751),(917,146,1.32),(884,61,.619)]:
        cranes(p,(x,y),u,navy)
    pen(p,294,1331,"На третий причал",77,navy,749,-.032)
    for r,width in [(113,6),(103,3),(79,2)]:p.ring(176,1296,r,scarlet,width)
    p.label(176,1262,"ПОРТ",42,scarlet,"bahnschrift")
    p.label(176,1321,"03",62,scarlet,"georgiab")
    q=distress(p.finish(),519)
    for y,h in [(0,318),(H-318,318)]:
        q.paste(q.crop((0,y,W,y+h)).transpose(Image.Transpose.FLIP_TOP_BOTTOM),(0,y))
    return q
if __name__=="__main__":
    inside().save(src/"promise.png")
    outside().save(src/"promise_back.png")
