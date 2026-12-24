"""Original synthetic effects and ambience for Zaton. Run from any path with Python 3."""
from dsp import *

def shot(name,pitch,dec,depth,click):
    t=time(1.48)
    punch=tone(t,pitch*(1+3.7*np.exp(-t/.008)))*env(t,dec*.65)*2.1
    gas=noise(t,32,260)*env(t,dec*1.25)*1.25
    body=noise(t,180,1180)*env(t,dec*.84)*1.08
    snap=noise(t,2100,14300)*env(t,dec*.27)*click
    w=np.tanh(1.27*(punch+gas+body+snap))
    add(w,.007,metal(.24,pitch/87,1.9),.43)
    add(w,.042+dec*.26,metal(.15,pitch/90),.21)
    cloud=noise(t,60,650)*env(t,dec*3,.012)
    w+=cloud*.20*depth
    w=np.tanh(w*1.32)
    echo(w,.95,.42)
    save(name,w)

shot('pistol',114,.049,.65,2.4)
shot('shotgun',62,.107,1.3,1.6)
shot('rifle',94,.038,.74,2.32)
for name,pattern in {
    'reload1':[(0,.64),(.11,.96),(.52,.56),(.67,1.09),(.99,.88),(1.05,1.3)],
    'reload2':[(.10,.7),(.32,.96),(.86,.61),(1.15,.85),(1.49,.72),(1.71,1.04)],
    'reload3':[(.05,.94),(.26,.65),(.50,1.21),(.96,.72),(1.09,.92),(1.38,.54),(1.46,1.04)],
    'pump':[(.012,.60),(.22,.96)], 'switch':[(0,.66),(.14,.92)],
    'click':[(0,1.52)], 'relay':[(0,.67),(.066,.45),(.258,.39),(.28,.68)],
    'lamp':[(0,1.51),(.04,.77)], 'lever':[(0,.56),(.11,.54),(.14,.76)]
}.items():
    t=time(pattern[-1][0]+.9)
    w=t*0
    for ofs,p in pattern:
        add(w,ofs,metal(.3,p,1.35),.75)
        add(w,ofs+.023,metal(.18,p*1.37),.33)
        add(w,ofs,noise(t,880,6400)*env(t,.071,.01),.2)
        if name in ['relay','lever','lamp']:
            add(w,ofs,(tone(t,50+110*np.exp(-t/.03))*1.6+noise(t,40,295))*env(t,.126),1.2)
            add(w,ofs+.033,tone(t,100)*env(t,.18,.01),.46)
    if name in ['relay','lever','lamp']: echo(w,1.12,.7)
    save(name,np.tanh(w))
for j in range(4):
    t=time(.62)
    w=noise(t,40,180)*env(t,.084,.012)+noise(t,160,650)*env(t,.042,.005)
    add(w,.04,noise(t,1000,3800)*env(t,.082,.022),.48)
    for k in range(31):
        f=rng.uniform(300,2200)
        add(w,rng.uniform(.012,.17),noise(t,f,f*3)*env(t,.018),rng.uniform(.03,.38))
    echo(w,.43,.3)
    save('step'+str(j),np.tanh(.94*w))
    for k in range(65):
        f=rng.uniform(480,3800)
        add(w,rng.uniform(.01,.21),tone(t,f*(1+t*8))*env(t,.012),rng.uniform(.13,.33))
    add(w,.02,noise(t,230,5600)*env(t,.096,.03),.78)
    save('splash'+str(j),np.tanh(w*.6))
t=time(3.2)
w=noise(t,25,145)*env(t,1.7,.12)*1.1 + (tone(t,73)+tone(t,145.7)*.55)*env(t,1.7,.25)*.36
for o in np.arange(.1,2.48,.118):
    add(w,o,metal(.54,rng.uniform(.22,.44)),.18)
add(w,2.52,metal(.56,.36),.88)
add(w,2.52,noise(t,40,280)*env(t,.22),1.3)
save('gate',np.tanh(w*.83))
def cry(name,dur,base):
    t=time(dur)
    x=t/dur
    pitch=base*(.69+.66*np.sin(x*pi)**1.37 + .15*np.sin(28*x)+.07*noise(t,0,45))
    osc=signal.sawtooth(2*pi/sr*np.cumsum(pitch),width=.78)+.47*signal.sawtooth(2*pi/sr*np.cumsum(pitch*.48))
    osc+=noise(t,60,12000)*.26
    w=osc*.46
    for f,g in [(370,.96),(695,1.12),(1150,.84),(2360,.36)]:
        w+=band(osc,f*.86,f*1.26)*g
    w*=(1+.3*np.sin(2*pi*(24*t-2.7*t*t)))*np.sin(x*pi)**.63
    w+=noise(t,150,650)*env(t,dur*.55,.08)*.33
    w=np.pad(w,(0,round(.8*sr)))
    echo(w,1.18,.6)
    save(name,np.tanh(w*1.26))
for name,d,b in [('bellow',1.68,71),('snarl',.85,153),('wail',1.26,48),('growl',.72,53),('screech',.54,190)]:
    cry(name,d,b)
for name,p in [('hit',1.0),('hurt',.58),('impact',1.68),('stomp',.35)]:
    t=time(.66)
    w=(noise(t,65*p,600*p)+tone(t,86*p*(1+np.exp(-t/.024))))*env(t,.074)
    w+=noise(t,640*p,5500*p)*env(t,.028)*.53
    add(w,.032,metal(.3,p),.27)
    echo(w,.52,.45)
    save(name,np.tanh(w*1.1))
# Ambience beds now come from cistern.py and gale.py. Restore the original
# random state before synthesizing the ferry.
rng.bit_generator.state={'bit_generator':'PCG64','state':{'state':137968798167804959731335144465456005606,'inc':301814239826426454335958883424239003305},'has_uint32':0,'uinteger':0}
t=time(5.35)
w=sum(tone(t,f+tone(t,.8)*.16)*g for f,g in [(117,.8),(117.8,.46),(175.5,.33),(234,.29),(352.1,.14),(584.7,.068)])
w*=np.clip(t/.25,0,1)*np.clip((3.72-t)/.8,0,1)
echo(w,1.65,.43)
save('ferry',w)
# The signal mechanism has its own sound library in signal_sound.py.
print('Synthesized',len(list(out.glob("*.wav"))),'WAV files')
