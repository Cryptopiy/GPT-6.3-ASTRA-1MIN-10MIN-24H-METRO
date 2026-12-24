"""An autumn gale in a block of tenements. Sound generated without recordings.
The wind bed is diffuse, other sounds have a position and an event in the scene.
"""
from dsp import *
from cistern import close_loop
u=rng.uniform

def gust(t,at,width,side=0):
    a=t-at-side
    return np.exp(-((a/width)*np.where(a<0,1.42,.823))**2)

def overcast():
    t=time(30.87)
    # The intermittent pressure wave remains central, even under headphones.
    swell=.617*np.ones_like(t)
    shear=.238*np.ones_like(t)
    positions=[]
    for i in range(13):
        y=u(-1.73,31.12)
        width=u(.467,2.911)
        swell+=gust(t,y,width)*u(.073,.321)
        shear+=gust(t,y+.211,width*.68)*u(.151,.593)
        positions.append((y,width))
    broad=noise(t,37,96)*.221+noise(t,117,261)*.167
    broad+=noise(t,182,397)*.089
    city=noise(t,287,616)*.114+noise(t,715,1262)*.049
    # The broken edge of a window colours the middle of a gust. Avoid steady
    # sine components so the loop cannot be identified by a recurring note.
    air=broad*swell+city*(.456+.414*shear)
    for k in [156,231,342,488,771,1152]:
        shape=gust(t,u(-2.,32.),u(1.71,4.431))
        air+=noise(t,k*.927,k*1.061)*shape*u(.016,.039)
    pair=[]
    for side in (-1,1):
        eddies=.131*np.ones_like(t)
        for y,width in positions:
            eddies+=gust(t,y+.123,width*.531,side*.267)*u(.117,.319)
        reed=noise(t,310,974)*.147+noise(t,1167,2597)*.078
        reed+=noise(t,2815,6688)*.051+noise(t,4178,9765)*.021
        bass=noise(t,142,393)*.074*(.618+.314*swell)
        fricative=reed*(.261+eddies)
        row=air+bass+fricative
        pair.append(band(row,42,10032))
    mix=np.stack(pair,axis=1)
    close_loop('wind',np.tanh(.613*mix),.61,4.417)

def skid():
    # A dry maple leaf rolling over wet paving. Each strike has a blade,
    # a fragile tip and a small rustle before the leaf turns over again.
    t=time(.178)
    blade=noise(t,791,3243)*env(t,.0461,.0113)
    blade+=noise(t,4331,9731)*env(t,.022,.0058)*.48
    blade+=noise(t,1394,2286)*env(t,.033,.0032)*.317
    a=u(.71,1.32)
    for f,g in [(1331,.13),(2600,.17),(3312,.32),(4174,.18),(7623,.22),(9561,.09)]:
        blade+=tone(t,f*a*(1.+.147*np.sin(282*t)))*env(t,.0031)*g
    return blade

def leaves():
    t=time(1.823)
    leaf=np.zeros_like(t)
    travel=u(.736,1.27)
    for j in range(10):
        off=u(.0,.226)
        n=int(u(5.,16.))
        for i in range(n):
            age=(i+u(.01,.87))/n
            at=off+travel*age**1.24
            grain=u(.041,.239)*(1.-age*.821)*(.442+.58*np.sin(age*3.1))
            add(leaf,at,skid(),grain)
    leaf+=noise(t,476,2231)*env(t,.531,.078)*.17
    leaf+=noise(t,1527,4612)*env(t,.217,.092)*.156
    for j in range(13):
        b=time(.41)
        edge=noise(b,1411,7955)*env(b,.047,.016)*.148
        edge+=noise(b,176,721)*env(b,.081,.023)*.143
        add(leaf,u(.056,travel),edge,u(.191,.879))
    leaf+=noise(t,3591,7498)*env(t,.501,.082)*.056
    return band(np.tanh(leaf*.82),441,9460)

def porcelain(pitch):
    t=time(.616)
    shell=noise(t,2791,8613)*env(t,.006)*.222
    shell+=noise(t,412,4977)*env(t,.021)*.871
    for f,a in [(414,.35),(739,.3),(926,.17),(1723,.09),(2113,.27),(3168,.1),(5391,.08)]:
        shell+=tone(t,f*pitch,u(0.,2*pi))*a*env(t,u(.071,.221),.0007)
    return shell

def strain(i):
    # A bearing seized under the weight of the loose span. The ceramic
    # insulator touches its collar in two or three irregular strokes.
    t=time(2.121)
    wet=np.zeros_like(t)
    base=[.744,.928,.664,1.11][i]
    at=.011
    for j in range(3+i%2):
        wobble=u(8.7,51.)
        local=time(u(.256,.412))
        roll=1.+u(.0,.126)*np.sin(local*wobble)
        groan=noise(local,127,691)*.23+noise(local,1211,3612)*.095
        for f,a in [(131,.217),(197,.23),(323,.071),(432,.18),(552,.11),(851,.046),(1310,.086),(2114,.037)]:
            groan+=tone(local,roll*f*base,u(0,6.27))*a
        groan*=env(local,u(.029,.092),u(.007,.023))
        groan*=.734+.34*tone(local,u(37.,94.))
        add(wet,at,groan,u(.137,.363))
        at+=u(.088,.171)
    for j in range(2+i%2):
        add(wet,at,porcelain(base*u(1.231,1.437)),.129*.587**j)
        at+=u(.061,.191)
    # Each movement tears free on the worn pivot. Model it as individual
    # impulses against an inharmonic steel body. No continuous pitched note.
    pos=u(.0,.104)
    pitch=[.751,1.03,.872,1.117][i]
    resonator=time(.278)
    for j in range(2+i%2):
        run=u(.069,.236)
        pulse=np.zeros_like(resonator)
        age=.0
        while age<run:
            phase=age/run
            force=(.137+np.sin(phase*pi))*u(.275,.821)
            pulse[round(age*sr)]=force
            age+=u(.0018,.0189)*(.938+.447*np.cos(phase*pi*2.7))
        body=noise(resonator,817,3957)*env(resonator,.0023)*.51
        for f,a in [(322,.094),(721,.163),(941,.243),(1279,.173),(2142,.346),(2741,.122),(3791,.068)]:
            k=1.+u(.008,.04)*np.sin(resonator*u(21.,71.))
            body+=tone(resonator,pitch*f*k)*a*env(resonator,u(.014,.053))
        ring=signal.fftconvolve(pulse,body)
        add(wet,pos,ring,u(.092,.149))
        pos+=run+u(.023,.128)
    echo(wet,1.44,.251)
    return band(np.tanh(wet),192,5731)

if __name__=="__main__":
    overcast()
    for i in range(4):save('hawser'+str(i),strain(i),.851)
    for i in range(5):save('leafbuzz'+str(i),leaves(),.774)
