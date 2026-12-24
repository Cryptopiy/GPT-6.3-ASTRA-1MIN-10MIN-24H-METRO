"""An empty spinning case landing on stone vs breaking a shallow surface.
The second and subsequent ticks are triggered by the actual bounce, so the
file contains a single impact and a short resonant aftertone only.
"""
from dsp import *
u=rng.uniform

def ring(k,offset):
    t=time(.38)
    mass=[1.239,.687,.991][k]*offset
    loudness=.31 if k==1 else 1.
    w=noise(t,1711,10127)*env(t,.0037,.000113)*.473
    w+=noise(t,642,3127)*env(t,.0057,.00013)*.391
    if k==1:
        w+=noise(t,301,891)*env(t,.017,.000216)*.433
        w+=noise(t,1156,2818)*env(t,.014,.0021)*.192
    for f,level,d in [(901,.084,.013),(1536,.163,.025),(2463,.211,.041),(3398,.21,.062),(3611,.142,.028),(5116,.106,.019),(7811,.037,.012)]:
        freq=f*mass
        q=tone(t,freq,u(.0,pi))+.34*tone(t,freq*1.013,u(.0,pi))
        w+=loudness*level*q*env(t,d,.000154)
    add(w,.00871,band(w,411,7331)*env(t,.076),.16)
    echo(w,.24,.21)
    return np.tanh(.871*w)

def water(k):
    t=time(.42)
    w=noise(t,216,857)*env(t,.021,.0007)*.34
    w+=noise(t,837,4836)*env(t,.017,.0018)*.21
    w+=tone(t,387.+327.*np.exp(-27.*t))*env(t,.023,.0021)*.396
    for j in range(10):
        rate=u(714,3417.)
        q=tone(t,rate*(.81+.94*np.exp(-124*t)))
        add(w,u(.009,.083),q*env(t,.008,.001),u(.069,.217))
    add(w,.002,ring(k,1.129),.096)
    echo(w,.169,.131)
    return w

if __name__=="__main__":
    for i in range(3):
        save('case_fall'+str(i),ring(i,1.),.894)
        save('case_pool'+str(i),water(i),.893)
