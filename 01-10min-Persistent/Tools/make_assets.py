import numpy as np,wave
from PIL import Image
rng=np.random.default_rng(42)
def noise(n):
 return np.asarray(Image.fromarray(rng.normal(size=(n,n)).astype('f')).resize((512,512),Image.Resampling.BICUBIC))
a=sum(noise(i)*k for i,k in [(6,14),(12,17),(25,12),(50,14),(100,12),(256,13),(512,25)])
for name,mat in [('stone',a),('steel',a*.7+noise(512)*9),('wood',a*.65+np.tile(rng.normal(size=(512,1))*18,(1,512)))]:
 d=np.clip(187+mat,28,255).astype('uint8')
 Image.fromarray(d).save('Source/'+name+'.png')
 y,x=np.gradient(mat)
 v=np.stack((-x,-y,np.ones_like(x)*90),axis=2)
 Image.fromarray((127+127*v/np.linalg.norm(v,axis=2,keepdims=True)).astype('uint8')).save('Source/'+name+'_n.png')
sr=24000
def sound(name,dur,events,echo=0):
 t=np.arange(int(dur*sr))/sr
 a=0*t
 for start,hz,end,life,amp,rough in events:
  u=np.maximum(0,t-start)
  n=rng.normal(size=len(t))
  n=np.convolve(n,np.ones(rough)/rough**.5,'same') if rough else np.sin(6.283*(u*end+(hz-end)*life*(1-np.exp(-u/life))))
  a+=amp*n*np.exp(-u/life)*(t>=start)*np.minimum(1,u*1900)
 if echo:
  for i in [0.09,.143,.26,.4]:
   j=int(i*sr)
   a[j:]+=a[:-j]*echo
 a=np.tanh(a)
 with wave.open('Source/'+name+'.wav','wb') as f:
  f.setparams((1,2,sr,0,'NONE','NONE')); f.writeframes((a*29000).astype('<i2').tobytes())
for i in range(3):
 sound('fire'+str(i),1.6,[(0,260,40,.073,1.3,0),(0,0,0,[.057,.14,.045][i],1.7,1),(0,0,0,.18,1, [9,40,5][i]),(.08,0,0,.03,.35,1),(.1,1800,800,.025,.27,0)],.26)
sound('step',.5,[(0,0,0,.08,.28,35),(.024,0,0,.085,.08,2),(0,125,40,.08,.38,0)],.12)
sound('relay',2,[(0,0,0,.11,1,6),(.07,220,36,.26,1,0),(.26,0,0,.16,.9,28),(.27,800,230,.1,.4,0)],.25)
sound('click',.65,[(0,0,0,.025,.7,1),(.11,0,0,.05,.6,3),(.11,980,110,.04,.5,0)],.16)
sound('beast',2,[(0,0,0,.56,.58,39)]+[(0,190*k,33*k,.38,.28,0) for k in [1,1.05,2,2.4,3.8,5.3]],.22)
sound('hurt',.65,[(0,0,0,.12,.58,16),(0,192,42,.16,.73,0)],.16)
sound('air',12,[(0,0,0,100,.10,185),(0,0,0,100,.022,6),(0,54,55,100,.05,0),(0,55,56,100,.04,0)])
sound('horn',6,[(0,k,k,1.7,.22,0) for k in [110,164,218,221,277,328]],.25)
