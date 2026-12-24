"""Grain leather gliding against cotton. One gesture, three variable
durations of tension and a soft tap at the bronze cuff."""
from dsp import *

def rub(duration):
    t=time(duration)
    dry=noise(t,1721,7251)*.142+noise(t,711,2317)*.263
    body=noise(t,112,675)*.463+noise(t,293,857)*.233
    envelope=(.89+.137*noise(t,0,24.)+.103*noise(t,0,126.))
    return (dry+body)*envelope*np.sin(np.pi*t/duration)**1.435

def lift():
    t=time(2.357)
    y=.129*noise(t,132,716)*env(t,.371,.183)
    for i,d,gain in [(.0,.137,.41),(.041,.413,.832),(.238,.247,.313),(.621,.257,.183),(1.144,.234,.231),(1.648,.411,.633),(1.891,.227,.411)]:
        add(y,i,rub(d),gain)
    for i,db in [(.211,.13),(.228,.081),(1.847,.091)]:
        add(y,i,metal(.136,1.521,.896),db)
    return np.tanh(.861*y)
if __name__=="__main__":
    save('gloveshift',lift(),.938)
