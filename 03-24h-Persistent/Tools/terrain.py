"""Survey grid for the courtyards at the river terminal.

One generated numerical field drives the actual topography, marsh, bitumen,
cracks, dry and submerged ground. Blueprints for every lowered crossing, wheel
track and puddle are in world x,z metres. The street datum is y = 7.72.
No scans, outside source images or third party street data are required.
"""
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw
from math import sin,cos,pi,sqrt
import struct
from scipy import ndimage as ndi

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'Source'/'terrain'
QA=ROOT/'QA'
X0,Z0=16,-127
WIDTH,LENGTH=48,98
PX=32
MESH=8
D=PX//MESH
W,H=WIDTH*PX+1,LENGTH*PX+1
WATER=-.0175
Z,X=np.ogrid[0:H,0:W]
X=X.astype('float32')/PX+X0
Z=Z.astype('float32')/PX+Z0
rng=np.random.default_rng(7445271)
def field(v=0.):
    return np.full((H,W),v,dtype='float32')

def saturate(a):return np.clip(a,0.,1.)
def mix(a,b,f):return a+(b-a)*f
def fade(low,high,v):
    x=saturate((v-low)/(high-low))
    return x*x*(3-2*x)
def layer(l,stretch=1.):
    r=rng.normal(size=(round(LENGTH/l/stretch)+2,round(WIDTH/l)+2)).astype('float32')
    return cv.resize(r,(W,H),interpolation=cv.INTER_CUBIC)
def ridge(low=3.,high=.06,atten=.57):
    r=field()
    h=1.
    while low>high:
        r+=layer(low)*h
        h*=atten
        low*=.478
    return r
def local(x,z,a):
    u=X-x;v=Z-z
    return u*cos(a)-v*sin(a),v*cos(a)+u*sin(a)
def rectangular(x,z,sx,sz,a=0.):
    u,v=local(x,z,a)
    u=abs(u)-sx; v=abs(v)-sz
    return np.minimum(np.maximum(u,v),0.)+np.hypot(np.maximum(0.,u),np.maximum(0.,v))
def widths(points):
    d=field(98.)
    for (x,z,r),(x2,z2,r2) in zip(points,points[1:]):
        u=X-x;v=Z-z
        dx=x2-x;dz=z2-z
        f=saturate((u*dx+v*dz)/(dx*dx+dz*dz))
        d=np.minimum(d,np.hypot(u-dx*f,v-dz*f)-mix(r,r2,f))
    return d

# A continuous turn between the two courtyards. The work gang resurfaced the
# straight section at number 17 and left a strip of older aggregate to the east.
ALIGNMENT=[(44.1,-40.42,3.456),(44.18,-44.5,3.308),(44.498,-49.43,3.834),(44.57,-59.71,3.791),
 (44.37,-70.2,3.358),(44.,-74.63,3.231),(43.48,-76.64,3.078),(42.27,-78.127,3.313),
 (40.481,-78.94,3.327),(37.14,-79.48,3.332),(34.323,-80.72,3.61),(32.24,-82.41,3.86),
 (30.875,-85.648,4.163),(30.61,-89.33,4.041),(30.6,-95.31,4.094),(30.51,-106,4.121),
 (30.54,-117.,3.863),(30.58,-122.641,3.116),(30.56,-128,3.4)]
SPURS=[[(37.,-39.,2.124),(44.32,-39.51,2.1)],[(38.8,-51.751,1.336),(44.391,-51.509,1.389)],
       [(44.214,-47.064,2.637),(52.811,-47.712,2.011),(55.15,-51.05,2.732),(55.321,-62.724,2.517),
        (54.239,-66.83,2.721),(49.87,-69.312,2.417),(44.15,-68.417,2.528)],
       [(43.27,-79.06,2.053),(43.851,-83.647,2.524),(42.467,-91.432,2.584),(42.36,-96.21,2.041)],
       [(43.61,-94.5,2.066),(37.32,-94.34,2.167),(30.51,-95.712,2.511)],
       [(17.824,-99.801,1.391),(30.1,-99.576,1.392)],
       [(30.37,-112.1,2.062),(42.74,-114.82,2.64)]]
