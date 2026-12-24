"""Hand-painted name, swallow and registry marks for the harbour launch."""
from ink import *

cream='#f3dfb2'; green='#264b4b'
def emblem(p,x,y,h):
    def xy(pts):
        return [(x+u*h,y+v*h) for u,v in pts]
    # Forked tail, swept right wing, a white mark on the throat.
    bird=[(-.746,-.482),(-.577,-.463),(-.322,-.412),(-.021,-.297),(.217,-.113),(.319,-.09),(.474,-.112),
          (.531,-.159),(.635,-.162),(.692,-.136),(.813,-.159),(.69,-.084),(.657,-.044),
          (.523,.012),(.356,.067),(.21,.214),(.027,.373),(-.193,.489),(-.408,.532),
          (-.291,.461),(-.112,.294),(-.009,.122),(-.189,.099),(-.542,.163),(-.873,.272),
          (-.414,.066),(-.924,.061),(-.513,.01),(-.069,-.051),(-.261,-.228),(-.496,-.373)]
    p.poly(xy(bird),cream)
    p.ring(x+h*.621,y-h*.128,h*.017,green,.51,green)
    for i in range(3):
        q=-.33+.068*i
        p.line(xy([(q,.518-.028*i),(-.13+.051*i,.241-.041*i)]),green,.78)
def name():
    p=Paper(1896,198,(0,0,0,0))
    line="ЛАСТОЧКА"
    for i,c in enumerate(line):
        p.label(119+187*i,94,c,204,cream,"georgiai","mm",189,2.)
    emblem(p,1722,94,174)
    return p.finish()
def tail():
    p=Paper(512,416,(0,0,0,0))
    body=[(256+(.415 if i%2 else 1.)*206*cos(i*pi/5-pi/2),208+(.415 if i%2 else 1.)*206*sin(i*pi/5-pi/2)) for i in range(10)]
    p.poly(body,cream)
    return p.finish()
def ensign():
    p=Paper(848,384,(0,0,0,0))
    p.poly([(1,1),(839,1),(678,192),(839,383),(1,383)],'#ae2e20')
    p.box(1,1,39,383,cream)
    p.line([(54,21),(755,21),(595,191),(755,361),(54,361)],"#d4aa63",7)
    emblem(p,263,191,211)
    p.label(517,194,"87",102,cream,"georgiab")
    return p.finish()
if __name__=="__main__":
    atlas("swallow_type",{
        "ferry_hull":name(),"pipe_star":tail(),"ensign":ensign(),
        "ferry_board":nameplate(960,224,"ЗАТОН  •  ЖУРАВЛИ",cream,green,"arialbd",.441,7),
        "route_087":nameplate(348,216,"087",cream,soot,"arialbd",.783,4),
        "registry":nameplate(646,136,"ЗТ — 087  •  1962",green,cream,"consolab",.664,3),
        "transom":nameplate(804,126,"Л А С Т О Ч К А",(0,0,0,0),cream,"georgiai",.968,0),
        "family":nameplate(498,94,"З А Т О Н",(0,0,0,0),cream,"georgiab",.789,0)
    },2048,1024)
