"""Slide valve, rollers and shoes for the Lastochka's boarding stair."""
from landing_sound import *

def traverse():
    t=time(2.81)
    # Roller speed follows the sliding section. Chatter slows much more
    # quickly than the pitch of the small gear pump.
    s=np.clip(t/1.26,.0,1.)
    fall=np.clip((t-1.11)/1.324,.0,1.)
    speed=np.sin(pi*s)
    low=np.sin(pi*fall)
    motor=(.051*tone(t,44.611+17.756*speed)+.152*tone(t,122.11+54.773*speed))
    motor+=.076*tone(t,317.945+55.937*speed+.91*noise(t,0,17.1))
    motor+=noise(t,57,446)*.241+noise(t,1046,4821)*.063
    motor*=speed**.691*(.951+.121*noise(t,0,25.))
    weight=tone(t,111.421+.461*noise(t,0,33.))*.115+noise(t,41,301)*.231
    weight+=noise(t,441,1729)*.067+tone(t,214.211+5.73*noise(t,0,9.))*.074
    y=motor+weight*low**.67
    increments=np.cumsum(speed)/sr
    for i in np.flatnonzero(np.diff(np.floor(increments*54.3))):
        add(y,i/sr,metal(.161,u(.374,.774),.631),u(.167,.371))
    for k in range(8):
        add(y,1.145+k*.152,metal(.221,.806+u(-.071,.067),.583),u(.073,.151))
    add(y,.013,knock(.447,1.37,.68))
    add(y,.024,metal(.237,.836,.751),.381)
    add(y,1.156,knock(.611,.847,.469))
    add(y,1.194,metal(.28,.537,.479),.437)
    return cabin(y)

def rest():
    t=time(1.47)
    y=.53*tone(t,49.273+27.1*np.exp(-t*36.))*env(t,.131,.0041)
    add(y,.0,noise(t,47,621)*env(t,.052,.002),.694)
    add(y,.015,knock(.71,.81,.82))
    add(y,.034,knock(.721,.941,.547))
    for j in range(13):
        add(y,rng.exponential(.164),metal(.291,u(.431,1.3),.741),u(.092,.278))
    return cabin(y)

if __name__=="__main__":
    for key,sample in [('ladder',traverse()),('boardtouch',rest())]:
        save(key,sample,.931)
        print(key,round(len(sample)/sr,3),round(20*np.log10(np.std(sample)/np.max(np.abs(sample))),2))
