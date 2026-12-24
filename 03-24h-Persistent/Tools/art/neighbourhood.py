"""Print shop drawings for the old workers' estate."""
from ink import *

enamel='#132f43'
paper='#eddcbb'
blued='#264653'
sienna='#96402a'

def pier():
    p=Paper(434,618,'#c7c1ae')
    p.label(217,51,'ОБЪЯВЛЕНИЕ',53,red,'bahnschrift',span=377)
    p.line([(29,102),(406,102)],red,8)
    p.label(217,151,'Нижний затон',43,soot,'arialbd')
    for j,line in enumerate(['Пассажиры с детьми','ожидают отправления','в санитарном поезде.','На станции оставаться','после второго гудка','ЗАПРЕЩЕНО.']):
        p.label(213,215+39*j,line,29,soot,'arialbd' if j==5 else 'arial',span=369)
    p.box(24,448,410,514,enamel)
    p.label(217,484,'ПРИЧАЛ № 3   •   18.40',35,ivory,'bahnschrift',span=350)
    p.label(213,550,'Сбор у речного вокзала',26,soot,'arialbd')
    p.label(212,585,'Возьмите документы и тёплые вещи',21,red,'bahnschrift')
    return p.finish()

def strips():
    p=Paper(302,410,"#e8d2ac")
    p.label(151,38,'ВЫВЕЗУ',52,blued,'bahnschrift')
    p.label(151,91,'НА ДРУГОЙ БЕРЕГ',31,soot,'arialbd',span=274)
    p.line([(24,127),(278,127)],blued,4)
    for j,text in enumerate(['Две перевозки в сутки','до ледостава. Лодка','с мотором, тент.','Звонить вечером.']):
        p.label(151,159+j*27,text,23,soot,'arial',span=284)
    p.label(151,285,'31 – 02 – 17',43,blued,'consolab')
    p.line([(8,317),(294,317)],soot,3)
    for i in range(6):
        x=6+48*i
        p.line([(x,318),(x,411)],soot,1)
        p.label(x+23,338,'31',20,blued,'consolab')
        p.label(x+23,365,'02',20,blued,'consolab')
        p.label(x+23,392,'17',20,blued,'consolab')
    return p.finish()

def stage():
    p=Paper(378,512,'#e1c98d')
    p.label(189,35,'ДОМ РЕЧНИКОВ',41,red,'bahnschrift',span=322)
    p.box(27,62,351,306,blued)
    p.ring(189,184,92,red,2,red)
    p.poly([(134,213),(139,147),(198,147),(215,113),(234,113),(243,216)],ivory)
    p.poly([(54,208),(337,208),(279,262),(108,265)],soot)
    p.poly([(26,259),(103,271),(184,251),(264,278),(352,242),(352,306),(26,306)],enamel)
    p.label(189,350,'ПОСЛЕДНИЙ',49,soot,'bahnschrift')
    p.label(189,416,'РЕЙС',82,soot,'bahnschrift')
    p.label(189,476,'20 ОКТЯБРЯ    •    ВХОД СВОБОДНЫЙ',22,red,'consolab',span=325)
    return p.finish()

def main():
    signs={}
    for address in ['14','16','17а','18','19','20','21','22','24']:
        signs['address'+address]=nameplate(268,181,address.upper(),enamel,'#f3eddd','bahnschrift',.828,5)
    signs.update(dict(ferryhours=pier(),ad_skiff=strips(),evening=stage(),
             lower=nameplate(963,162,'НИЖНЯЯ НАБЕРЕЖНАЯ',enamel,'#f3eddd','bahnschrift',.641,5),
             foyer=nameplate(371,137,'кв. 1 – 20',enamel,ivory,'arialbd',.621,4),
             postrooms=nameplate(561,112,'ПОЧТА   /   ОТДЕЛЕНИЕ  3',blued,paper,'consolab',.582,4)))
    for i in range(1,21):
        signs['box'+str(i)]=nameplate(57,30,str(i),'#cec19c',soot,"consolab",.87,0)
    atlas("neighbours",signs,2048,1536)
if __name__=="__main__":main()
