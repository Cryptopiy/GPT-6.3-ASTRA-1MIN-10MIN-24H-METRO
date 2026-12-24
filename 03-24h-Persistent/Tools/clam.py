"""Wet adductor and percussion of the three overlapping shell leaves."""
from dsp import *

def knuckle(t,scale):
    # The upper partials are very short. Leave the low resonance of the
    # air chamber singing between the individual taps.
    w=noise(t,387,3310)*env(t,.00771,.00043)*.49
    w+=noise(t,123,537)*env(t,.019,.00083)*.63
    for hz,vol,duration in [(127,.783,.108),(248,.768,.054),(407,.476,.071),(847,.556,.036),(991,.282,.043),(1821,.208,.019),(2586,.364,.014),(4867,.188,.009)]:
        w+=tone(t,scale*hz*(1.+.319*np.exp(-t*136.)),rng.uniform(0.,2*pi))*vol*env(t,duration,.00089)
    return w

def pull(release):
    # Valve margins slide and click. A faint wet tear and straining
    # tendon cross the clicks. Two leaves lead the third.
    t=time(.573 if release else .487)
    w=np.zeros_like(t)
    h=time(.32)
    peak=.121 if release else .075
    e=(t/peak)**1.833*np.exp(-t/peak*2.)
    w+=noise(t,271,1874)*e*(1.927 if release else 1.174)
    w+=noise(t,83,242)*e*3.1
    w+=tone(t,113.+(.6 if release else 1.)*np.exp(-t*22.)*228.+np.cos(21.*t)*16.+noise(t,0,131)*9.)*e*1.6
    for i in range(41):
        j=rng.uniform(.0,.211 if release else .155)
        pressure=abs(e[round(j*sr)])
        pitch=rng.uniform(416,2636)
        g=noise(h,1447,7614)*.281+tone(h,pitch*(1.+rng.uniform(-.45,1.3)*(1.-np.exp(-h*68.))))*.763
        g*=env(h,rng.uniform(.0037,.0117),.0008)*1.46
        add(w,j,g,rng.uniform(.821,2.24)*pressure)
    contacts=[(.011,.921,.847),(.046,1.229,.617),(.102,1.479,.381),(.219,1.327,.488)] if release else [(.0,.94,.638),(.047,.789,.782),(.071,.873,1.),(.104,1.438,.443)]
    for sec,rate,amp in contacts:
        b=knuckle(h,rate)
        add(w,sec,b+band(b,863,8417)*.437,amp)
    add(w,.027,band(w,96,946),.177)
    return np.tanh(.553*w)

if __name__=="__main__":
    save('clam_shut',pull(False),.894)
    save('clam_release',pull(True),.798)
