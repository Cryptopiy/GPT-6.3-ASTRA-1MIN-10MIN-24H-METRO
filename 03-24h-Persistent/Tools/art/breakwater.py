"""Fender piles, tidal weeds and the broken dolphins of the former ferry pier."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from coachworks import *
from harbor import beam
OAK='dampoak'
END='oakend'
OLD='coupler'
FIBRE='tarrope'
MOSS='sedge'
un=R.uniform
choice=R.choice
colors.update(dict(dampoak='584938',oakend='8d6a41',tarrope='69523b',sedge='697530'))
def radial(t):return X*cos(t)-Z*sin(t)

def pile(b,o,r,h,lean,broken=False,saw=False,n=18):
    # Scalloped top, deliberate splits and small strips of missing sapwood.
    lean=V(lean)
    phase=un(.0,tau)
    top=[]
    scales=[]
    mask=[]
    for i in range(n):
        t=i*tau/n+phase
        longitudinal=-.17*abs(sin(t*1.72)) if broken else .0
        erosion=un(-.183,.041) if broken else un(-.014,.016)
        if broken and R.random()<.196:erosion-=.113
        if saw:erosion*=.09
        top.append(h+erosion+longitudinal+r*.127*cos(t))
        scales.append(un(.916,1.083))
        mask.append(un(.58,.991))
    rows=[]
    for level in range(7):
        row=[]
        b.mat(END if level>5 else OAK)
        for i in range(n):
            angle=tau*i/n+phase
            v=radial(angle)
            fade=.83 if level<5 else .63
            y=[-1.339,-.21,.279*h,.51*h,top[i]-.16,top[i],top[i]-.027][level]
            if level==4:y=max(h*.541,y)
            if level==5:y=max(h*.611,y)
            if level==6:y=max(h*.611-.039,y)
            if level==4 and not broken:y=h-.101
            scale=[.971,.965,.977,.986,1.,.981,.763][level]
            thickness=r*scale*scales[i]
            if level==2:thickness*=un(.96,1.043)
            if broken and level==5:thickness*=un(.81,1.104)
            if level==6:thickness*=un(.916,1.116)
            d=v*thickness+lean*y*.873
            shade=mask[i]
            normal=(v*(.83 if level!=6 else .311)+Y*(.42 if level==5 else .0)).normalized()
            row.append(b.vert(o+Y*y+d,normal,1.-fade,shade))
        rows.append(row)
    b.mat(OAK)
    b.connect(rows[:6])
    b.mat(END)
    b.connect(rows[-2:])
    center=b.vert(o+Y*(h-(.301 if broken else .042))+lean*h*.873,Y,.43,.713)
    for i in range(n):
        b.face(rows[-1][i],rows[-1][(i+1)%n],center)
    # Serrated thin strips of exposed inner grain.
    for j in range(12 if broken else 5):
        a=R.randrange(n)
        d=radial(a*tau/n+phase)
        side=d.cross(Y)
        length=un(.167,.526) if broken else un(.036,.105)
        y=top[a]
        t=o+Y*y+d*r*scales[a]+lean*y*.873
        c=t-Y*(.53*length)+d*.011
        q=c-Y*length*.587
        tip=t+Y*length*un(.192,.611)+d*length*un(.017,.193)+lean*length*.218
        width=r*un(.071,.23)
        b.mat(END if j%3 else OAK)
        ring=[b.vert(q,d,.04,.56),b.vert(c+side*width,d,.37,.693),b.vert(tip,d,.932,.811),b.vert(c-side*width,d,.71,.771)]
        b.face(*ring)
    return o+Y*h+lean*h*.873

def cling(b,p,length=.441,width=.122,drift=O):
    for i in range(17):
        linepts=[]
        h=un(.24,1.325)*length
        phase=un(0,tau)
        dx,dz=un(-width,width),un(-width,width)
        v=V((un(-.3,.3),0,un(-.31,.31)))
        r=un(.006,.021)
        for j in range(7):
            t=j/6
            tremor=sin(t*8.+phase)
            a=p+X*(dx+.017*tremor)+Z*(dz+.013*cos(6.*t+phase))+drift*t+v*t*h*.169-Y*h*t
            linepts.append((a,r*(1.-.78*t)))
        b.sweep(linepts,MOSS,3,caps=False)
        for j in range(1,6):
            if R.random()>.417:continue
            base=linepts[j][0]
            leaf=base+V((un(-.041,.033),-.087,un(-.044,.039)))
            b.mat(MOSS)
            b.face(b.vert(base,None,.31,.51),b.vert(leaf,None,.76,.681),b.vert(base+X*.017-Z*.012,None,.46,.59))

def tie(b,c,rad,loops,phase=.0):
    for i in range(loops):
        pts=[]
        t0=phase+i*.31
        for j in range(29):
            a=tau*j/28
            off=rad*(1.+.037*cos(a*3.41+t0))
            p=c+radial(a)*off+Y*(i*.033+.03*cos(a+phase)+.013*sin(a*3.))
            pts.append((p,.021 if i==0 or i+1==loops else .019))
        b.sweep(pts,FIBRE if i%3 else OLD,6,up=Y,caps=False,closed=True)
    b.torus(c+Z*rad,Y,.081,.017,FIBRE,14,5)
    line(b,[c+Z*rad,c+Z*(rad+.041)-Y*.053,
            c+Z*(rad+.156)-Y*.327,c+Z*(rad+.231)+X*.044-Y*.621,
            c+Z*(rad+.378)-Y*un(.711,1.149)],.018,FIBRE,smooth=4)

def single(index):
    def make():
        b=Part("Stump"+str(index))
        r=un(.137,.198)
        top=pile(b,O,r,1.793,(0,0,0),index in [1,3,4],index==0)
        if index in [0,2]:
            c=Y*1.178
            tie(b,c,r*1.071,5,.218)
            b.tube(Y*1.642,Y*1.736,r*1.081,OLD,18)
            for i in range(5):
                d=radial(tau*i/5.)
                b.tube(Y*1.673+d*r,Y*1.673+d*r*1.19,.02,OLD,6)
        for i in range(2):
            v=radial(un(0,tau))
            cling(b,top*(.181+i*.164)+v*r,.324,.086,v*.076)
        return b
    return make

def dolphin():
    b=Part("Triple")
    for j in range(3):
        v=radial(tau*j/3.+.713)
        pile(b,v*.183,.154,un(1.717,2.139),v*(un(-.037,.137)+.023),j!=1)
    for h in [.613,1.19]:
        c=Y*h
        tie(b,c,.358,6,R.random()*tau)
        cling(b,c+Z*.331,.527 if h<.8 else .423,.091,Z*.071)
        cling(b,c-X*.336,.437,.103,Z*.058)
    return b

def broken():
    b=Part("Brokenway")
    pile(b,-X*1.48,.173,1.976,(.059,0,.053),True)
    pile(b,X*1.48,.169,1.22,(.142,0,.044),True)
    for z in [-.189,.176]:
        beam(b,(-1.789,1.093,z),(1.921,.417,z),.239,.148,OAK)
        beam(b,(-1.94,.793,z),(1.88,.141,z),.106,.094,OAK)
        for x in [-1.411,1.484]:
            h=.781-.174*x
            a=V((x,h,z))
            b.tube(a-Z*.113,a+Z*.111,.039,OLD,7)
            b.tube(a-Z*.089,a+Z*.087,.063,OLD,10)
    for x in [-1.361,-1.074,-.812,-.65,.134,.792,.96,1.175,1.431]:
        h=.783-.174*x
        z=un(-.534,.08)
        beam(b,(x,h+.152,z),(x,h+.191,z+un(.616,1.371)),.149,.104,OAK,Y)
        if R.random()<.468:cling(b,V((x,h,.289)),un(.307,.764),.136)
    return b

def drape():
    b=Part("Weed")
    cling(b,O,.61,.116,V((.091,.02,.031)))
    return b

if __name__=="__main__":
    library('breakwater',[single(i) for i in range(5)]+[dolphin,broken,drape],.226,17)
