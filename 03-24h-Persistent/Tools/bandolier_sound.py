"""Burun. Short original foley synchronised to the fingers and undergate.
A rising sleeve, thumb on crimped paper, the latch engaging the bronze cap.
Three variations keep a long refill from having a metronome quality.
"""
from dsp import *
u=rng.uniform

def room(a):
    s=a.copy()
    for delay,vol in [(.0089,.12),(.0193,.132),(.035,.071),(.064,.056)]:
        add(s,delay,band(a,241,3581),vol)
    echo(s,.32,.161)
    return band(np.tanh(.69*s),72,10964)

def sleeve():
    t=time(.416)
    belt=noise(t,117,356)*.31+noise(t,516,1347)*.192+noise(t,1417,1958)*.082
    s=belt*(.71+.1*noise(t,0,31)+.17*noise(t,0,117))*env(t,.071,.036)
    for j in range(19):
        at=u(.037,.193)
        q=time(.09)
        a=noise(q,842,u(3427,6248))*env(q,.008,.001)
        add(s,at,a,u(.017,.041))
    add(s,.114,metal(.137,.689,.215),.064)
    return room(s)

def rivet(q,shift):
    y=noise(q,3741,9317)*env(q,.0041,.00011)*.227
    y+=noise(q,371,1007)*env(q,.011)*.366
    for amp,f,d in [(.23,311.09,.03),(.18,750.8,.028),(.26,1391.46,.015),(.17,3615.13,.027),(.034,6127.7,.062)]:
        y+=tone(q,shift*f,u(0,2*pi))*amp*env(q,d)
    return y

def paper():
    t=time(.294)
    s=noise(t,323,921)*env(t,.062,.015)*.123
    s+=noise(t,2281,4781)*env(t,.046,.023)*.13
    q=time(.174)
    for j in range(31):
        a=u(.004,.098)
        add(s,a,noise(q,u(451,2661),u(3681,6417))*env(q,u(.001,.009)),u(.013,.072))
    add(s,u(.01,.031),rivet(q,u(1.09,1.34)),.537)
    add(s,u(.062,.081),rivet(q,u(1.1,1.421)),.301)
    return room(s)

def seat():
    t=time(.315)
    q=time(.215)
    s=noise(t,101,439)*env(t,.031,.0027)*.293
    s+=tone(t,183.+107.*np.exp(-t*121))*env(t,.024,.002)*.412
    add(s,.0012,rivet(q,u(.961,1.04)),1.09)
    add(s,u(.026,.037),metal(.161,u(1.36,1.42),.591),.537)
    add(s,u(.046,.063),rivet(q,u(.72,.93)),.363)
    add(s,u(.094,.106),rivet(q,1.183),.089)
    return room(s)

if __name__=="__main__":
    save("sleeve_rise",sleeve(),.861)
    for stem,draw in [("shell_lift",paper),("shell_seat",seat)]:
        for i in range(3):
            s=draw()
            key=stem+str(i)
            save(key,s,.879)
            print(key,round(20*np.log10(np.std(s)/np.max(np.abs(s))),2))
