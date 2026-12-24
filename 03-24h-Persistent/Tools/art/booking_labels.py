"""Prints from the fictional inland waterway, set in two inks with hand corrections."""
from sheets import *
river="#3c7280"
forest="#829370"
sepia="#725130"
paper="#e7cda0"
sand="#c2a876"
signal="#b43018"
navy="#173b52"

def path(points,steps=10):
    pts=np.array([points[0]]+list(points)+[points[-1]],dtype=float)
    knots=[]
    for j in range(len(pts)-3):
        a,b,c,d=pts[j:j+4]
        for k in range(steps):
            t=k/steps
            v=b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*b-3*c+d-a)))
            knots.append(tuple(v))
    return knots+[points[-1]]

def route():
    p=Paper(958,1180,paper)
    rand=Random(867)
    # Patches of old forest, wooded slopes and sand spits.
    for i in range(125):
        u=rand.randrange(32,929)
        v=rand.randrange(37,1144)
        scale=rand.randrange(36,146)
        poly=[(u+cos(t)*rand.uniform(.52,1.21)*scale,v+.712*sin(t)*rand.uniform(.74,1.11)*scale)
              for t in (tau*k/13 for k in range(13))]
        p.poly(path([poly[-1]]+poly+[poly[0]],5),rand.choice(["#b1aa7a","#bdb484","#dcbf89","#d4b989"]))
        for k in range(17):
            x=u+rand.uniform(-.581,.581)*scale
            y=v+rand.uniform(-.364,.363)*scale
            p.line([(x-2.7,y+1),(x,y-3.1),(x+2.7,y+1)],"#94875f",.98)
    for x in range(45,955,87):p.line([(x,0),(x,1180)],"#b59f79",.9)
    for y in range(60,1180,87):p.line([(0,y),(958,y)],"#b59f79",.9)
    # Backwaters. The right-bank city is on the outside of an old bend.
    def water(points,w):
        curve=path(points,18)
        for width,colour in [(w+4,river),(w+1,"#e1c39a"),(w-1,"#73a3ac")]:
            p.line(curve,colour,width)
        return curve
    water([(44,0),(115,56),(157,173),(308,215),(294,301),(394,381),(455,488)],14)
    water([(0,720),(82,711),(133,765),(172,752),(204,748),(239,856)],19)
    water([(958,737),(918,708),(846,730),(801,682),(783,581),(636,572)],22)
    water([(129,1180),(190,1103),(216,1021),(282,949)],25)
    water([(548,0),(646,68),(648,154),(461,295)],17)
    water([(541,520),(512,621),(550,720),(491,802),(399,853)],21)
    course=[(833,-14),(729,62),(652,166),(523,193),(444,311),(394,337),
             (422,421),(531,453),(624,518),(636,582),(531,641),(457,756),
             (286,831),(230,868),(261,941),(442,1011),(555,1001),(666,1061),(711,1206)]
    path0=water(course,73)
    water([(398,422),(312,478),(285,543),(378,589),(457,521),(539,460)],21)
    for i in range(1900):
        pos=rand.choice(path0)
        x=pos[0]+rand.uniform(-23,23)
        y=pos[1]+rand.uniform(-22,22)
        p.line([(x-3,y),(x+4,y)],rand.choice(["#458891","#94bbc1","#72a2ae"]),1.2)
    for x,y,a,b in [(576,195,34,11),(597,489,18,8),(419,789,41,9),(281,833,24,7),
                        (336,978,27,8),(526,979,19,6),(736,37,29,6),(658,165,29,8)]:
        p.d.ellipse(p.xy([(x-a,y-b),(x+a,y+b)]),fill=sand,outline=river,width=3)
    # Service villages, roads and the old railway.
    roads=[[(0,316),(274,305),(358,363),(312,451),(175,549),(123,833),(118,958),(204,1030),(110,1190)],
            [(23,1148),(285,1089),(422,1096),(534,1149),(699,1135),(947,992)],
            [(959,240),(781,284),(621,306),(631,367),(754,484),(708,651),(733,709),(683,902),(724,1154)],
            [(925,983),(779,913),(655,844),(594,874),(489,923),(436,956)],
            [(149,642),(338,686),(433,694),(521,469),(572,310),(698,223),(921,182)],
            [(253,0),(239,117),(368,188),(441,275),(491,311),(599,307)]]
    for points in roads:
        pts=path(points)
        p.line(pts,sepia,4.2)
        p.line(pts,"#edcb89",2.4)
    rail=path([(321,1205),(228,1077),(193,988),(197,884),(253,773),(282,693),
               (287,589),(362,504),(461,394),(556,343),(713,326),(828,364),(992,348)],14)
    p.line(rail,soot,3.8)
    for a,b in zip(rail[::2],rail[1::2]):
        u=atan2(b[1]-a[1],b[0]-a[0])
        x,y=a
        p.line([(x-5*sin(u),y+5*cos(u)),(x+5*sin(u),y-5*cos(u))],soot,3.5)
    for j,(x,y) in enumerate([(273,313),(366,371),(761,278),(575,311),(219,1072),(174,854),
        (169,788),(696,217),(122,952),(378,694),(503,900),(575,875),(709,687),(109,698)]):
        for i in range(25 if j in [5,7] else 8):
            a=x+rand.randrange(-31,34)
            b=y+rand.randrange(-19,22)
            w=rand.randrange(5,16)
            p.box(a,b,a+w,b+rand.randrange(3,8),"#986947",soot,.93)
    stops=[(221,867,"ЗАТОН",125,832,39),(453,747,"Бакен",396,705,25),
           (628,574,"Луч",705,533,27),(489,438,"Мостовая",572,404,23),
           (444,308,"Ключи",375,262,24),(641,165,"ЖУРАВЛИ",760,201,36)]
    # Hand drawn dispatch line with numbered stops.
    pts=path([(221,867),(268,839),(361,802),(453,747),(535,642),(628,574),
            (602,501),(489,438),(407,396),(397,349),(444,308),(525,200),(641,165)],19)
    p.line(pts,"#edd6a6",9)
    p.line(pts,signal,5.6)
    for a,b in zip(pts[10::42],pts[11::42]):
        t=atan2(b[1]-a[1],b[0]-a[0])
        p.poly([clock_point(a,degrees(t)+q,r) for q,r in [(0,13),(130,11),(-130,11)]],signal)
    for i,(x,y,label,m,n,s) in enumerate(stops):
        p.ring(x,y,16,signal,6,paper)
        p.ring(x,y,6,signal,2,signal)
        if i in (0,5):
            p.ring(x,y,28,signal,3)
            p.ring(x-2,y+2,29,signal,1.2)
        width=1.894*len(label)*s*.186+14
        p.box(m-width,n-s*.7,m+width,n+s*.7,paper,r=6)
        p.label(m,n,label,s,navy,"bahnschrift")
    for x,y,t in [(141,419,"Лесной"),(765,795,"Устье"),(619,901,"Плёсы"),(393,1126,"Ветлы"),
                 (719,376,"Старая мельница"),(291,621,"Разлив"),(792,278,"Слобода"),(158,1097,"Переезд")]:
        p.label(x,y,t,23,soot,"timesi")
    p.box(34,39,416,190,paper,navy,3,7)
    p.label(224,78,"РЕЧНЫЕ ЛИНИИ",38,navy,"georgiab",span=353)
    p.line([(58,110),(394,110)],navy,2.1)
    p.label(224,143,"Северный плёс",35,sepia,"timesi")
    # Compass rose and scale.
    cx,cy=817,1022
    for radius in [51,54,67]:p.ring(cx,cy,radius,navy,2)
    for j in range(8):
        t=45.*j
        r=76 if j%2==0 else 47
        for sign in [-1,1]:
            p.poly([(cx,cy),clock_point((cx,cy),t,r),clock_point((cx,cy),t+sign*45.,18)],
                navy if sign==1 else paper,navy,1.4)
    for i,letter in enumerate("СВЮЗ"):
        p.label(*clock_point((cx,cy),90.*(i-1),91),letter,22,navy,"georgiab")
    p.label(502,1084,"0        5       10   км",22,soot,'georgiab')
    for j in range(4):p.box(386+j*39,1104,425+j*39,1114,soot if j%2==0 else paper,soot,2)
    p.line([(5,2),(5,1175),(951,1175),(951,5),(5,5)],sepia,8)
    p.border(navy,15,2,2)
    return distress(p.finish(),341)


