"""Old transit company type and map, painted on card and lithographed paper."""
from ink import *

def route():
    paper=Paper(936,304,"#eadab6")
    blue="#24434b"
    paper.box(0,0,936,68,blue)
    paper.label(66,41,"7",62,ivory,'bahnschrift')
    paper.label(450,38,"ВАГОННОЕ ДЕПО    —    ПРИЧАЛ",40,ivory,'bahnschrift')
    paper.label(851,38,"23 мин",25,ivory,'arialbd')
    paper.line([(88,188),(851,188)],red,15)
    for i,station in enumerate(["Депо","Ул. Вязов","Сады","Затон","Шлюзы","Причал"]):
        x=88+i*153
        paper.ring(x,188,23 if i not in (0,5) else 28,red,9,"#fdf2d9")
        paper.label(x,129 if i%2 else 245,station,33,blue,'bahnschrift',span=157)
        if i==3:
            paper.box(x-55,227,x+55,271,red,r=9)
            paper.label(x,250,"М",37,ivory,'arialbd')
    paper.border(blue,4,5,0)
    return paper.finish()

def warning():
    a=Paper(610,301,"#dbcbab")
    a.border(soot,6,5,1)
    a.label(305,48,"УВАЖАЕМЫЕ ПАССАЖИРЫ",36,red,"bahnschrift",span=554)
    a.line([(49,81),(556,81)],red,3)
    a.label(305,128,"С  16  ОКТЯБРЯ  МАРШРУТ  № 7",35,soot,"bahnschrift",span=543)
    a.label(305,178,"СЛЕДУЕТ ТОЛЬКО ДО ШЛЮЗОВ",36,soot,"bahnschrift",span=534)
    a.label(305,247,"К причалу проходите через двор 17а",28,red,"ariali",span=569)
    return a.finish()

def fleet(n):
    p=Paper(413,138,(0,0,0,0))
    p.label(206,71,n,146,ivory,"bahnschrift",span=402)
    return p.finish()

def main():
    shades="#d9cdb1";indigo="#202930"
    d=dict(route_seven=route(),changes=warning(),fleet705=fleet("705"),fleet712=fleet("712"),
           seven=nameplate(334,238,"7",shades,indigo,'bahnschrift',.972,0),
           to_pier=nameplate(938,206,"П Р И Ч А Л",shades,indigo,'bahnschrift',.728,0),
           to_depot=nameplate(938,206,"В  П А Р К",shades,indigo,'bahnschrift',.728,0),
           fare=nameplate(398,109,"4   КОП.",ivory,red,"bahnschrift",.723,4),
           disembark=nameplate(419,95,"В Ы Х О Д",red,ivory,"bahnschrift",.785,3),
           embark=nameplate(419,95,"В Х О Д",patina,ivory,"bahnschrift",.785,3))
    atlas("trolleyink",d,2048,1024)
if __name__=="__main__":main()
