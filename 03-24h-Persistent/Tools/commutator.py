"""Short components triggered by the contact and voltage of the cabinet."""
from dsp import *

u=rng.uniform

def linen(t,weight):
    waves=noise(t,382,2018)*.341+noise(t,2307,8113)*.286
    waves+=noise(t,148,477)*.257+noise(t,5273,12248)*.143
    return waves*(.716+.137*noise(t,0,74)+.056*noise(t,0,256))*env(t,weight*.063,weight*.036)

def reach():
    t=time(.317)
    v=linen(t,1.336)
    v+=noise(t,46,417)*.211*np.sin(np.pi*t/t[-1])**2
    add(v,.019,linen(t,.81),.553)
    add(v,.132,linen(t,.771),.647)
    for j in range(3):add(v,.119+.016*j,metal(.102,.846,.41),u(.031,.084))
    return v

def rod(x,f,life,at):
    # Transient bends down to the resting pitch of the member.
    m=tone(x,f*(1.+at*np.exp(-264*x)),u(.11,.86))
    return m*env(x,life,u(.00009,.00028))

def rattle(base=.84,loss=.62):
    x=time(.437)
    a=noise(x,372,6822)*env(x,.011,.00037)*.194
    a+=noise(x,118,1753)*env(x,.019,.00018)*.233
    for f,g,d in [(271,.32,.067),(344,.271,.11),(531,.249,.116),(823,.19,.093),
                  (1195,.214,.13),(1768,.178,.081),(2384,.164,.063),(3351,.136,.049),
                  (4667,.167,.037),(7518,.103,.015)]:
        a+=rod(x,base*f,d*loss*u(.88,1.13),u(.004,.035))*g
    return a

def pivot():
    t=time(.612)
    a=noise(t,51,271)*env(t,.034,.002)*.811+noise(t,278,1628)*env(t,.017)*.427
    a+=rod(t,121,.041,.86)*.419
    add(a,.003,rattle(.618,.289),.41)
    add(a,.026,linen(t,.653),.742)
    # Passing the pair of dents in the worn track, spring climbing the detent.
    add(a,.043,rattle(.936,.633),.699)
    add(a,.072,rattle(.709,.354),.33)
    for at in [.076,.107,.136,.161,.181,.196]:
        add(a,at,metal(.094,.316+at,.729),u(.044,.144))
    force=np.clip((t-.05)/.182,0,1)
    bend=tone(t,(114.+force**2*142.)*(1.+noise(t,0,109)*.141))
    drag=noise(t,229,1094)*.247+noise(t,1512,5097)*.092+.18*bend
    a+=drag*(.864+.291*noise(t,0,55))*np.sin(force*pi)**.814
    return np.tanh(a*1.092)


def arc(length,strength=.728):
    t=time(length)
    rate=100.*u(.952,1.043)
    flick=np.clip(tone(t,rate,.163)+.891+.229*noise(t,0,782),.0,1.3)**.77
    buzz=tone(t,rate*2.)*.579+tone(t,rate*4.)*.347+tone(t,rate*8.)*.216
    pop=noise(t,490,12353)*.612+noise(t,1623,4763)*.417
    wav=(.581*buzz+flick*pop)*strength*env(t,length*.391,.00021)
    for k in range(round(129*length)):
        at=u(.0,length*.77)
        x=time(.013)
        tick=noise(x,1643,14313)*env(x,u(.00041,.0017),.0000381)
        add(wav,at,tick,u(.374,1.71)*strength)
    return wav

def relay():
    t=time(1.378)
    # First the stop, then the much heavier contactor. The cabinet door
    # follows on its two points of play as the indicator bulbs come up.
    a=rattle(1.17,.791)
    x=t*0.
    add(x,.0,a,.74)
    add(x,.007,rattle(.518,.643),.498)
    thump=(.429*noise(t,81,515)*env(t,.029)+.651*noise(t,38,122)*env(t,.084,.004))
    thump+=.718*rod(t,83,.079,1.16)+.614*rod(t,147,.049,.581)
    thump+=.717*noise(t,84,1087)*env(t,.026)
    thump+=rushing(t)
    add(x,.021,thump,1.148)
    add(x,.022,rattle(.612,1.147),.799)
    add(x,.024,arc(.16),.628)
    for f,level,d in [(63,.274,.166),(128,.243,.133),(206,.214,.106),(371,.146,.094),(572,.106,.066)]:
        add(x,.019,rod(t,f,d,.137),level)
    add(x,.068,rattle(.456,.592),.343)
    add(x,.137,rattle(.579,.79),.196)
    add(x,.251,arc(.076),.141)
    add(x,.176,linen(t,1.461),.69)
    add(x,.104,band(x,95,1193),.149)
    return np.tanh(x*1.133)

def rushing(t):
    return .326*noise(t,37,358)*env(t,.176,.017)+.164*tone(t,100.)*env(t,.317,.016)

def ballast(index):
    t=time(.768)
    # The second strike of number three follows the visible failed start.
    f=u(.931,1.069)
    a=np.zeros_like(t)
    for delay,gain in [(0.,1.),(.119,.727)]+([(.249,.644)] if index==2 else []):
        add(a,delay,rattle(.773*f,.633),.487*gain)
        add(a,delay,arc(.069),.531*gain)
        add(a,delay,rod(t,158*f,.049,.87),.749*gain)
        add(a,delay,noise(t,85,431)*env(t,.029,.0008),.624*gain)
        add(a,delay+.019,rattle(1.263*f,.844),.213*gain)
    a+=(tone(t,100.)*.439+tone(t,200.)*.216+tone(t,602.)*.151)*env(t,.171,.03)
    a+=noise(t,341,1908)*.158*env(t,.214,.044)
    return np.tanh(a*1.411)

if __name__=="__main__":
    save('reachcoat',reach(),.934)
    save('pivotpin',pivot(),.921)
    save('contactor',relay(),.936)
    for i in range(5):save('igniter'+str(i),ballast(i),.89)
