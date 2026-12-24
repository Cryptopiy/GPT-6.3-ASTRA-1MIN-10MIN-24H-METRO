"""A deforming throat and hyoid for Zvonar.
The membrane is a single pleated surface. Its top follows the mandible.
The base descends into the ribs, with the mobile centre free to sing.
Red contains the repeat phase, blue the position between both corners.
"""
from forge import *

def throat(part,bones,weights):
    bones["Hyoid"]=("Head",V((0,1.055,-.787)))
    rows=[]
    part.mat("lure")
    rings=62
    width=44
    for i in range(rings+1):
        row=[]
        t=i/rings
        def weight(p,t=t):
            jaw=(1.-t)**2.03
            root=t**2.25
            hyoid=sin(pi*t)**1.39*(.48+.172*(1.-abs(p.x)*2.5))
            hyoid=max(.0,min(hyoid,1.-root-jaw))
            return [("Spine",root),("Head",max(.0,1.-root-jaw-hyoid)),("Hyoid",hyoid),("Jaw",jaw)]
        key="pleat%02d"%i
        weights[key]=weight
        part.on(key)
        for j in range(width+1):
            u=(j/width-.5)*2.
            a=1.927*u
            c=cos(a)
            radius=sin(pi*t)**.84
            phase=t+.008*sin(a*8.373+t*11.41)+.0035*sin(a*15.3+t*18.6)
            roll=(phase*5.415+.092*sin(a*2.7+t*2.3)+.089)*tau
            lip=(.5+.5*cos(roll))**1.61
            swell=lip*(.012+.019*radius)*(.919+.181*cos(8.*u+t*12.23))
            # Ridges merge at the rear into the thick attachment of the shell.
            rib=.0037*sin(u*109.+t*7.)+.00479*sin(a*12.87+t*7.7)
            w=.303-.173*t**1.62+.095*radius+rib+swell
            x=w*sin(a)+.011*radius*sin(t*4.77-a)
            y=mix(1.31,.641,t)+(.024+.104*radius)*(1.-c)+.006*sin(11.*t+7.*u)
            y-=.016*radius*sin(roll)
            z=mix(-.982,-.326,t)-(.309-.16*t+swell+rib)*c-.207*radius
            row.append(part.vert(V((x,y,z)),None,roll/(tau*7.),.817+.149*lip-.071*(1.-c),j/width))
        rows.append(row)
    part.connect(rows,False)
