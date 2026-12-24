"""Spatial effects for the flooded gallery. No samples."""
from dsp import *

def leak():
    t=time(8.8)
    flutter=noise(t,1.3,12.)
    spit=noise(t,37,77)
    valve=(.16*tone(t,.96)+.08*tone(t,2.1)+.07*flutter+.05*spit+1.)
    jet=(noise(t,1004,4800)*.62+noise(t,4228,10987)*.41+.34*noise(t,284,1480))*valve
    jet+=.34*noise(t,2400,3070)*(.58+.37*flutter)
    jet+=.072*tone(t,1367+65*flutter+5*spit)
    jet+=.098*noise(t,88,460)
    for i in range(47):
        q=time(.23)
        b=(tone(q,rng.uniform(880,2910)*(1.26-.5*np.exp(-q*86)))+.69*noise(q,2060,7100))*env(q,.0052,.00039)
        add(jet,rng.uniform(.012,8.793),b,rng.uniform(.18,1.22))
    save('bleed',np.tanh(.37*jet),.73,True)

def shaft():
    t=time(9.4)
    guide=noise(t,.33,1.37)
    shaft=13.42+.14*tone(t,.328)+.07*guide
    w=sum(tone(t,shaft*k,rng.random())*g for k,g in [(4,.259),(7,.274),(14,.135),(21,.166),(30,.092),(38,.051),(46,.025)])
    w+=tone(t,49.76)*.478+tone(t,98.74+.071*guide)*.206
    w+=.422*noise(t,46,141)+.289*noise(t,147,487)
    w+=.214*noise(t,327,1334)*(.87+.25*tone(t,shaft))
    w+=.061*noise(t,1010,6901)*(.43+.25*tone(t,shaft/7))
    w*=.88+.113*tone(t,shaft/7.)+.071*tone(t,shaft/3.)
    # One loose spring clips the case on the downstroke.
    for i in range(19):
        add(w,.123+.516*i,metal(.267,.61,.32),rng.uniform(.091,.231))
    echo(w,.727,.27)
    save('shaft',np.tanh(w*.48),.82,True)

def knock():
    t=time(3.62)
    w=noise(t,51,196)*env(t,.121)+metal(3.62,.559,.47)
    body=0
    for f,level in [(129,.657),(291,.45),(544,.43),(775,.164),(871,.24),(1915,.243),(2909,.11)]:
        body+=tone(t,f*(.971+.068*np.exp(-t*48)),rng.random())*level*env(t,rng.uniform(.114,.27))
    w+=body
    for i in range(6):
        add(w,.132+.095*i,metal(.516,.62+i*.011,.27),.457*.74**i)
    jet=(noise(t,267,1724)*.69+noise(t,2309,3279)*.39+noise(t,1579,9311)*.84)
    chop=.25+.75*np.clip(1.-t,0.,1.)
    jet*=1.+.26*noise(t,6,56)*chop
    jet+=tone(t,960.+384.*np.exp(-t*1.453)+noise(t,1.69,64)*23.)*.199
    add(w,.056,jet*env(t,.659,.034),1.17)
    echo(w,1.385,.604)
    save('escape',np.tanh(w*.814))

def drops():
    for idx in range(3):
        t=time(1.37)
        f=[672.,836.,1160.][idx]
        w=noise(t,2867,12655)*env(t,.007,.0008)*.72
        for g in [1,1.581,2.362]:
            w+=tone(t,f*g*(.881+.366*(1.-np.exp(-t*102))))*env(t,.0159,.0019)*.74/g
        w+=.33*tone(t,312+163*np.exp(-t*106))*env(t,.047,.003)
        for i in range(21):
            p=rng.uniform(1471,3581)
            q=time(.131)
            x=tone(q,p*(.91+.46*(1.-np.exp(-q*84))))*env(q,.012,.0006)
            add(w,rng.exponential(.067),x,rng.uniform(.027,.121))
        echo(w,1.058,.631)
        save('drip'+str(idx),w,.812)

if __name__=="__main__":
    leak()
    shaft()
    knock()
    drops()
