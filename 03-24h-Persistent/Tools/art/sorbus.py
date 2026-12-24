"""Ochre and vermilion rowans, late leaves and scarlet fruit."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from betula import *

def corymb(g,p,a,f,phase,r):
    d=axis(a*.531-Y*.968)
    start=p+d*(r*.963)
    g.wands.twig([p,start],.0042,3,'fruitwood',(f,f+.031),phase,.8)
    u,v=perps(d)
    top=un(.698,.962)
    for k in range(13):
        phi=k*2.39
        along=axis(u*cos(phi)+v*sin(phi))
        end=start+along*(r*math.sqrt((k+.54)/13))+d*r*un(.424,.736)
        g.wands.twig([start,end],.00198,3,'fruitwood',(f+.031,f+.061),phase,.61)
        radius=un(.011,.018)
        gold=un(.011,.961)
        b=g.wands
        b.mat("fruit")
        sides=5
        row=[]
        above=b.point(end+Y*radius,Y,f+.061,.751*top,phase,.44,.0,.0,gold)
        below=b.point(end-Y*radius,-Y,f+.061,top*.577,phase,.54,.99,.0,gold)
        for j in range(sides):
            z=horizontal(j*tau/sides)
            row.append(b.point(end+z*radius,z,f+.061,top,phase,j/sides,.5,.0,gold))
        for j in range(sides):
            b.face(above,row[(j+1)%sides],row[j])
            b.face(below,row[j],row[(j+1)%sides])

def compound(g,p,vec,f,phase,age):
    shape=3
    d=axis(vec)
    u=axis(d.cross(Y))
    n=axis(u.cross(d))
    length=un(.186,.323)
    end=p+d*length
    mid=p+d*length*.52+n*.034
    leaf=g.wands.twig([p,mid,end],.00294,3,'fruitwood',(f,f+.083),phase,.2)
    light=un(.673,.992)
    for i in range(4):
        t=.19+i*.211
        a=arc(leaf,t)
        for s in (-1,1):
            if rf()<.081:continue
            move=axis(d*(.184+.511*t)+u*s+n*un(-.751,.271))
            side=axis(move.cross(n))
            l=un(.069,.123)*(.751+.247*sin(pi*t))
            g.leaves.blade(a,move,side,l,l*un(.184,.247),shape,'rowanleaf',f+.083*t,light,phase,clamp(age+un(-.147,.142),.0,.994))
    g.leaves.blade(end,d,u,.116,.023,shape,'rowanleaf',f+.083,light,phase,age)

def prong(g,root,d,span,phase,age,base=.143,fan=4):
    end=root+d*span-Y*un(-.103,.332)
    u=axis(d.cross(Y))
    b=root+d*span*.521+u*.124+Y*un(.067,.234)
    twig=bend(curve(root,b,end-d*.246,end,4),.031)
    g.wands.twig(twig,.017,4,'kink',(base,.352),phase,.16)
    richness=rf()
    for i in range(fan):
        if rf()<.281 and i!=fan-1:continue
        t=.217+.773*i/(fan-1)
        p=arc(twig,t)
        side=u*(1 if i%2==0 else -1)
        along=d*.481+side*un(.117,1.141)+Y*.144
        split=p+along*un(.158,.372)
        f=mix(base,.352,t)
        g.wands.twig([p,p.lerp(split,.47)+Y*.032,split],.00647,4,"kink",(f,f+.117),phase,.194)
        if rf()>.466:
            compound(g,p.lerp(split,.47)+Y*.032,side*.56+d-Y*.493,f+.058,phase,age)
        if richness+rf()>.271:
            for j in range(2+int(rf()>.641)):
                v=axis(d*un(.661,1.131)+horizontal(j*2.306+i)+Y*un(-.821,.276))
                compound(g,split,v,f+.117,phase,clamp(age+un(-.142,.133),0,1.))
        if rf()>.742:corymb(g,split,d,f+.117,phase,un(.052,.09))

def rowan(number):
    rng.seed(165445+number*52212)
    g=Stand("R"+str(number))
    age=[.46,.267,.683][number]
    r=[.146,.115,.068][number]
    h=[6.25,4.918,3.126][number]
    k=[3,2,2][number]
    foot(g.bole,r,8,"rowanwood")
    for j in range(k):
        a=j*2.461+.61
        d=horizontal(a)
        near=d*(r*.23)-Y*.14
        height=h*(1. if j==0 else un(.642,.946))
        spread=un(.181,.438)*height if j else .144*height
        top=Y*height+d*spread
        path,rad=join([near,Y*.531+d*.087,Y*height*.373+d*spread*.238,
                    Y*height*.672+d*spread*.536+drift(.219,.176,.198),top-Y*.647-d*.112,top],
                    [r*i for i in (1.134,.837,.633,.424,.183,.076)],3,.034)
        g.bole.limb(path,rad,12,'rowanwood',(.0,.163),.372,twist=.476,rough=.14)
        g.walk(path,rad)
        branches=7 if number<2 else 4
        for i in range(branches):
            t=.382+.586*(i+rf()*.696)/branches
            origin=arc(path,t)
            direct=axis(d*un(.136,1.021)+horizontal(a+i*2.392)+Y*un(.271,1.192))
            tip=origin+direct*height*un(.12,.392)
            spray=bend(curve(origin,origin+Y*.336,tip-direct*.647,tip,6),.072)
            phase=rf()
            g.bole.twig(spray,r*un(.236,.423),7,'rowanwood',(.163*t,.217),phase,.142)
            for s in range(3 if number<2 else 2):
                k1=.339+.326*s
                q=arc(spray,k1)
                point=axis(direct+horizontal(s*2.68+i)*.937+drift(.44,.67,.462))
                prong(g,q,point,un(.611,1.16)*(.7 if number==2 else 1.),phase,clamp(age+un(-.271,.28),.04,.957),mix(.163*t,.217,k1))
    return g

if __name__=="__main__":
    save_wood('sorbus',[rowan(i) for i in range(3)])
