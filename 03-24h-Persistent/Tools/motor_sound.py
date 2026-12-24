"""An empty shell, a folded metal bonnet and a dry door hinge, recorded synthetically."""
from dsp import *

def sheet(factor):
    t=time(1.047)
    w=(.96*noise(t,219,1168)+.68*noise(t,1579,6782)+.32*noise(t,6070,13419))*env(t,.014)
    for f,amp,trail in [(133,.816,.166),(264,.472,.214),(387,.422,.217),(506,.358,.16),
                        (853,.317,.087),(1928,.36,.076),(3162,.113,.063),(5278,.166,.031)]:
        w+=amp*env(t,trail)*tone(t,f*factor*(.979+.098*np.exp(-t*47.)),rng.random())
    w+=.441*noise(t,92,217)*env(t,.081)
    for start in [.008,.024,.036,.056]:
        add(w,start,metal(.137,factor*.946,.511),.363)
    echo(w,.664,.314)
    return w

def bonnet():
    t=time(2.42)
    w=sheet(.798)
    b=.371*noise(t,98,364)*env(t,.13)
    add(b,0,w,.761)
    add(b,.031,sheet(.876),.33)
    b+=tone(t,71+45*np.exp(-t*29))*env(t,.179)*.955
    b+=noise(t,45,103)*env(t,.124)*.819
    for i in range(24):
        start=.012+rng.exponential(.086)
        add(b,start,metal(.096,rng.uniform(.617,1.34),.39),.221*np.exp(-start*5.7))
    echo(b,1.67,.67)
    save('bonnet',np.tanh(.543*b))

def hinge():
    t=time(1.571)
    u=1.+.139*tone(t,4.14)+.03*noise(t,5,68)
    f=(372+697*np.exp(-t*3.153))*u
    g=noise(t,1171,8114)
    t0=tone(t,f)*.32+tone(t,f*2.114)*.264+tone(t,f*3.178)*.134
    t0+=noise(t,102,596)*.776+noise(t,1888,4762)*.336
    w=t0*(.419+np.clip(g+.572*tone(t,24.181),-.237,1.993))*env(t,.196,.033)
    for i in range(7):
        add(w,.053*i,metal(.111,.814,.516),.33)
    echo(w,1.14,.581)
    save('carhinge',np.tanh(w*.791),.786)

if __name__=="__main__":
    for i,factor in enumerate([.896,1.143,1.316]):
        save('tincan'+str(i),np.tanh(sheet(factor)*.569))
    bonnet()
    hinge()
