"""Synthesize original score, spatial action cues, ambience and radio reception."""
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
base=Path(__file__).parent.parent
out=base/'Source'/'sfx'
sr=32000
pi=np.pi
rng=np.random.default_rng(167)
def t_(s):return np.arange(int(sr*s))/sr
def noise(t,f=7000,h=20):
    y=signal.sosfilt(signal.butter(3,[h,f],'bandpass',fs=sr,output='sos'),rng.normal(size=len(t)))
    return y/(y.std()+1e-8)
def osc(t,f,phase=0):return np.sin(2*pi*t*f+phase)
def save(k,v,echo=.0,peak=.92):
    if echo:
        a=v.copy()
        for d,r in [(.089,.72),(.17,.55),(.229,.41),(.31,.27),(.459,.25),(.634,.22),(.897,.11)]:
            j=int(sr*d)
            if j<len(a):v[j:]+=echo*r*a[:-j]
    v=v/(abs(v).max()+.00001)
    v[-min(len(v),800):]*=np.linspace(1,0,min(len(v),800))
    wavfile.write(out/(k+'.wav'),sr,(32765*peak*v).astype('int16'))
def shift(y,sec):
    j=int(sr*sec)
    return np.concatenate([np.zeros(j),y[:-j]]) if j else y
def click(t,f=840):
    return (.56*noise(t,12300)+osc(t,f)*.36+osc(t,f*.48)*.3)*np.exp(-t*91)+osc(t,f*1.6)*np.exp(-t*34)*.21
for i,f in enumerate([99,62,136]):
    t=t_([1.54,2.1,1.05][i])
    blast=noise(t,4500)*np.exp(-t*32)+.86*noise(t,527)*np.exp(-t*18)+.6*noise(t,13000,3800)*np.exp(-t*54)
    body=osc(t,f+236*np.exp(-t*53))*np.exp(-t*14)*1.8
    if i==1:
        blast+=shift(blast,.022)
        body+=1.46*noise(t,411)*np.exp(-t*8)+.94*osc(t,57)*np.exp(-t*6.86)
    if i==2:
        body+=osc(t,780)*np.exp(-t*49)
    y=np.tanh(1.38*(blast+body))+.15*noise(t,1500,120)*np.exp(-t*4.)
    y+=shift(click(t,831)*.41,.108)
    save('shot'+str(i),y,[.52,.64,.31][i])
    t=t_(1.96)
    y=0*t
    for j,d in enumerate([[.04,.36,.91,.999],[.032,.22,.52,.79,1.16,1.46],[.05,.34,.82,1.21,1.32]][i]):
        y+=shift(click(t,[1020,668,1450][i]+j*149),d)
    save('load'+str(i),y+.081*noise(t,6500)*np.exp(-t*1.64),.25)
t=t_(1.22)
save('relay',np.tanh(1.9*click(t,363)+osc(t,89)*np.exp(-t*12)+.51*osc(t,172)*np.exp(-t*6)+.6*shift(click(t,159),.128)),.66)
save('switch',click(t,520)+.43*osc(t,128)*np.exp(-t*12)+.153*noise(t,4500)*np.exp(-t*9),.43)
save('click',click(t,832),.15)
save('smack',np.tanh(noise(t,880)*np.exp(-t*16)+1.2*osc(t,95+27*np.exp(-t*46))*np.exp(-t*17)),.36)
save('impact',(noise(t,690)*.69+noise(t,8900)*.35)*np.exp(-t*31)+.17*osc(t,1454+112*t)*np.exp(-t*17),.3)
for i in range(5):
    t=t_(.88)
    env=(1-np.exp(-t*97))*np.exp(-t*17)
    y=noise(t,228+i*29)*env+.17*noise(t,5100)*env+.39*shift(noise(t,383)*env,.12)
    if i<2:y+=.23*shift(noise(t,6500,850)*np.exp(-t*13),.082)+.053*osc(t,581)*np.exp(-t*9)
    save('foot'+str(i),y,.37)
t=t_(3.45)
save("gate",np.tanh((.36*noise(t,614)+.43*osc(t,79)+.13*osc(t,346+osc(t,.45)*21))*np.clip(2.31-t,0,1))+shift(click(t,325),2.29),.38)
for k,f,d in [('snarl',94,1.36),('growl',47,2.3),('hurt',132,.81),('fall',66,2.)]:
    t=t_(d)
    x=t/d
    pitch=f*(1.+.47*np.sin(pi*x)+.092*osc(t,17)+.031*osc(t,26)-.51*x)
    a=np.cumsum(pitch/sr)*2*pi
    y=.72*np.sin(a)+.32*np.sin(a*2.03)+.23*np.sin(a*3.94)+.16*np.sin(a*7.37)
    y+=noise(t,1473,180)*.34+noise(t,6500,1900)*.09
    y=np.tanh(2.05*y)*np.minimum(1,t*13)*np.clip(1.-x**1.25,0,1)*(.73+.24*np.sin(1.36*a))
    save(k,y,.47)
