"""Plant last summer's grass and ragwort in gaps between asphalt, kerbs and walls.

The terrain survey is in metres. The data file contains tile-local instances,
then a ground occlusion map which doubles as a footstep lookup. No image input.
"""
from pathlib import Path
import math
import struct
import numpy as np
import cv2 as cv
from terrain import ASSETS, QA, PARKING, ALIGNMENT, fade, saturate, mix

LEVEL=7.72
rng=np.random.default_rng(8145651)
def samples():
    with (ASSETS/'survey.bin').open('rb') as f:
        assert f.read(4)==b'ZTN3'
        w,h,steps,x0,z0,level,_=struct.unpack('<IIIfffI',f.read(28))
        def unpack(dtype):
            return np.fromfile(f,dtype=dtype,count=w*h).reshape((h,w))
        return x0,z0,steps,level,unpack('<f4'),unpack('u1')/255,unpack('u1')/255
X0,Z0,GRID,WATER,T,SCRUB,TRAVEL=samples()
H,W=T.shape
A=(W-1)/GRID
B=(H-1)/GRID

def chart(x,z,field):
    # Vegetation and stone tops sit on the very same diagonal split as the street.
    xx=np.clip((x-X0)*GRID,0.,W-1.00001)
    zz=np.clip((z-Z0)*GRID,0.,H-1.00001)
    i,j=xx.astype(int),zz.astype(int)
    a=xx-i
    b=zz-j
    return np.where(a+b<=1,field[j,i]*(1.-a-b)+field[j,i+1]*a+field[j+1,i]*b,
          field[j+1,i+1]*(a+b-1.)+field[j+1,i]*(1.-a)+field[j,i+1]*(1.-b))

def noise(x,z,period,depth=1.):
    ph,pw=round(B/period/depth)+5,round(A/period)+5
    values=rng.standard_normal((ph,pw)).astype('float32')
    return cv.remap(values,((x-X0)/period+1).reshape(-1,500).astype('float32'),
       ((z-Z0)/(period*depth)+1).reshape(-1,500).astype('float32'),cv.INTER_CUBIC).reshape(x.shape)

def rectangle(x,z,cx,cz,w,h,yaw=0.):
    a=x-cx;b=z-cz
    u=abs(a*math.cos(yaw)-b*math.sin(yaw))-w
    v=abs(b*math.cos(yaw)+a*math.sin(yaw))-h
    return np.minimum(np.maximum(u,v),0)+np.hypot(np.maximum(u,0),np.maximum(v,0))
def kinks(x,z,pts):
    v=np.full_like(x,1e3)
    for (a,b,r),(c,d,s) in zip(pts,pts[1:]):
        p=x-a;q=z-b
        dx=c-a;dz=d-b
        t=np.clip((p*dx+q*dz)/(dx*dx+dz*dz),0,1)
        v=np.minimum(v,np.hypot(p-dx*t,q-dz*t)-mix(r,s,t))
    return v

def porches():
    # Keep the landing, the ramp and the two pairs of posts open at every house.
    # Position and orientation are shared with the estate generator.
    import re
    from terrain import ROOT
    source=(ROOT/'Source'/'housing.gd').read_text('utf8')
    headings={'PI':math.pi,'-PI*.5':-math.pi/2,'PI*.5':math.pi/2,'.0':0}
    for m in re.finditer(r'house\("[^"]+",Vector3\(([.0-9]+),0,([.0-9-]+)\),([PI.*05-]+),\d+,"(\w+)"\)',source):
        x,z,a,layout=m.groups()
        yaw=headings[a]
        for j,c in enumerate(layout):
            if c!='P':continue
            u=(j-len(layout)*.5+.5)*3.21
            yield float(x)+math.cos(yaw)*u+math.sin(yaw)*1.33,float(z)-math.sin(yaw)*u+math.cos(yaw)*1.33,yaw

