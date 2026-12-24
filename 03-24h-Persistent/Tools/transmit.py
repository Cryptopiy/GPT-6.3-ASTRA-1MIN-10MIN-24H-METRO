"""Radio receiver and pier dialogue mastering.
Run with Python, SciPy and NumPy from Tools. speech/ contains the edited
dry takes and their synthesis notes. Only the resulting mixes are needed
by the executable. No network access or synthesis model is used here.
"""
from pathlib import Path
import numpy as np
from scipy import signal, ndimage
from scipy.io.wavfile import read, write
from dsp import sr,band,time,env,tone,add
here=Path(__file__).resolve().parent
raw=here/'speech'
dest=here.parent/'Source'/'audio'
rng=np.random.default_rng(7054193)
names=['set_call','set_platform','set_smoke','set_hurry','set_reply','dock_hand','dock_safe']

def smooth(u):
    v=np.clip(u,0.,1.)
    return v*v*(3.-2.*v)
def rms(w):
    return float(np.sqrt(np.mean(w*w)+1e-12))
def noise(t,f0,f1):
    w=band(rng.standard_normal(len(t)),f0,f1)
    return w/max(rms(w),1e-6)
def body(w,period=.036):
    return np.sqrt(np.maximum(1e-9,ndimage.uniform_filter1d(w*w,round(sr*period))))
def active(w):
    return max(1e-6,float(np.percentile(body(w,.064)[::124],78)))
def gain(w,target=-15.8):
    return w*((10.**(target/20))/active(w))
def compress(w):
    g=body(w,.061)
    slow=ndimage.maximum_filter1d(g,round(.063*sr))
    small=np.clip(.24/(slow+.063),.38,1.97)**.67
    return w*ndimage.uniform_filter1d(small,round(.031*sr))
def equalize(w):
    w=gain(band(w,93.,10200.))
    # Keep consonants under the level of the radio's carrier transient.
    s=band(w,5161.,9867.)
    hiss=body(s,.019)
    w-=s*smooth((hiss-.044)/.092)*.61
    return compress(w)
def keyclick(w,offset,level,bias):
    t=time(.064)
    pulse=tone(t,997.*bias)*.31+tone(t,2131.*bias,.312)*.29+noise(t,861.,8136.)*.42
    add(w,offset,(pulse*env(t,.0037,.00013)+.296*tone(t,277.)*env(t,.0092,.0002)),level)
    add(w,offset+.014,-pulse*env(t,.0031,.00031),.321*level)
def ether(w,index):
    # Narrow band, small front-end overload, voltage drift, and the metallic
    # rattle of the receiver's loose rear cover.
    a=band(w,248.,4324.,3)
    a+=band(w,860.,1512.)*.239+band(w,2075.,2716.)*.343
    a=gain(a,-13.65)
    a=.653*np.tanh(1.72*a)+.027*np.tanh(7.6*a)
    a=band(a,267.,4721.,3)
    a+=.071*np.roll(a,round(.00276*sr))-.041*np.roll(a,round(.00791*sr))
    a=gain(a,-15.77)
    lead=[.207,.128,.187,.117,.119][index]
    out=time(lead+len(w)/sr+.246)*0.
    add(out,lead,a)
    t=np.arange(len(out))/sr
    duration=len(out)/sr
    close=duration-.207
    tap=noise(t,417.,6246.)
    fine=noise(t,3893.,6931.)
    low=noise(t,197.,1331.)
    consonants=body(out,.036)
    noise_floor=tap*.00413+fine*.00151+low*.0026
    starved=1.-.52*smooth((consonants-.01)/.112)
    rattle=noise_floor*starved
    scan=4731.-417.*smooth(t/.11)+18.*np.sin(t*21.)
    rattle+=tone(t,scan,-.417)*.00072
    for _ in range(round(1.82*duration)):
        center=rng.uniform(.09,close)
        q=(t-center)/rng.uniform(.00047,.00729)
        shape=np.exp(-q*q)
        out*=1.-shape*.129
        rattle+=shape*tap*rng.uniform(.003,.018)
    out+=rattle
    outgoing=smooth((t-close)/.012)*np.exp(-np.maximum(.0,t-close)/.046)
    acquire=smooth((t-.028)/.017)*(1.-smooth((t-.061)/(.083+lead*.132)))
    out+=band((.023*acquire+.036*outgoing)*(tap+.411*fine+.369*low),489.,5176.)
    out+=tone(t,1248.-t*1863.)*.017*acquire
    if index==0:
        ring=env(np.maximum(0.,t-.032),.041,.001)*(t>.032)
        out+=(tone(t,1006.)+.43*tone(t,1679.))*.039*ring
    out*=smooth(t/.006)*(1.-smooth((t-close-.117)/.067))
    keyclick(out,.009,.184,.959)
    keyclick(out,close+.109,.151,1.147)
    return out
def deck(w,index):
    # The covered cabin is close behind her. Early reflections from
    # glass and timber, with a much quieter return from under the pier.
    lead=.037 if index==5 else .011
    w=gain(w,-15.37)
    out=time(len(w)/sr+lead+.337)*0.
    add(out,lead,w)
    reflected=band(w,273.,5492.)
    for delay,volume in [(.0087,.061),(.013,-.086),(.0238,.047),(.041,.032),(.068,-.017),(.11,.014)]:
        add(out,lead+delay,reflected,volume)
    t=time(.369)
    ir=noise(t,137.,6497.)*np.exp(-t*17.53)*smooth((t-.022)/.016)
    ir*=.064/np.linalg.norm(ir)
    add(out,lead,signal.fftconvolve(w,ir))
    return out
def produce(source=raw,output=dest):
    output.mkdir(exist_ok=True,parents=True)
    for i,name in enumerate(names):
        source_file=source/(name+'.wav')
        if not source_file.is_file():continue
        rate,signal_data=read(source_file)
        a=signal_data.astype('float64')/32768.
        if rate!=sr:a=signal.resample_poly(a,sr,rate)
        voice=equalize(a)
        mix=ether(voice,i) if i<5 else deck(voice,i)
        master=.924*np.tanh(mix*1.164)
        write(output/(name+'.wav'),sr,(master*32767.).round().astype(np.int16))
        print('%-16s %5.3f sec  peak %+5.2f  RMS %+5.2f  active %+5.2f dBFS'%(name,len(master)/sr,20*np.log10(abs(master).max()),20*np.log10(rms(master)),20*np.log10(active(master))))
if __name__=="__main__":produce()
