"""Close perspective for a man in a heavy oiled jacket. The rush of the
strike, impact in the material, breath and heartbeat have separate timings."""
from dsp import *
from vocal import line, resonate, folds

rng.bit_generator.state = np.random.default_rng(954375).bit_generator.state
u=rng.uniform

def bump(t,at,width):
    return np.exp(-.5*((t-at)/width)**2)

def finish(name,w,level=.92):
    out=band(w,42,12871)
    w=out/(np.max(np.abs(out))+.00001)
    save(name,np.tanh(w*1.63),level)

def turn(i):
    # The arm or head cuts through air even on a miss.
    claw=i<2
    t=time(.411 if claw else .336)
    t0=.099 if claw else .067
    gain=env(t,.081 if claw else .061,.057)+.42*bump(t,t0,.024)
    curve=(1.+.177*noise(t,0,29))*gain
    pitch=(187. if claw else 287.)*(.71+.035*i+.636*bump(t,t0-.013,.051))
    w=noise(t,37,335)*.73
    w+=resonate(noise(t,200,2342),pitch*1.89,184)*1.951
    w+=.322*noise(t,216,2316)
    w+=noise(t,927,6241)*.177
    w*=curve
    for j in range(3 if claw else 2):
        whistle=noise(t,800,5220)*bump(t,t0+j*.011,.016)
        shell=resonate(whistle,pitch*(3.46+.47*j),216)
        w+=shell*(.69 if claw else .42)+whistle*.091
    w+=noise(t,51,194)*env(t,.094,.069)*.761
    finish("rush"+str(i),w,.88)

def blow(i):
    thick=i<2
    scale=(1. if thick else 1.42)*u(.91,1.08)
    t=time(.701)
    # Force transmitted through a coat and the strap across the sternum.
    deep=tone(t,(42.+148.*np.exp(-t/.021))*scale)*env(t,.082,.0015)
    w=(deep*.987+noise(t,41,176)*env(t,.08,.0013)*.719+
       noise(t,136,527)*env(t,.044,.001)*.561)
    w+=noise(t,528,3885)*env(t,.018)*.36
    for j in range(3 if thick else 5):
        d=u(.004,.064)
        s=noise(t,71,544)*env(t,u(.023,.055))*.621
        s+=noise(t,1335,8373)*env(t,u(.008,.015))*.267
        add(w,d,s,(.681 if thick else .891)*np.exp(-d/.101))
    # Buckles pulled tight, followed by the dampened rattle of cartridges.
    for j in range(3):
        add(w,u(.037,.137)+j*.013,metal(.23,u(.562,1.246),.67),u(.042,.137))
    w+=noise(t,69,1171)*env(t,.106,.019)*.32
    w+=noise(t,43,78)*bump(t,.161,.091)*.143
    out=np.tanh(w*1.87)
    echo(out,.326,.168)
    finish("thud"+str(i),out,.934)

def scrape(i):
    t=time(.609)
    claw=i<2
    sub=.061 if claw else .043
    w=noise(t,473,6936)*env(t,sub,.0024)*.247
    for j in range(3 if claw else 2):
        start=j*(.012 if claw else .037)
        arc=env(t,u(.033,sub+.021),.0014)
        weave=band(noise(t),973,6186)
        yarn=band(noise(t),279,2163)
        width=(1.+.43*noise(t,0,103)+.39*noise(t,62,281))
        tear=(weave*.66+yarn*1.04)*width*arc
        tear+=noise(t,731,4427)*env(t,.0023)*.35
        add(w,start,tear,u(.662,.86))
        for _ in range(15):
            torn=.206 if claw else .33
            pinch=tone(t,u(770,1752)*(1.+2.13*np.exp(-t/.00153)))
            add(w,start+min(.275,rng.exponential(.049)),pinch*env(t,u(.001,.004)),u(.106,torn))
    w+=noise(t,241,2551)*bump(t,.148,.037)*(.082 if claw else .121)
    if not claw:
        for _ in range(7):
            add(w,u(.006,.152),noise(t,2819,7549)*env(t,u(.001,.0068)),u(.11,.43))
        add(w,.066,noise(t,642,1430)*env(t,.094)*.186)
        add(w,.187,noise(t,178,916)*env(t,.034)*.21)
    finish("seam"+str(i),w)

