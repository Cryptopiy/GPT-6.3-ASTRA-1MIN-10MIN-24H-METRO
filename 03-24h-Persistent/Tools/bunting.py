"""Twisting soaked canvas, brass luff rings on a metal pole, torn flax."""
from dsp import *

def taut(delay,tension):
    t=time(.38)
    bass=noise(t,67,276)*.921+noise(t,219,563)*.463
    bass+=noise(t,612,1263)*.233
    thump=tone(t,76+179*np.exp(-124*t))*env(t,.039,.00163)
    return (bass*env(t,delay,.00412)+thump*1.14)*tension

def eyelet(n):
    t=time(.29)
    f=rng.uniform(.947,1.017)
    x=noise(t,2511,9373)*env(t,.003)*.531
    x+=noise(t,923,2802)*env(t,.017)*.294
    for a,b,w in [(767,.043,.374),(1742,.022,.261),(2162,.048,.182),(3865,.071,.382),(5917,.024,.193),(7061,.023,.163)]:
        x+=tone(t,a*f,rng.uniform(0.,2*pi))*env(t,b*(1.-n*.56))*w
    return x

def buffet(index):
    t=time(.74)
    x=noise(t,235,1211)*.84+noise(t,88,599)*1.12+noise(t,1465,5211)*.29
    x*=env(t,.161,.032)*(.68+.27*np.sin(t*82.-index*1.7)+.106*noise(t,0,43))
    peak=[.139,.083,.061][index]
    add(x,peak,taut(.047,.782))
    add(x,peak+.108,taut(.069,.36))
    for j in range(5):
        add(x,peak+rng.uniform(.0,.115),eyelet(rng.random()),rng.uniform(.24,.633))
    echo(x,.34,.134)
    save('canvas'+str(index),np.tanh(.688*x),.78)

def split():
    t=time(.326)
    x=tone(t,304+891*np.exp(-293*t))*env(t,.014,.00016)*.482
    x+=noise(t,241,5361)*env(t,.016)*.617
    x+=noise(t,133,461)*env(t,.063,.00121)*.533
    for j in range(18):
        h=time(.112)
        bite=noise(h,1852,7684)+tone(h,rng.uniform(716,2523)*(1.-1.19*h))
        add(x,rng.uniform(.0003,.059),bite*env(h,.0037,.00118),rng.uniform(.086,.311))
    add(x,.108,eyelet(.332),.269)
    save("ripstop",np.tanh(x),.89)

if __name__=="__main__":
    for i in range(3):buffet(i)
    split()
