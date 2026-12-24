"""Hand to hand, leather creasing under a load, wet sleeves."""
from keepers_sound import *
def clasp():
    t=time(2.831)
    y=.231*tone(t,63.41+75.*np.exp(-t*48.))*env(t,.061,.00311)
    y+=noise(t,42,343)*env(t,.034,.004)*.511+noise(t,747,1971)*env(t,.022,.006)*.391
    for start,length,level in [(.031,.21,.671),(.093,.549,.741),(.287,.112,.652),(.381,.741,.317),(.972,.397,.317),(1.393,.903,.217)]:
        add(y,start,rub(length),level)
    for i,level in [(.119,.121),(.742,.068),(.839,.076),(.977,.043)]:
        add(y,i,metal(.114,1.341,.71),level)
    return y
if __name__=="__main__":save("holdfast",clasp(),.923)