def heart(i):
    t=time(.436)
    w=0*t
    for j,(when,rate,width,level) in enumerate([(0.,68.,.042,1.),(.155,82.,.029,.56)]):
        pit=rate*(.981+.022*i)
        m=noise(t,36,151)*.472+noise(t,137,261)*.151
        m+=tone(t,pit*(1.+.683*np.exp(-t/.027)))*.816
        m+=tone(t,(1.338+.218*j)*pit)*.403
        m+=noise(t,222,491)*.071
        add(w,when,m*env(t,width,.0061),level)
    w+=noise(t,53,87)*bump(t,.136,.109)*.055
    finish("heart"+str(i),band(w,29,312),.933)


def airpass(t,f,aperture,pressure,voiced,hiss):
    fold=folds(t,f,aperture,.73+noise(t,0,43)*.244)
    voice=fold*voiced*.41
    jet=noise(t,146,4311)*(.594+.336*hiss)+.198*noise(t,611,1757)
    jet*=.537+.051*noise(t,0,26)+.041*noise(t,71,157)
    jet*=.77+.32*aperture
    breath=jet*(.34+.588*hiss)
    core=voice+breath
    # Moving formants and an unvoiced component of the exhalation.
    wobble=noise(t,0,13)
    f1=249.+697.*aperture+21.*wobble
    f2=841.+377.*aperture+241.*hiss+25.*wobble
    f3=2031.+437.*aperture+53.*wobble
    w=voice*.49+breath*.091
    def breath_band(center,low,high):
        return resonate(core,center,low)*(1.-hiss)+resonate(core,center,high)*hiss
    w+=breath_band(f1,73,118)*1.394
    w+=breath_band(f2,91,157)*.619
    w+=breath_band(f3,244,314)*.397
    w+=resonate(core,3251.+128.*wobble,486)*.173
    w+=noise(t,3493,9142)*hiss*.032
    return band(w,68,7191)*pressure*(1.+.069*noise(t,0,28))

def gasp(i):
    dur=[.604,.541,.488,.477][i]
    t=time(dur)
    x=t/dur
    lead=.047 if i<2 else .022
    power=line(x,[(0.,0.),(lead,.0),(lead+.056,.54),(.234,1.),(.318,.891),(.552,.431),(.666,.176),(.876,.071),(1.,0.)])
    teeth=(.623 if i%2==0 else .784)
    a=line(x,[(.0,.102),(.071,.117),(.159,teeth),(.651,.68*teeth),(1.,.139)])
    f=line(x,[(.0,87.),(.117,178.),(.219,149.-8*i),(.429,114.),(.637,76.),(.923,68.),(1.,68.)])
    f*=.974+.027*i+.029*noise(t,0,39)
    voice=line(x,[(.0,.11),(.149,.97),(.234,.817),(.362,.452),(.514,.047),(.821,0.),(1.,0.)])
    hiss=line(x,[(0.,1.),(.136,.491),(.25,.528),(.53,.91),(.91,1.),(1.,.841)])
    voice*=[1.29,.841,.656,1.083][i]
    w=airpass(t,f,a,power,voice,hiss)
    w+=.071*noise(t,71,367)*env(t,.134,.069)
    w=np.pad(w,[0,int(sr*.17)])
    echo(w,.219,.087)
    finish("gasp"+str(i),w,.828)

def labored(i):
    dur=[1.221,1.419,1.087][i]
    t=time(dur)
    x=t/dur
    x=x+[.012,-.056,.027][i]*np.sin(pi*x)
    power=line(x,[(0.,0.),(.074,.316),(.182,.533),(.264,.51),(.359,.112),(.387,.041),(.467,.487),(.619,1.),(.744,.661),(.894,.211),(1.,0.)])
    a=line(x,[(0.,.232),(.15,.462),(.239,.482),(.385,.288),(.552,.567),(.748,.521),(.894,.354),(1.,.306)])
    f=(96.+4.7*i+34.*bump(x,.416,.061)-41.*bump(x,.81,.226))*(1.+.036*noise(t,0,37))
    voice=(.078+.023*i)*bump(x,.558,.098)*(.816+.155*noise(t,0,14))
    hiss=.918+.082*noise(t,0,5)
    w=airpass(t,f,a,power,voice,hiss)
    w=band(w,96,4117)+.116*noise(t,2200,6819)*power
    w*=.914+.053*noise(t,0,14)
    w+=noise(t,78,233)*.108*bump(x,.588,.104)
    w+=noise(t,319,633)*power*.088
    finish("lungs"+str(i),w,.757)

if __name__=="__main__":
    for i in range(4):
        turn(i)
        blow(i)
        scrape(i)
        gasp(i)
    for i in range(3):
        heart(i)
        labored(i)
