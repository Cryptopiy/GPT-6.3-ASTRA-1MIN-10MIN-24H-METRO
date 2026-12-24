"""Cross section drawing shared by the ferryman's larger view models.
Each station travels along z. Sloping shoulders may use a different rounding on
the upper and lower halves. Units are the same as in smithy.Metal."""
from smithy import *

def oblong(width,top,bottom,hi,lo,n=9):
    pts=[]
    for i,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        limit=hi if sy>0 else lo
        r=min(limit,width-.001,(top-bottom)*.85)
        y=top if sy>0 else bottom
        for a in arc(i*pi/2,(i+1)*pi/2,n):
            x=sx*(width-r)+cos(a)*r
            h=y-sy*r+sin(a)*r
            ridge=abs(sin(a*2.))**2.12
            pts.append((x,h,ridge*min(.89,3.8/max(r,.31))))
    return pts

def signpow(a,p):
    return abs(a)**p * (-1 if a<0 else 1)

def oval(width,top,bottom,hi,lo,n=9):
    return [(width*signpow(cos(a),hi if a<pi else lo),
            (top+bottom)*.5+(top-bottom)*.5*signpow(sin(a),hi if a<pi else lo),
            .0) for a in arc(.0,tau,n*4)[:-1]]

def loft(o,stations,key,n=8,outline=oblong,close=True,fade=None,warp=None):
    """Station: z, half width, top, bottom, top radius, bottom radius,
    wear, optional material of the incoming span, optional occlusion."""
    points=[];edges=[]
    for i,(z,width,top,bottom,hi,lo,w,*opts) in enumerate(stations):
        loop=[];attr=[]
        for j,(x,y,e) in enumerate(outline(width,top,bottom,hi,lo,n)):
            point=V((x,y,z))
            if warp:point=warp(point,i,j)
            loop.append(point)
            attr.append(max(w,e))
        points.append(loop);edges.append(attr)
    count=len(points[0])
    rows=[]
    for i,loop in enumerate(points):
        row=[]
        data=stations[i]
        for j,p in enumerate(loop):
            t=axis(p-loop[j-1])+axis(loop[(j+1)%count]-p)
            along=axis(points[min(i+1,len(points)-1)][j]-p)+axis(p-points[max(0,i-1)][j])
            normal=axis(t.cross(along))
            visibility=data[8] if len(data)>8 else 1.
            wear=edges[i][j]
            if fade:
                alpha,extra=fade(p,i,j)
                visibility*=alpha
                wear=max(wear,extra)
            row.append(o.point(p,normal,wear,visibility))
        if i:
            o.mat(data[7] if len(data)>7 else key)
            o.connect([rows[-1],row])
        rows.append(row)
    if close:
        for i,k in ((0,-Z),(-1,Z)):
            data=stations[i]
            o.mat(data[7] if len(data)>7 else key)
            ids=[o.point(p,k,edges[i][j]*.34) for j,p in enumerate(points[i])]
            o.face(*(ids if i else ids[::-1]))
    return points

def plate(o,where,dir0,x0,w,h,depth,key,rounding=.9,edge=.39,n=6):
    loop=[(-w*.5,h*.5),(w*.5,h*.5),(w*.5,-h*.5),(-w*.5,-h*.5)]
    o.face2(where,dir0,x0,loop,key,depth,edge,rounding,n=n)

def ribbon(o,where,normal,along,path,core='ochre',rim='marina',thick=.59):
    normal,along=axis(normal),axis(along)
    up=normal.cross(along)
    ps=[V(where)+along*x+up*y for x,y in path]
    if rim:o.trail(ps,thick*1.63,rim,7,up)
    o.trail([v+normal*.57*thick for v in ps],thick,core,7,up)

def stock_grip(o,material):
    """Dark rounded grip continuing into the palm shared by both long guns."""
    g=spin(X,-.162)
    q=V((0,-84.33,9.24))
    o.block(q,(48.33,135.17,64.7),'gunblack',11.92,g,steps=4)
    o.block((0,-144.,18.),(53.3,25.1,69.1),'rib',7.83,g,steps=4)
    o.block((0,-155.,19.43),(54.87,9.3,73.41),'marina',4.04,g,steps=3)
    o.block((0,-159.91,20.31),(53.936,7.77,72.224),'gunblack',3.76,g,steps=3)
    for s in (-1,1):
        d=X*s
        o.block(q+d*21.467,(14.47,118.973,61.48),material,6.821,g,steps=4)
        for t in [-41.,40.]:
            o.fastener(q+d*28.729+g@(Y*t),d,4.611,'ochre')
        for i in range(-10,11):
            a=q+d*28.72+g@(Y*(3.28*i)+Z*22.2)
            b=q+d*28.72+g@(Y*(3.28*i+16.)-Z*22.2)
            o.barrel(a,b,.537,'marina',5,caps=False)
    guard=[(-15.,-12.),(-9.2,-26.73),(-20.4,-32.87),(-40.61,-38.57),(-44.4,-52.7),
        (-26.5,-59.2),(-36.4,-66.),(-69.1,-62.4),(-84.5,-57.7),(-93.1,-18.9),(-79.4,-16.2)]
    o.face2((-14.4,0.,0.),-X,Z,guard,'rib',28.8,2.1,6.781)
    q=cubic((0,-21.,-48.),(0,-29.,-46.1),(0,-45.,-39.),(0,-53.,-58.),13)
    o.trail(q,5.17,'nickel',12)