# Rim boxes aligned with Source/wrecks.gd and Source/trolley.gd.
PARKING=[(48.37,-47.54,pi+.463),(41.173,-56.983,pi-.161),(53.791,-66.482,.312),
     (55.57,-56.229,-.667),(26.321,-88.936,pi-.127),(34.918,-95.835,-2.216),
     (26.857,-109.393,-2.891),(40.544,-113.711,-.931),(48.251,-58.823,pi+.084),
     (43.291,-87.824,pi+.079)]

def layout():
    high=widths(ALIGNMENT)
    road=high.copy()
    for path in SPURS:road=np.minimum(road,widths(path))
    apron=np.minimum(rectangular(44.605,-60.,6.15,10.223),rectangular(43.268,-87.824,2.197,6.83))
    old=np.minimum(apron,road)
    softer=np.minimum(road+.075,apron+.43)
    safe=np.minimum(rectangular(37.78,-39.0,1.367,1.984),rectangular(38.1,-51.76,3.497,1.52))
    safe=np.minimum(safe,rectangular(16.74,-99.8,3.391,1.46))
    for k,(x,z,a) in enumerate(PARKING):
        dimensions=(1.61,5.896) if k>=8 else (.931,2.067)
        drive=rectangular(x,z,*dimensions,a)
        safe=np.minimum(safe,drive)
    # Borders and the tile landing are pinned to their fitted datum.
    safe=np.minimum(safe,Z-Z0-.041)
    return high,road,old,softer,safe

# Elongated depressions left by traffic. x, z, major/minor radii, yaw and
# depth in metres. Smaller impact scars are scattered between these pits.
BOWLS=[
 (42.62,-40.631,1.174,.738,.144,.038),(45.22,-42.863,1.512,1.331,-.42,.061),
 (43.22,-45.212,1.061,2.284,.247,.046),(44.83,-48.292,1.397,1.799,-.16,.058),
 (42.238,-49.568,.84,.83,.616,.039),(44.288,-51.145,.711,.919,.48,.043),
 (43.311,-53.735,1.23,1.684,.283,.061),(45.126,-56.619,1.741,2.627,.131,.079),
 (42.932,-57.109,.562,1.337,.171,.035),(43.964,-60.26,.784,1.137,-.62,.041),
 (45.573,-62.023,.516,2.413,-.034,.046),(42.523,-63.978,1.018,1.481,-.16,.047),
 (44.057,-66.309,1.976,1.374,-.294,.047),(46.146,-69.518,.749,.979,.911,.068),
 (43.711,-71.367,.741,1.419,-.054,.064),(42.024,-73.431,1.081,1.267,.484,.053),
 (44.04,-76.213,1.721,2.147,.471,.075),(41.329,-78.262,1.04,1.93,.995,.053),
 (38.209,-80.112,2.611,1.471,-.057,.06),(34.169,-80.268,1.858,1.168,-.2,.051),
 (31.133,-82.169,1.368,1.793,.193,.038),(29.319,-86.838,1.774,1.698,.121,.046),
 (31.498,-89.816,1.131,2.237,.087,.07),(30.146,-93.127,1.941,1.433,.448,.064),
 (32.121,-94.334,1.418,1.036,-.748,.062),(29.34,-96.33,1.068,1.683,-.219,.053),
 (31.429,-99.217,.98,1.952,.061,.061),(29.321,-101.918,1.149,1.974,-.127,.068),
 (31.141,-104.841,1.773,1.644,-.025,.069),(28.323,-107.904,.617,2.118,.083,.045),
 (31.459,-110.936,1.953,2.705,-.152,.073),(32.745,-114.173,1.231,1.198,.652,.048),
 (29.214,-115.337,1.277,1.448,-.246,.049),(30.712,-118.313,1.877,1.827,-.354,.08),
 (30.617,-122.814,1.441,1.926,-.179,.053),(30.062,-125.95,.927,.98,.18,.044)]

