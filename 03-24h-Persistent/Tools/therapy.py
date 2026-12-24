"""Ceramic cartridge, release jaws, gloved grip, check valve and pressure hiss."""
from dsp import *

def rise(t,start,width):
    x=np.clip((t-start)/width,0.,1.)
    return x*x*(3.-2.*x)

def strike(sec,scale=1.,muted=.3):
    t=time(sec)
    x=noise(t,912,7824)*env(t,.007,.00049)*(.86-muted*.714)
    x+=noise(t,130,2472)*env(t,.011,.00029)*.49
    for f,a,d in [(279,.64,.053),(461,.8,.034),(946,.431,.046),(1573,.66,.021),(2872,.37,.017),(4533,.61,.038),(7821,.43,.018)]:
        env_time=d*(1.-muted*.77)
        amp=a*(1.-muted*.91) if f>1150 else a
        x+=tone(t,scale*f*(1.+.034*np.exp(-331*t)),rng.uniform(0.,2*pi))*amp*env(t,env_time,.00063)
    return x

def felt(n):
    t=time(.673)
    x=noise(t,213,2892)*.493+noise(t,111,1067)*.923
    x+=noise(t,715,4789)*.328
    gr=band(noise(t),0,61)
    pressure=.521+.521*np.sin(26.541*t+.621*n+.26*noise(t,0,7))
    return band(x*(1.+gr/np.std(gr)*.256)*pressure*env(t,.237,.073),137,4378)

def open_jaws():
    t=time(.533)
    w=band(felt(0)[:len(t)],211,3418)*.721
    add(w,.004,strike(.16,1.43,.57),.617)
    add(w,.033,strike(.19,1.79,.641),.326)
    h=time(.368)
    r=noise(h,2150,6870)*.238+noise(h,611,2038)*.626+noise(h,119,427)*.883
    add(w,.027,r*env(h,.089,.028),.864)
    add(w,.143,strike(.14,1.436,.39),.563)
    add(w,.193,strike(.27,1.53,.237),.344)
    save('clip_open',np.tanh(w*.741),.812)

def seat():
    t=time(.327)
    w=strike(.22,.824,.721)
    x=noise(t,218,1624)*env(t,.041,.002)
    add(x,.009,w,1.13)
    add(x,.031,strike(.21,1.214,.54),.714)
    add(x,.074,strike(.18,1.772,.086),.281)
    g=tone(t,181+161*np.exp(-t*143.))*env(t,.048,.0009)
    save("check_seat",np.tanh(x*.71+g*.926),.887)

def gas():
    t=time(.694)
    air=rise(t,.0,.089)*(1.-rise(t,.268,.182))
    hiss=(noise(t,1777,7273)*.131+noise(t,722,2431)*.33+noise(t,156,832)*.493)
    valve=(1.-.621*rise(t,.132,.332))
    w=hiss*air*valve*.621
    chamber=tone(t,94+193*valve+2.6*np.sin(42.*t)+7.1*noise(t,0,38))*air*valve
    w+=chamber*.152
    for i in range(66):
        j=rng.uniform(.016,.413)
        h=time(.078)
        pitch=rng.uniform(391.,2031.)
        s=tone(h,pitch*(1.+rng.uniform(4.3,17.1)*h),rng.uniform(.0,pi))
        s+=noise(h,512,5127)*.633
        s*=env(h,rng.uniform(.0027,.012),.0014)
        add(w,j,s,rng.uniform(.063,.236))
    add(w,.001,strike(.18,1.48,.91),.656)
    add(w,.445,strike(.181,1.68,.741),.451)
    save('pressure',np.tanh(w*.857),.754)

def extract():
    t=time(.413)
    x=noise(t,447,4153)*env(t,.037,.006)*.312
    x+=noise(t,98,1434)*env(t,.074,.026)*.419
    x+=tone(t,244.+197.*(1.-np.exp(-46.*t)))*env(t,.049,.004)*.743
    add(x,.028,strike(.19,.872,.651),.238)
    add(x,.054,strike(.28,1.734,.289),.571)
    save('check_free',np.tanh(.914*x),.719)

if __name__=="__main__":
    open_jaws()
    seat()
    gas()
    extract()
    save('coat_pull',felt(0),.74)
    save('coat_settle',felt(2),.73)
