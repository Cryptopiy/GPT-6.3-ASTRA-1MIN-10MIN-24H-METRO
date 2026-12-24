"""Impulses from two different palm sizes, loose deck fasteners and the
water squeezed out at contact. Mono, for spatialization at each foot."""
from dsp import *
u=rng.uniform

def room(a,life,wet):
    # Gently displace the reflections with respect to the dry transient.
    t=time(life)
    tail=noise(t,96,2721)*env(t,life*.151,.017)
    tail+=.54*noise(t,42,482)*env(t,life*.236,.018)
    tail/=np.linalg.norm(tail)+1e-8
    add(a,u(.017,.036),signal.fftconvolve(tail,a),wet)
    return a

def compress(a):
    return band(np.tanh(a*1.14),36,14033)

def pad(big):
    # Oscillating floor loaded by the leading edge and the wrist.
    t=time(.953 if big else .659)
    scale=u(.907,1.103) if big else u(1.539,1.894)
    attack=u(.0003,.00084)
    body=(noise(t,83*scale,301*scale)*.537+noise(t,247*scale,818*scale)*.316)*env(t,.036/scale,attack)
    for f,level,d,p in [(58,.69,.095,.013),(104,.421,.058,.007),(173,.291,.034,.023),(412,.101,.017,.0078)]:
        freq=scale*f*(1.+u(.391,2.4)*np.exp(-t/p))*(1.+.093*noise(t,0,15))
        body+=tone(t,freq)*level*env(t,d/scale,.0016)
    body+=noise(t,48*scale,127*scale)*env(t,.083/scale,.0031)*.612
    heel=noise(t,57*scale,514*scale)*env(t,.033/scale,.0028)*.397
    add(body,u(.021,.055)/scale,heel)
    body*=.776 if big else .388
    # Short sliding pads. The upper end opens and closes as the weight
    # migrates from the nails to the heel of the hand.
    scrape=noise(t,361,1971)*.177+noise(t,1786,6061)*.369
    beat=env(t,.072,.016)*(.856+.344*noise(t,0,86))
    body+=scrape*beat*(.781 if big else 1.091)
    # Individual nails, grit dislodging from the asphalt.
    for j in range(3 if big else 4):
        t1=time(.19)
        f=u(617,1477)*scale
        tick=(noise(t1,780,5331)*.791+tone(t1,f)+tone(t1,f*1.529)*.36)*env(t1,u(.002,.0061),.000083)
        tick+=noise(t1,121,758)*env(t1,.012,.0009)
        add(body,u(.002,.047),tick,u(.071,.159) if big else u(.089,.243))
    particles=rng.integers(43,79)
    for j in range(particles):
        start=u(.0,.434)**1.384
        f=u(1797,5823)
        x=time(.036)
        flake=noise(x,f*.56,f*1.71)*env(x,u(.00061,.0032),.000092)
        flake+=tone(x,f)*env(x,.0036)*.37
        add(body,start,flake,u(.061,.227)*np.exp(-7.3*start))
    body+=noise(t,1562,8820)*env(t,.053,.013)*(.097 if big else .104)
    return room(compress(body),.447 if big else .31,.194)

def lattice():
    # A resonating section of grating, followed by two loose, short members.
    t=time(1.113)
    w=noise(t,792,8150)*env(t,.006,.000047)*.338
    w+=noise(t,382,3173)*env(t,.023,.00103)*.275
    f0=u(.901,1.109)
    for f,g,d in [(112,.44,.177),(209,.443,.098),(278,.214,.137),(377,.276,.164),(519,.168,.117),
                  (671,.177,.088),(833,.138,.061),(1078,.134,.053),(1426,.11,.086),(1746,.136,.054),
                  (2690,.153,.079),(3391,.084,.093),(4538,.106,.066),(6351,.054,.072)]:
        w+=tone(t,f*f0*u(.985,1.01),rng.random())*.683*g*env(t,d*u(.429,1.034),.00054)
    a=metal(.24,f0*.543,.67)
    add(w,.004,a,.284)
    for r in range(2):
        add(w,u(.035,.117),metal(.159,f0*u(.53,1.17),.66),u(.061,.184))
    return room(compress(w),.939,.379)

def puddle():
    t=time(.772)
    w=(noise(t,566,2330)*.417+noise(t,3539,9178)*.342)*env(t,.067,.0123)
    w+=.363*noise(t,29,419)*env(t,.082,.011)
    w+=.309*noise(t,717,6730)*env(t,.115,.047)*(.832+.52*noise(t,1,63))
    w+=.53*tone(t,274+224.*np.exp(-42.*t))*env(t,.019,.00098)
    for i in range(274):
        x=time(.087)
        at=rng.exponential(.156)
        f=np.exp(u(np.log(436),np.log(9180)))
        pitch=f*(1.+x*u(1.861,6.639))
        bubble=tone(x,pitch)*env(x,u(.0014,.013),.000278)
        bubble+=noise(x,f*.41,f*1.731)*env(x,.003,.00036)*.317
        add(w,at,bubble,u(.051,.237)*np.exp(-3.421*at))
    return room(compress(w),.57,.246)

def main():
    for k in range(4):
        save('padrum'+str(k),pad(True),.906)
        save('patter'+str(k),pad(False),.936)
        save('deckhit'+str(k),lattice(),.876)
        save('froth'+str(k),puddle(),.861)

if __name__=='__main__':main()
