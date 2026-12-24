"""Generate original tileable albedo, roughness and normal fields from numeric noise."""
import numpy as np
from scipy import ndimage as ndi
from pathlib import Path
from PIL import Image,ImageDraw
out=Path(__file__).parent.parent/'Source'/'tex'
N=768
rng=np.random.default_rng(7440)
def clamp(a):return np.clip(a,0.,1.)
def noise(n,m=None):
    raw=rng.normal(size=(n,m or n)).astype('f')
    a=ndi.zoom(raw,(N/n,N/(m or n)),mode='grid-wrap',grid_mode=True,order=2)
    return (a-a.mean())/a.std()
def fbm(freqs=(3,6,12,24,48,96,192,384,768),decay=.86,x=1):
    a=sum(noise(i,max(3,int(i*x)))*decay**j for j,i in enumerate(freqs))
    return (a-a.mean())/a.std()
y,x=np.mgrid[0:N,0:N]/N
def im(k,a): Image.fromarray((clamp(a)*255.).astype('uint8')).save(out/(k+'.png'),compress_level=2)
def rgb(a,b,c):return np.array([a,b,c])/255
def c(a):return np.asarray(a)[...,None]
def mix(a,b,f):return a+(b-a)*c(clamp(f))
def mat(key,color,h,r,d=1.):
    im(key,color)
    fx=(np.roll(h,1,1)-np.roll(h,-1,1))*d
    fy=(np.roll(h,-1,0)-np.roll(h,1,0))*d
    v=np.stack([fx,fy,fx*0+1],2)
    v/=np.linalg.norm(v,axis=-1,keepdims=True)
    im(key+'_n',v*.5+.5)
    im(key+'_r',r)
    print(key,flush=True)
l=fbm(); s=fbm((16,32,64,128,256,512,768));gr=noise(768);st=fbm((4,12,36,64),.8,7)
moss=clamp(1.3*(l*.72+s*.32+st*.32-1.0))
pits=clamp((s+gr*.32-1.58)*2.1)
lime=clamp((st-l*.45-1.3)*.65)
base=mix(rgb(98,98,94),rgb(188,180,164),.51+l*.16+s*.092+gr*.065)
base=mix(base,rgb(64,58,47),moss*.87)
base=mix(base,rgb(209,195,169),lime*.44)
base*=c(1-pits*.42-st*.035)
mat('cement',base,l*2+s*.19-pits*.42+lime*.22, .82+.08*s-.28*moss,.74)
# Patinated sheet metal with flaked areas
n=fbm();grain=fbm((22,40,90,240,480,768));rust=clamp((n*.89+grain*.36-.16)*4)
steel=mix(rgb(99,101,103),rgb(189,191,191),.56+grain*.14+st*.1+gr*.1)
steel=mix(steel,mix(rgb(65,40,26),rgb(203,105,41),.46+s*.22+gr*.1),rust)
mat('rust',steel,n*.25+grain*.12-rust*.4+gr*.02,.38+rust*.42+st*.057,.9)
scr=clamp((noise(390,10)-2.15)*3.2)
smooth=mix(rgb(86,95,103),rgb(209,217,225),.55+grain*.11+st*.05+gr*.08+scr*.59)
mat('steel',smooth,scr*.21+grain*.043+gr*.018,.42+grain*.09+scr*.12,.7)
bark=fbm((5,11,26,56,128),.97,5)
woodgrain=np.sin(160*x+bark*.85+3*n)
mat('wood',mix(rgb(53,34,25),rgb(188,127,83),.54+bark*.13+woodgrain*.088+gr*.07+l*.084),bark*.24+woodgrain*.13+gr*.03,.66+.11*l)
skin=fbm((18,34,68,124,256,512))
vein=clamp((.36-abs(l+st*.28))*3.6)
mat('skin',mix(rgb(100,77,83),rgb(210,205,194),.64+skin*.17+l*.08-vein*.2),skin*.13+vein*.12,.44+.1*l,1.3)
# Uneven blacktop and deep joints following perturbed Voronoi cells.
def cell(num):
    r=[]
    u=x+.009*s+.001*gr;v=y+.011*n+.001*grain
    for i in range(num):
        a,b=rng.uniform(size=2)
        r.append(np.hypot((u-a+.5)%1-.5,(v-b+.5)%1-.5).astype('f'))
    aa=np.partition(np.stack(r),1,axis=0)
    return aa[1]-aa[0]
fracture=clamp((.004-cell(12))*310)*clamp(l+1.6)
dust=clamp(n*.7+st*.1-.18)
ground=mix(rgb(49,53,56),rgb(134,127,110),.52+l*.15+s*.12+gr*.13)
ground=mix(ground,rgb(111,83,56),dust*.62)*c(1-fracture*.83-pits*.41)
mat('grit',ground,l*1.35+s*.33+gr*.052-pits*.34-fracture*.69,.52+.19*l+.12*grain,1.23)
# Ceramic maintenance tiles
t=np.minimum(abs((x*8+.5)%1-.5),abs((y*8+.5)%1-.5))
gap=clamp((.034-t)*40+s*.13)
mat('tile',mix(rgb(167,178,164),rgb(44,40,34),gap*.9+st*.092+moss*.56+gr*.05),n*.16+grain*.015-gap*.82,.42+gap*.28+l*.072)
# Organic alpha fields for decals and dust puffs
r=np.hypot(x-.5,y-.5)
for k,f in [('mist',clamp(1-2*r)**2*clamp(.65+n*.23+s*.035)),('flare',clamp(1-2*r)**3),('oil',clamp((.34-r+n*.038+s*.012)*52)),('gore',clamp((.26-r+n*.074+s*.032)*50))]:
    im(k,np.dstack([r*0+1,r*0+1,r*0+1,f]))
im('waves',np.stack([l*.14+.5,n*.13+.5,grain*.13+.5],axis=2))