def schedule():
    # An out-of-season timetable with the final crossing marked by the dispatcher.
    p=Paper(664,946,paper)
    p.border(sepia,14,3,2)
    p.border(sepia,23,1,1)
    p.label(332,59,"РАСПИСАНИЕ",58,navy,"georgiab")
    p.label(332,108,"ОТПРАВЛЕНИЕ  ИЗ  ЗАТОНА",29,navy,"bahnschrift")
    p.line([(33,139),(628,139)],navy,3)
    p.label(332,166,"осенняя навигация",29,sepia,"timesi")
    p.box(37,194,627,757,None,soot,3)
    for x in [142,389,528]:p.line([(x,194),(x,757)],soot,2)
    for x,label in [(92,"№"),(261,"Пристань"),(458,"Время"),(578,"Прич.")]:
        p.label(x,220,label,29,soot,"timesbd")
    rows=[("011","Ключи","7.15","2"),("023","Журавли","8.40","3"),
          ("026","Луч","9.20","1"),("032","Мостовая","10.25","2"),
          ("037","Бакен","11.10","1"),("043","Журавли","12.40","3"),
          ("049","Луч","14.00","1"),("053","Ключи","15.30","2"),
          ("071","Мостовая","16.20","2"),("082","Луч","17.10","1"),("087","Журавли","18.40","3")]
    for j,(num,destination,time,pier) in enumerate(rows):
        y=248+j*46
        p.line([(37,y),(627,y)],soot,1.3)
        p.label(91,y+24,num,26,soot,"consola")
        p.label(169,y+24,destination,34,navy,"timesbd","lm")
        p.label(458,y+24,time,32,soot,"consolab")
        p.label(577,y+24,pier,29,navy,"consolab")
    p.label(336,788,"Посадка открывается за 10 минут",29,sepia,"timesi",span=554)
    p.label(334,819,"до отхода судна",27,sepia,"timesi")
    for j,r in enumerate([1.,1.037]):
        p.line([(338+r*cos(t)*304,733+r*sin(t)*36+cos(t)*(-4.1+j)) for t in (tau*k/81 for k in range(83-j*21))],signal,4)
    for i in [3,5,8,9]:
        y=271+i*46
        p.line([(52,y+14),(254,y-9),(601,y-7)],signal,4.4)
    p.label(329,878,"87-й идёт без остановок!",39,signal,"ariali",span=561)
    return distress(p.finish(),87)

