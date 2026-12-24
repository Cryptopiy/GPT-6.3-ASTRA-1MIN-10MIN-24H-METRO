"""Indoors and under pressure. All sounds built at the game sample rate.
The station can be listened to for a long time. Use different lengths for the
two continuous beds, and let the scene decide when and where each drop lands.
"""
from dsp import *

u=rng.uniform

def room_ir(length,reflection,spread):
    t=time(length)
    imp=np.zeros_like(t)
    for jump,weight in reflection:
        imp[round(sr*jump*u(1.-spread,1.+spread))]=weight
    early=band(imp,78,5243)
    tail=noise(t,69,2796)*.91*env(t,length*.141,.036)
    tail+=noise(t,42,377)*.65*env(t,length*.226,.057)
    tail+=noise(t,3201,6910)*.39*env(t,length*.081,.018)
    return early*.98+tail*.872/np.linalg.norm(tail)

def resound(signal_in,length=1.56,stereo=False,wet=.68):
    rows=[]
    for i in range(2 if stereo else 1):
        a=signal_in.copy()
        walls=room_ir(length,[(.023,.481),(.046,.271),(.093,-.378),(.147,.219),(.232,-.091)],.047)
        add(a,.0,signal.fftconvolve(signal_in,walls),wet)
        rows.append(a)
    return np.stack(rows,axis=1) if stereo else rows[0]

def close_loop(name,mix,peak,blend):
    # Constant-power crossfade for decorrelated air. The two sides of the
    # seam are taken from the middle of continuous audio, including reverb.
    n=round(sr*blend)
    k=np.linspace(0,np.pi/2,n)
    if mix.ndim>1:k=k[:,None]
    mix[:n]=mix[-n:]*np.cos(k)+mix[:n]*np.sin(k)
    mix=mix[:-n]
    mix*=peak/np.max(abs(mix))
    write(out/(name+'.wav'),sr,(32765*mix).astype(np.int16))

def throb(t):
    # Pulses of pressure from the empty bore. Avoid a recognisable
    # rhythmic loop. Leave the low middle free for steps and animal calls.
    w=noise(t,38,124)*.276*(.935+.145*np.sin(t*.51)+.116*np.cos(.921*t))
    x=noise(t,183,963)*.117+noise(t,987,3461)*.059
    w+=x*(.792+.147*np.sin(t*.312)+.086*np.cos(t*1.83))
    for f,level in [(48.7,.096),(72.4,.076),(97.8,.047),(131.16,.031),(186.71,.018)]:
        period=u(.17,.61)
        partial=tone(t,f+np.sin(t*u(.513,1.14))*u(.134,.36),u(0,pi*2))
        w+=partial*level*(.771+.21*np.sin(t*period))
    # A gust buffered by two deep shafts.
    for i in range(11):
        at=u(-2.2,t[-1]+.5)
        gain=np.exp(-((t-at)/u(.83,2.14))**2)
        w+=(noise(t,97,372)*u(.086,.181)+noise(t,39,91)*.092)*gain
    return w

def settling():
    t=time(3.43)
    f=u(.743,1.041)
    metalwork=np.zeros_like(t)
    for base,d,g in [(95,.613,.232),(212,.463,.289),(288,.396,.292),(449,.313,.207),(667,.433,.148),(992,.194,.132),(1236,.212,.123)]:
        freq=base*f*(1.+.008*np.sin(23*t))*(1.+np.exp(-7.3*t)*.042)
        metalwork+=tone(t,freq,rng.random())*g*env(t,d,.0201)
    metalwork+=noise(t,124,2540)*env(t,.239,.028)*.167
    return band(metalwork,83,1406)

def underground():
    t=time(26.65)
    a=throb(t)
    a-=.378*band(a,0,162)
    for at in [1.617,9.359,19.87]:
        b=settling()
        add(a,at,b,u(.491,.684))
        add(a,at+u(.19,.59),b,u(.124,.229))
    mix=resound(band(a,44,5231),2.52,True,.184)
    for side in range(2):
        layer=noise(t,209,1876)*.083+noise(t,43,161)*.089
        layer+=noise(t,2432,6094)*.053
        mix[:,side]+=layer*(.92+.176*np.cos(.613*t+side))
    # Keep the deepest pressure wave near the centre, also for mono fold-down.
    spread=band(.5*(mix[:,1]-mix[:,0]),0,137)*.73
    mix[:,0]+=spread
    mix[:,1]-=spread
    close_loop('vault',np.tanh(mix*.601),.564,3.713)


def bubble(scale=1.):
    t=time(.039)
    f=np.exp(u(np.log(468),np.log(5390)))*scale
    bend=f*(1.+t*u(1.47,6.51))
    p=tone(t,bend)*env(t,u(.00114,.00642),.000137)
    p+=tone(t,bend*1.927)*env(t,.00224,.00013)*.284
    p+=noise(t,384,8671)*env(t,.0021,.000174)*.497
    return p

def curtain():
    t=time(11.57)
    w=noise(t,96,431)*.177+noise(t,533,2647)*.247
    w+=noise(t,2384,9181)*.178+noise(t,3571,5942)*.027
    w*=.964+.082*noise(t,1.66,16)+.054*noise(t,1.4,68.)
    liquid=np.zeros_like(t)
    for n in range(1741):
        at=u(.0,t[-1])
        add(liquid,at,bubble(),u(.054,.46))
    w+=liquid*.803
    # Short folds when the water breaks into spray against the flooded line.
    for n in range(138):
        x=time(.369)
        pulse=env(x,u(.014,.096),u(.0045,.023))
        grain=noise(x,181,2897)*.381+noise(x,3644,9000)*.24
        add(w,u(.0,t[-1]),grain*pulse,u(.271,1.149))
    w*=.782+.123*np.cos(.911*t)+.079*np.sin(1.227*t)
    close_loop('cascade',resound(band(np.tanh(w),112,10922),1.385,False,.338),.84,1.712)

def drop():
    t=time(.65)
    a=noise(t,132,1324)*env(t,.016,.0018)*.183
    a+=noise(t,1041,6821)*env(t,.008,.000157)*.41
    for i in range(8):
        add(a,u(.0,.017),bubble(.871),u(.21,.426))
    for j in range(12):
        at=u(.021,.158)
        add(a,at,bubble(),u(.084,.271)*np.exp(-at*10.83))
    f=u(441,1634)
    a+=tone(t,f*(1.+t*7.42))*env(t,.0057,.00053)*.723
    return band(a,126,9163)

def transformer():
    length=6.
    t=time(length)
    a=np.zeros_like(t)
    # A transformer on 50 Hz mains. Integer number of cycles.
    for j,v in enumerate([.31,.731,.179,.334,.125,.263,.093,.083,.061,.116,.078,.073,.043]):
        a+=tone(t,50.*(j+1),u(.0,pi*2.))*v
    n=time(1.+length)
    h=noise(n,221,681)*.274+noise(n,861,3716)*.31+noise(n,4812,10338)*.117
    k=np.linspace(0,pi*.5,sr)
    h[:sr]=h[:sr]*np.sin(k)+h[-sr:]*np.cos(k)
    a+=h[:-sr]*(.73+.489*tone(t,100.))
    a*=.712+.101*tone(t,1.5)+.043*tone(t,2./3.)
    w=np.tanh(.861*a)
    write(out/'ironhum.wav',sr,(w*27971.).astype(np.int16))

if __name__=="__main__":
    underground()
    curtain()
    transformer()
    for i in range(5):save('droplet'+str(i),drop(),.821)
