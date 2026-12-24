"""Reed-bed families. A two-stage syrinx model with unsteady voicing,
warbling harmonics and a short reflection across the backwater."""
from dsp import *
from scipy.interpolate import PchipInterpolator

def envelope(t,points):
    q,v=zip(*points)
    return PchipInterpolator(q,v)(np.clip(t,min(q),max(q)))

def voice(points,level,duration,rough,seed):
    t=time(duration)
    f=envelope(t,points)
    gain=envelope(t,level)
    # A variable-rate valve tone with simultaneous noisy turbulence.
    flutter=tone(t,19.+8.*tone(t,2.7*seed))*.046+noise(t,0,71.)*.033
    f=f*(1.+.0091*tone(t,12.76+2.*seed)+.0023*noise(t,0,134)+flutter*.109)
    overtone=tone(t,f*.5021)
    g=rough*(.31+.71*envelope(t,[(0.,.9),(.14,.37),(.29,.911),(.43,.58),(.69,1.)]))
    y=.0
    phase=tone(t,f*.211)*.036
    for j in range(1,14):
        formant=np.exp(-((f*j-1321.*seed)/611.)**2)+.32*np.exp(-((f*j-2761.)/711.)**2)
        strain=.321+1.191*formant
        breath=.131+g*.43
        y+=tone(t,f*j*(1.+.000307*j),rng.random()*pi+phase+g*(.493+.061*j)*overtone)*strain/(j**1.012)
        if j<7:y+=tone(t,f*(j+.5),.17*j+phase)*(g*.123)/j
    y+=tanh_sigh(t,f,g)
    # A rolling onset is the salient cue for the adult. The juvenile
    # has a shorter, less resonant trachea and a piping second note.
    onset=envelope(t,[(0.,.366),(.044,.977),(.153,.913),(.344,.133),(.673,.351)])
    trill=.5+.5*tone(t,26.+8.44*tone(t,4.173)+.973*noise(t,0,41.))
    rasp=.173*noise(t,947,2461)*onset*trill
    y+=g*(.416*tone(t,f*.499+23.41*tone(t,25.9))+.571*rasp)
    y*=gain*(1.-g*onset*.846*trill**.417)
    y*=1.+g*(.261*overtone+.174*tone(t,37.)+.147*noise(t,0,84.))
    y=np.tanh(y*.949)
    z=np.pad(y,(0,round(sr*.764)))
    for offset,amp in [(.059,.167),(.173,.113),(.316,.066)]:
        add(z,offset,band(y,353,1957),amp)
    echo(z,.811,.316)
    return z

def tanh_sigh(t,f,g):
    turbulence=.033*noise(t,411,4681)+.071*noise(t,811,2319)
    return turbulence*(.531+1.11*g)+.073*noise(t,41,861)*env(t,.086,.01)

def adult_a():
    return voice([(0.,319.),(.039,418),(.081,498),(.127,463),(.164,427),(.207,381),
        (.22,404),(.26,561),(.321,716),(.381,767),(.568,728),(.652,693),(.696,549),(.779,371)],
        [(0.,.0),(.03,.242),(.087,.84),(.137,.793),(.201,.09),(.233,.161),(.329,.876),
        (.391,.921),(.518,.74),(.61,.563),(.69,.209),(.771,.0)],.792,.847,.896)

def adult_b():
    return voice([(0.,281.),(.071,571),(.144,658),(.239,577),(.301,542),(.361,567),
           (.412,541),(.536,491),(.639,316)],
        [(.0,.0),(.044,.841),(.137,.891),(.198,.771),(.3,.624),(.427,.947),(.57,.388),(.638,.0)],
        .667,.939,1.116)

def chick():
    return voice([(0.,631),(.033,917),(.079,1184),(.126,1317),(.167,1224),(.211,818),
        (.261,937),(.327,1136),(.415,1271),(.52,1143),(.603,841)],
        [(0.,.0),(.053,.737),(.123,.941),(.184,.316),(.233,.0),(.269,.0),(.316,.677),
        (.434,.943),(.517,.723),(.596,.0)],.613,.253,1.313)
def beat(c):
    length=.272+.031*c
    t=time(length)
    rate=1.+.044*c
    x=t/length
    air=noise(t,53,183)*.641+noise(t,96,354)*.477+noise(t,241,711)*.271
    peak=1.-.529*x
    v=air*(np.sin(pi*x)**2.1)*peak
    v+=.097*tone(t,113.*(1.-.51*x))*np.sin(pi*x)**1.39
    for i in range(12):
        start=i*.007+rng.uniform(.012,.036)
        q=time(rng.uniform(.041,.139))
        flap=noise(q,578+145*i,3281+317*i)*.387+noise(q,321,1997)*.511
        add(v,start,flap*env(q,.026,.008),.23)
    v+=noise(t,491,2774)*.239*np.sin(pi*x)**2.1
    return np.tanh(v*1.14*rate)

if __name__=="__main__":
    save("crane0",adult_a(),.823)
    save("crane1",adult_b(),.827)
    save("crane2",chick(),.733)
    save("wing0",beat(0),.927)
    save("wing1",beat(1),.887)