def stamp(w,x,z,rx,rz,a,power,jagged,style=0):
    rad=max(rx,rz)*1.5+.493
    i,j=round((x-X0)*PX),round((z-Z0)*PX)
    r=round(rad*PX)
    sub=np.s_[max(j-r,0):min(j+r+1,H),max(i-r,0):min(i+r+1,W)]
    u=X[:,sub[1]]-x;v=Z[sub[0],:]-z
    ux=(u*cos(a)-v*sin(a))/rx;uz=(v*cos(a)+u*sin(a))/rz
    radius=np.sqrt(ux*ux+uz*uz)+jagged[sub]
    if style==0:pit=fade(1.179,.029,radius)
    elif style==1:pit=fade(1.161,.421,radius)
    else:pit=fade(1.151,.73,radius)
    w[sub]=np.maximum(w[sub],pit*power)

def pits(road):
    trench=field()
    weathering=field()
    noise=layer(.521)*.067+layer(.239)*.097+layer(.083)*.074+layer(.037)*.038
    for i,b in enumerate(BOWLS):
        stamp(trench,*b,noise,i%3)
    y,x=np.nonzero((road<.717) & (Z>-126.5))
    for j in rng.integers(0,len(x),570):
        px=x[j]/PX+X0;pz=y[j]/PX+Z0
        r=rng.uniform(.093,.637)
        w=r*rng.uniform(.22,1.56)
        stamp(weathering,px,pz,w,r,rng.uniform(0.,pi),rng.uniform(.127,1.),noise,2)
    return trench,weathering

def traction():
    wheel=field()
    # Parallel tracks curve where the roads join. Channel strength alternates
    # to suggest packed sand and areas where the asphalt was washed away.
    pts=np.asarray(ALIGNMENT,dtype=np.float32)[:,:2]
    direction=np.gradient(pts,axis=0)
    direction/=np.maximum(np.linalg.norm(direction,axis=1,keepdims=True),.2)
    for lane,track in [(-.666,.878),(.515,.878),(1.739,.89)]:
        for s in (-1,1):
            t=lane+track*s
            curve=pts+np.stack((-direction[:,1],direction[:,0]),1)*t
            path=rng.normal(0,.086,size=curve.shape)+curve
            track_map=np.full((H,W),255,dtype='uint8')
            line=np.rint((path-np.array([[X0,Z0]]))*PX).astype('int32')
            cv.polylines(track_map,[line],False,0,1,cv.LINE_AA)
            distance=cv.distanceTransform(track_map,cv.DIST_L2,5)/PX
            wheel=np.maximum(wheel,fade(.437,.016,distance)*rng.uniform(.461,1.))
    return saturate(wheel*(.873+layer(1.33)*.296+layer(.253)*.167))

