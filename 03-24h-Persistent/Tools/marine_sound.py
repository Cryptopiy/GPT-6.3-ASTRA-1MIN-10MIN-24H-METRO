"""The return voyage of the Lastochka. Procedural mono layers for its
four-cylinder engine, stern tube, bow waves and the air horn on the roof."""
from dsp import *
from ferry_sound import air, wave, knock
from chimes import basin
u=rng.uniform
def diesel():
    # 470 rpm, two crank revolutions per full cycle.
    t=time(10.73)
    f=7.833*(1.+.009*tone(t,.762)+.011*noise(t,0,1.42)+.004*noise(t,0,6.81))
    angle=np.cumsum(f*2/sr)
    y=.32*tone(t,f*6.013)+.249*tone(t,f*7.017,.811)+.215*tone(t,f*10.043,.133)
    y+=.132*noise(t,36,184)+.072*noise(t,137,846)+.027*noise(t,716,5227)
    for k,i in enumerate(np.flatnonzero(np.diff(np.floor(angle)))):
        a=i/sr
        b=time(.379)
        gain=(.864,1.034,.962,1.12)[k%4]*u(.882,1.036)
        rpm=(.971,1.016,1.013,.992)[k%4]*u(.961,1.046)
        w=1.112*tone(b,(59.2+56*np.exp(-b*61))*rpm)*env(b,.059,.0028)
        w+=.446*tone(b,rpm*137.1)*env(b,.031,.001)
        w+=.721*noise(b,58,272)*env(b,.026,.008)
        w+=.486*noise(b,184,617)*env(b,.013,.00213)
        w+=.434*noise(b,633,2353)*env(b,.00441,.00032)
        add(y,a,w,gain)
        add(y,a+u(.019,.023),metal(.087,.38,.792),.147*u(.61,1.821))
        add(y,a+u(.041,.045),noise(b,717,4216)*env(b,.0061),u(.081,.137))
    air_intake=noise(t,328,1973)*(.58+.42*np.cos(angle*2*pi))
    y=np.tanh(.732*band(y,32,7632,2))
    y=band(y+.064*air_intake,33,4861,3)
    return y
def propeller():
    t=time(10.18)
    rpm=18.41*(1.+noise(t,0,1.807)*.036)
    pulses=.13*(tone(t,rpm)+1.)+.41+.171*noise(t,0,6.523)
    hiss=noise(t,577,3653)*.131+noise(t,218,1226)*.344+noise(t,89,524)*.73
    y=pulses*hiss+.335*noise(t,74,236)+.47*tone(t,rpm*3.13)
    for _ in range(1500):
        v=time(.094)
        f=np.exp(u(np.log(131.),np.log(3252.)))
        add(y,u(.0,10.),air(v,f),u(.09,1.223)/(1.+f/1837.))
    return np.tanh(.592*y)
def bow_wave():
    t=time(12.713)
    env=.71+.14*noise(t,0,2.218)+.053*noise(t,0,12.)
    y=env*(noise(t,366,2951)*.321+noise(t,2237,9493)*.163+noise(t,121,622)*.23)
    for _ in range(39):
        add(y,u(.0,12.41),wave(u(.47,.912)),u(.18,.84))
    for _ in range(1652):
        v=time(.06)
        f=np.exp(u(np.log(639.),np.log(8612.)))
        add(y,u(.0,12.614),air(v,f),u(.153,.796))
    return np.tanh(.651*y)
def voice(t,f,duration,phase):
    # The reed speaks a little flat on attack and falls at cut-off.
    curve=f*(1.-.091*np.exp(-t*19.)-.033*np.clip((t-duration+.117)/.29,.0,1.)**1.123)
    curve+=.413*tone(t,1.19)+.115*noise(t,0,6.)+.133*noise(t,0,47.)
    amplitude=(1.-np.exp(-t/.053))*np.exp(-np.maximum(.0,t-duration)/.077)
    reed=noise(t,211,2478)*.026
    for h,gain in enumerate([.842,.73,.441,.322,.172,.143,.111,.077,.038,.024,.021]):
        f1=curve*(h+1)
        reed+=tone(t,f1,phase+h*1.117)*gain*(.98+.027*noise(t,0,11.))
    y=amplitude*reed
    y+=.142*noise(t,136,1328)*env(t,.068,.011)
    return y
def greeting():
    t=time(6.34)
    y=np.zeros_like(t)
    for at,d in [(.063,.463),(.977,2.693)]:
        h=time(d+.73)
        add(y,at,voice(h,115.76,d,-.043))
        add(y,at+.019,voice(h,173.91,d*.951,.671),.513)
        add(y,at+.007,voice(h,116.584,d*.918,.114),.377)
        add(y,at+max(.0,d-.046),noise(h,560,3478)*env(h,.088,.017),.07)
    y=band(np.tanh(.591*y),63,3197,3)
    return basin(y)
def nudge():
    t=time(3.21)
    a=noise(t,46,233)*env(t,.141,.032)+noise(t,311,1646)*env(t,.059,.013)*.561
    y=np.zeros_like(t)
    for pos,g in [(.0,.927),(.118,.68),(.291,.37),(.734,.491)]:
        add(y,pos,knock(.54,u(.672,.934),g),.746)
        add(y,pos+.032,a,g)
    # A mooring ring settles against the cleat.
    for j in range(14):
        add(y,.034+rng.exponential(.362),metal(.317,u(.407,1.187),.682),u(.038,.19))
    f=.77*noise(t,0,18.)+tone(t,2.783)
    y+=tone(t,234.+56*f)*env(t,.42,.13)*.441
    return basin(np.tanh(.813*y))

if __name__=="__main__":
    for key,fn in [('diesel',diesel),('screw',propeller),('parting',bow_wave),('salute',greeting),('cushion',nudge)]:
        signal1=fn()
        save(key,signal1,.931,key in ('diesel','screw','parting'))
        print(key,round(len(signal1)/sr,3),round(20*np.log10(np.std(signal1)/np.max(np.abs(signal1))),2),'dB RMS relative to peak')
