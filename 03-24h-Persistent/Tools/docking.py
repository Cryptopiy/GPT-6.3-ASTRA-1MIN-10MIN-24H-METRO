"""Generate elapsed time, heading and run for Lastochka. Run in the project root."""
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from math import pi
from ast import literal_eval
stations=np.array([[26.47,-221.2],[27.477,-203.34],[27.16,-181.0],[26.702,-171.3],[26.941,-163.735],[27.971,-157.142],[29.481,-153.226],[31.918,-150.051],[33.427,-148.922],[35.23,-148.265]])
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(stations,axis=0),axis=1))]
p=CubicSpline(s,stations,bc_type=((1,[.081,.996]),(1,[.998,.048])))
# Path length as the independent parameter, so a change of heading has no
# effect on the time needed to cover a metre.
for k in range(4):
 t=np.linspace(0,s[-1],4097)
 r=p(t)
 arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(r,axis=0),axis=1))]
 s=np.interp(s,t,arc)
 p=CubicSpline(s,stations,bc_type=((1,[.081,.996]),(1,[.945,.327])))
length=s[-1]
# Clock map for coasting speed, distance run and handling at the quayside.
knots=np.array([.0,1.77,3.8,6.6,9.3,11.44,13.63,15.7,17.4,19.5,20.78])
vel=np.array([.0,2.1,5.25,5.97,5.91,5.21,4.137,2.687,1.67,.616,.0])
speed=PchipInterpolator(knots,vel)
pos=speed.antiderivative()
scale=length/pos(knots[-1])
times=np.linspace(.0,knots[-1],int(knots[-1]*60)+1)
distance=pos(times)*scale
rate=scale*speed(times)
coords=p(distance)
# The instantaneous centre of rotation is forward of midships.
yaw_time=np.array([.0,5.,9.12,11.,12.,13.,14.,15.,16.,17.,18.,19.5,20.78])
yaw_keys=np.array([.075,.025,-.054,.024,.103,.239,.443,.765,1.076,1.313,1.454,1.548,pi/2])
heading=CubicSpline(yaw_time,yaw_keys,bc_type='clamped')
yaw=heading(times)
def place(heading,mid,local):
 x=mid[:,0:1]+np.cos(heading)[:,None]*local[None,:,0]+np.sin(heading)[:,None]*local[None,:,1]
 z=mid[:,1:2]-np.sin(heading)[:,None]*local[None,:,0]+np.cos(heading)[:,None]*local[None,:,1]
 return np.stack((x,z),axis=-1)
def shape():
 txt=(Path("Tools/art/swallow.py")).read_text('utf-8')
 for name in ['AFT','BOW','BEAM','DECK_H']:
  number=txt.split(name+"=")[1].splitlines()[0]
  txt=txt.replace(name,number)
 sections=np.array(literal_eval(txt.split("SECTIONS=")[1].split("def curve")[0].strip()))
 z=np.arange(-8.133,8.724,.075)
 half=PchipInterpolator(sections[:,0],sections[:,1])(z)+.137
 for x,y in zip((2.854,2.943,2.943,2.928),(-6.397,-3.537,-.584,2.696)):
  half=np.where(abs(z-y)<.52,np.maximum(half,x+.172),half)
 return np.vstack([np.column_stack([half*i,z]) for i in [1,-1]])
at=place(yaw,coords,shape())
bell=np.linalg.norm(at-np.array([19.631,-162.17]),axis=2).min(axis=1)-1.77
center=np.array([30.,-139.])
diff=abs(at-center)-np.array([2.62,6.045])
pont=np.linalg.norm(np.maximum(diff,.0),axis=2).min(axis=1)
entry=place(yaw,coords,np.array([[-2.258,-5.104]]))[:,0,:]
back=place(yaw,coords,np.array([[.0,-8.113]]))[:,0,:]
dv=np.gradient(yaw,times)
def write():
 print('length',length,'speed change',scale,'peak yaw speed',np.max(dv),'yaw slowdown',np.min(dv),'min bell',bell.min(),'min pier',pont.min())
 for i in list(range(0,len(times),60))+[len(times)-1]:
  print(f"{times[i]:5.2f}: {distance[i]:5.2f}m {rate[i]:5.2f}m/s    xz={coords[i,0]:5.2f} {coords[i,1]:7.2f}  yaw={yaw[i]:5.3f} {dv[i]:6.3f}rad/s   buoy={bell[i]:5.2f} pier={pont[i]:5.2f}   entry={entry[i,0]:.1f} {entry[i,1]:.1f}")

def build():
    if min(bell)<.6 or min(pont)<.072 or max(abs(dv))>.367:
        raise ValueError('Check blade clearance, buoy and turn rate')
    t=np.linspace(.0,knots[-1],129)
    xz=p(pos(t)*scale)
    a=heading(t)
    v=scale*speed(t)
    keys=np.column_stack([xz,a,v])
    rows=['extends RefCounted', '# Generated from Tools/docking.py. X, Z, compass angle and speed.',
        f'const ARRIVAL:={knots[-1]:.3f}',f'const LENGTH:={length:.6f}', 'const COURSE:=[']
    for x,z,h,r in keys:
        rows.append(f'\tVector4({x:.6f},{z:.6f},{h:.8f},{r:.6f}),')
    rows+= [']','']
    dest=Path("Source/terrain/berth.gd")
    dest.write_text('\n'.join(rows),encoding='utf-8')
    print('Written',dest)
if __name__=="__main__":
    write()
    build()