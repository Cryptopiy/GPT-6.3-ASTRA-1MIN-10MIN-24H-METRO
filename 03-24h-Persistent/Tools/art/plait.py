"""A three strand braid over the shoulder, carried by the skull and scarf."""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from stormcoat import *
from tresses import Groom
def pigtail():
    b=Groom("Plait",70341)
    outer=[(32.,1524.,-38.),(53.,1506.,-22.),(68.,1485.,5.),(79.,1473.,40.),
        (85.,1465.,73.),(89.,1447.,101.),(82.,1429.,121.),(74.,1403.,130.),
        (74.,1377.,135.),(77.,1351.,137.)]
    chain=curve(outer,4)
    last=Z
    three=[[],[],[]]
    dist=0.
    for i,p in enumerate(chain):
        if i:dist+=(p-chain[i-1]).length
        f=i/(len(chain)-1)
        d=axis(chain[min(len(chain)-1,i+1)]-chain[max(0,i-1)])
        u,v=perps(d,last)
        last=u
        size=1.392-.461*ease(.08,.47,f)-.274*ease(.892,.991,f)
        for k in range(3):
            a=dist*(tau/123.1)+k*tau/3.+.233
            q=p+u*(size*12.911*sin(a))+v*(size*7.417*sin(2.*a))
            width=size*(11.89+.723*cos(a*3.+.747))
            three[k].append((*q,width))
    for j in range(3):
        b.lock(three[j],X,.947,9,-.47+j*.837,.541+.049*j,steps=2,sides=12,loose=2.1)
    rng=b.rng
    for i in range(5):
        a=tau*i/5.
        dx=cos(a)
        dz=sin(a)
        dy=rng.uniform(-7.,7.)
        b.lock([(76.+dx*6.,1358.,136.+dz*5.,5.42),
            (77.+dx*5.,1349.,138.+dz*5.,5.61),
            (78.+dx*7.56,1334.,139.+dz*8.01,7.63),
            (81.+dx*10.15,1316.+dy,144.14+dz*11.11,9.191),
            (86.+dx*8.3,1294.+dy,148.7+dz*7.81,6.11),
            (93.+dx*6.37,1275.+dy,147.2+dz*6.43,2.411),
            (98.+dx*11.7,1269.+dy,147.21+dz*5.64,.261)],X,.844,5,-.4,.527+.159*dx,
            steps=4,sides=9,loose=4.3)
    for i in range(4):
        t=i/3.
        offset=spin(Z,.311*sin(5.*t+.191))@spin(X,.151*cos(i*4.))
        c=V((77.54,1347.+t*13.,137.763))
        b.torus(position(c),offset@Y,.013773+i*.000237,.003014,SILK,28,8,oval=.943)
    b.labels=["braid"]*len(b.pts)
    return b
