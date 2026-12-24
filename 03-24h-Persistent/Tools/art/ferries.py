"""Print shop for the municipal harbour and train service."""
from ink import *

cream='#f2d5a5';paper='#e0c596'; cobalt='#244957'; mint='#48877c'
def transit():
    p=Paper(864,328,cream)
    p.border(cobalt,8,4,0)
    p.label(34,39,'ЗАТОНСКАЯ',51,soot,'bahnschrift','lm')
    p.label(830,41,'СХЕМА ЭВАКУАЦИИ',38,red,'bahnschrift','rm')
    route=[(23,265),(112,264),(202,213),(257,213),(371,250),(401,250),(537,169),(621,164),(711,104),(840,92)]
    width=38
    p.line(route,"#538495",width)
    for i in range(24):
        x=rng.randint(12,847);y=rng.randint(72,310)
        length=rng.randint(15,102)
        p.line([(x,y),(min(x+length,843),y)],'#99683b',.748)
    stations=[(79,180),(211,180),(273,131),(423,131),(486,197),(644,197),(742,134)]
    p.line(stations,cream,23)
    p.line(stations,soot,11)
    for (x,y) in stations:
        p.ring(x,y,13,soot,6,cream)
    p.ring(79,180,22,red,4)
    for i in range(4):
        x=742+21*i;p.box(x-5,123,x+8,144,cobalt)
    p.box(780,157,795,179,cobalt)
    p.poly([(739,181),(826,181),(815,194),(749,194)],cobalt)
    p.label(43,121,'Вы здесь',29,red,'arialbd','lm')
    p.poly([(69,143),(90,143),(79,153)],red)
    p.label(358,98,'Галерея',29,soot,'arialbd')
    p.label(572,229,'Набережная',29,soot,'arialbd')
    p.label(827,268,'Старый мост',43,red,'bahnschrift','rm')
    p.label(35,292,'ПАРОМ   •   ПРИЧАЛ  № 3',30,cobalt,'bahnschrift','lm')
    p.line([(427,290),(815,290)],cobalt,3)
    return p.finish()

def arrow(side=1,col=cream):
    p=Paper(480,226,(0,0,0,0))
    def pts(a):return [(240+x*side,113+y) for x,y in a]
    p.poly(pts([(-231,-24),(100,-24),(38,-94),(110,-94),(230,0),(110,94),(38,94),(100,24),(-231,24)]),col)
    return p.finish()

def machine_ticket(n=3,lost=False):
    p=Paper(306,400,'#d7c095' if lost else '#f7d8a0')
    p.ring(153,26,12,soot,3,'#462d1b')
    p.border(soot,6,1,1)
    p.label(153,57,'РЕЧНОЙ ПОРТ  /  ЗАТОН',21,soot,'bahnschrift')
    p.label(153,87,'ТАЛОН НА ПОСАДКУ',24,soot,'bahnschrift')
    p.line([(22,111),(282,111)],soot,2)
    for i,data in enumerate(['ПРИЧАЛ','РЕЙС','МАШИНА','БРИГАДА','ПРИМЕЧАНИЕ']):
        y=142+i*34
        p.label(22,y,data,15,soot,'consolab','lm')
        p.line([(22,y+12),(278,y+12)],soot,1)
    p.label(164,136,'03',29,cobalt,'ariali')
    p.label(162,170,'18.40',24,cobalt,'ariali')
    p.label(169,207,'Б-12',20,cobalt,'ariali')
    p.label(158,236,'В',20,cobalt,'ariali')
    p.label(30,322,f'№   0120{n:02d}',22,red,'consolab','lm')
    p.ring(231,313,43,red,4)
    p.ring(231,313,38,red,1)
    p.label(232,311,'ЗП',32,red,'bahnschrift')
    for i in range(24):
        p.line([(12+i*12,366),(18+i*12,366)],dark,2)
    p.label(153,381,'СОХРАНЯТЬ ДО КОНЦА ПОЕЗДКИ',13,dark,'consolab')
    return p.finish()

def destination(text,left=False,invert=False):
    bg,fg=(cream,cobalt) if invert else ("#213e3b",cream)
    p=Paper(780,176,bg)
    p.border(fg,7,5,11)
    p.label(458 if left else 324,87,text,109,fg,'bahnschrift',span=551)
    a=arrow(-1 if left else 1,fg).resize((156*FAC,87*FAC),Image.Resampling.LANCZOS)
    p.im.alpha_composite(a,(FAC*(25 if left else 593),44*FAC))
    return p.finish()

def warning():
    p=Paper(472,320,cream)
    p.border(red,8,4,5)
    p.label(238,49,'В Н И М А Н И Е',41,red,'arialbd',span=412)
    p.line([(28,79),(444,79)],red,3)
    for i,text in enumerate(['После второго гудка','ворота будут закрыты.','Кто остался на станции,','подайте красный сигнал','с третьего причала.']):
        p.label(236,113+i*41,text,30,soot,'consolab',span=416)
    return p.finish()

def evac():
    p=Paper(358,414,'#f3d9ac')
    p.border(soot,8,2,1)
    p.label(178,37,'САНИТАРНЫЙ ПОЕЗД',28,soot,'bahnschrift')
    p.label(177,68,'ПУТЕВОЙ ЛИСТ',26,red,'bahnschrift')
    p.line([(25,88),(331,88)],soot,1)
    for i,data in enumerate(['Выезд:   17 ч 45 мин','Состав:  03-017','Маршрут:  Старый мост','Прибыло на пристань     ','Посажено      64 чел.','Осталось       1 чел.','Дежурный   ______________']):
        y=i*34+116
        p.label(25,y,data,19,soot,'consolab','lm')
        p.line([(25,y+13),(331,y+13)],soot,.75)
    p.label(173,366,'Не ждать. Закрою затвор.',23,cobalt,'ariali')
    return p.finish()
def main():
    atlas('transport',dict(
        diagram=transit(),arrow_r=arrow(),arrow_l=arrow(-1),
        boarding=machine_ticket(),boarding2=machine_ticket(4,True),manifest=evac(),
        substation=destination('ЩИТОВАЯ'),substationL=destination('ЩИТОВАЯ',True),
        togate=destination('НАВЕРХ'),toport=destination('К ПРИЧАЛУ',False,True),
        train_no=nameplate(472,108,'03 – 017','#203f42',cream,'bahnschrift',.79,4),
        train_title=nameplate(786,114,'САНИТАРНЫЙ ПОЕЗД',cream,red,'bahnschrift',.72,4),
        firstaid=nameplate(432,106,'МЕДПУНКТ',red,cream,'bahnschrift',.66,4),
        last_call=warning(),
        close=nameplate(482,107,'ПРОХОД ЗАКРЫТ',red,cream,'bahnschrift',.75,4),
        door_notice=nameplate(542,50,'НЕ ПРИСЛОНЯТЬСЯ',cream,soot,'consolab',.69,2),
        car_tag=nameplate(672,67,'ЛИНИЯ  3     •     ЗАТОНСКАЯ    —    ПОРТ',cobalt,cream,'bahnschrift',.63,3)
    ),2048,2048)
if __name__=="__main__":main()
