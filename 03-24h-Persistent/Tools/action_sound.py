"""Short event-driven reload sounds. Small pistol and large rifle use
different cavity resonances, pitches and spacing. No animation-length loops."""
from bandolier_sound import *

def cavity(t,density,long):
    scale=.703 if long else 1.091
    a=t*.0
    for f,d,amp in [(176.166,.046,.16),(251.,.038,.171),(442.187,.04,.135),(671.46,.014,.091),(1853.,.017,.087),(3131.,.026,.061)]:
        a+=amp*tone(t,f*scale*u(.982,1.017),u(.0,pi*2))*env(t,d,.00057)
    return density*a

def latch(long):
    f=.817 if long else 1.26
    t=time(.323)
    s=cavity(t,1.1,long)
    add(s,.0,metal(.161,f,.367),.85)
    add(s,.026 if long else .016,rivet(t,1.278*f),.62)
    add(s,.082 if long else .061,metal(.131,f*1.63,.37),.29)
    y=time(.191)
    speed=np.sin(pi*y/.191)
    drag=noise(y,362,1055)*.136+noise(y,1541,6334)*.156
    scrape=tone(y,667+458*speed+15.3*noise(y,0,66.1))
    add(s,.025,(drag+.086*scrape)*speed)
    return room(s)

def raise_mag(long):
    t=time(.413)
    f=.737 if long else 1.244
    s=cavity(t,.8,long)
    s+=noise(t,285,1121)*env(t,.087,.013)*.34
    s+=noise(t,1184,4371)*env(t,.052,.011)*.21
    for start,amplitude in [(.008,.37),(.045,.686),(.129,.33),(.157,.217),(.181,.166)]:
        add(s,start,rivet(t,f*u(.93,1.54)),amplitude)
    return room(s)

def rock(long):
    t=time(.413)
    f=.849 if long else 1.21
    s=cavity(t,1.45,long)
    s+=noise(t,91,483)*env(t,.022,.001)*.541
    s+=tone(t,131.+95.*np.exp(-t*136))*env(t,.026)*.429
    for start,amplitude in [(.0,.71),(.0031,.981),(.0117,.413),(.043 if long else .026,.83),(.061,.271),(.092,.166)]:
        add(s,start,metal(.217,f*u(.79,1.211),u(.33,.712)),amplitude)
    return room(s)

def snap(long):
    t=time(.366)
    f=.671 if long else 1.233
    s=cavity(t,.838,long)
    s+=noise(t,841,3772)*env(t,.011,.0005)*.61
    if long:
        add(s,.019,metal(.154,f,.424),.811)
        add(s,.023,cavity(t,.81,long))
    add(s,.0012,rivet(t,f*1.67),.837)
    add(s,.014 if long else .009,metal(.19,f*1.11,.66),.671)
    add(s,.047 if long else .026,rivet(t,f),.873)
    add(s,.056,metal(.16,f*1.27,.39),.311)
    return room(s)

def rack():
    t=time(.251)
    s=metal(.251,.571,.39)*.391
    q=time(.139)
    speed=np.sin(pi*q/.139)
    growl=noise(q,78,413)*.197+noise(q,831,4422)*.067
    add(s,.001,(growl+.126*tone(q,534.+821.7*speed+36*noise(q,0,32)))*speed)
    add(s,.064,rivet(t,.761),.52)
    add(s,.111,metal(.136,.621,.619),.661)
    return room(s)

if __name__=="__main__":
    save("pull_back",rack(),.91)
    for k,fun in [("unlock",latch),("fresh",raise_mag),("lock",rock),("snap",snap)]:
        for i in [0,2]:
            a=fun(i==2)
            name="mag_"+k+str(i)
            save(name,a,.917)
            print(name,round(np.std(a)/np.max(np.abs(a)),4))
