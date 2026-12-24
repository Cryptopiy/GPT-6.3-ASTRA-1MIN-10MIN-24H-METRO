"""Panelled booking kiosk and the adjoining dispatch window. +Z faces the customer."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from waiting import *
from courthouse import VOID
W=3.176
def casing(k):
    b=Part("WindowBay"+str(k))
    p=O
    # Plinth, stile, rail and floating panels.
    b.box((0.,.511,.086),(W,1.022,.172),PANEL,.014)
    b.box((0.,.081,.167),(W+.015,.142,.077),DARK,.012)
    b.box((0.,.139,.199),(W+.019,.058,.044),PANEL,.01)
    b.box((0.,.199,.181),(W+.019,.043,.033),NICK,.009)
    for i in range(6):
        x=(i-2.5)*.505
        center=V((x,.567,.171))
        b.box(center,(.393,.53,.056),DARK,.008)
        b.box(center+Z*.019,(.359,.483,.064),PANEL,.013)
        pressed(b,center,X,Y,.362,.492,.013,[(.046,.0,.0,.731),(.038,.037,.21,.763),
                (.026,.044,.91),(.014,.041),(.0,.034),(-.009,.019)],NICK,3)
        outline(b,center+Z*.05,X,Y,.351,.494,.021,.009,DARK,4,6)
    for j in range(7):
        x=(j-3)*.505
        b.box((x,.568,.203),(.047,.728,.068),PANEL,.008)
        for y in [.257,.869]:stud(b,(x,y,.238),Z,.009,LOCK)
    for y,h,d,mat in [(.889,.073,.28,DARK),(.952,.068,.299,PANEL),(1.004,.051,.372,DARK)]:
        b.box((0.,y,d*.5),(W,h,d),mat,.012)
    # Back wall and drawer bank under the fascia. The small depth is real.
    b.box((0.,1.766,.019),(W,1.527,.043),VOID)
    for j in range(10):
        x=(j-4.5)*.292
        c=V((x,1.518,.045))
        b.box(c,(.289,.865,.052),DARK,.003,steps=1)
        for row in range(4):
            q=V((x,1.187+.175*row,un(.087,.117)))
            b.box(q,(.277,.166,.064),PANEL,.006,ao=.67,steps=1)
            b.box(q+Y*.018+Z*.034,(.148,.069,.014),IRONBAND,.003,steps=1)
            b.box(q+Y*.018+Z*.041,(.131,.052,.007),NICK,ao=.56)
            b.tube(q-Y*.041+Z*.026,q-Y*.041+Z*.057,.011,LOCK,8,.021,ao=.69)
    for s in [-1,1]:
        x=s*(W*.5-.057)
        b.box((x,1.794,.158),(.136,1.57,.289),DARK,.008)
        b.box((x,1.792,.301),(.071,1.584,.059),PANEL,.007)
        for y in [1.077,2.104,2.489]:
            b.box((x,y,.274),(.181,.089,.147),PANEL,.009)
    for y,h,d,k1 in [(2.041,.097,.241,DARK),(2.419,.066,.213,DARK),(2.471,.064,.276,PANEL),
                    (2.54,.071,.328,DARK),(2.601,.063,.389,PANEL)]:
        b.box((0.,y,.074+.5*d),(W+.033,h,d),k1,.009)
    for j in range(1,6):
        x=(j-3)*.504
        if k==0 and j==3:
            b.box((x,2.236,.237),(.076,.389,.092),PANEL,.01)
        else:
            b.box((x,1.742,.236),(.074,1.494,.136),PANEL,.009)
            b.box((x,1.744,.312),(.036,1.416,.041),DARK,.008)
    for j in range(6):
        x=(j-2.5)*.504
        outline(b,(x,2.241,.264),X,Y,.41,.298,.012,.014,DARK,3,6)
        if k==1 or j not in [2,3]:
            outline(b,(x,1.519,.261),X,Y,.416,.937,.016,.014,DARK,3,6)
        if j%2==1:
            for a in [-1,1]:
                y=1.537+.321*a
                b.tube((x+.227,y-.052,.307),(x+.227,y+.052,.307),.016,LOCK,9)
    # Transom glazing is independent of the wooden window frame.
    return b

def counter():
    b=Part("Till")
    p=Y*.982+Z*.293
    b.box(p,(1.276,.084,.524),DARK,.014)
    b.box(p+Y*.041,(1.293,.021,.537),PANEL,.007)
    b.box(p+Z*.253,(1.307,.073,.043),LOCK,.009)
    for s in [-1,1]:
        q=p+X*.448*s+Z*.174
        beam(b,q-Z*.061,q-Z*.253-Y*.368,.073,.097,PANEL)
        line(b,bezier(q+Z*.062-Y*.051,q-Z*.184-Y*.075,q-Z*.233-Y*.422,9),.022,LOCK,7)
        b.box(q-Z*.233-Y*.194,(.082,.43,.06),DARK,.012)
        for y in [-.397,-.074]:stud(b,q+Y*y-Z*.194,Z,.011)
    for j in range(11):
        x=(j-5)*.092
        y=.0 if abs(j-5)<2 else -.147
        q=V((x,1.213+y,.364))
        b.tube(q,q+Y*(.837-y),.013,LOCK,8)
        for h in [1.263,1.863]:
            a=V((x,h,.364))
            b.tube(a-Y*.031,a+Y*.024,.022,FASCIA,9)
        b.tube(q-Y*.028,q+Y*.031,.021,LOCK,9)
    for h in [1.237,1.921]:
        b.tube(V((-.526,h,.364)),V((.526,h,.364)),.022,LOCK,11)
    b.box((.0,1.049,.417),(.491,.034,.22),FASCIA,.013)
    b.box((.0,1.069,.417),(.446,.017,.182),TRUSS,.008)
    for s in [-1,1]:
        b.box((s*.226,1.081,.417),(.024,.052,.184),LOCK,.008)
        b.box((s*.344,1.123,.281),(.248,.161,.037),DARK,.006)
    return b
if __name__=="__main__":
    library('counters',[lambda:casing(0),lambda:casing(1),counter],.198,26)
