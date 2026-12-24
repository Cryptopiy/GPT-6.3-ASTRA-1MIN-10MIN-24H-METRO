"""Old enamel signs at the two decision points on the road to pier three."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from patterns import *
colors.update(dict(bluesign='214f55',striped='d7c6a9',tarblack='23282a'))
WIDTH,HEIGHT=3.517,.839
def rivet(b,p,normal=Z,r=.018):
    b.tube(p,p+.005*normal,r,'nut',12,bevel=.0017)
    b.tube(p+.005*normal,p+.014*normal,r*.69,'edgeiron',6,bevel=.0023)
def board():
    b=Part("Quay")
    rolled(b,O,X,Y,WIDTH,HEIGHT,.036,.044,"bluesign",steps=7)
    pressed(b,O,X,Y,WIDTH-.016,HEIGHT-.016,.028,[(.008,.016,.25),(.005,.031,1.),(.001,.036,.49),(-.009,.036,.64),(-.012,.025,.02)],"bluesign")
    for x in [-1.688,-.935,.935,1.688]:
        for y in [-.357,.357]:rivet(b,V((x,y,.025)))
    # Rolled channels on the plain back, small clips and insulating washers.
    for y in [-.24,.24]:
        b.box((0,y,-.041),(3.34,.073,.038),"galvanized",.004)
        for k in (-1,1):
            b.box((0,y+k*.033,-.074),(3.342,.009,.038),"edgeiron",.0022)
        for x in (-1.59,-1.06,0,1.06,1.59):rivet(b,V((x,y,-.057)),-Z,.019)
    for x in (-1.428,1.428):
        b.box((x,.0,-.093),(.063,.676,.032),"galvanized",.003)
    return b
def post():
    b=Part("Footway")
    for x in [-.964,.964]:
        z=-.158
        base=V((x,-2.682,z))
        b.tube(base,(x,.347,z),.059,"striped",18,bevel=.005)
        b.tube((x,.34,z),(x,.369,z),.065,"edgeiron",14,bevel=.008)
        for j in range(3):
            b.tube((x,-2.411+.563*j,z),(x,-2.147+.563*j,z),.0608,"tarblack",18)
        b.tube(base,(x,-2.164,z),.091,"edgeiron",16,r2=.074,bevel=.006)
        for y in (-.24,.24):
            p=V((x,y,-.13))
            b.box(p,(.243,.084,.061),"nut",.006)
            b.box((x,y,-.23),(.229,.063,.029),"edgeiron",.007)
            for s in (-1,1):
                q=V((x+s*.084,y,-.083))
                b.tube(q,q-Z*.19,.01,"galvanized",10,bevel=.002)
                rivet(b,q-Z*.161,-Z,.019)
    return b
def hanger():
    b=Part('Suspend')
    for s in (-1,1):
        p=V((1.164*s,1.048,-.184))
        # Two half bands and ears gripping the lower face of the steam main.
        pts=[(p+Y*cos(i*tau/32)*.347+Z*sin(i*tau/32)*.347,.021) for i in range(33)]
        b.sweep(pts,"edgeiron",8,up=X,caps=False,closed=True)
        for k in (-1,1):
            c=p+Z*.358*k
            b.box(c,(.144,.049,.169),"edgeiron",.007)
            for l in (-1,1):rivet(b,c+Z*k*.029+X*l*.037+Y*.023,Y,.019)
        b.box((p.x,.517,-.178),(.073,.528,.057),"galvanized",.005)
        b.box((p.x,.156,-.113),(.094,.679,.069),"iron",.005)
        for y in (-.241,.244,.382,.619):
            rivet(b,V((p.x,y,-.163 if y<.49 else -.214)),-Z,.022)
    return b
def terminus():
    b=Part('BusStop')
    w,h=.643,.794
    rolled(b,O,X,Y,w,h,.036,.027,"bluesign")
    pressed(b,O,X,Y,w-.016,h-.016,.027,[(.009,.008,.23),(.002,.021,.84),(-.006,.023,.24),(-.01,.013,.26)],"bluesign")
    b.tube((.0,-3.173,-.08),(.0,.449,-.08),.049,'striped',14,bevel=.004)
    b.tube((.0,.432,-.08),(.0,.472,-.08),.052,'galvanized',14,bevel=.01)
    b.tube((.0,-3.123,-.08),(.0,-2.246,-.08),.072,'edgeiron',14,r2=.056,bevel=.006)
    for j in range(4):
        b.tube((.0,-2.128+.462*j,-.08),(.0,-1.899+.462*j,-.08),.05,'tarblack',14)
    for y in [-.34,.34]:
        for x in [-.261,.261]:rivet(b,V((x,y,.018)),Z,.015)
        b.box((0,y,-.043),(.574,.057,.044),"edgeiron",.005)
        b.box((0,y,-.124),(.169,.047,.034),"iron",.004)
        for x in [-.062,.062]:
            b.tube((x,y,-.018),(x,y,-.16),.009,"galvanized",7)
            rivet(b,V((x,y,-.141)),-Z,.018)
    return b

if __name__=="__main__":
    library('waymarks',[board,post,hanger,terminus],.138,30)
