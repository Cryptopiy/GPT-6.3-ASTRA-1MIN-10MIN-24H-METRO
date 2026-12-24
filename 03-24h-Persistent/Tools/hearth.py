"""An original end cue for Lastochka. Procedural bowed strings, felt
piano and a residue of the two-pipe whistle. No external samples.
"""
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io.wavfile import read,write
from dsp import sr,band,out,time,root
rng=np.random.default_rng(705426)
tau=np.pi*2.
dur=36.84
def track():return np.zeros((int(sr*dur),2))
def total(w):
    return float(np.sqrt(np.mean(w*w)))
def add(w,start,sample,gain,pan=0):
    i=round(start*sr)
    n=min(len(w)-i,len(sample))
    if n<=0:return
    g=np.sqrt(.5*np.array([1.-pan,1.+pan]))
    w[i:i+n]+=sample[:n,None]*g[None,:]*gain
def soft(x):
    t=np.clip(x,0.,1.)
    return t*t*(3.-2.*t)
def norm(w):
    return w/max(np.percentile(abs(w),99.71),.0001)
def noise(t,f0,f1):
    w=band(rng.standard_normal(len(t)),f0,f1)
    return w/max(1e-10,total(w))
def note(key):
    return 440.*2**((key-69)/12)
def halfpedal(w,at,f):
    t=time(4.31)
    for i in [3,5,7,9]:
        pitch=f*i*.5*(1.+rng.normal(0,.00081))
        wash=np.sin(tau*pitch*t+rng.uniform(0,tau))
        tone=wash*np.exp(-t*(.864+i*.094))*soft(t/.12)
        add(w,at+.013,tone,.021*5./i,rng.uniform(-.79,.79))

def felt(w,at,key,gain,length,pan,edge=.7):
    f=note(key)
    t=time(length+2.55)
    b=.000074+.00017*((key-58.)/34.)**2
    tail=soft((length+.077-t)/.152)
    press=tail+(1.-tail)*np.exp(-np.maximum(t-length,.0)*6.19)
    strength=np.clip((key-44.)/30.,0.,1.)
    phase=tau*f*t+.012*np.sin(3.918*t)*np.exp(-t*1.52)
    phase+=.044*(1.-np.exp(-t*7.18))
    keyvel=.858+.439*gain
    strings=[]
    for detune,weight in [(0.,1.),(-.000973,.46),(.00141,.394)]:
        dry=np.zeros_like(t)
        for k in range(1,14):
            harm=k*np.sqrt(1.+k*k*b)
            a=(.679+.52*abs(np.sin(np.pi*.139*k)))*min(1.11,4./k)
            a*=np.exp(-(k-1)*(.296+.095*strength)/keyvel)
            if k>2:a*=edge*.86
            if (k==2 and f<220.):a*=1.24
            if k>1:a*=rng.uniform(.82,1.21)
            partial=np.sin(phase*harm*(1.+detune)+rng.uniform(-1.91,1.91))
            loss=.27+.17*strength+.163*k+.039*k*k
            decay=.627*np.exp(-t*loss)+.373*np.exp(-t*loss*3.1)
            dry+=a*partial*decay
        strings.append(dry*weight)
    stem=sum(strings)
    grit=.052*noise(t,153,1488)*np.exp(-t*33.17)+.043*noise(t,1727,4644)*np.exp(-t*44.9)
    grit+=.029*noise(t,267,543)*np.exp(-t*15.1)
    for i,peak in enumerate([77.41,127.59,232.9,410.8,777.4,1642.,1897.]):
        body=np.sin(tau*t*peak+rng.uniform(-1.6,1.6))*np.exp(-t*(16.273+2.644*i))
        grit+=.076*body
    for i in [3,5,6,8,11,14,17,21,24,27]:
        if i*f>6900:continue
        bridge=np.sin(i*phase*np.sqrt(1.+i*i*b)*1.0016+rng.uniform(-.481,.481))
        grit+=.157*bridge*np.exp(-t*(3.+i*1.03))*17./(14.+i)
    pulse=np.sin(tau*(73.+.094*f)*t)
    stem+=.16*pulse*np.exp(-t*38.51)
    dry=stem*soft(t/(.0036+.003*edge))*press+grit*soft(t/.0014)
    stem=band(dry,57.,7513.)
    add(w,at,norm(stem),gain,pan)
    if key>51:halfpedal(w,at,f)

