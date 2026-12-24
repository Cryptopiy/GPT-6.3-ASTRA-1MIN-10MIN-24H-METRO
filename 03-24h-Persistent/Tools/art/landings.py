"""Hand-drawn prints and civil service instructions for the pump room."""
from ferries import *
rust='#a6351f';petrol='#224754';teal='#478172';buff='#e4c792';orange='#d96a31'
def lightning():
    p=Paper(468,468,'#ebd3a1')
    p.border('#4a2d21',8,6,26)
    p.border('#8b4930',21,2,18)
    p.poly([(237,53),(327,53),(213,217),(318,176),(207,376),(249,355),(166,433),(160,327),(183,366),(245,246),(125,291)],rust)
    for x in [46,425]:
        for y in [46,425]:
            p.ring(x,y,7,soot,3,dark)
            p.ring(x,y,15,'#af825c',3)
    return p.finish()

def poster():
    # A two-colour relief print of the port, the arch and a patient aboard.
    p=Paper(496,714,buff)
    p.box(17,17,479,566,petrol)
    p.ring(334,280,142,orange,2,orange)
    for x in [251,263,275,287,299,311,323,335,347,359]:
        p.line([(x,138),(x-34,426)],petrol,1)
    for i in range(5):p.line([(17,395+i*21),(478,368+i*21)],teal,7)
    for j in range(17):
        x=j*29+12
        if x>460:break
        p.line([(x,404),(x+18,401)],buff,4)
        p.line([(x+7,411),(x+27,407)],buff,1)
    p.poly([(17,352),(83,301),(143,320),(182,299),(231,330),(257,321),(278,368),(370,341),(406,315),(478,309),(478,399),(17,417)],petrol)
    for (x,y,w) in [(47,252,11),(77,241,24),(121,191,9),(153,266,16),(192,252,22),(384,313,32),(417,262,24),(456,297,9)]:
        p.box(x,y,x+w,346,petrol)
        for k in range(3):
            p.box(x+3,y+5+9*k,x+6,y+9+k*9,orange)
    p.poly([(17,357),(51,351),(94,464),(17,492)],teal)
    p.poly([(373,353),(417,341),(478,362),(478,422),(431,431),(400,406)],teal)
    for x in [54,394]:
        p.box(x-13,271,x+13,399,petrol)
        p.line([(x-16,333),(x+15,330)],buff,6)
    for y in [301,317]:
        p.line([(17,y+40),(478,y)],buff,5)
    pts=[(x,288-88*sin(pi*(x-54)/340)+40*(479-x)/461) for x in range(54,395,4)]
    p.line(pts,buff,7)
    for x,y in pts[::4]:p.line([(x,y),(x,301+40*(479-x)/461)],buff,2)
    for i in range(6):
        x=136+i*55;y=503-i*9
        p.line([(x-29,y),(x+17,y-5)],orange,3)
    p.poly([(74,468),(403,417),(379,458),(141,511),(96,506)],rust)
    p.line([(97,474),(401,425)],buff,9)
    p.poly([(156,450),(150,410),(322,380),(327,421)],buff)
    for j in range(7):
        x=165+j*22;y=417-j*3.7
        p.box(x,y,x+12,y+16,petrol)
    p.poly([(299,386),(293,354),(354,348),(358,403),(328,411),(322,381)],buff)
    p.box(305,359,346,370,petrol)
    p.box(342,315,346,359,buff)
    p.poly([(342,314),(291,327),(298,347),(342,336)],buff)
    p.box(309,328,328,333,rust);p.box(316,321,321,341,rust)
    p.label(47,66,'БОЛЬШАЯ',64,buff,'bahnschrift','lm')
    p.label(45,133,'ВОДА',90,buff,'bahnschrift','lm')
    p.label(244,608,'ПРОВЕРЬ ЗАТВОР',59,rust,'bahnschrift',span=456)
    p.line([(23,649),(471,649)],rust,4)
    p.label(248,674,'Сохрани жизнь тем, кто внизу',28,petrol,'arialbd',span=449)
    return p.finish()

