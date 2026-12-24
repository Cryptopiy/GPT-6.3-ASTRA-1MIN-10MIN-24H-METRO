"""Cable pair in the flooded station. Original whistles, a little turbulence
and wing beats. One-shot dry stems in mono. The station adds its own tail."""
import numpy as np
from pathlib import Path
from scipy import signal
from scipy.io.wavfile import write
HZ=44100
rng=np.random.default_rng(3113419)
out=Path(__file__).resolve().parents[1]/"Source"/"audio"

def band(t,a,b):
    noise=rng.standard_normal(len(t))
    sos=signal.butter(3,[a,b],btype="bandpass",fs=HZ,output="sos")
    noise=signal.sosfilt(sos,noise)
    return noise/(np.std(noise)+1e-8)

def envelope(t,dt,a=.14,b=.8):
    u=np.clip(t/dt,0,1)
    return np.sin(np.minimum(1,u/a)*np.pi*.5)**2*np.sin(np.minimum(1,(1-u)/(1-b))*np.pi*.5)**2

def whistle(t,a,d,notes,gain):
    clock=t-a
    u=clock/d
    f=np.interp(u,np.linspace(.0,1.,len(notes)),notes)
    f*=1.+.009*np.sin(2*np.pi*76.*clock)+.002*band(t,68,337)
    w=2*np.pi*np.cumsum(f/HZ)
    shape=envelope(clock,d,.186,.623)*(.753+.234*np.sin(np.pi*np.clip(u,0,1)))
    tone=np.sin(w)+.169*np.sin(2*w+.71)+.038*np.sin(3*w+1.089)
    return gain*shape*(tone+.054*band(t,2547,8521))

def emit(key,v,peak):
    v-=np.mean(v)
    write(out/(key+".wav"),HZ,np.rint(v*32767*peak/np.max(np.abs(v))).astype("<i2"))

def make(i):
    t=np.arange(round(HZ*.249))/HZ
    if i==0:
        a=whistle(t,.003,.065,[3188,3875,4514,4732,4517,3997,3712],1.)
        a+=whistle(t,.087,.047,[4266,4667,5188,4914,4192,3570],.72)
        a+=whistle(t,.159,.059,[4488,4187,3562,3238,3225,3559],.576)
    else:
        a=whistle(t,.003,.052,[3420,4761,4847,4528,3679],.76)
        a+=whistle(t,.064,.109,[4139,3595,3364,3987,4171,4974,5154,4625,3811],1.)
        a+=whistle(t,.178,.043,[3966,3862,3156,2991],.32)
    emit("twitter"+str(i),a,.467)
    t=np.arange(round(HZ*.802))/HZ
    flutter=np.zeros(len(t))
    # Membrane noise and the two edges of the primary stack pass in
    # slightly different phases. The exposed end feathers whistle once.
    for j in range(6):
        a=.006+.1048*j*(1.+i*.087)+.005*rng.random()
        pressure=.842**j
        gust=band(t,369,953)*.521+band(t,1137,3127)*.247+band(t,3986,5821)*.152
        flutter+=pressure*envelope(t-a,.063,.193,.414)*gust
        flutter+=pressure*envelope(t-a-.057,.047,.142,.355)*band(t,717,2053)*.286
        flutter+=pressure*envelope(t-a-.014,.012)*band(t,101,534)*.196
    flutter+=envelope(t-.001,.219,.098,.189)*np.sin(2*np.pi*(116*np.sqrt(1.+6.*t))*t)*.087
    emit("flick"+str(i),flutter,.539)

if __name__=="__main__":
    for i in [0,1]:make(i)
