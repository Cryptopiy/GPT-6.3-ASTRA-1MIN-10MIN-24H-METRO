"""Hull fittings and saloon of the Lastochka. Keep all glazing separate so
that the water, canopy and the people behind it retain their depth."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from swallow import *
WALL=2.234
FRONT=4.382
STERN=-6.214
FLOOR=1.361
ROOF=3.765
CORNER=.391
WOOD='stainedwood'
FELT='plush'
PANELS='walnutpanels'
SHELL='lining'
SHADOW='lacquer'
GLAZE='seaglass'
SHINE='shipglass'
DIFFUSE='portbeam'
OXIDE='brownleather'
GLOW='ambercoat'
colors.update(dict(stainedwood='713724',plush='a7371e',walnutpanels='874925',lining='bd885c',
               lacquer='2a211d',seaglass='694329',shipglass='402a22',portbeam='ffb54a',
               brownleather='6e3421',ambercoat='d68924'))
END=FRONT-CORNER
BAY=1.047
WINDOWS=[END-(k+.5)*BAY for k in range(8)]
OPENING=END-8*BAY
ENTRY=mix(OPENING,STERN+CORNER,.5)
HELM=2.691

def hole(b,p,u,v,w,h,gap,r,k,bore,inner=PANELS,glass=True,frame=True):
    """Ring of sheet metal with actual rounded cut-out, return and reveal.
    gap describes the aperture width, height and local vertical offset."""
    d=u.cross(v)
    iw,ih,raise_by=gap
    c=p+v*raise_by
    for side in [0,1]:
        b.mat(k if not side else inner)
        outer=rounded_path(p-d*bore*side,u,v,w,h,.0011,5,False)
        centre=rounded_path(c-d*bore*side,u,v,iw,ih,r,5,False)
        rings=[]
        for path,wear in [(outer,.032),(centre,.183)]:
            rings.append([b.vert(q,d if not side else -d,wear) for q in path])
        b.connect(rings,True,bool(side))
    pressed(b,c,u,v,iw,ih,r,[(.0,.0,.68),(.0,-.013,.129),(.0,-bore,.337)],SHADOW,5)
    if frame:
        pressed(b,c,u,v,iw,ih,r,[(.023,-.01,.012),(.021,.006,.173),(.013,.015,.792),(-.012,.013,.316),
                (-.019,.008,.742),(-.018,-.015,.141)],GOLD,5)
        outline(b,c+d*.008,u,v,iw+.049,ih+.049,r+.021,.0094,SHADOW,5,7)
        outline(b,c-d*.016,u,v,iw-.049,ih-.049,max(.009,r-.024),.014,SHADOW,5,7)
    return c

def sheet(b,p,u,v,w,h,r,k=GLAZE):
    b.mat(k)
    d=u.cross(v)
    plane=rounded_path(p,u,v,w,h,r,5,False)
    b.face(*[b.vert(q,d) for q in plane])

def corner(b,s,f):
    """Curved corners of the plated cabin shell."""
    x=WALL-CORNER
    z=END if f>0 else STERN+CORNER
    for k,r,n in [(PALE,CORNER,1.),(PANELS,CORNER-.076,-1.)]:
        def pt(u,v):
            angle=pi*.5*u
            return V((s*(x+r*cos(angle)),mix(FLOOR-.029,ROOF,v),z+f*r*sin(angle)))
        grid(b,k,13,3,pt,X*s*n)
    for h in [FLOOR+.194,2.994,ROOF-.089]:
        n=axis(V((s,0,f)))
        b.tube(V((s*x,h,z))+n*.39,V((s*x,h,z))+n*.41,.017,BOLT,7,.011)

def clearance(b,p,u,wide,head,ground=FLOOR):
    # Opening for a hinged marine door with an inset sill.
    d=u.cross(Y)
    h=ROOF-ground
    dh=head-ground
    c=hole(b,p+Y*h*.5,u,Y,wide,h+.004,(.936,dh-.11,.118+dh*.5-h*.5),.046,PALE,.086,frame=False)
    outline(b,c+d*.009,u,Y,.956,dh-.096,.057,.027,TIN)
    outline(b,c+d*.031,u,Y,.927,dh-.123,.036,.012,BLACK)
    return c

def shellworks():
    b=Part("SwallowSaloon")
    panes=Part("SwallowGlass")
    h=ROOF-FLOOR+.012
    middle=(FLOOR+ROOF)*.5
    for s in [-1,1]:
        u=-Z*s
        d=X*s
        for z in WINDOWS:
            p=V((WALL*s,middle,z))
            c=hole(b,p,u,Y,BAY+.001,h,(.901,1.51,.124),.133,PALE,.079)
            sheet(panes,c-d*.019,u,Y,.896,1.509,.129)
            seam=p+Z*(BAY*.5-.004)
            b.box(seam,(.009,h,.019),PALE,.003,steps=1)
            for i in range(8):
                pt=seam+Y*(-1.038+i*.291)
                b.tube(pt+d*.003,pt+d*.014,.011,TIN,7,.008)
        corner(b,s,1)
        corner(b,s,-1)
        door_p=V((s*WALL,FLOOR,ENTRY))
        clearance(b,door_p,u,abs(STERN+CORNER-OPENING),3.431)
        for t in [-1,1]:
            z=ENTRY+t*.576
            path=[V((s*WALL,2.087,z)),V((s*(WALL+.094),2.087,z)),V((s*(WALL+.094),3.117,z)),V((s*WALL,3.117,z))]
            b.path(rounded_line(path,.08),.018,PALE,10)
            for p in (path[0],path[-1]):b.tube(p-d*.008,p+d*.034,.037,TIN,13,bevel=.004)
        for z in [3.482,1.911,.273,-1.322,-2.899,-4.731,-5.911]:
            q=V((s*WALL,ROOF-.332,z))
            path=bezier(q,q+Y*.326,q+Y*.326+d*.387,10)
            b.sweep([(v,.018,.047-.026*i/10) for i,v in enumerate(path)],PALE,9,Z)
            b.box(q+Y*.051,(.037,.169,.067),PALE,.012,steps=1)
    for f in [-1,1]:
        centre=V((.0,FLOOR,FRONT if f>0 else STERN))
        clearance(b,centre,X*f,1.216,3.44)
        side=WALL-CORNER-.608
        for s in [-1,1]:
            c=centre+X*(.608+side*.5)*s+Y*h*.5
            w=.786 if f>0 else .701
            c=hole(b,c,X*f,Y,side,h,(w,1.149,.192),.118,PALE,.094)
            sheet(panes,c-Z*.019*f,X*f,Y,w,1.149,.118)
            for t in [-1,1]:
                path=[c+X*t*.46+Y*d for d in [-.722,.856]]
                line(b,path,.0068,PALE,7)
            b.box(centre+X*s*.612+Y*1.178,(.039,2.362,.041),PALE,.011,steps=1)
    b.box((.0,1.354,-.895),(WALL*1.86,.047,10.321),WOOD,.018,steps=1)
    return b,panes

def door():
    # Pivot on the left jamb, facing +Z. One shared door for all four entrances.
    b=Part("SwallowDoor")
    glass=Part("DoorLite")
    p=V((.459,1.011,.0))
    c=hole(b,p,X,Y,.918,2.015,(.609,.856,.31),.089,PALE,.059)
    sheet(glass,c-Z*.014,X,Y,.608,.856,.089)
    outline(b,p-Z*.022,X,Y,.908,2.002,.048,.03,PALE)
    outline(b,p-Y*.592,X,Y,.751,.635,.066,.013,PALE)
    for y in [.243,.952,1.787]:
        q=Y*y+Z*.038
        b.box(q+X*.078,(.17,.063,.024),GRAY,.012,steps=1)
        b.tube(q-Y*.091,q+Y*.091,.025,TIN,12,bevel=.006)
        brass(b,q+X*.118+Z*.011,Z,.013)
    b.box((.912,.994,-.031),(.013,1.951,.057),TIN,.003,steps=1)
    b.box((.008,.994,-.031),(.015,1.951,.056),TIN,.003,steps=1)
    for h in [.016,2.008]:
        b.box((.455,h,-.031),(.881,.017,.056),TIN,.003,steps=1)
    b.box((.919,.914,-.031),(.007,.147,.037),GRAY,.003,steps=1)
    for h in [.862,.965]:brass(b,V((.923,h,-.031)),X,.0061)
    b.box((.922,.903,-.031),(.012,.036,.023),GOLD,.005,steps=2)
    latch=Part("SwallowHandle")
    q=V((.792,.9,.0))
    for s in [-1,1]:
        face=Z*(-.059 if s<0 else .0)
        b.tube(q+face-Z*.017*s,q+face+Z*.016*s,.043,TIN,22,bevel=.003)
        b.torus(q+face+Z*.016*s,Z,.033,.0032,GOLD,26,8)
        for h in [-.027,.027]:brass(b,q+face+Z*.018*s+Y*h,Z*s,.005)
        q2=Z*(.092 if s>0 else -.146)
        latch.path(rounded_line([face,q2,q2-X*.151,q2-X*.151-Z*.028*s],.016),.0165,GOLD,14)
        latch.tube(q2-X*.037,q2-X*.135,.019,SHADOW,16,bevel=.004)
        for d in [.037,.133]:
            latch.torus(q2-X*d,X,.0171,.003,GOLD,18,8)
        latch.tube(face+Z*.009*s,face+Z*.031*s,.023,GOLD,16,.018,bevel=.002)
    return b,glass,latch

def canopy():
    b=Part("SwallowCanopy")
    c=V((.0,ROOF+.062,-.886))
    w,h,r=5.263,11.876,.63
    rolled(b,c,X,-Z,w,h,r,.193,RED,steps=12)
    outline(b,c-Y*.074,X,-Z,w,h,r,.027,TIN,10,9)
    outline(b,c+Y*.093,X,-Z,w-.027,h-.027,r,.021,GOLD,11,8)
    rolled(b,c+Y*.111,X,-Z,w-.127,h-.119,r-.061,.115,PALE,steps=11)
    rolled(b,c-Y*.083,X,-Z,w-.071,h-.066,r-.053,.04,SHELL,steps=10)
    for j in range(13):
        z=-6.637+j*.918
        half=2.389 if j not in [0,12] else 2.041
        b.box((0,3.994,z),(half*2.,.021,.067),PALE,.009,steps=1)
    for s in [-1,1]:
        a=V((s*2.351,3.953,-6.049))
        zdir=Z*10.393
        b.tube(a+Y*.284,a+Y*.284+zdir,.021,PALE,10)
        for i in range(10):
            q=a+zdir*(i/9)
            b.tube(q,q+Y*.284,.015,TIN,9)
            b.tube(q,q+Y*.043,.037,GRAY,10,.019)
        for i in range(40):
            q=c+X*(w*.5)*s+Z*(-5.281+10.56*i/39)
            b.tube(q-X*.006*s,q+X*.016*s,.016,TIN,7,.01)
    # Under the arc of the canopy are vertical light-green cabin beams.
    for i in range(9):
        z=END-BAY*i
        b.box((0.,ROOF-.032,z),(WALL*1.94,.118,.092),PANELS,.017,steps=1)
    for s in [-1,1]:
        b.box((s*1.167,3.688,-.942),(.076,.124,10.288),WOOD,.018,steps=1)
    return b

def gangway():
    b=Part("SwallowAft")
    # Open narrow stair to the sun deck at the stern.
    foot=V((-1.841,1.409,-6.829))
    rise=Y*2.568+X*1.471
    for s in [-1,1]:
        p=foot+Z*.331*s
        beam(b,p,p+rise,.041,.134,RED,Z)
        q=p+Y*.712
        path=[p,q,q+rise,X*-.211+Z*(-6.829+.331*s)+Y*4.867]
        if s>0:path=path[:-1]
        b.path(rounded_line(path,.111),.023,PALE,11)
        for j in [.42,.871]:
            a=p+rise*j
            b.tube(a,a+Y*.743,.017,PALE,10)
    for j in range(11):
        p=foot+rise*((j+.63)/11.)
        b.box(p,(.219,.046,.638),RUB,.014,steps=1)
        for i in range(3):
            b.tube(p+Y*.023+Z*.292+X*(i*.053-.052),
                   p+Y*.023-Z*.292+X*(i*.053-.052),.009,GRAY,6)
    for s in [-1,1]:
        p=V((s*2.317,1.451,-6.12))
        b.tube(p,p+Y*2.357,.037,PALE,14)
    # Access hatch and mushroom vents.
    p=V((1.101,1.446,-7.123))
    rolled(b,p,X,-Z,1.316,1.136,.129,.124,SEA)
    rolled(b,p+Y*.071,X,-Z,1.437,1.16,.128,.05,RUB)
    outline(b,p+Y*.097,X,-Z,1.33,1.07,.116,.017,TIN)
    for s in [-1,1]:
        q=V((.052,1.33,-7.49+.446*s))
        b.tube(q,q+Y*.368,.105,PALE,18,bevel=.012)
        b.tube(q+Y*.342,q+Y*.451,.156,RED,18,.116,bevel=.017)
    return b

def lifering():
    b=Part("SwallowLife")
    # Free-standing ring in front of two white stanchions.
    for i in range(4):
        a=tau*i/4+.392
        b.torus(O,Z,.368,.096,'rescue',16,13,start=a,end=a+pi*.5)
        b.torus(O,Z,.368,.1,'chalkstrap',5,13,start=a-.151,end=a+.151)
        p0=spin(Z,a)@X*.374
        c1=spin(Z,a)@X*.457
        b.path([p0,c1,c1-Z*.076],.014,TIN,9)
    b.torus(-Z*.032,Z,.477,.014,WEAVE,56,7)
    for x in [-.237,.237]:
        p=V((x,-.321,-.084))
        b.path(rounded_line([p+Y*.671,p-Y*.012,p+Z*.19,p+Z*.181+Y*.109],.071,5),.016,RED,9)
    return b

def pendant():
    b=Part("Pendant")
    # Cabin ceiling lamp, local zero at the rose.
    b.tube(O,-Y*.062,.086,GOLD,14,.061,bevel=.009)
    b.tube(-Y*.04,-Y*.383,.012,DARK,9)
    b.tube(-Y*.236,-Y*.328,.051,GOLD,13,.137,bevel=.011)
    bands(b,WOOD,-Y,O,[(.277,.081),(.296,.186,.47),(.318,.226,.36),
        (.343,.241,.782),(.347,.227,.14),(.321,.111,.24)],23)
    b.orb(-Y*.347,(.185,.144,.185),DIFFUSE,20,10)
    b.torus(-Y*.338,Y,.221,.013,GOLD,22,6)
    return b

def lights():
    b=Part("SwallowGlobes")
    for s in [-1,1]:
        for f in [-1,1]:
            c=V((s*(1.654 if f>0 else 1.272),3.466,FRONT+.131 if f>0 else STERN-.136))
            b.tube(c-Z*f*.138,c,.048,GOLD,13)
            b.tube(c+Y*.054,c+Y*.128,.123,TIN,19,.076,bevel=.011)
            b.orb(c,(.087,.119,.087),DIFFUSE,18,12)
            for y in [-.077,.0,.064]:
                b.torus(c+Y*y,Y,.096,.007,TIN,16,6)
            for i in range(6):
                d=spin(Y,tau*i/6)@X
                b.tube(c+d*.096+Y*.073,c+d*.093-Y*.102,.004,TIN,6)
    return b
if __name__=="__main__":
    print('Window centres',WINDOWS,'door',ENTRY)
    library("bulkheads",[shellworks,door,canopy,gangway,lifering,pendant,lights],.264,28)
