"""Broken windrows of leaves on settled soil, in hollows and on water.
Dry leaves are pitched to the same triangles that support the boots.
"""
from verges import *
from math import sin,cos
rng=np.random.default_rng(907208)
def deposit():
    n=388000
    x=rng.uniform(X0,X0+A,n)
    z=rng.uniform(Z0,Z0+B,n)
    d=chart(x,z,T)
    grass=chart(x,z,SCRUB)
    wheel=chart(x,z,TRAVEL)
    space,rim,walk=clearance(x,z)
    verge=kinks(x,z,ALIGNMENT)
    # The leaves collect against the leeward side of wheels, the last intact
    # edge of the road and the lip of each water-filled hollow.
    storm=noise(x,z,1.467,1.77)
    gales=noise(x,z,.438,1.416)
    drifts=noise(x,z,.216,.734)
    piles=noise(x,z,.658,1.97)
    lift=noise(x,z,.343,.691)
    coarse=noise(x,z,3.717,1.72)
    blown=fade(-.17,1.167,.526*storm+.174*coarse+.476*gales+.283*drifts+.572*piles)
    wet=fade(WATER+.037,WATER-.011,d)
    beach=fade(.022,.002,abs(d-WATER))
    verge_spur=fade(1.663,.23,abs(verge+.653+.391*storm))
    catching=fade(.837,.122,rim)
    verge_tufts=fade(.27,.829,grass+.154*drifts)
    shade=saturate(blown+.283*gales)
    rich=saturate(.36*beach+.821*verge_spur+.624*catching+.131*verge_tufts+.174)
    packed=.183*rich+.711*rich*blown+.132*blown+.036
    packed*=mix(1.,.317,wheel)*mix(1.,.473,verge_tufts)*mix(1.,.248,wet)
    packed*=mix(1.,.713,fade(1.71,5.,verge))
    yes=(space>-.09)&(rng.random(n)<packed)
    # Select a few displaced leaves in the wake of the storm, then the
    # individual curled sections of pavement edge that form the big heaps.
    def take(*fields):
        return [v[yes] for v in fields]
    x,z,d,wet,shade,lift,coarse,storm,piles,blown=take(x,z,d,wet,shade,lift,coarse,storm,piles,blown)
    n=len(x)
    afloat=d<WATER-.002
    q=.036
    dx=(chart(x+q,z,T)-chart(x-q,z,T))/(2.*q)
    dz=(chart(x,z+q,T)-chart(x,z-q,T))/(2.*q)
    rain=rng.random(n)
    twist=rain**1.14
    size=rng.uniform(.064,.191,n)*(1.+saturate(lift*.46)*.132)
    size*=rng.uniform(.816,1.091,n)
    dry=saturate(.529+.21*coarse+.127*piles-.271*wet+rng.normal(0.,.242,n))
    species=np.floor(saturate(.498+.176*storm+.093*coarse+rng.normal(0.,.286,n))*4)
    species=np.minimum(species,3)
    # A thin leaf trapped in the surface film stays visibly flat.
    kink=shade*.263*twist
    offset=(rain*.009+.0013)+.024*rain*shade
    drift=LEVEL+d+offset
    drift[afloat]=LEVEL+WATER+.002+rain[afloat]*.004
    dx=-dx+rng.normal(0.,.047,n)+kink
    dz=-dz+rng.normal(0.,.041,n)-kink*.693
    dx[afloat]=0.;dz[afloat]=0.
    width=size*rng.uniform(.763,1.04,n)
    side=size*rng.uniform(.671,1.14,n)
    height_scale=size*mix(.321,1.04,dry)
    height_scale[afloat]*=.387
    normal=np.stack([dx,np.ones_like(dz),dz],axis=1)
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    yaw=rng.uniform(.0,math.tau,n)
    axis=np.stack([np.cos(yaw),np.zeros_like(dx),-np.sin(yaw)],axis=1)
    depth=np.cross(axis,normal)
    depth/=np.linalg.norm(depth,axis=1)[:,None]
    axis=np.cross(normal,depth)
    axis*=width[:,None]
    normal*=height_scale[:,None]
    depth*=side[:,None]
    aspect=.461+.181*lift+.152*piles+rng.normal(0.,.28,n)
    tint=np.stack([(.5+species)*.25,dry,saturate(aspect),rain],axis=1)
    matrix=np.stack([axis,normal,depth,np.column_stack([x,drift,z])],axis=2)
    print(n,'leaves',int(afloat.sum()),'afloat')
    return matrix,tint
def cells(matrix,tint,cell=11.):
    x=matrix[:,0,3]
    z=matrix[:,2,3]
    ids=(np.floor((x-X0)/cell)+16.*np.floor((z-Z0)/cell)).astype(int)
    for k in sorted(np.unique(ids)):
        x0=X0+cell*(k%16+.5)
        z0=Z0+cell*(k//16+.5)
        part=matrix[ids==k].copy()
        part[:,:,3]-=np.array([[x0,LEVEL,z0]])
        data=np.hstack([part.reshape((-1,12)),tint[ids==k]])
        yield x0,z0,data.astype('<f4')
def main():
    rows=list(cells(*deposit()))
    with (ASSETS/'autumn.bin').open('wb') as f:
        f.write(b'LEF1')
        f.write(struct.pack('<I',len(rows)))
        for cx,cz,data in rows:
            f.write(struct.pack('<ffI',cx,cz,len(data)))
            f.write(data.tobytes())
    print(len(rows),'windrows')
if __name__=='__main__':main()
