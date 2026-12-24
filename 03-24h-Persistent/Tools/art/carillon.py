"""Original enamel face and blue route plates of the river station."""
from ink import *
def timeface():
    p=Paper(976,976,(0,0,0,0))
    c=488
    umber="#473928"
    p.ring(c,c,487,"#b79762",4,"#ead1a2")
    p.ring(c,c,442,"#705533",5)
    p.ring(c,c,331,"#ad8e5e",3)
    p.ring(c,c,322,"#907143",2)
    for i in range(12):
        t=radians(30*i-90)
        p.label(c+376*cos(t),c+376*sin(t)-2,str(i if i else 12),87,soot,"georgiab")
    p.line([(410,648),(566,648)],umber,2)
    p.label(c,616,"ЗАТОН",46,umber,"georgiab")
    p.label(c,675,"1962",33,umber,"georgia")
    # Anchor and two length scales
    p.ring(c,263,19,umber,7)
    p.line([(c,283),(c,382)],umber,11)
    p.line([(421,304),(555,304)],umber,8)
    p.arc(c,294,91,28,152,umber,12)
    p.poly([(393,314),(428,345),(395,357)],umber)
    p.poly([(582,314),(548,345),(582,357)],umber)
    return p.finish()

if __name__=="__main__":
    atlas("channel_labels",{
        "portdial":timeface(),
        "onward":nameplate(960,154,"ПРИЧАЛ    3    →","#155755",ivory,"arialbd",.753),
        "locker":nameplate(480,136,"СПАСАТЕЛЬНЫЙ","#1d4138",ivory,"arialbd",.436),
        "portway":nameplate(960,112,"Р Е Ч Н О Й    В О К З А Л","#145356",ivory),
        "toquay":nameplate(960,132,"К ПРИЧАЛАМ    ↑","#155755",ivory),
        "backtown":nameplate(960,132,"ВЫХОД В ГОРОД","#155755",ivory),
        "firstdock":nameplate(256,191,"1",red,ivory,"georgiab"),
        "seconddock":nameplate(256,191,"2",red,ivory,"georgiab"),
        "lastdock":nameplate(256,191,"3","#1e605b",ivory,"georgiab")
    },2048,1536)
