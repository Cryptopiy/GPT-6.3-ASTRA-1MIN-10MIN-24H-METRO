"""Wear on the pressed magazine mouths, sprung followers, small inspection
holes and the last round. Parent all moving parts to the imported magazine.
This module works in the modelling units used in pilot.py and captain.py.
"""
from smithy import *

def case(o,p,d,long=False,spent=False,detail=True):
    # Worn crimp, bimetal head and a little stamped wheel on the primer.
    h=28.71 if long else 15.43
    r=9.7 if long else 8.84
    d=axis(d)
    rings=[(-h-.57,.1,.071,'marina'),(-h-.42,r*.611,.142,'ochre'),
        (-h-.431,r*.851,.731,'firebrass'),(-h+.277,r,.962),
        (-h+1.317,r,.611),(-h+1.831,r*.851,.321,'ochre'),
        (-h+3.611,r*.859,.112,'marina'),(-h+4.516,r*.961,.391),
        (h*.68,r*.956,.188),(h*.801,r*(.69 if long else .945),.612),
        (h,r*(.681 if long else .944),.211),(h+.166,r*(.603 if long else .829),.943)]
    if not spent:
        rings+=([(h+.236,r*.581,.213,'marina'),(h+3.172,r*.557,.236,'nickel'),
          (h+5.357,r*.528,.191),(h+11.312,r*.331,.487),(h+16.802,.43,.886)] if long else
          [(h+.162,r*.783,.413,'marina'),(h+2.764,r*.783,.413,'nickel'),(h+5.61,r*.711,.388),
           (h+8.22,r*.491,.33),(h+9.667,r*.26,.711),(h+9.713,.091,.66)])
    else:rings+=[(h-5.,r*.431,.0,'gunblack'),(h-6.,.01,.0,'gunblack')]
    o.lathe(p,d,rings,'firebrass',24 if detail else 14)
    o.barrel(p-h*d,p-d*(h+.722),r*.46,'ochre',18)
    o.barrel(p-d*(h+.422),p-d*(h+.86),r*.281,'marina' if spent else 'nickel',14,lip=.216)
    if detail:
        u,v=perps(d,Y)
        for i in range(6):
            a=tau*i/6
            w=u*cos(a)+v*sin(a)
            o.barrel(p-d*(h+.516)+w*r*.54,p-d*(h+.518)+w*r*.789,.387,'ochre',6)

def pilot_body(m):
    # Fold-over reinforcing channels on both sides of the short magazine.
    tilt=spin(X,-.165)
    t=V((.0,-109.,11.))
    for side in (-1,1):
        for z in (-18.21,-11.411,15.1):
            p=t+tilt@V((side*21.71,9.81,z))
            m.block(p,(3.814,96.32,3.54),'rib',1.731,tilt,steps=3)
            m.barrel(p+X*side*1.82-tilt@Y*39.12,p+X*side*1.82+tilt@Y*39.12,.496,'nickel',6)
        for j in [1,2,3]:
            p=t+tilt@V((side*21.71,-42.137+8.171*j,-2.163))
            m.barrel(p,p+side*X*1.661,2.067,'rib',12,lip=.472)
    m.block(t+tilt@V((0.,-33.44,27.313)),(13.,38.71,4.57),'marina',1.639,tilt,steps=3)
    for k in range(5):
        a=t+tilt@V((0.,-44.714+5.4*k,29.3))
        m.barrel(a-X*4.74,a+X*4.74,.973,'nickel',8)

def finish_magazine(m,long=False):
    if not long:pilot_body(m)
    center=V((.0,-26.317,-124.77)) if long else V((.0,-37.916,-.712))
    tilt=spin(X,.04 if long else -.165)
    width=30.91 if long else 21.402
    deep=44.114 if long else 25.311
    m.block(center,(2*width,6.21,2*deep),"marina",2.63,tilt,steps=4)
    m.block(center+tilt@Y*3.514,(2*width-6.714,3.84,2*deep-5.73),"gunblack",1.82,tilt)
    m.block(center+tilt@Y*6.452,(2*width-16.71,4.711,2*deep-11.771),"rib",2.14,tilt)
    for side in (-1.,1.):
        # Curled lips and drag marks.
        a=center+tilt@V(((width-3.714)*side,8.,6.214))
        m.block(a,(5.461,19.74,2*deep-17.),'cool',2.352,tilt,steps=4)
        b=center+tilt@V(((width-5.714)*side,17.41,6.271))
        m.block(b,(9.772,4.853,2*deep-19.673),'rib',2.183,tilt,steps=4)
        m.barrel(b+tilt@Y*2.174-tilt@Z*(deep-13.07),b+tilt@Y*2.174+tilt@Z*(deep-14.79),.716,'nickel',8)
        m.block(a+tilt@V((side*2.37,3.1,-deep*.417)),(2.214,6.431,6.363),'marina',.853,tilt)
    q=center+tilt@V((4.947 if long else .0,15.341,3.217))
    live=Metal('Charge',q,m)
    case(live,q,tilt@-Z,long)
    if long:case(live,q-X*16.8-tilt@Y*7.287,tilt@-Z,True)
    windows=[live]
    for j in range(3):
        h=48.911+j*24.621 if long else 31.391+j*16.6
        g=V((35.11,-39.611-h,-157.196-h*.085)) if long else center+tilt@V((-.0,-h,5.81))
        peek=Metal('Witness'+str(j),g,m)
        for s in (-1.,1.):
            p=V((s*31.633,g.y,g.z)) if long else V((s*21.972,g.y,g.z))
            d=X*s
            m.barrel(p-d*.7,p+d*.611,4.018,'marina',16,lip=.336)
            m.rim(p+d*.611,d,3.842,.66,'nickel',15,6)
            m.barrel(p,p+d*.76,3.34,'gunblack',15)
            peek.barrel(p+d*.711,p+d*.977,2.813,'firebrass',13,lip=.244)
            peek.barrel(p+d*.976,p+d*1.07,1.31,'ochre',11)
        windows.append(peek)
    return windows
