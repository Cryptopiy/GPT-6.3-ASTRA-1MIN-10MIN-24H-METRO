"""Original synthetic effects and ambience for Zaton. Run from any path with Python 3."""
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io.wavfile import write
import math
root=Path(__file__).resolve().parents[1]
out=root/'Source'/'audio'
out.mkdir(parents=True,exist_ok=True)
sr=44100
rng=np.random.default_rng(907130)
pi=np.pi

def time(sec):
    return np.arange(round(sec*sr))/sr

def band(w,lo,hi,n=2):
    if lo==0:
        design=signal.butter(n,hi,fs=sr,btype='lowpass',output='sos')
    elif hi==0:
        design=signal.butter(n,lo,fs=sr,btype='highpass',output='sos')
    else:
        design=signal.butter(n,[lo,hi],fs=sr,btype='bandpass',output='sos')
    return signal.sosfilt(design,w)

def noise(t,lo=0,hi=0):
    w=rng.normal(size=len(t))
    if lo or hi: w=band(w,lo,hi)
    return w/max(1e-10,np.std(w))

def tone(t,freq,phase=0):
    return np.sin(2*pi*freq*t+phase) if np.isscalar(freq) else np.sin(np.cumsum(freq)*(2*pi/sr)+phase)

def env(t,decay,attack=.0003):
    return (1-np.exp(-t/attack))*np.exp(-t/decay)

def add(w,start,sample,gain=1.0):
    i=round(start*sr)
    if i>=len(w): return
    n=min(len(w)-i,len(sample))
    w[i:i+n]+=sample[:n]*gain

def save(name,w,vol=.95,loop=False):
    w=band(w,32,0)
    if loop:
        x=sr
        f=np.linspace(0,math.pi*.5,x)
        w[:x]=w[:x]*np.sin(f)+w[-x:]*np.cos(f)
        w=w[:-x]
    else:
        n=min(len(w)//4,1800)
        w[-n:]*=np.linspace(1.,0.,n)
    w=vol*w/np.max(np.abs(w))
    write(out/(name+'.wav'),sr,(w*32766).astype('int16'))

def metal(length=.18,base=1.0,dry=.7):
    t=time(length)
    res=0
    for f in [385,494,886,1475,1780,2254,2840,6322]:
        res+=tone(t,f*base,rng.random())*rng.uniform(.4,.8)*env(t,rng.uniform(.015,.07))
    return dry*noise(t,800,10200)*env(t,.009)+noise(t,90,1200)*env(t,.014)*.64+res*.19

def echo(w,duration=.9,gain=.45):
    t=time(duration)
    early=noise(t,120,5600)*env(t,duration*.18,.014)
    early/=np.linalg.norm(early)
    add(w,.022,signal.fftconvolve(w,early),gain)