t=t_(5.7)
y=sum(np.sin(t*2*pi*f+osc(t,.36)*.8)/m for f,m in [(112.,1.),(168.,1.16),(224,1.38),(337,2.3),(448,4.2)])
save('horn',y*np.minimum(1,t*3.7)*np.clip(3.964-t,0,1),.84)
for name in ['first','diary','power','after','pier','end','dive','echo']:
    rate,v=wavfile.read(base/'Tools'/'VoiceSources'/(name+'.wav'))
    v=signal.resample_poly(v.astype(float)/32768,sr,rate)
    a=signal.sosfilt(signal.butter(3,[340,3350],fs=sr,btype='bandpass',output='sos'),v)
    a=np.tanh(6*a)
    t=t_(len(a)/sr+.51)
    v=.036*noise(t,6600,780)+.39*click(t,1374)
    j=int(.185*sr)
    v[j:j+len(a)]+=a
    v+=shift(.27*click(t,1723),len(t)/sr-.24)
    save(name,v,.47 if name in ['echo','power'] else .13)
t=t_(19)
a=(noise(t,132)*.31+noise(t,1184)*.045+noise(t,8000)*.038)*(.83+.18*osc(t,.211))
a+=osc(t,53)*.098+osc(t,67)*.056+osc(t,111)*.026
for i in range(41):
    d=rng.uniform(0,18.22)
    a+=shift(osc(t,1346+rng.uniform(0,1421)-np.exp(-t*51)*1060)*np.exp(-t*14)*rng.uniform(.074,.41),d)
save('tunnel',a,.34)
save('wind',noise(t,348)*(.46+.21*osc(t,.21))+.186*noise(t,3400)*(.74+.29*osc(t,.38))+.12*osc(t,351+3*osc(t,.45)),.08)
save('shore',(noise(t,4000)*.28+noise(t,320)*.46+noise(t,11000,5600)*.04)*(.68+.28*osc(t,.354)+.13*osc(t,.714)),.16)
for k,notes in [('calm',[55,82.5,110,164.81,223,246.94,329.62]),('hunt',[41.2,61.74,82.4,84.2,116.5,164.81,174.61]),('home',[73.416,110,146.83,184.997,220,293.66,369.99,439])]:
    y=0*t
    for j,f in enumerate(notes):
        y+=(osc(t,f,.92*osc(t,.26))+.57*osc(t,f*1.003))*(.51+.43*osc(t,.081+j*.029,j))/(1.+j*.94)
    if k=='hunt':
        y+=np.exp(-(t%.467)*8.)*(osc(t,52.+3.*osc(t,2))*1.78+noise(t,580)*.56)
    else:
        for i,j in enumerate([4,3,6,5,4,2,1]):
            u=np.maximum(0,t-i*2.6-.81)
            y+=(np.sin(2*pi*u*notes[j])+np.sin(2*pi*u*notes[j]*2)*.34)*np.exp(-u*1.18)*.66
    save(k,y*np.clip(t,0,1)*np.clip(19.-t,0,1),.38)

t=t_(4.1)
scrape=noise(t,4725,230)*.28+noise(t,139)*.52+osc(t,321+23*osc(t,1.08))* .24
tear=scrape*np.clip(2.5-t,0,1)*np.minimum(1,t*3.1)
for d in [.43,.91,1.23,1.58,2.1]:
    metal=np.tanh(2.2*noise(t,492)*np.exp(-t*11)+.54*osc(t,111)*np.exp(-t*4.12))
    tear+=shift(metal,d)
save("tear",np.tanh(tear),.61)
t=t_(6.34)
crash=1.55*noise(t,182)*np.exp(-t*1.73)+.6*noise(t,1821,149)*np.exp(-t*5)
crash+=.76*osc(t,49+osc(t,.8)*11)*np.exp(-t*2.7)+noise(t,9260,640)*np.exp(-t*.68)*.66*np.minimum(1,t*6.96)
crash+=.49*shift(noise(t,354)*np.exp(-t*.98),.42)
save('crash',np.tanh(crash),.58)

t=t_(1.24)
clink=(osc(t,4312)*.36+osc(t,6328)*.16+osc(t,2373)*.51+noise(t,12340,5210)*.22)*np.exp(-t*36)
save("brass",clink+shift(clink*.42,.136)+shift(clink*.31,.22)+shift(clink*.19,.282),.41)
