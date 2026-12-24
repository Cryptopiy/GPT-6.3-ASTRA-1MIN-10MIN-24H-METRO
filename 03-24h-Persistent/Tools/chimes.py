"""Waterway marker: unequal cored bronze, a ship channel and two concrete banks."""
from dsp import *

def basin(y):
    length=len(y)
    source=y.copy()
    for path,gain,hz in [(24.,.137,3627.),(83.,.164,2628.),(142.,.086,1450.),(239.,.044,1863.)]:
        add(y,path/343.,band(source,112,hz),gain)
    t=time(2.63)
    tail=noise(t,117,3222)*env(t,.477,.059)
    add(y,.174,signal.fftconvolve(source,tail/np.linalg.norm(tail)),.193)
    return y[:length]

def bronze(hard):
    t=time(5.36 if hard else 3.84)
    partials=[
        # frequency, amplitude, decay constant, beat of the doublet
        (135.74,.34,1.676,.21),(276.1,.633,1.321,.636),(332.7,.397,.927,.944),
        (417.12,.256,.596,1.443),(559.6,.781,.813,1.71),(717.13,.221,.61,1.716),
        (856.3,.27,.39,2.211),(1161.,.181,.42,3.94),(1426.6,.147,.396,2.97),
        (1917.8,.164,.173,2.17),(2426.7,.108,.216,7.36),(3132.,.142,.128,3.443),
        (4257.,.096,.092,6.21),(5304.1,.112,.096,9.71),(6976.,.046,.048,14.18)]
    ans=np.zeros_like(t)
    for f,a,d,off in partials:
        phase=rng.uniform(-.116,.114)
        factor=1. if hard else .78/(1+(f/1046.)**1.43)
        form=tone(t,f,phase)+rng.uniform(.24,.763)*tone(t,f+off,phase+.073)
        ans+=a*factor*env(t,d if hard else d*.87,.00036 if hard else .0012)*form
    ans+=noise(t,516.,12216.)*env(t,.009)*(.562 if hard else .14)
    ans+=noise(t,57.,480.)*.32*env(t,.029)
    if hard:
        add(ans,.009,metal(.134,1.345,.781),.41)
    else:
        add(ans,.038,metal(.091,.76,.422),.216)
    return basin(np.tanh(ans*.464))

def drum():
    t=time(2.73)
    w=metal(.248,.819,.666)
    y=.92*noise(t,62,171)*env(t,.091)+.76*tone(t,100+46*np.exp(-41*t))*env(t,.123,.003)
    for f in [91.,136.,378.,417.,655.,773.]:
        y+=tone(t,f,rng.random())*env(t,rng.uniform(.09,.517)/(1.+f/673.))*.33
    add(y,.0,w,.656)
    for i in range(6):
        add(y,.027+i*.069,metal(.184,.912,.78),.171/(1+i))
    return basin(np.tanh(y*.618))

if __name__=="__main__":
    save('buoy',bronze(False),.731)
    save('toll',bronze(True),.913)
    save('floatiron',drum(),.861)
