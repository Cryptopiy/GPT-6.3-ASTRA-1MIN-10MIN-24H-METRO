"""Hand-cranked feed, torn ticket, rail straps and a spring bell."""
from dsp import *

def crank():
    t=time(1.671)
    w=band(noise(t,234,3194),72,3141)*.063*env(t,.31,.076)
    add(w,0,metal(.076,.586),.728)
    for i in range(10):
        start=.086+.287*(i/10.)**.673
        add(w,start,metal(.117,1.235+.097*np.sin(i*2.7),.733),.45)
        add(w,start+.007,metal(.063,.673,.34),.338)
    add(w,.386,metal(.267,.418,.531),1.322)
    for i in range(6):
        add(w,.487+.163*(i/5.)**.811,metal(.076,.978,.426),.192)
    add(w,.673,metal(.22,.62,.571),.661)
    rubbing=noise(t,1964,9641)*env(t,.211,.119)*(.31+.237*tone(t,127.))
    add(w,.113,rubbing,.818)
    x=time(1.2)
    chime=np.zeros_like(x)
    for f,amp,decay in [(1216.7,.28,.144),(1219.36,.231,.151),(2301,.167,.081),(2770,.143,.171),(5515,.13,.027)]:
        chime+=tone(x,f)*amp*env(x,decay)
    add(w,.39,chime)
    echo(w,.64,.41)
    save('winder',np.tanh(w))

def rip():
    t=time(.714)
    w=noise(t,1447,8660)*env(t,.133,.024)*(.192+.135*noise(t,219,264))
    for j in range(23):
        x=time(.048)
        at=.011+j*.006
        w1=noise(x,2874,13731)*env(x,.0037)
        w1+=noise(x,364,3176)*env(x,.008)*.584
        add(w,at,w1,.517+rng.random()*.616)
    add(w,.154,metal(.086,.861),.277)
    echo(w,.461,.361)
    save('tear',np.tanh(.618*w))

def swish():
    t=time(1.731)
    w=.331*noise(t,253,1964)*env(t,.167,.071)
    for j in range(3):
        at=.029+.06*j
        add(w,at,metal(.055,1.924+rng.random()*.384,.247),.73)
        add(w,at+.283,metal(.125,1.437,.211),.266)
    w+=tone(t,567.+tone(t,5)*115.+noise(t,34,132)*57.)*env(t,.139,.028)*.173
    w+=.136*noise(t,1129,4492)*env(t,.128,.019)
    echo(w,.641,.441)
    save('strap',np.tanh(w))

if __name__=="__main__":
    crank()
    rip()
    swish()