def tag():
    p=Paper(245,362,paper)
    p.border(navy,8,4,8)
    p.box(11,54,234,103,navy)
    p.label(122,79,"БАГАЖ",33,ivory,"bahnschrift")
    p.label(122,141,"ЗАТОН",43,navy,"bahnschrift")
    p.label(122,182,"ЖУРАВЛИ",35,navy,"bahnschrift")
    p.line([(19,206),(226,206)],navy,2)
    p.label(121,242,"РЕЙС  087",30,soot,"consolab")
    p.label(121,299,"№ 65",51,signal,"timesi")
    return distress(p.finish(),65)

def passage(words="К ПРИЧАЛАМ"):
    p=Paper(970,169,"#164465")
    p.border(ivory,11,4,11)
    p.label(409,83,words,111,ivory,"bahnschrift",span=715)
    p.poly([(803,66),(868,66),(868,40),(928,84),(868,128),(868,103),(803,103)],ivory)
    return p.finish()

if __name__=="__main__":
    atlas("booking_labels",{
        "basin":route(),"dispatch":schedule(),"consigned":tag(),"port_arrow":passage(),
        "cashdesk":nameplate(489,112,"КАССА  № 1",navy,ivory,"bahnschrift",.685,3),
        "closed":nameplate(512,128,"ЗАКРЫТО",red,ivory,"bahnschrift",.682,3),
        "controlroom":nameplate(739,112,"СПРАВОЧНАЯ",navy,ivory,"bahnschrift",.751,3),
        "tohome":passage("В ГОРОД")
    },2048,1600)