def fissures():
    # Cracks in patches: each branch keeps growing along the current heading.
    mat=field()
    def line(x,z,a,n,r,depth=0):
        points=[]
        angle=a
        for i in range(n):
            angle+=.187*(a-angle)+rng.normal(0,.486)
            size=rng.uniform(.061,.227)
            x+=cos(angle)*size
            z+=sin(angle)*size
            points.append((round((x-X0)*PX),round((z-Z0)*PX)))
            if depth<2 and i%3==1 and rng.random()<.297:
                line(x,z,angle+rng.choice([-1,1])*rng.uniform(.639,1.739),max(3,n//3),r*.71,depth+1)
        cv.polylines(mat,[np.asarray(points,'int32')],False,float(r),max(1,round(r*2.7)),cv.LINE_8)
    for x,z,w,h,a,_depth in BOWLS:
        for j in range(10):
            phi=rng.uniform(0,pi*2)
            line(x+cos(phi)*w,z+sin(phi)*h,phi+1.073,int(rng.integers(6,23)),rng.uniform(.376,.993))
    for i in range(260):
        x,z,r=ALIGNMENT[int(rng.integers(0,len(ALIGNMENT)))]
        line(x+rng.normal(0.,r*.71),z+rng.uniform(-2.741,2.741),rng.uniform(0,pi*2),int(rng.integers(7,46)),rng.uniform(.364,.817))
    return np.maximum(cv.GaussianBlur(mat,(3,3),.696),mat*.916)
def survey():
    high,road,old,soft,safe=layout()
    trench,weathering=pits(soft)
    wheels=traction()
    cracks=fissures()
    origin=ridge(3.564,.074,.627)
    ragged=ridge(.767,.036,.817)
    rubble=layer(.263)
    fracture=layer(.056)
    edge=soft+.378*ragged+.094*origin
    vulnerable=fade(-2.163,.169,edge)
    turf=fade(-.416,.712,edge)
    green=fade(-.21,1.237,edge)
    chips=saturate(.131+.242*vulnerable+weathering*.924+ragged*.116+cracks*.731+.291*fade(-.017,-.052,-trench))
    bank=fade(-.541,1.027,soft+.117*ragged)
    natural=fade(-.189,.744,old+.39*ragged)
    surface=.0072+origin*.0092+layer(.071)*.00146+rubble*.0037+ragged*.0019
    surface+=bank*(.026+.014*origin+.011*ragged)+natural*.027
    surface+=natural*(.023*layer(1.191)+.017*layer(.719)+.0065*layer(.09))
    surface-=.0127*wheels+.003*vulnerable
    surface-=weathering*.0438+trench+.0094*cracks
    surface+=chips*fracture*.00232
    # Smooth lips near front doors, at wheel footprints and onto the quay.
    pin=fade(.06,.597,safe)
    surface=np.clip(surface,-.1,.138)*pin
    # One row sits flush in the border of the stairway.
    land=fade(38.85,38.17,X)*fade(2.563,2.1,abs(Z+39))
    surface-=land*.006
    # The indexed mesh follows the large shape. The material restores residual
    # differences at high frequency on top of it.
    return surface,turf,cracks,chips,saturate(wheels+.13*origin),high,road
def write_buffers(grade,natural,wheels):
    # Cut the geometry at the shop entrances and the stairwell. Its origin is
    # at world x=16,z=-127. Absolute heights are relative to the asphalt datum.
    gy=cv.GaussianBlur(grade,(5,5),1.144)[::D,::D].copy()
    grit=cv.GaussianBlur(natural,(5,5),1.6)[::D,::D]
    groove=cv.GaussianBlur(wheels,(5,5),1.2)[::D,::D]
    dz,dx=np.gradient(gy,1./MESH)
    normals=np.stack((-dx,np.ones_like(gy),-dz),axis=-1)
    normals/=np.linalg.norm(normals,axis=-1,keepdims=True)
    rows,cols=gy.shape
    zz,xx=np.meshgrid(np.linspace(Z0,Z0+LENGTH,rows),np.linspace(X0,X0+WIDTH,cols),indexing='ij')
    pos=np.stack((xx,gy,zz),axis=-1)
    tiles=[]
    for a,b,c,d in [(16,-127,50,-73),(38,-73,64,-29),(50,-75,64,-73)]:
        for x in range(a,c,15):
            for z in range(b,d,15):
                i,j=(x-X0)*MESH,(z-Z0)*MESH
                x2=(min(x+15,c)-X0)*MESH;z2=(min(z+15,d)-Z0)*MESH
                tiles.append((i,j,x2,z2))
    def indices(nr,nc):
        count=nr*nc
        grid=np.arange(count,dtype='int32').reshape((nr,nc))
        a=grid[:-1,:-1].ravel()
        return np.stack((a,a+1,a+nc,a+1,a+nc+1,a+nc),axis=1).astype('<i4')
    triangles=0
    with open(ASSETS/'survey.bin','wb') as f:
        f.write(b'ZTN3')
        f.write(struct.pack('<IIIfffI',cols,rows,MESH,X0,Z0,WATER,len(tiles)))
        f.write(gy.astype('<f4').tobytes())
        f.write(np.rint(saturate(grit)*255).astype('uint8').tobytes())
        f.write(np.rint(saturate(groove)*255).astype('uint8').tobytes())
        for i,j,x2,z2 in tiles:
            p=pos[j:z2+1,i:x2+1]
            n=normals[j:z2+1,i:x2+1]
            tris=indices(*p.shape[:2])
            collision=cv.GaussianBlur(p[:,:,1].astype('float32'),(5,5),.847)
            collision[0,:]=p[0,:,1];collision[-1,:]=p[-1,:,1]
            collision[:,0]=p[:,0,1];collision[:,-1]=p[:,-1,1]
            plane=p[::2,::2].copy()
            plane[:,:,1]=collision[::2,::2]
            faces=plane.reshape((-1,3))[indices(*plane.shape[:2]).ravel()]
            f.write(struct.pack('<III',p.size//3,tris.size,faces.size//3))
            f.write(p.astype('<f4').tobytes())
            f.write(n.astype('<f4').tobytes())
            f.write(tris.tobytes())
            f.write(faces.astype('<f4').tobytes())
            triangles+=tris.size//3
    print('terrain',len(tiles),'patches',triangles,'faces',float(gy.min()),float(gy.max()),'min normal',normals[:,:,1].min())

def main():
    ASSETS.mkdir(parents=True,exist_ok=True)
    grade,soil,crack,chip,groove,high,road=survey()
    write_buffers(grade,soil,groove)
    packed=np.stack(((grade+.11)/.26,soil,crack,chip),2)
    Image.fromarray((saturate(packed)*255+.5).astype('uint8')).save(ROOT/'Source'/'materials'/'tarmac_field.png',compress_level=3)
    p=road<.0
    w=(grade<WATER)
    print('water on asphalt',np.mean(w[p]),'under water on main line',np.mean(w[high<-1.971]))
    # Internal plan to check the turns, wheel patches and levels.
    rgb=np.zeros((H,W,3),np.float32)
    rgb[:,:,:]=np.array([115,112,107])
    rgb=mix(rgb,np.array([74,71,41],np.float32),soil[:,:,None])
    rgb*=((grade+.177)/.177+chip*.091-groove*.112-crack*.61)[:,:,None]
    rgb[w]=np.array([42,122,168])*np.clip(-grade[w,None]*8.664+.517,.5,1.3)
    rgb[(X<38.) & (Z>-73.)]=12
    rgb[(X>50.) & (Z<-73.)]=12
    image=Image.fromarray(np.clip(rgb,0,255).astype('uint8'))
    plan=ImageDraw.Draw(image)
    for i,(x,z,a) in enumerate(PARKING):
        w,h=(1.34,5.79) if i>=8 else (.891,2.067)
        points=[((x+s*w*cos(a)+t*h*sin(a)-X0)*PX,(z+t*h*cos(a)-s*w*sin(a)-Z0)*PX) for s,t in [(1,1),(-1,1),(-1,-1),(1,-1)]]
        plan.polygon(points,fill='#483c2b',outline='#edba76',width=4)
    for x in range(20,65,5):
        for z in range(-125,-29,5):
            plan.text(((x-X0)*PX,(z-Z0)*PX),f"{x},{z}",fill='#efe3c1')
    image.resize((688,1405),Image.Resampling.LANCZOS).save(QA/'grading.png')

if __name__=="__main__":main()