def bowed(w,at,key,gain,length,pan,thread=0):
    # A quiet staggered section, each bow has its own pressure, speed
    # and vibrato. Low and high string resonances are deliberately broad.
    f=note(key)
    t=time(length)
    for count in range(3):
        qpan=np.clip(pan+(.241*(count-1)),-.92,.92)
        third=rng.uniform(0.,tau)
        attack=soft(t/rng.uniform(.49,1.31))
        sustain=soft((length-t)/rng.uniform(1.09,2.528))
        jump=rng.uniform(.003,.161)
        swell=.846+.174*np.sin(third+t*1.72)+.071*np.sin(third*3+t*4.371)
        vibrato=np.sin(tau*t*rng.uniform(4.49,5.73)+third+.369*np.sin(t*5.623))
        drift=np.interp(t,np.arange(-.521,length+1.,.33),rng.normal(0,.0013,len(np.arange(-.521,length+1.,.33))))
        detune=1.-.0021+.0021*count+drift+(.0027+.00169*thread)*vibrato*attack
        bend=-.0062*np.exp(-t*4.92)
        phase=np.cumsum(detune+bend)*f*tau/sr
        phase+=.0032*noise(t,49.,116.)
        harmonic=np.zeros_like(t)
        for k in range(1,17):
            formant=1.+1.47*np.exp(-((f*k-448.)/134.)**2)
            formant+=1.02*np.exp(-((f*k-1227.)/271.)**2)
            gaink=formant*k**(-1.28)*np.exp(-.097*k)
            gaink*=rng.uniform(.734,1.214)*(.731+.39*np.sin(k*.915)**2)
            slope=.072*np.sin(1.53*t+third*k)
            harmonic+=gaink*(1.+slope)*np.sin(k*phase+rng.uniform(-.31,.31))
        grain=noise(t,599,5704)*(.013+.006*thread)
        pressure=attack*sustain*swell
        bow=norm(band(harmonic+grain,73.,3488.))*pressure
        add(w,at+jump,bow,gain*.57,qpan)

def color(w):
    # The longest modes are the ship's two brass pipes, low double stop
    # and a softer octave in the room. Slowly remove all but the air.
    sr_in,raw=read(root/'Source/audio/salute.wav')
    assert sr_in==sr
    x=raw.astype(float)/32768.
    if x.ndim==2:x=x.mean(axis=1)
    t=np.arange(len(x))/sr
    for i,f in enumerate([116.,174.,231.5,347.,521.5]):
        strand=norm(band(x,f-1.42,f+1.42,3))
        env=soft(t/.428)*soft((t[-1]-t)/3.161)
        strand*=env
        add(w,.181+i*.143,strand,.076/(1.+.32*i),.093*(i-2))
        add(w,25.172+i*.23,strand[::-1],.047/(1.+.516*i),-.34+.106*i)
def room(w,tone):
    # Stereo early reflections feed a decaying high vault.
    wet=np.zeros_like(w)
    t=time(5.016)
    for i in [0,1]:
        ir=np.zeros(len(t))
        for lo,hi,drop,g in [(79,477,.994,.84),(451,2173,1.326,.46),(2041,6776,2.316,.214)]:
            v=noise(t,lo,hi)*np.exp(-t*drop)*g
            ir+=v*soft((t-.029)/.182)
        ir=ir/np.sqrt((ir*ir).sum())
        feed=.793*w[:,i]+.409*w[:,1-i]
        wave=signal.oaconvolve(feed,ir)[:len(feed)]
        pulse=wave*.067*total(feed)/total(wave)
        for sec,db in [(.053,.184),(.076,.124),(.113,-.103),(.192,.136),(.294,-.067),(.516,.054)]:
            lag=int(sr*sec*rng.uniform(.938,1.063))
            pulse[lag:]+=db*w[:-lag,(i+round(sec*1000))%2]
        wet[:,i]=pulse
    return wet*tone

