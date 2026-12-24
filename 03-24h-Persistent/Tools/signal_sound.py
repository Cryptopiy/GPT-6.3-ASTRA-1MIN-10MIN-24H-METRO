"""Launch signal. Hammer, reports and a small pyrotechnic star above the water."""
from dsp import *
from chimes import basin
from ferry_sound import air

u=rng.uniform
def hit(t,f,ata,dt0):
    return tone(t,f*u(.996,1.008),u(-.12,.24))*env(t,dt0,ata)

def pawl():
    # One cycle from the first touch of leather to the bottom stop.
    t=time(1.69)
    w=noise(t,312.,1881.)*env(t,.061,.014)*.19
    w+=noise(t,1786.,9602.)*env(t,.021,.006)*.091
    x=time(.311)
    scrape=noise(x,320.,3146.)*.4+noise(x,133.,692.)*.312
    f=376.2+313.*np.sin(x*17.)+noise(x,0.,64.)*19.
    scrape+=(tone(x,f)+.32*tone(x,f*3.)+.473*tone(x,f*2.013))*.345
    add(w,.054,scrape*env(x,.066,.081))
    for j in range(5):add(w,.078+.0291*j,metal(.073,1.19-.069*j,.76),u(.031,.158))
    x=time(.887)
    thunk=noise(x,116,1327)*env(x,.013)*1.17
    thunk+=.787*noise(x,2035,6753)*env(x,.004)
    for f,level,d in [(77,.61,.087),(127,.43,.105),(348,.51,.092),(567,.42,.049),
            (921,.377,.073),(1396,.433,.064),(2109,.361,.057),(3543,.207,.048)]:
        thunk+=hit(x,f,.0003,d)*level
    add(w,.262,thunk)
    add(w,.286,metal(.21,.614,.713),.284)
    for j in range(8):
        add(w,.318+j*.052,metal(.138,1.352*u(.82,1.29),.697),.111/(j+.8))
    return basin(np.tanh(.882*w))

def rocket():
    t=time(3.632)
    # Low pressure wave followed by the shorter steel resonance.
    w=tone(t,57.+199.*np.exp(-65.*t))*env(t,.119,.00018)*1.37
    w+=noise(t,55,461)*env(t,.111,.001)
    w+=noise(t,712,8237)*env(t,.025)*.741
    w+=tone(t,93.+134.*np.exp(-17.*t))*env(t,.161,.008)*.467
    w+=noise(t,212.,2411.)*env(t,.045,.009)*.757
    for f,level,r in [(209.,.526,.131),(396.,.491,.073),(626.,.231,.149),(897.,.13,.052),(1334.,.218,.104)]:
        w+=hit(t,f,.00053,r)*level
    # Propellant, loose scale vibrating on the lip, and receding whistle.
    x=time(2.36)
    p=.3*noise(x,612,6738)+.4*noise(x,214,1786)+.28*noise(x,3127,13219)
    flutter=np.clip(.76+noise(x,.0,94)*.173,.13,1.241)
    p*=flutter
    k=1.-np.exp(-t*5.2)
    f=1143.+681.*k-464.*t+144.*np.sin(2.64*t)+11.*noise(t,0.,42.)
    f=np.maximum(354,f)
    tone1=.233*tone(t,f)+.079*tone(t,1.936*f)+.047*tone(t,.512*f)
    w+=tone1*env(t,.477,.132)
    add(w,.013,p*env(x,.461,.062),1.161)
    add(w,.18,noise(x,230.,6119.)*env(x,.235,.047),.129)
    for j in range(8):add(w,.057+j*.066,metal(.103,.78,.524),u(.034,.224)/(1+j*.74))
    z=np.tanh(.896*w)
    for dist,gain in [(69.,.187),(122.,.112),(184.,.115),(235.,.052)]:
        add(z,dist/343.,band(w,96.,1996.),gain)
    return basin(z)
    
def split():
    t=time(2.952)
    w=noise(t,247,917)*env(t,.058,.003)*.847
    w+=noise(t,75,371)*env(t,.129,.001)
    w+=noise(t,512,4567)*env(t,.023,.001)*.66
    w+=tone(t,92.+257.*np.exp(-52*t))*env(t,.146,.002)
    for i in range(78):
        x=time(.15)
        tap=noise(x,412,3843)*env(x,u(.001,.028))
        delay=min(1.,rng.gamma(1.23,.159))
        add(w,delay,tap,u(.15,.537)*np.exp(-delay*2.47))
    return basin(np.tanh(w))

def burning():
    t=time(8.191)
    w=noise(t,127,749)*.285+.347*noise(t,765,1737)+.616*noise(t,2384.,10236.)
    w*=np.clip(.687+noise(t,0.,7.14)*.228+noise(t,47.,213.)*.156,.11,1.29)
    for i in range(1662):
        x=time(.034)
        f=u(411.,6381.)
        add(w,u(.0,8.04),noise(x,f*.63,f*1.927)*env(x,u(.00046,.0073),.000173),u(.09,1.761))
    return np.tanh(.9*w)*np.clip(t/.14,.0,1.)*np.clip((8.094-t)/.261,0.,1.)
def brine():
    t=time(2.67)
    w=noise(t,2784.,11794.)*env(t,.134,.034)
    w+=noise(t,123.,1376.)*env(t,.216,.011)
    for i in range(142):
        add(w,rng.gamma(1.33,.124),air(time(.12),u(176.,4211.)),u(.12,.617))
    return basin(np.tanh(w))
if __name__=="__main__":
    save("pawl",pawl(),.961)
    save("launch",rocket(),.929)
    save("starsplit",split(),.942)
    save("phosphor",burning(),.844)
    save("brine",brine(),.863)
