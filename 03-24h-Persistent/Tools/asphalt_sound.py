"""Short upward water jets on a flooded section of street."""
from dsp import *

def spatter(mass):
    t=time(1.46)
    water=.216*noise(t,516,3629)*env(t,.093,.017)
    water+=noise(t,87,381)*env(t,.064,.002)
    water+=.841*noise(t,2714,13012)*env(t,.044,.002)
    water+=tone(t,158+325*np.exp(-56*t))*env(t,.037)*1.03
    for i in range(143):
        x=time(.086)
        at=rng.exponential(.092)
        pitch=rng.uniform(680,8731)
        ring=tone(x,pitch*(1.+x*3.061),rng.random())*env(x,rng.uniform(.004,.012))
        drop=ring+.44*noise(x,452,14719)*env(x,.003)
        add(water,at,drop,rng.uniform(.046,.357)*np.exp(-at*3.6))
    for j in range(3+mass):
        x=time(.15)
        puff=noise(x,1813,7824)*env(x,.022,.006)
        add(water,rng.uniform(.0,.188),puff,.168)
    echo(water,.88,.39)
    return np.tanh(.819*water)

if __name__=="__main__":
    save('jet0',spatter(1))
    save('jet1',spatter(5))