def play():
    wind=track()
    keys=track()
    brass=track()
    color(brass)
    # B flat and F answer the steamer. The opening figure has an empty
    # measure for the family of cranes crossing the bow.
    melody=[
      (.438,46,.36,5.91,-.22),(.741,53,.434,5.33,-.18),(.911,62,.637,4.1,.211),
      (1.713,65,.677,2.77,.231),(3.221,60,.441,3.54,.064),(4.008,58,.366,4.18,-.21),
      (4.144,53,.179,4.17,-.37),(5.317,50,.227,3.1,-.078),
      (9.226,43,.478,3.77,-.27),(9.637,50,.29,4.71,-.147),(10.16,58,.379,3.33,-.218),
      (10.929,65,.584,3.88,.28),(11.317,70,.629,3.14,.193),(12.641,69,.516,2.794,.21),
      (13.493,39,.424,5.31,-.23),(13.936,46,.264,4.67,-.34),(14.107,67,.441,4.71,.166),
      (15.146,62,.495,3.581,.077),(16.336,58,.288,3.114,-.106),(17.437,60,.237,2.173,.03),
      (18.269,41,.351,4.1,-.147),(18.718,53,.252,4.32,-.139),(18.882,65,.539,3.17,.242),
      (20.581,62,.369,3.17,.33),(21.963,60,.287,2.27,.061),
      (22.687,46,.417,5.61,-.3),(23.113,53,.317,5.04,-.144),(23.48,58,.337,4.84,-.077),
      (23.566,62,.471,3.837,.213),(24.627,65,.432,3.671,.341),(26.181,60,.237,5.141,.053),
      (27.311,58,.24,5.47,-.124),(28.841,53,.19,4.6,-.239),(29.078,70,.219,4.311,.36)]
    for line in melody:felt(keys,*line)
    print("HAMMERS",flush=True)
    for part in [
      (.04,46,.189,9.81,-.37),(.761,53,.14,9.22,.19),(1.552,60,.108,5.419,.471),
      (3.191,62,.126,6.434,-.31),(8.291,43,.197,5.935,-.17),
      (8.781,53,.129,5.17,.362),(9.294,58,.142,7.316,-.491),
      (10.77,65,.141,5.239,.29,1),(12.516,39,.228,6.437,-.172),
      (12.917,55,.161,6.243,.441),(13.377,62,.163,7.375,-.26),
      (14.977,58,.121,5.534,.091),(17.34,41,.203,6.027,-.116),
      (17.897,53,.137,6.811,-.407),(18.537,60,.164,5.742,.3),
      (20.161,57,.123,3.641,-.132),(21.739,46,.188,9.214,-.18),
      (22.789,53,.139,9.69,.294),(23.396,62,.116,8.314,-.41),
      (24.773,65,.117,6.191,.391),(26.138,60,.081,6.661,.092),
      (27.611,58,.103,7.274,-.371)]:
        bowed(wind,*part)
    print("STRINGS",flush=True)
    ensemble=keys+wind+brass
    score=ensemble+room(keys+.76*wind+brass,1.01)
    score=np.column_stack([band(score[:,i],52,8200,2) for i in [0,1]])
    score=np.tanh(score*.871)
    score*=.851/abs(score).max()
    score[-sr:]*=np.linspace(1.,.0,sr)[:,None]
    print("rms",*(round(20*np.log10(total(k)),2) for k in [keys,wind,brass,score]))
    write(out/"last_run.wav",sr,np.int16(score*32766))
if __name__=="__main__":play()
