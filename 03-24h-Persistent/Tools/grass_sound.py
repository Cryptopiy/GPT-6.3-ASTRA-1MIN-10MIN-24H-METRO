"""Short separate footsteps, brushing a shin through weeds and wind in grasses."""
from dsp import *

def rustle(at,returning=False):
    # A quiet bed of friction with isolated bursts as dry stems unfold or snap.
    w=np.zeros_like(at)
    for count,pitch,strength in [(69,4900,.623),(32,1189,.916),(26,9119,.48)]:
        f=1.
        for j in range(count):
            x=time(rng.uniform(.018,.075))
            at_time=abs(rng.normal(.085+.134*returning,.062+.039*returning))
            edge=pitch*rng.uniform(.71,1.34)
            shape=noise(x,edge*.637,edge*1.41)
            b=env(x,rng.uniform(.0018,.0122),rng.uniform(.0001,.0042))
            add(w,at_time,shape*b,strength*rng.uniform(.13,.96))
    return band(w,247,14321,1)
def foot(k):
    t=time(.72)
    impact=env(t,.049,.004)*noise(t,42,162)
    out=impact*.862+noise(t,173,381)*env(t,.024,.002)*.476
    out+=.52*noise(t,530,2145)*env(t,.076,.013)
    out+=.41*rustle(t)
    out+=.136*rustle(t,True)
    if k in [1,3]:
        x=time(.07)
        stick=metal(.07,1.14,.741)*env(x,.008,.00019)
        add(out,.086+.038*(k-1),stick,.39)
    echo(out,.36,.15)
    return np.tanh(out*.831)
if __name__=="__main__":
    for j in range(4):save('straw'+str(j),foot(j))
    for j in range(2):
        t=time(.886)
        save('brush'+str(j),.578*rustle(t)+rustle(t,True))
