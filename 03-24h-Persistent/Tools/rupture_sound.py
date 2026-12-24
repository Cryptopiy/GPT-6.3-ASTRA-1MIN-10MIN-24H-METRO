"""Impacts on a ribbed keratinous surface and on pliant damp hide.
All elements are synthesized rather than recorded.
"""
from dsp import *
u=rng.uniform

def scute(semitone):
    t=time(.56)
    res=noise(t,830,7416)*env(t,.007,.000072)*.48
    res+=noise(t,240,740)*env(t,.023,.00061)*.348
    for f,d in [(318,.031),(412,.021),(756,.036),(1928,.026),(2411,.023)]:
        res+=tone(t,f*semitone)*env(t,d)*.164
    for i in range(18):
        x=u(.0,.298)**1.431
        f=u(340,2250)
        h=noise(t,f,f*3.)*env(t,u(.001,.008),.000061)
        h+=tone(t,f*1.73)*env(t,.016)*.446
        add(res,.006+x,h,.404*np.exp(-15.*x))
    for j in range(11):
        p=u(3310,7290)
        frag=(tone(t,p)+tone(t,p*1.185)*.622)*env(t,.012,.0006)
        add(res,u(.046,.277),frag,u(.026,.078))
    return res

def blow(semitone):
    t=time(.48)
    res=tone(t,semitone*(71.+236.*np.exp(-99.*t)))*env(t,.031,.00022)*.631
    res+=noise(t,109,636)*env(t,.046,.000541)*.231
    res+=noise(t,762,2831)*env(t,.009,.000073)*.327
    res+=noise(t,930,4136)*env(t,.041,.016)*.087
    for i in range(17):
        offset=u(.003,.149)
        f=u(221,1181)
        p=tone(t,f*(.719+1.69*np.exp(-186.*t)))*env(t,u(.004,.016))
        h=noise(t,f,4.*f)*env(t,.0041)
        add(res,offset,h+p,.221*np.exp(-15.*offset))
    return res

for idx,fn in enumerate([scute,blow]):
    for i,v in enumerate([.877,1.128]):
        w=np.tanh(fn(v)*1.554)
        echo(w,.438,.28)
        save(['shellcrack','thump'][idx]+str(i),w,.936)