def clearance(x,z):
    # Numbers 17a and 21 have accessible vestibules. Keep the two aprons clear.
    garden=rectangle(x,z,42.002,-35.718,1.411,1.411,.064)
    f=np.minimum(rectangle(x,z,37.78,-39.0,1.53,1.744),rectangle(x,z,38.388,-51.76,2.573,1.717))
    f=np.minimum(f,rectangle(x,z,16.79,-99.8,2.47,1.64))
    walk=np.minimum(rectangle(x,z,39.19,-58.56,.576,14.517),rectangle(x,z,17.92,-99.8,.87,21.32))
    for px,pz,yaw in porches():
        f=np.minimum(f,rectangle(x,z,px,pz,1.34,1.446,yaw))
    guard=np.full_like(x,98.)
    for j,(cx,cz,a) in enumerate(PARKING):
        w,h=(1.34,5.72) if j>=8 else (.934,2.06)
        d=rectangle(x,z,cx,cz,w,h,a)
        guard=np.minimum(guard,d)
        if j>=8:
            u=x-cx;v=z-cz
            # The kerbside door wells and their approaches.
            dx=u*math.cos(a)-v*math.sin(a)
            dz=u*math.sin(a)+v*math.cos(a)
            f=np.minimum(f,rectangle(dx,dz,1.687,-3.647,.7,.74))
            f=np.minimum(f,rectangle(dx,dz,1.687,1.187,.7,1.17))
    limit=np.maximum(np.minimum.reduce((x-38.173,61.76-x,z+73.71,-30.55-z)),
                     np.minimum.reduce((x-16.98,49.071-x,z+120.89,-73.395-z)))
    return np.minimum.reduce((f,guard+.086,limit,garden+.026)),guard,walk

def grass():
    # Stratification prevents the small-scale pattern of a regular lattice.
    u,v=np.meshgrid(np.arange(320),np.arange(650))
    x=X0+(u.ravel()+rng.uniform(.02,.98,u.size))*A/320
    z=Z0+(v.ravel()+rng.uniform(.02,.98,v.size))*B/650
    surface=chart(x,z,T)
    scrub=chart(x,z,SCRUB)
    travelled=chart(x,z,TRAVEL)
    broad=noise(x,z,3.8,1.28)
    strips=noise(x,z,.796,1.78)
    tufts=noise(x,z,.312,.794)
    family=noise(x,z,2.27)
    road=kinks(x,z,ALIGNMENT)
    space,rim,walk=clearance(x,z)
    # Concentrate growth at wheel arches, below gas mains and along the fence.
    frame=fade(.749,.157,rim)
    wall=np.maximum.reduce((fade(.866,.05,abs(x-38.31))*(z> -73.3),
                 fade(.93,.05,abs(x-61.64))*(z> -73.3),fade(1.207,.11,abs(x-16.872))*(z< -73.3),
                 fade(1.12,.1,abs(x-49.123))*(z< -73.3)))
    run=np.maximum.reduce((fade(.81,.106,abs(x-40.64))*(z>-70.83)*(z< -44.67),
                           fade(.826,.118,abs(x-34.803))*(z< -84.43),
                           fade(.679,.14,abs(x-26.416))*(z< -87.91)))
    heat=fade(.756,.273,abs(x-39.81+.262*strips))*(z< -40.71)*(z> -70.414)
    ragged=fade(1.396,.25,abs(x-40.714))*(z< -40.67)*(z> -70.361)
    tram=fade(.614,.05,abs(x-46.676+.053*(z+59.))) * (z> -65.44) * (z< -48.91)
    spread=np.maximum.reduce((heat,ragged*.782,tram*.527))
    habitat=np.maximum.reduce((frame*.976,wall,run*.892,scrub,spread))
    growth=fade(-1.33,.142,road+strips*.397)
    lot=saturate(.411+.202*strips+.197*broad+.129*tufts)
    damp=fade(WATER+.038,WATER,surface)
    edge=fade(WATER-.004,WATER+.006,surface)*fade(WATER+.026,WATER+.008,surface)
    shelter=fade(-.511,.391,walk)
    scatter=fade(.61,1.51,.91*tufts+.447*strips)
    lush=saturate(.083+habitat*.89+frame*.277+run*.216+wall*.216)
    chance=lot*lush*growth*shelter+.193*scatter*growth*shelter
    chance=np.maximum(chance,frame*.296+run*.137+wall*.24)
    chance+=spread*(.211+.144*scatter)
    chance+=scatter*edge*.117+fade(.487,.169,travelled)*.031*scatter
    height=(.197+.304*habitat+.127*strips+.101*broad+.044*tufts+.124*lot)
    height=np.maximum(.105,height)*rng.uniform(.587,1.236,u.size)
    height*=mix(.238,1.,growth)*mix(1.,.51,travelled**.64)
    height*=1.-damp*.52
    height*=mix(.791,1.178,spread)
    height*=mix(.46,1.,shelter)
    height*=np.where((space<.21)|(rim<.241),.622,1.)
    keep=(rng.random(u.size)<chance)&(surface>WATER+.0014)&(space>.013)&(height>.068)
    keep&=(road>-1.638)|(scrub>.213)|((height<.16)&(travelled<.166))
    # Favour the early bent seed heads where the soil is wet and rich.
    age=saturate(.497+.193*family-.232*damp+.267*broad+.094*tufts+rng.normal(0,.098,u.size))
    kind=np.floor(4*saturate(.49+.214*family+rng.normal(0,.263,u.size)))
    kind=np.where((height<.169)&(rng.random(u.size)>.281),2,np.minimum(kind,3))
    width=height*rng.uniform(.717,1.389,u.size)
    phase=rng.random(u.size)
    yaw=rng.uniform(-math.pi,math.pi,u.size)
    return np.stack((x,surface+LEVEL-.013,z,yaw,width,height,(kind+.5)/4,age,phase,lot),1)[keep]

