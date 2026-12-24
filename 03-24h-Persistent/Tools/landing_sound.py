"""Small sounds from the landing. The hinges load up before the door
breaks free. Couple the resonance of the empty saloon to the latch and rim."""
from dsp import *
from ferry_sound import knock
u=rng.uniform

def cabin(y):
    # Reflections off the roof, other door and wet deck.
    out=y.copy()
    for delay,level in [(.0087,.212),(.0147,.213),(.0357,.127),(.0574,.076),(.113,.052)]:
        add(out,delay,band(y,97,3521),level)
    echo(out,.583,.217)
    return band(np.tanh(.94*out),56,8322)

def catch():
    t=time(2.237)
    a=noise(t,361,1158)*env(t,.017,.0008)*.422
    a+=noise(t,1519,7316)*env(t,.008,.00037)*.473
    a+=tone(t,728.13+23*np.exp(-t*82))*env(t,.019)*.247
    for start,pitch,amp in [(.013,1.31,.26),(.052,1.137,.74),(.069,.719,.41),(.104,1.181,.244),
                            (.48,1.46,.354),(.506,1.53,.168),(.592,1.716,.072)]:
        add(a,start,metal(.231,pitch,.78),amp)
        add(a,start+.0017,knock(.254,.74*pitch,.316),amp)
    # Stick/slip in three pins at the same instantaneous speed.
    q=time(1.33)
    speed=np.sin(pi*q/1.33)
    strain=.331*noise(q,0,9.)+.188*noise(q,0,39.)+.112*tone(q,76.21)
    f=277.316+15.249*strain+78.156*speed
    end=np.clip(7.*speed,.0,1.)
    hinge=noise(q,352,1841)*.059+noise(q,92,859)*.119
    for m in [1.,1.128,2.139,2.86,3.966]:
        gain=(.397 if m<1.6 else .204)*u(.61,1.171)
        hinge+=gain*tone(q,m*f+.271*noise(q,0,15.))*np.clip(strain+.137,.0,.76)
    add(a,.091,hinge*end*(.517+.38*speed))
    for k in range(32):
        add(a,u(.089,1.387),metal(.11,u(.19,.587),.48),u(.017,.063))
    return cabin(a)

def bumper():
    t=time(1.533)
    y=.67*noise(t,73,314)*env(t,.104,.004)
    y+=.577*tone(t,97+46*np.exp(-61*t))*env(t,.097,.001)
    add(y,.001,knock(.721,.686,.734))
    for start,vol in [(.021,.375),(.083,.247),(.177,.19),(.224,.088)]:
        add(y,start,metal(.198,1.267,.761),vol)
    for freq in [117.63,221.86,469.17,663.11]:
        y+=tone(t,freq)*u(.109,.277)*env(t,.191,.013)
    return cabin(y)

def heel(shift):
    t=time(.923)
    y=knock(.62,.886*shift,.678)
    a=noise(t,57,478)*env(t,.026,.004)
    a+=.234*noise(t,137,2611)*env(t,.029,.017)
    add(a,.024,y,.77)
    add(a,u(.122,.201),knock(.451,1.23,.244))
    tail=noise(t,382,4512)*env(t,.081,.013)
    add(a,.023,tail,.106)
    return cabin(a)

if __name__=="__main__":
    for key,sample in [('cabincatch',catch()),('cabinstop',bumper()),('bootleft',heel(1.041)),('bootright',heel(.91))]:
        save(key,sample,.928)
        print(key,round(len(sample)/sr,3),round(20*np.log10(np.std(sample)/np.max(np.abs(sample))),2))
