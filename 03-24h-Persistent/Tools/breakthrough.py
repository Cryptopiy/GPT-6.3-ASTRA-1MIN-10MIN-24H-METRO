"""An empty metal body, a ruptured windscreen and the shower of falling chips."""
from dsp import *

def frame(pitch=1.,length=.77):
    t=time(length)
    impact=tone(t,pitch*(57.+131*np.exp(-124.*t)))*env(t,.102,.0007)*1.23
    w=impact+noise(t,42,347)*env(t,.079,.002)*.763
    for f,a,d in [(81,.52,.153),(127,.431,.204),(228,.225,.127),(341,.417,.108),(766,.167,.16),(1327,.143,.098)]:
        w+=tone(t,pitch*(f*(1.+.041*np.exp(-182*t))))*env(t,d,rng.uniform(.0006,.0027))*a
    w+=noise(t,493,3487)*env(t,.037)*.353
    return w

def pane(timbre):
    t=time(.381)
    w=noise(t,824,7664)*env(t,.008,.00037)*.47
    w+=noise(t,143,721)*env(t,.059,.0021)*.612
    for f in [511.,1382.,2087.,3163.,4987.,7684.]:
        w+=tone(t,f*timbre*(1.-.031*np.exp(-t*173.)),rng.uniform(.0,2.*pi))*env(t,rng.uniform(.014,.093),.00041)*rng.uniform(.076,.29)
    return w

def cavity():
    t=time(1.47)
    w=np.zeros_like(t)
    add(w,.004,frame(.86),1.322)
    add(w,.16,frame(1.741),.253)
    rub=noise(t,166,4313)*.361+noise(t,361,986)*.62+noise(t,3361,8934)*.109
    rub*=.45+.16*np.sin(t*82.)+.07*noise(t,0.,26.)
    rub*=env(t,.33,.173)
    add(w,.112,rub,1.843)
    for i in range(24):
        delay=rng.uniform(.015,.913)
        add(w,delay,metal(.191,rng.uniform(.67,1.73)),np.exp(-delay*4.)*.288)
    for delay,f,v in [(.14,.751,.41),(.228,1.07,.19),(.376,.751,.253),(.591,1.341,.209),(.711,1.283,.11)]:
        add(w,delay,pane(f),v)
    echo(w,.663,.423)
    save('cavity',np.tanh(.53*w),.923)

def bursting():
    t=time(1.85)
    w=noise(t,106,3540)*env(t,.023,.0012)*.841
    w+=noise(t,233,988)*env(t,.159,.027)*.341
    add(w,.002,frame(.886),.916)
    add(w,.039,frame(1.739),.39)
    add(w,.015,pane(.717),.947)
    for i in range(151):
        a=rng.uniform(.0,1.)**1.736
        delay=.012+a*.915
        scale=rng.uniform(.731,1.946)
        add(w,delay,pane(scale),rng.uniform(.106,.351)*(.413+.587*np.exp(-a*3.86)))
    echo(w,1.185,.514)
    save("burstglass",np.tanh(.533*w),.973)

def chips():
    t=time(.914)
    w=np.zeros_like(t)
    for i in range(68):
        start=rng.uniform(.012,.563)**1.353
        h=time(.183)
        x=noise(h,2176,9754)*env(h,.008,.00064)*.42
        pitch=rng.uniform(824.,2472.)
        for k,a in [(1.,.485),(1.887,.214),(2.329,.288),(3.799,.38)]:
            x+=tone(h,pitch*k)*env(h,rng.uniform(.012,.047),.00039)*a
        add(w,start,x,rng.uniform(.126,.711)*np.exp(-start*4.7))
    echo(w,.32,.294)
    save('chinks',np.tanh(.82*w),.746)

if __name__=="__main__":
    cavity()
    bursting()
    chips()