def make_batches(spikes,cell=9):
    buckets={}
    for i,(x,_,z) in enumerate(spikes[:,:3]):
        key=(int((x-X0)//cell),int((z-Z0)//cell))
        buckets.setdefault(key,[]).append(i)
    for (i,j),ids in sorted(buckets.items()):
        rng.shuffle(ids)
        x,y,z,yaw,width,height,kind,hue,phase,density=spikes[ids].T
        x0=X0+cell*(i+.5);z0=Z0+cell*(j+.5)
        c=np.cos(yaw)*width;s=np.sin(yaw)*width
        zero=np.zeros_like(c)
        buf=np.stack((c,zero,s,x-x0, zero,height,zero,y-LEVEL,
                      -s,zero,c,z-z0, kind,hue,phase,density),axis=1).astype('<f4')
        yield x0,z0,buf

def shade(spikes,step=16):
    x,y,z,a,w,h,*_=spikes.T
    plane=np.zeros((round(B*step)+1,round(A*step)+1),np.float32)
    centres=(np.rint((z-Z0)*step).astype(int),np.rint((x-X0)*step).astype(int))
    np.add.at(plane,centres,h**.91)
    roots=cv.GaussianBlur(plane,(0,0),.878)*7.388
    ground=cv.GaussianBlur(plane,(0,0),3.316)*14.192
    shade=1.-np.exp(-roots-ground)
    return step,np.rint(shade*255).astype('uint8')

def main():
    spikes=grass()
    tiles=list(make_batches(spikes))
    step,atlas=shade(spikes)
    with (ASSETS/'verge.bin').open('wb') as f:
        f.write(b'GRA1')
        f.write(struct.pack('<IIIfff',len(tiles),atlas.shape[1],atlas.shape[0],step,X0,Z0))
        f.write(atlas.tobytes())
        for cx,cz,data in tiles:
            f.write(struct.pack('<ffI',cx,cz,len(data)))
            f.write(data.tobytes())
    print(len(tiles),'patches',len(spikes),'plants','median/95/100 heights',np.percentile(spikes[:,5],[50,95,100]))
    print('kinds',np.bincount((spikes[:,6]*4).astype('int32')))
    # Diagnostic plan. Cyan shows the waterline and white the vehicle footprints.
    img=np.stack((47+atlas*.117,41+atlas*.483,52+atlas*.717),axis=-1).astype('uint8')
    img[cv.resize(T,(img.shape[1],img.shape[0]))<WATER]=[177,133,57]
    for j,(x,z,a) in enumerate(PARKING):
        w,h=(1.33,5.72) if j>=8 else (.934,2.06)
        ox,oz=(x-X0)*step,(z-Z0)*step
        verts=cv.boxPoints(((ox,oz),(w*2*step,h*2*step),-math.degrees(a))).astype('int32')
        cv.polylines(img,[verts],True,(193,204,205),1,cv.LINE_AA)
    cv.imencode('.png',img)[1].tofile(QA/'grassplan.png')
if __name__=='__main__':main()
