"""On the jetty. Modal timber, wet boot rubber and a wash of air bubbles."""
from dsp import *
from chimes import basin

u=rng.uniform
def skin(t,lo,hi):
    return band(noise(t,lo,hi),lo,hi,1)

def knock(length,pitch,strength):
    t=time(length)
    result=noise(t,74,427)*env(t,.021,.00053)
    result+=.28*noise(t,642,4850)*env(t,.017,.00037)
    for partial,amount,decay in [
        (72.15,.84,.126),(96.8,.489,.073),(132.9,.813,.086),(168.7,.654,.048),
        (192.,.431,.052),(271.3,.322,.036),(417.8,.491,.032),(653.,.28,.031),
        (773.28,.162,.024),(926.,.245,.029),(1217.,.214,.032),(1952.,.145,.021),
        (2314.,.089,.019),(2874.,.134,.016)]:
        f=partial*pitch*u(.974,1.052)
        if partial<89.:f=partial*u(.936,1.043)
        body=tone(t,f,u(-.31,.24))+.19*tone(t,f*u(.88,1.03),u(.0,pi))
        result+=amount*body*env(t,decay,1./(386+f*3.1))*u(.711,1.02)
    return strength*result
def on_plank(i):
    t=time(1.02)
    pitch=[.87,1.113,1.168,.986][i]
    w=knock(1.02,pitch,.624)
    add(w,u(.038,.084),knock(.411,pitch*u(1.17,1.57),u(.212,.349)))
    smear=noise(t,613,2586)*env(t,.05,.024)
    smear+=noise(t,120,532)*env(t,.06,.008)*1.26
    smear+=noise(t,3185,10864)*env(t,.076,.003)*.27
    w+=smear*.411
    # Nail heads ticking and a little suction as the heel comes up.
    for j in range(11):
        seg=time(.058)
        f=u(1132,5411)
        add(w,u(.016,.143),noise(seg,f*.723,f*1.41)*env(seg,u(.0014,.006)),u(.039,.273))
    if i in (0,3):add(w,.106,metal(.109,1.361,.877),.064)
    if i==2:
        x=time(.217)
        add(w,.059,tone(x,351.+x*313.+4*noise(x,0,48))*env(x,.044,.018),.199)
    echo(w,.4,.131)
    return np.tanh(.731*w)
def air(t,f):
    tau0=.017*(411./f)**.643
    curve=f*(1.+u(.021,.349)*(1.-np.exp(-t/tau0*.477)))
    return env(t,tau0,.000141)*(tone(t,curve)+.24*tone(t,curve*1.958))
def wave(duration):
    p=time(duration)
    envelope=env(p,u(.116,.38),u(.052,.126))
    y=noise(p,64,231)*envelope
    y+=noise(p,141,778)*envelope*.574
    y+=noise(p,573,2981)*envelope*.424
    y+=noise(p,3122,9514)*envelope*.233
    for _ in range(int(duration*181.)):
        f=np.exp(u(np.log(115.),np.log(7242.)))
        x=time(min(.174,.135*(433./f)**.648))
        pos=min(duration-.008,rng.gamma(1.2,.176))
        add(y,pos,air(x,f),u(.016,.913)/(1.+f/1754.))
    return y
def wash(secs):
    t=time(secs+1.)
    r=noise(t,72,644)*.163
    r+=noise(t,1041,7255)*.064
    for _ in range(round(2.91*secs)):
        pos=u(.0,secs+1.)
        add(r,pos,wave(u(.782,1.657)),u(.24,1.092))
    y=band(r,95,11118)
    return np.tanh(.706*y)
def creak(k):
    t=time(1.764)
    pitch=(144.4,177.1,214.7)[k]
    pulse=np.zeros_like(t)
    v=0.
    while v<1.114:
        vel=.319+.467*sinus(v*6.11+1.)
        add(pulse,v,knock(.2,u(1.059,1.396),u(.068,.212)))
        v+=u(.014,.083)*(1.+vel)
    freq=pitch*(.994+.107*sinus(6.7*t)+.014*noise(t,.1,18))
    y=tone(t,freq)*.63+.378*tone(t,1.889*freq)+.324*tone(t,3.718*freq)
    y+=.384*noise(t,200.,697.)
    pulse+=y*.348*(.366+.394*sinus(9.63*t)+.19*noise(t,.0,18.))
    return pulse*env(t,.363,.041)
def sinus(x):
    return np.sin(x)
if __name__=="__main__":
    for j in range(4):save("jetty"+str(j),on_plank(j),.922)
    for j in range(3):save("creak"+str(j),creak(j),.716)
    for j,secs in enumerate([13.913,15.791]):save("lapping"+str(j),wash(secs),.823,True)
