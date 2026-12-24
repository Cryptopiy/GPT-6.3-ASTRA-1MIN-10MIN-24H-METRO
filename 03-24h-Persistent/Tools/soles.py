"""Short dry walking Foley for original spaces in Zaton.
First contact, load transfer, rubber release. Spatial reflections are added
live on the two underground audio buses, never baked into the transients.
"""
from dsp import *

u=rng.uniform

def scuff(t,tone_scale=.9):
    band1=noise(t,493,1675)*.51+noise(t,2193,5734)*.36
    wave=(.873+.23*noise(t,0,124))*(.463+.106*noise(t,0,36))
    amount=env(t,u(.034,.091),u(.005,.017))
    return band1*amount*wave*tone_scale

def sole(t,hard=1.,lo=1.):
    # Deform the heel, transfer weight, flatten the sole and lift the edge.
    drop=u(.943,1.077)
    x=noise(t,47,181)*.83*env(t,.048,.0021)*lo
    x+=noise(t,156,502)*.522*env(t,.023,.001)
    x+=noise(t,465,3744)*hard*.391*env(t,.013,.00039)
    x+=tone(t,drop*(86+137*np.exp(-t/.018)))*env(t,.039,.0012)*.684*lo
    x+=tone(t,drop*(181+220*np.exp(-t/.008)))*env(t,.019,.00089)*.496
    at=u(.029,.059)
    toe=noise(t,121,518)*.457*env(t,.024,.0023)+scuff(t)
    toe+=noise(t,735,4200)*.26*env(t,.016,.001)
    toe+=noise(t,54,143)*.604*env(t,.038,.003)
    add(x,at,toe,u(.774,1.041))
    add(x,u(.106,.152),scuff(t),u(.201,.46))
    return x

def pebbles(t,bound=.028,qty=37):
    w=t*0
    for _ in range(qty):
        x=time(.047)
        at=abs(rng.normal(.057,bound))
        scale=u(.502,1.49)
        f=u(1301,3672)
        grit=noise(x,332*scale,2205*scale)*env(x,u(.0023,.0082),.00027)*.73
        grit+=noise(x,f*.47,9711)*env(x,u(.00071,.0045),.000067)
        grit+=tone(x,f)*env(x,.0037,.0002)*.41
        add(w,at,grit,u(.051,.196))
    return w

def settle(x):
    return band(np.tanh(x*1.217),48,13772)

def masonry():
    t=time(.548)
    heel=sole(t,1.184,1.083)
    heel+=.35*pebbles(t,.043,18)
    k=u(.948,1.078)
    for f,d,g in [(181,.064,.186),(311,.039,.191),(421,.023,.119),(863,.019,.137),
                  (1876,.008,.204),(2822,.006,.272)]:
        heel+=tone(t,f*k)*env(t,d,.00057)*g
    # Short reflection from the riser just above the toe.
    add(heel,.0042,band(heel,233,6859),.217)
    add(heel,u(.037,.053),band(heel,142,3627),.136)
    return settle(heel)

def walkway():
    t=time(.821)
    strain=u(.966,1.033)
    heel=sole(t,1.082,.947)
    deck=t*0.
    # Rusted square piercings. The supporting stringer stays near pitch.
    for f,d,g in [(84,.138,.235),(152,.092,.294),(218,.134,.198),(281,.059,.236),
                  (428,.097,.171),(596,.076,.134),(718,.056,.127),(1159,.083,.176),
                  (1738,.046,.179),(3110,.041,.149),(4898,.021,.132)]:
        deck+=tone(t,f*strain*u(.982,1.018),rng.random())*env(t,d*u(.67,1.09),.0004)*g
    heel+=deck
    add(heel,u(.026,.046),deck,u(.142,.347))
    for j in range(2):
        add(heel,u(.061,.154),metal(.135,u(.44,.77),.74),u(.104,.244))
    # Water just below the rail trembles.
    heel+=.118*noise(t,880,5113)*env(t,.105,.039)
    return settle(heel)


def ballast():
    t=time(.736)
    w=sole(t,.636,.788)
    w+=pebbles(t,.026,33)
    add(w,.053,pebbles(t,.047,13),.541)
    w+=noise(t,230,2973)*.338*env(t,.081,.013)
    # Popping bubbles, pebbles displaced into shallow water.
    for j in range(96):
        x=time(.072)
        at=rng.exponential(.082)
        f=np.exp(u(np.log(391),np.log(6121)))
        pitch=f*(1.+x*u(2.2,8.4))
        bubble=tone(x,pitch)*env(x,u(.0021,.0148),.00024)
        bubble+=noise(x,f*.381,f*1.63)*env(x,.0036,.00041)*.38
        add(w,at,bubble,u(.109,.324)*np.exp(-2.346*at))
    return settle(w)

def jacket(number):
    t=time(.392)
    w=np.zeros_like(t)
    # Flexible waxed fabric. Keep the pressure bunched, with space
    # after each bunch. One rounded metal knock, occasionally two.
    for j in range(2):
        peak=(.028 if j==0 else .094)+u(-.011,.023)
        snap=noise(t,376,1187)*.449+noise(t,1300,4615)*.49+noise(t,5616,11709)*.243
        snap*=.63+.236*noise(t,0,66)+.079*noise(t,0,171)
        add(w,peak,snap*env(t,u(.027,.047),u(.009,.021)),u(.71,1.228))
    f=u(.943,1.16)
    add(w,.029,noise(t,111,266)*env(t,.057,.024),.173)
    for k in range(1+number%2):
        buckle=metal(.153,f*u(.67,.891),.324)
        at=u(.064,.102)+k*.029
        add(w,at,band(buckle,372,7341),.266 if k==0 else .187)
        add(w,at+.013,noise(t,186,738)*env(t,.017,.002),.199)
    return band(w,117,12704)

def chippings():
    t=time(.529)
    w=sole(t,.738,.873)
    w+=pebbles(t,.043,97)
    add(w,.059,pebbles(t,.084,29),.647)
    w+=noise(t,627,3718)*.182*env(t,.096,.037)
    return settle(w)

if __name__=="__main__":
    for i in range(4):
        for k,fun in [('shingle',ballast),('riser',masonry),('meshboot',walkway),('gritboot',chippings)]:
            save(k+str(i),fun(),.912)
        save('strapboot'+str(i),jacket(i),.877)