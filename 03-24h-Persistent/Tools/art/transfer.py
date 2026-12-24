"""An original transfer coupon with a river tram, overprinted control number and
offset guilloche. The paired digit sums are the same, an old conductor's omen."""
from ink import *

def ticket():
    c='#1d5957'
    f='#337369'
    base='#e7d29a'
    sub='#bfbd86'
    serial='#9b3227'
    p=Paper(1116,526,base)
    for i in range(-9,55):
        p.line([(x,round(16*i+33*sin(.031*x+.394*i)+26*cos(.013*x))) for x in range(-3,1128,4)],sub,1.3)
    for i in range(7):
        pts=[(263+142*cos(j*.022)+i*2*cos(j*.196),245+118*sin(j*.022)+i*2*sin(j*.196)) for j in range(1000)]
        p.line(pts,'#c7bd7d',1.06)
    p.box(41,32,1075,492,None,c,5,11)
    p.box(49,39,1067,486,None,c,2,7)
    p.line([(418,39),(418,486)],c,3)
    p.line([(411,39),(411,486)],c,3)
    for y in [13,512]:
        for x in range(9,1116,21):p.line([(x,y),(x+11,y)],f,2)
    # River interchanging routes and the barred quayside tower.
    p.label(224,90,"ЗАТОН",77,c,"bahnschrift",span=291)
    p.label(224,147,"ГОРОДСКИЕ ЛИНИИ",27,c,"bahnschrift",span=323)
    for i in range(3):
        y=364+i*18
        p.line([(x,y+6*cos(x*.094)) for x in range(80,373,3)],c,5)
    p.poly([(78,294),(375,294),(350,347),(132,347)],c)
    p.poly([(112,283),(139,241),(332,241),(346,283)],c)
    for i in range(6):
        x=151+28*i
        p.box(x,252,x+16,277,base)
    p.poly([(157,234),(179,209),(295,209),(310,234)],c)
    p.box(213,169,221,213,c)
    p.poly([(221,171),(281,182),(221,191)],serial)
    p.box(196,215,282,227,base)
    p.line([(208,215),(208,227)],f,5)
    p.line([(264,215),(264,227)],f,5)
    p.label(225,448,"ОТДЕЛ КОНТРОЛЯ",31,c,"bahnschrift",span=294)
    p.label(739,83,"Т Р О Л Л Е Й Б У С",56,c,"bahnschrift",span=589)
    p.line([(468,126),(1012,126)],c,3)
    p.label(570,193,"БИЛЕТ",49,c,'arialbd')
    p.label(570,243,"серия  ЗН",32,c,'consolab')
    p.line([(714,148),(714,277)],c,3)
    p.label(796,216,"4",137,c,"bahnschrift")
    p.label(935,231,"КОП.",54,c,"bahnschrift")
    p.line([(468,294),(1012,294)],c,3)
    p.label(730,341,"СОХРАНИТЕ ДО КОНЦА ПОЕЗДКИ",31,c,'bahnschrift',span=565)
    for i,t in enumerate('705426'):
        x=534+i*78+(9 if i>2 else -9)
        p.label(x,418+rng.randint(-3,3),t,98,serial,'consolab')
    for s in (-1,1):
        for i in range(22):
            p.ring(558+s*558,11+24*i,6,(0,0,0,0),1,(0,0,0,0))
    return p.finish()

if __name__=="__main__":
    ticket().save(src/'transfer.png')
