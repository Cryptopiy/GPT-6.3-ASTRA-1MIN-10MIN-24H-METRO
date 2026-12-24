"""Audio for the old train. Layers of dry pulp, buckles, glass granules and a flexing roof."""
from dsp import *
def pulp():
    t=time(.783)
    w=np.zeros_like(t)
    for start,length,level in [(.0,.13,.61),(.086,.202,1.),(.224,.093,.35)]:
        q=time(length)
        n=noise(q,980,8100)
        m=noise(q,40,120)
        f=noise(q,304,955)
        rubbing=(n*(.83+.73*m)+f*1.04+noise(q,1010,2160)*.79)*np.sin(q*pi/length)**1.43
        add(w,start,rubbing,.27*level)
        for _ in range(19):
            u=time(.071)
            v=(noise(u,1800,10250)+.53*tone(u,rng.uniform(1404,4150))+.5*noise(u,766,2621))*env(u,rng.uniform(.0016,.009))
            add(w,start+rng.uniform(.003,length-.003),v,level*rng.uniform(.19,.869))
    add(w,.261,metal(.23,1.42,.51),.21)
    echo(w,.24,.14)
    save('paper',np.tanh(w*.73))

def glass():
    t=time(2.07)
    q=time(.14)
    w=(noise(t,101,1100)+tone(t,150+800*np.exp(-t*82)))*env(t,.029)
    w+=noise(t,1550,11800)*env(t,.138,.006)*.65
    for i in range(168):
        f=rng.uniform(880,5300)
        start=.012+rng.exponential(.205)
        strike=sum(tone(q,a*f,rng.random())*g for a,g in [(1,1.),(1.913,.76),(2.42,.35)])
        strike=strike*env(q,rng.uniform(.015,.047))+.6*noise(q,2100,14100)*env(q,.008)
        for j in range(3):
            add(w,start+.063*j,strike,.29*rng.uniform(.49,.94)*.46**j*np.exp(-.59*start))
    echo(w,1.01,.473)
    save('crystal',np.tanh(w*1.17))

def ceiling():
    t=time(3.256)
    w=noise(t,30,96)*env(t,1.114,.033)*.146
    for j in range(3):
        q=time(1.66)
        pitch=[.79,.93,.84][j]
        waves=sum(tone(q,f*pitch,rng.random())*g*env(q,d) for f,g,d in [(79,.91,.192),(161,.637,.348),(184,.427,.291),(239,.48,.223),(571,.187,.31),(1473,.091,.156)])
        hit=waves+(noise(q,286,1870)+noise(q,41,178))*env(q,.036)
        add(w,[.064,.464,1.14][j],hit,[1.,.51,.343][j])
    for j in range(18):
        add(w,.033+rng.exponential(.65),metal(.29,rng.uniform(.789,1.61),.38),rng.uniform(.027,.178))
    w+=sum(tone(t,(1.+.021*tone(t,9.45))*f+8*tone(t,1.019),rng.random()) for f in [229,439,681,875])*.043*env(t,.83,.111)
    echo(w,1.18,.59)
    save('roof',np.tanh(w*1.21))

def foot():
    for j in range(4):
        t=time(.854)
        w=noise(t,39,174)*env(t,.036)*.91
        w+=sum(tone(t,f*rng.uniform(.961,1.036))*env(t,d)*g for f,d,g in [(96,.124,.43),(134,.093,.39),(361,.095,.154),(628,.054,.127)])
        w+=noise(t,710,2900)*env(t,.028)*.52
        add(w,rng.uniform(.061,.105),noise(t,240,1260)*env(t,.051,.003),.45)
        add(w,rng.uniform(.006,.069),metal(.21,.813,.32),.198)
        for i in range(11):
            a=time(.088)
            add(w,rng.uniform(.042,.153),noise(a,2475,10753)*env(a,.006),rng.uniform(.022,.079))
        echo(w,.47,.304)
        save('coach'+str(j),np.tanh(w*.94))
if __name__=="__main__":
    pulp()
    glass()
    ceiling()
    foot()
