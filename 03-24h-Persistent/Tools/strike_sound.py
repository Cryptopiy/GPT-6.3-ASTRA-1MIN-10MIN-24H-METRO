"""Impacts on concrete, sheet steel, and split timber. Dry transient,
surface vibration and a separate train of dislodged particles at short range.
"""
from dsp import *
u=rng.uniform

def contact(k):
    t=time(.824)
    w=noise(t,2234,12616)*env(t,.005,.000081)*.317
    w+=noise(t,247,1461)*env(t,.018,.00013)*.422
    w+=tone(t,177+427*np.exp(-184*t))*env(t,.017)*.368
    if k=='pock':
        w+=noise(t,122,589)*env(t,.046,.00197)*.318
        w+=noise(t,3661,7431)*env(t,.067,.0067)*.127
        for i in range(43):
            freq=u(1581,7821)
            part=noise(t,freq*.69,freq*1.14)*env(t,u(.0012,.0071))
            ti=u(.01,.523)
            add(w,ti,part,.274*np.exp(-4.3*ti))
    if k=='splinter':
        w+=noise(t,397,1241)*env(t,.036,.000041)*.17
        for f,d in [(218,.036),(371,.037),(714,.019),(1171,.012)]:
            w+=tone(t,f)*env(t,d)*.259
        for i in range(17):
            f=u(679,3201)
            ti=.012+.221*u(0.,1.)**1.7
            part=tone(t,f+f*.115*np.exp(-167*t))*env(t,u(.002,.012))
            part+=noise(t,.52*f,f*2.7)*env(t,.0041)
            add(w,ti,part,.372*np.exp(-13.1*ti))
    if k=='ding':
        for f,v,d in [(193,.213,.043),(586,.285,.063),(791,.241,.077),(1531,.183,.072),(2376,.173,.123),(4828,.166,.081),(6871,.112,.053)]:
            w+=(tone(t,f)+tone(t,f*1.017)*.42)*env(t,d)*v
        # The glancing component drifts quickly down in pitch.
        f=756.+987.*np.exp(-5.41*t)+29.*np.sin(t*297.)
        slide=tone(t,f)+.415*tone(t,f*1.511)
        w+=slide*.338*env(t,.095,.023)
    w=np.tanh(w*1.34)
    echo(w,.691,.387)
    return w

if __name__=="__main__":
    for key in ['pock','ding','splinter']:
        save(key,contact(key))