def register(n=1):
    p=Paper(414,574,'#d7c096' if n else '#e4d2ab')
    p.label(203,31,'ВОДООТЛИВНАЯ СЛУЖБА',26,soot,'bahnschrift')
    p.line([(22,55),(387,55)],soot,3)
    p.label(24,78,'ОБХОД   /   14  ОКТЯБРЯ' if n else 'ВЫПИСКА    /    ПРИКАЗ  72',23,rust,'consolab','lm')
    if n:
        for i,col in enumerate([20,145,231,314,391]):
            p.line([(col,103),(col,442)],soot,2)
        for i in range(13):
            y=103+i*28
            p.line([(20,y),(391,y)],soot,2)
            for x in [25,150,236,319]:
                if i==12:continue
                msg='КЛАПАН' if i==0 else f'У/{i+11} – {i%3+1}'
                if x!=25:msg=str((2*i+6)%24)+' ч' if i else str((x-149)//82+1)
                if i>=9 and x!=25:continue
                p.label(x,y+15,msg,16,soot if x==25 or i==0 else petrol,'consolab' if x==25 or i==0 else 'ariali','lm')
        p.label(205,479,'Работает только ручной пуск',25,petrol,'ariali')
        p.label(204,521,'Сдал смену в   _____ ч   _____ мин',21,soot,'consolab')
    else:
        for j in range(3):
            y=124+138*j
            p.label(21,y,['По сигналу тревоги','После эвакуации','При отказе реле'][j],23,soot,'consolab','lm')
            paragraphs=[[
                "Старшему смены надлежит открыть",
                "путь к третьему причалу. Детей",
                "вывести через щитовую первыми,",
                "больных отправить на дрезине."],[
                "Закрыть затвор № 3 со стороны",
                "путей. Слить воду из галереи.",
                "Ожидать на связи. В шум машин",
                "слышно только двойной гудок."],[
                "Включить насосы вручную.",
                "Затвор откроется после",
                "прогрева обмотки.",
                "Диспетчер   М. Муров"]]
            for i,sentence in enumerate(paragraphs[j]):
                p.label(23,y+24+i*21,sentence,18,soot,'consola','lm',span=365)
        p.ring(293,488,58,teal,5)
        p.ring(293,488,50,teal,2)
        p.label(293,487,'УПС',32,teal,'bahnschrift')
    return p.finish()

def tag():
    p=Paper(608,251,'#1c3833')
    p.border(cream,7,4,10)
    p.label(298,59,'ЩИТОВАЯ',78,cream,'bahnschrift')
    p.line([(27,109),(584,109)],cream,3)
    p.label(325,152,'ПИТАНИЕ ВОРОТ',48,cream,'bahnschrift',span=408)
    p.label(326,206,'РУБИЛЬНИК 06',46,cream,'bahnschrift',span=412)
    p.poly([(27,178),(76,130),(76,156),(106,156),(106,199),(76,199),(76,225)],cream)
    return p.finish()

def main():
    atlas('landing_ink',dict(
        bolt=lightning(),flood=poster(),service=register(),order=register(0),working=tag(),
        shield=nameplate(588,99,'ЗАТВОР   03',petrol,cream,'bahnschrift',.73,3),
        escape=nameplate(780,122,'НА ПОВЕРХНОСТЬ',petrol,cream,'bahnschrift',.726,3),
        shutdown=nameplate(522,145,'ЗАКРЫТО',rust,cream,'bahnschrift',.748,4),
        air=nameplate(470,71,'ВЕНТИЛЯЦИЯ   •   Б',cream,petrol,'bahnschrift',.643,3),
        inspection=nameplate(580,113,'СЛУЖЕБНЫЙ ПРОХОД',cream,soot,'bahnschrift',.716,3),
        relay_no=nameplate(385,151,'РП–06',soot,cream,'consolab',.74,2),
        danger_small=nameplate(286,80,'380 В',rust,cream,'bahnschrift',.743,3),
        carbon=nameplate(254,102,'ОБР.',soot,cream,'bahnschrift',.619,3),
        hot=nameplate(254,102,'ПАР',rust,cream,'bahnschrift',.698,3),
        depth=nameplate(510,132,'– 7,00 м',petrol,cream,'bahnschrift',.687,4),
        reserve=nameplate(478,124,'РЕЗЕРВ',petrol,cream,'bahnschrift',.67,4),
    ),2048,2048)
if __name__=="__main__":main()
