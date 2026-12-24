"""Short coat and sling rushes, weapon furniture recoil and glancing knocks."""
from dsp import sr,band,save,rng,time,tone,add,env,metal,noise,pi
import numpy as np

def ease(a):
    t=np.clip(a,0.,1.)
    return t*t*(3.-2.*t)

def fit(x):
    return x/max(.001,np.max(abs(x)))

def ring(k,t,hard,clash):
    x=np.zeros_like(t)
    pitch=[1.43,.843,1.][k]
    for i,f in enumerate([178.,343.,527.,714.,1356.,1962.,2740.,3683.,4310.,6117.]):
        freq=f*pitch*rng.uniform(.955,1.033)
        w=1.09/(i*.421+1.)
        w*=rng.uniform(.61,1.23)
        length=(.011+.012*hard)*rng.uniform(.63,1.19)
        if i in [3,6,9] and clash:
            length+=.063 if i==6 else .035
            w*=1.24
        x+=w*tone(t,freq,rng.uniform(0,pi))*env(t,length)
    return fit(x)
def rush(index):
    k=index//2
    t=time(.579)
    rate=[1.168,.916,1.011][k]
    v=t*rate
    p=pi*(1.+rng.random())
    x=np.zeros_like(t)
    # First pull cloth taut then force air out of the sleeves.
    rub=(1.-np.exp(-v*74.))*np.exp(-v*19.42)
    brush=(noise(t,281.,1441.)+.48*noise(t,984.,3710.))
    x+=.091*brush*rub
    for start,length,low,mid,high,strength in [
      (.015,.056,88.,351.,1838.,.504),(.084,.061,72.,291.,542.,.9),
      (.114,.077,131.,367.,1917.,.53),(.172,.114,111.,289.,749.,.364)]:
        u=(v-start*rng.uniform(.94,1.084))/length
        g=np.exp(-u*u*1.28)*ease(v/.051)
        flow=.58*noise(t,low,mid)+.209*noise(t,mid,high)
        x+=flow*g*strength
    phase=.71+.242*np.sin(88.*v-13.*v*v+p)
    x*=phase
    x+=.173*tone(t,147.-47.*np.tanh((v-.096)*21.))*ease(v/.04)*np.exp(-((v-.091)/.078)**2)
    for lag,gain in [(.008,.127),(.031,.091),(.208,.175),(.242,.079),(.313,.046)]:
        sample=time(.214)
        r=ring(k,sample,.531,False)
        if k==1:r+=.164*tone(sample,156.)*env(sample,.033)
        add(x,(lag+rng.uniform(.0,.011))/rate,r,gain*(.74+.183*k))
    save("thrust%d"%index,band(x,39.,6360.),.82)
def knock(i):
    k=i%3
    kind=i//3  # soft, pearled ridge, hard surface
    t=time(.783)
    scale=[1.11,.937,1.][k]
    hard=[.17,.71,.99][kind]
    x=ring(k,t,hard,True)*(.283+hard*.789)
    x+=.374*noise(t,1193.,6692.)*env(t,.0053)
    x+=noise(t,531.,2916.)*env(t,.0117)*(.297+hard*.14)
    x+=.612*noise(t,86.,353.)*env(t,.033)
    x+=.347*noise(t,273.,853.)*env(t,.023)
    x+=.951*tone(t,scale*(57.+157.*np.exp(-t*48.)))*env(t,.0534,.00164)
    x+=.371*tone(t,scale*(229.+59.*np.exp(-t*73.)))*env(t,.0194,.00019)
    for lag,gain in [(.008,.467),(.017,.316),(.033,.137),(.138,.081),(.161,.082)]:
        u=time(.27)
        burst=.673*ring(k,u,hard,False)+.271*noise(u,167.,3846.)*env(u,.037)
        add(x,lag*rng.uniform(.78,1.218),burst,gain)
    if kind==0:
        u=time(.171)
        for _ in range(10):
            lag=rng.exponential(.021)
            hz=rng.uniform(430.,3860.)
            add(x,lag,tone(u,hz*(1.+rng.uniform(-.375,.429)*ease(u/.021)))*env(u,.0071,.002),.097*np.exp(-lag*15.1))
        x+=noise(t,263.,988.)*.091*env(t,.097,.003)
    else:
        for j in range(4+kind*3):
            add(x,.031+rng.exponential(.102),metal(.17,1.27-.13*k,.43),rng.uniform(.013,.032))
    x=band(x,39.,8611.)
    x=np.tanh(.94*x)
    save("check%d"%i,x,.854)

if __name__=="__main__":
    for j in range(6):rush(j)
    for j in range(9):knock(j)
