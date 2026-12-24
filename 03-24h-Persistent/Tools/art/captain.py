"""Боцман. A burst-fire game prop for the ferryman.
Inspired by the lower picture in study 05. Green enamel, brass fairleads,
an open wheel sight and the nine lanterns of the remaining bursts."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from loft import *

colors.update(dict(hull='266163',cutwater='163638',oldkeel='715338',ivorystripe='baa777',
    blackrope='27201b',amberlens='ff9c27',speck='ffd671',wakebeam='ffdb75',
    elmwood='753d26',oldbrown='44261a',tarwood='2e1b14',tarnish='976739',tipiron='272f3a',
    rosebay='6a362d',brazier='9a543b',tealoxide='324944'))

BASE=V((0.,-56.,-123.))
HATCH=V((-52.,-1.,-82.))

def portside(o):
    # A folded shell with an arched cover. Leave space below the top ridge
    # for the running handle and along the port side for an amber gauge.
    profiles=[
        (-238.,42.,49.3,-52.,13.,8.,.116,'tipiron'),
        (-233.,45.1,52.7,-54.1,13.,8.,.661,'tipiron'),
        (-219.,46.31,55.18,-54.821,15.,8.,.276,'marina'),
        (-211.,46.11,55.21,-55.76,16.,8.,.15,'cutwater'),
        (-204.,46.1,55.24,-55.67,16.,8.,.17),
        (-201.86,47.71,56.88,-56.63,16.,8.,.61),
        (-197.,48.824,57.12,-56.78,16.,8.,.161),
        (-188.,49.,57.28,-56.8,16.,8.,.14),
        (-164.,49.,57.28,-56.8,16.,8.,.037),
        (-126.,49.,57.28,-56.8,16.,8.,.086),
        (-84.,49.,57.28,-56.8,16.,8.,.052),
        (-57.,49.,57.28,-56.8,16.,8.,.043),
        (-34.,49.,57.28,-56.8,16.,8.,.011),
        (-21.,49.,57.28,-51.81,16.,8.,.03),
        (-9.7,49.,57.28,-37.761,16.,7.,.17),
        (.0,49.,57.28,-21.71,16.,7.,.161),
        (16.,49.,57.28,-15.31,16.,6.,.052),
        (30.,49.,57.28,-14.761,16.,5.,.04),
        (44.77,49.,57.28,-14.65,16.,5.,.07),
        (61.79,49.,57.28,-14.29,16.,5.,.11),
        (72.613,49.,57.28,-13.7,16.,5.,.19),
        (77.641,48.766,56.913,-13.,16.,5.,.244),
        (79.751,48.171,56.33,-12.217,16.,5.,.946),
        (80.614,47.,54.881,-11.413,16.,5.,.38),
        (81.73,44.,53.7,-10.67,14.,5.,.14,'cutwater')]
    rings=loft(o,profiles,"hull",9)
    # The green shell rolls around the raised cover like an old ferry railing.
    for j in [7,11,17,20]:
        o.trail(rings[j][:20],.873,'cutwater',7)
        o.trail([v+Z*.83 for v in rings[j][:20]],.456,'oldkeel',6)
        for s in (-1,1):
            o.barrel((s*48.926,41.28,profiles[j][0]),(s*48.926,34.4,profiles[j][0]),.881,'cutwater',7)
    for s in [-1,1]:
        d=X*s;u=-Z*s
        o.trail([V((w*s,b+7.13,z)) for z,w,t,b,*_ in profiles[4:23]],1.211,'oldkeel',8)
        o.trail([V(((w-.13)*s,b+9.77,z)) for z,w,t,b,*_ in profiles[4:23]],.881,'cutwater',7)
        o.block((s*48.721,27.816,-65.823),(3.113,8.14,244.7),'cutwater',1.234)
        o.block((s*49.782,31.28,-65.823),(2.72,2.4,244.72),'oldkeel',.891)
        for z in (-177.42,-65.73,43.72):
            o.fastener((s*50.476,28.021,z),d,2.841,'marina')
        for z in [-172.,-149.,17.131,41.41]:
            p=V((s*44.86,52.81,z))
            o.fastener(p,axis(d*.72+Y*.77),2.176,'tarnish')
        # Small inspection cover blown out into a ledge over the grip.
        plate(o,(49.86*s,7.743,31.16),d,u,64.173,34.4,4.122,'marina',6.74,.911)
        plate(o,(50.821*s,7.71,30.216),d,u,59.86,31.41,2.77,'cutwater',5.49,.812)
        for n in range(6):
            pos=V((s*50.72,8.15,20.43+n*4.141))
            o.barrel(pos-Y*9.711+Z*2.7,pos+Y*9.711-Z*2.7,1.161,'hull',7)
        for k,r in [(8.17,4.66),(51.41,3.717)]:
            p=V((s*50.76,9.811,k))
            o.fastener(p,d,r,'tarnish')
    # A thin shadow line down the flat. The running handle is a separate piece.
    plate(o,(0.,58.245,-48.3),Y,X,59.47,252.437,5.631,'cutwater',11.61,1.129)
    plate(o,(0.,59.136,-47.411),Y,X,56.67,246.537,5.87,'hull',11.017,1.017)
    for s in [-1,1]:
        o.block((s*18.218,59.24,-39.19),(2.27,1.61,208.37),'tarnish',.711)
        o.block((s*22.118,59.06,-89.323),(2.,1.731,142.54),'cutwater',.672)
    plate(o,(0.,59.924,17.316),Y,X,26.077,120.93,2.117,'tipiron',6.43,.616)
    plate(o,(0.,60.441,19.416),Y,X,14.661,104.831,2.616,'gunblack',4.147,.514)
    for s in [-1,1]:
        o.barrel((s*10.48,59.817,-29.417),(s*10.48,59.817,68.179),.976,'cool',9)
        for z in (-23.611,64.16):
            o.fastener((s*25.646,59.34,z),Y,2.77,'tarnish',flange=False)

def catch(o):
    o.block((0.,62.411,-13.614),(17.176,8.491,24.363),'rib',2.241,steps=3)
    o.block((0.,68.4,-12.671),(23.862,9.681,21.476),'oldkeel',2.713,steps=4)
    o.block((0.,72.237,-12.611),(21.714,3.614,19.37),'marina',1.62)
    for j in range(6):
        o.barrel((-9.437,74.047,-20.4+j*3.056),(9.437,74.047,-20.4+j*3.056),.821,'tarnish',8)
    for s in [-1,1]:o.fastener((s*11.932,68.181,-13.6),X*s,2.394,'rib',flange=False)
    plate(o,(50.76,1.453,-112.),X,-Z,107.,24.6,6.17,'cool',5.311,1.717)
    plate(o,(51.38,1.487,-124.13),X,-Z,64.,15.7,3.41,'nickel',4.136,.694)
    o.barrel((51.,.0,-71.),(61.274,.0,-71.),8.991,'marina',20,lip=1.673)
    o.barrel((60.,.0,-71.),(88.168,.0,-71.),6.376,'rib',20,r2=7.718,lip=1.213)
    o.barrel((72.1,.0,-71.),(89.979,.0,-71.),9.217,'oldkeel',24,lip=1.981)
    for j in range(6):
        o.rim((76.711+j*1.917,0.,-71.),X,9.241,.691,'marina',23,6)
    o.fastener((89.967,0.,-71.),X,4.91,'rib')

def breech(o):
    # The narrow line is recessed behind three rings and a reinforced jaw.
    loft(o,[(-237.,49.72,55.4,-55.4,19.,9.,.17),(-236.,52.417,57.61,-57.61,19.,9.,.711),
        (-234.13,53.42,58.861,-58.861,19.,9.,.157),(-227.,53.487,59.847,-59.847,19.,9.,.19),
        (-225.,52.63,59.104,-59.104,19.,9.,.817),(-224.76,51.631,58.561,-58.561,19.,9.,.118),
        (-219.,51.14,57.31,-57.31,18.,8.,.18)],'marina',9)
    loft(o,[(-220.,49.331,55.421,-55.421,17.,10.,.098),
        (-218.72,51.21,58.841,-58.841,17.8,10.,.812),
        (-217.,52.721,60.89,-60.89,18.742,11.,.43),
        (-214.,53.117,61.161,-61.161,19.141,11.,.097),
        (-205.,53.117,61.161,-61.161,19.141,11.,.062),
        (-203.,52.412,60.731,-60.731,19.,11.,.511),
        (-201.11,51.872,59.72,-59.72,18.711,10.,.829),
        (-200.,48.42,56.212,-56.212,16.,10.,.08)],'oldkeel',10)
    for s in (-1,1):
        for y in [-28.16,18.972]:
            o.fastener((53.262*s,y,-210.),X*s,3.873,'tarnish')
        o.fastener((23.841*s,61.24,-210.),Y,3.44,'marina')
    o.block((0.,61.63,-210.),(36.43,4.311,13.512),'oldkeel',1.697)
    o.block((0.,62.81,-210.),(26.63,3.634,10.721),'marina',1.34)
    for j in range(3):o.fastener(((j-1)*8.22,64.713,-210.),Y,1.764,'tarnish',angle=pi*.5,flange=False)


def meter(o):
    # Each glass cell accounts for one burst. Slots in a deep brass outer frame
    # keep the indicator recognisable through bright sun and amber fog.
    d=-X
    c=HATCH
    plate(o,c+d*.342,d,Z,149.711,47.621,7.621,'cutwater',9.4,1.732)
    plate(o,c+d*2.761,d,Z,146.211,42.372,5.614,'marina',10.662,1.141)
    plate(o,c+d*7.722,d,Z,136.617,38.431,6.561,'tarnish',8.637,1.17)
    plate(o,c+d*8.331,d,Z,119.762,29.162,2.117,'rosebay',7.49,.861)
    plate(o,c+d*9.234,d,Z,115.496,26.73,2.271,'gunblack',7.44,.714)
    for s in (-1,1):
        a,b=c-Z*52.+Y*13.437*s,c+Z*52.+Y*13.437*s
        o.barrel(a+d*10.67,b+d*10.67,2.731,'oldkeel',15,lip=.931)
        o.barrel(a+d*12.56,b+d*12.56,.741,'ochre',8,caps=False)
        o.barrel(a+d*10.11+Y*2.11*s,b+d*10.11+Y*2.11*s,.613,'marina',8,caps=False)
        h=c+Z*s*60.76+d*5.31
        o.barrel(h-Z*s*8.61,h+Z*s*5.94,15.711,'oldkeel',26,lip=2.74)
        o.rim(h-Z*s*6.73,Z,15.471,.917,'tarnish',28,7)
        o.rim(h+Z*s*2.217,Z,15.37,.717,'marina',28,7)
        o.fastener(h+d*15.391,d,4.173,'tarnish',angle=.137+.371*s)
        o.fastener(c+Z*s*71.011+d*2.684,d,3.349,'rib')
    lamps=[]
    for j in range(9):
        z=11.26*(j-4)
        q=c+d*8.88+Z*z
        o.barrel(q-Z*5.683,q+Z*5.683,10.692,'blackrope',24)
        lens=Metal('Lamp'+str(j),q)
        lens.lathe(q,Z,[(-5.141,10.31,.0),(-4.916,11.31,.39),
            (-4.21,11.941,.74),(-3.39,12.266,.31),
            (3.27,12.271,.16),(4.43,11.766,.68),
            (4.883,11.21,.34),(5.18,10.413,.0)],'amberlens',26)
        lamps.append(lens)
    for j in range(10):
        z=11.26*(j-4.5)
        q=c+d*8.88+Z*z
        r=1.42 if j%3==0 else .927
        o.rim(q,Z,12.393,r,'marina',27,7)
        if j%3==0:
            o.rim(q,Z,13.314,.779,'ochre',27,7)
            o.barrel(q+Y*13.671,q+Y*18.441,1.921,'tarnish',10,lip=.571)
    o.rim(c+Z*65.99+d*5.31,Z,10.726,1.3,'marina',27,7)
    o.barrel(c+Z*65.84+d*5.31,c+Z*66.94+d*5.31,9.337,'rosebay',24,lip=.47)
    o.fastener(c+Z*67.241+d*5.31,Z,4.61,'oldkeel',angle=.69)
    return lamps

def boxmag(o,m):
    # Reinforced mouth and a curved column of stamped blue steel.
    o.block((0.,-50.,-121.),(88.82,30.92,133.7),'cutwater',8.361,steps=4)
    o.block((0.,-61.34,-122.62),(83.9,21.21,126.31),'hull',5.462,steps=3)
    o.block((0.,-73.897,-122.89),(83.243,9.414,120.23),'oldkeel',4.34,steps=3)
    o.block((0.,-78.311,-122.88),(75.63,3.847,111.74),'gunblack',1.551)
    for s in (-1,1):
        d=X*s
        o.fastener((s*43.74,-55.13,-71.388),d,4.611,'marina')
        o.fastener((s*43.74,-55.13,-169.731),d,4.611,'marina')
    o.block((0.,-68.733,-49.371),(28.11,18.632,17.661),'tipiron',4.317,spin(X,-.23))
    for j in range(4):
        o.barrel((-11.841,-68.11-2.161*j,-40.17),(11.841,-68.11-2.161*j,-40.17),.821,'oldkeel',7)
    def frame(t):
        center=BASE+V((.0,-231.*t,-t*t*49.844))
        return center,axis(Z-Y*.4315*t)
    loop=oblong(31.3,46.116,-46.116,8.767,8.767,7)
    m.mat('tipiron')
    rows=[]
    for t in arc(-.131,1.,28):
        center,z=frame(t)
        dn=X.cross(z)
        row=[]
        for j,(x,u,wear) in enumerate(loop):
            x0,u0=loop[j-1][:2]
            x1,u1=loop[(j+1)%len(loop)][:2]
            across=axis(X*(x-x0)+z*(u-u0))+axis(X*(x1-x)+z*(u1-u))
            n=axis(across.cross(dn))
            row.append(m.point(center+X*x+z*u,n,wear*1.231))
        rows.append(row)
    m.connect(rows)
    m.face(*rows[0][::-1])
    m.face(*rows[-1])
    for s in [-1,1]:
        d=X*s
        for offset in (-33.173,-14.856,8.311,29.42):
            ps=[]
            for t in arc(.181,.93,21):
                c,z=frame(t)
                ps.append(c+d*31.611+z*offset)
            m.trail(ps,3.157,'rib',12,X)
            m.trail([v+X*s*2.912 for v in ps],.718,'oldkeel',7)
        p=V((s*35.08,-151.141,-131.19))
        plate(m,p,d,-Z*s,75.412,28.391,4.66,'cutwater',7.316,.821)
        plate(m,p+d*.741,d,-Z*s,70.722,23.421,2.161,'oldkeel',5.71,.411)
        plate(m,p+d*1.278,d,-Z*s,66.413,19.61,1.291,'marina',4.83,.56)
        for t in (-1,1):
            m.fastener(p+d*1.336+Z*t*26.73,d,2.84,'tarnish',flange=False)
            m.barrel(p+d*1.492+Y*t*6.86-Z*18.38,p+d*1.492+Y*t*6.86+Z*18.38,.639,'tarnish',7)
        for j in range(5):
            m.block(p+d*1.617+Z*(j-2)*6.382,(1.611,8.441,3.444),'tarnish',.711,spin(X,.151))
    for t,key,r,h in [(0.,'marina',1.,18.),(.152,'rib',1.04,7.),(.956,'marina',1.053,17.),(.989,'oldkeel',1.072,12.),(1.,'tipiron',1.079,8.)]:
        q,z=frame(t)
        axis_matrix=Matrix([X,z.cross(X),z]).transposed()
        m.block(q,(65.891*r,h,96.11*r),key,min(5.,h*.46),axis_matrix,steps=3)
    q,z=frame(1.)
    down=X.cross(z)
    plate(m,q+down*5.734,down,X,53.113,83.47,3.331,'gunblack',6.331,.771)
    for t in [-1.,1.]:m.fastener(q+down*5.779+z*29.31*t,down,4.178,'tarnish')


EYE=V((0.,136.,-80.))

def compass(o):
    # Compass ring, patinated bezel and an ivory index on the very top.
    c=EYE
    plate(o,(0.,62.151,-86.743),Y,X,71.468,86.51,7.383,'tipiron',7.31,1.479)
    plate(o,(0.,66.017,-86.647),Y,X,67.18,78.16,7.181,'oldkeel',7.713,1.741)
    plate(o,(0.,68.92,-86.921),Y,X,65.11,71.34,4.847,'marina',6.714,1.14)
    for s in (-1,1):
        for z in (-111.732,-61.32):
            o.fastener((s*24.732,68.93,z),Y,3.717,'tarnish')
        o.block((s*21.29,77.147,-83.117),(17.731,22.341,37.161),'rib',3.371,steps=4)
        o.block((s*21.39,81.314,-83.117),(13.738,17.713,30.36),'tipiron',3.641,steps=3)
    o.barrel((-33.621,79.721,-80.),(33.621,79.721,-80.),7.934,'marina',23,lip=1.647)
    for s in [-1,1]:
        a=V((s*30.76,79.718,-80.))
        d=X*s
        o.barrel(a-d*3.661,a+d*5.811,9.743,'oldkeel',24,lip=1.741)
        o.rim(a+d*3.479,d,9.731,.77,'tarnish',25,6)
        o.fastener(a+d*5.773,d,5.313,'marina',angle=.563)
        o.fastener((s*21.34,77.4,-64.771),Z,3.156,'oldkeel')
    stem=[(-16.,-12.),(16.,-12.),(16.,-1.),(10.,6.),(7.,19.),(-7.,19.),(-10.,6.),(-16.,-1.)]
    o.face2((0.,81.227,-68.612),Z,X,stem,'oldkeel',22.789,1.612,4.721)
    o.face2((.0,81.227,-67.3),Z,X,[(x*.796,y*.861) for x,y in stem],'tipiron',3.137,.681,4.37)
    o.fastener((.0,81.187,-67.171),Z,4.367,'tarnish',angle=.0)
    o.lathe(c,Z,[(-6.811,45.21,.107),(-6.77,47.51,.612),(-6.11,48.91,.891),
        (-4.741,49.074,.146),(-2.741,48.912,.17),(-2.117,48.076,.371,'marina'),
        (-.341,48.142,.367,'marina'),(.24,49.023,.831),(.741,49.34,.46),
        (3.341,49.38,.127),(4.612,48.861,.937),(5.116,48.057,.623),
        (5.163,46.761,.217),(4.741,45.891,.431,'marina'),(4.413,45.17,.239,'marina'),
        (4.842,44.587,.341),(4.794,43.146,.681),(4.371,42.894,.821),
        (3.238,42.146,.217,'marina'),(.093,42.11,.047,'tipiron'),
        (-4.79,42.226,.114,'tipiron'),(-6.761,43.751,.651)],'tarnish',72,closed=True)
    o.rim(c+Z*5.111,Z,46.841,.419,'ochre',71,6)
    o.rim(c-Z*4.771,Z,49.112,.557,'oldkeel',70,6)
    for j in range(24):
        a=tau*j/24.
        d=cos(a)*X+sin(a)*Y
        q=c+d*45.82+Z*5.161
        o.barrel(q-d*2.381,q+d*(2.474 if j%3==0 else .31),.476 if j%3==0 else .316,'ivorystripe' if j%6==0 else 'marina',6)
    for d in [X,-X]:
        q=c+d*43.89
        o.barrel(q-d*5.616,q+d*6.86,3.731,'oldkeel',15,lip=.973)
        o.fastener(q+d*6.691,d,2.447,'marina',flange=False)
    for d in [X,-X,-Y]:
        o.barrel(c+d*8.371,c+d*43.97,1.051,'gunblack',8,r2=1.611)
        o.barrel(c+d*34.74,c+d*39.96,2.197,'marina',11,lip=.774)
    o.rim(c,Z,8.976,1.246,'tarnish',42,9)
    o.rim(c+Z*.773,Z,8.476,.437,'ochre',38,6)
    # The centre dot, held by a fine dark line from below, is what the player
    # actually aligns. sight_test reads the imported vertices labelled speck.
    o.barrel(c-Y*8.738,c-Y*1.117,.391,'marina',7,r2=.327)
    o.barrel(c-Z*.87,c+Z*.16,2.29,'gunblack',20,lip=.46)
    o.bead(c+Z*.274,(1.739,1.739,.594),'speck',20,9)
    o.block(c+Y*48.948+Z*.17,(7.412,3.631,11.44),'marina',1.714)
    o.block(c+Y*49.781+Z*4.641,(3.927,1.727,2.417),'ivorystripe',.711)

def flue(o):
    # A broken-up silhouette from the front bracket to the short dark nose.
    p=Y*2.
    o.lathe(p,Z,[(-723.31,20.84,.51),(-721.49,22.351,.84),(-720.117,23.21,.347),
        (-717.71,23.161,.16),(-715.31,22.341,.49),(-712.41,22.34,.076),
        (-710.21,23.178,.594),(-668.,23.629,.13),(-661.,23.751,.193),
        (-659.77,22.41,.671),(-656.417,21.371,.09),(-652.,20.79,.673),
        (-640.,20.77,.061),(-601.,20.37,.142),(-517.,20.97,.41),(-471.,21.61,.14)],'tipiron',39)
    o.lathe(p,Z,[(-690.,13.763,.03,'gunblack'),(-720.,13.79,.141,'gunblack'),(-722.87,14.661,.717),
        (-723.48,15.731,.411),(-723.48,19.571,.316),(-723.31,20.931,.442)],'rib',38)
    o.barrel(p-Z*697.,p-Z*694.,14.21,'gunblack',24,ao=.16)
    for z in [-718.41,-664.79,-643.,-589.,-531.]:
        o.rim(p+Z*z,Z,23.247 if z< -660 else 21.13,.887,'oldkeel',32,7)
    for j in range(6):
        d=X*cos(j*pi/3)+Y*sin(j*pi/3)
        for k in range(3):
            q=p+Z*(-703.412+k*13.612)+d*23.417
            plate(o,q,d,Z,7.214,11.77,1.163,'marina',3.38,.396,n=4)
            plate(o,q+d*.27,d,Z,5.139,9.144,1.271,'gunblack',2.52,.343,n=4)
    o.barrel((0.,-33.41,-603.147),(0.,-33.41,-453.744),12.873,'cool',23,lip=1.844)
    o.barrel((0.,-33.41,-614.),(0.,-33.41,-574.133),15.861,'marina',26,lip=2.321)
    for i in range(4):o.rim((0.,-33.41,-609.3+i*2.946),Z,15.632,.787,'tarnish',25,7)
    loft(o,[(-608.,24.11,30.,-48.,16.,12.,.231),(-606.,26.71,32.617,-49.34,17.,14.,.716),
       (-593.,26.877,32.812,-49.81,17.,15.,.11),(-591.,26.,31.46,-48.47,17.,14.,.67),
       (-589.,25.,30.,-46.3,17.,13.,.32)],'oldkeel',9)
    o.block((0.,33.317,-598.),(37.74,11.196,22.14),'tipiron',3.684)
    o.block((0.,58.372,-598.),(6.371,54.773,11.711),'rib',1.443)
    for s in (-1,1):
        o.fastener((s*26.751,-12.631,-598.),X*s,5.137,'marina')
        o.block((s*16.76,60.74,-598.),(5.831,56.941,22.37),'tipiron',2.711,spin(Z,-.067*s),steps=3)
        o.block((s*16.76,48.81,-598.),(9.21,19.344,22.639),'marina',3.471,steps=3)
        o.barrel((s*18.31,85.34,-605.911),(s*18.31,85.34,-587.421),2.921,'rib',14,lip=1.137)
    o.barrel((0.,83.311,-603.),(0.,83.311,-591.),3.471,'marina',17,lip=1.04)
    o.barrel((0.,83.311,-592.413),(0.,83.311,-590.647),1.811,'ivorystripe',16,lip=.583)


def hatch(o,p,d,right):
    # A roll of tarnished brass curves from the outer hood into a black gap.
    u,v=perps(d,right)
    prev=None
    for hx,hy,r,z,w,a,k in [(19.961,11.44,3.911,-2.16,.0,1.,'marina'),
        (19.842,11.13,3.713,-.161,.641,1.,'oldkeel'),
        (19.227,10.43,3.623,.741,.911,1.,'tarnish'),
        (18.617,9.87,3.362,1.291,.431,1.,'oldkeel'),
        (16.961,8.371,3.116,1.286,.23,.986,'oldkeel'),
        (16.218,7.719,2.671,.814,.797,.97,'tarnish'),
        (15.74,7.241,2.396,.241,.414,.873,'marina'),
        (15.61,7.14,2.278,-2.921,.0,.621,'cutwater'),
        (15.44,6.937,2.26,-9.613,.0,.316,'gunblack')]:
        ids=[]
        for x,y in rounded_profile(hx,hy,r,r,5):
            n=X
            side=axis(u*(x-clamp(x,-hx+r,hx-r))+v*(y-clamp(y,-hy+r,hy-r)))
            n=axis(d-side*.316) if z>.27 else (-side if hx<17. else axis(d*.41+side))
            ids.append(o.point(p+d*z+x*u+y*v,n,w,a))
        if prev:
            o.mat(k)
            o.connect([prev,ids])
        prev=ids
    o.face(*prev)

def gallery(o):
    # The long forestock follows the spread of the supporting palm. The
    # slotted hood is a saddle, lined with a continuous dark surface behind it.
    o.barrel((0.,-2.471,-505.),(0.,-.771,-221.),35.846,'tipiron',34,lip=2.431)
    for j in range(13):
        z=-265.-16.47*j
        o.rim((0.,-2.471,z),Z,36.211,1.461,'marina',26,6)
    body=[(-504.,35.16,-21.76,-65.93,12.,21.,.19),
        (-497.,41.311,-14.9,-71.617,11.4,25.,.61),
        (-486.,43.33,-12.1,-74.26,9.,28.,.431),
        (-467.,44.17,-10.711,-75.16,9.,29.,.071),
        (-424.,44.73,-10.361,-77.66,9.,29.,.176),
        (-373.,45.111,-10.361,-79.82,9.,29.,.176),
        (-326.,45.543,-10.11,-77.673,9.,29.,.184),
        (-272.,46.31,-8.71,-74.991,9.,29.,.071),
        (-249.,45.761,-8.71,-71.641,9.,29.,.161),
        (-241.,44.71,-8.931,-66.613,9.,25.,.628),
        (-228.,42.667,-9.771,-57.217,9.,23.,.09)]
    loft(o,body,'elmwood',9)
    loft(o,[(-491.,29.,51.141,-16.,13.,6.,.37),
        (-473.,33.44,53.113,-15.,13.,7.,.18),(-256.,33.74,53.117,-15.,13.,7.,.12),
        (-228.,31.611,51.871,-16.,13.,6.,.531)],'cutwater',8)
    for s in [-1,1]:
        a=axis(X*s+Y*.647)
        u=-Z*s
        v=a.cross(u)
        # Uniformly spaced cut-outs are separated by solid partitions. The
        # lower rail drops to meet the top fillet of the walnut palm rest.
        center=V((s*40.318,29.4,-365.))
        m=Matrix([u,v,a]).transposed()
        for j in range(5):
            z=-456.7+j*45.814
            p=V((center.x,center.y,z))
            hatch(o,p,a,u)
            for h in [-1,1]:
                o.block(p+v*h*11.88-a*2.7,(45.89,6.471,4.87),'hull',1.117,m)
        for j in range(6):
            pos=center+Z*(-114.61+j*45.814)-a*2.84
            o.block(pos,(7.61,24.136,5.531),'hull',1.291,m)
        # Dark handrail and worn inlaid edge.
        p0=center-v*15.151-a*.37
        p1=center+v*15.231-a*.37
        o.barrel(p0-Z*119.,p0+Z*119.,2.118,'tarnish',11,lip=.767)
        o.barrel(p1-Z*119.,p1+Z*119.,1.476,'marina',11,lip=.641)
        q=-X*s
        o.block((s*46.553,.64,-364.),(7.274,36.017,246.17),'hull',2.716,steps=3)
        o.block((s*48.771,-12.171,-364.),(4.491,7.144,243.44),'oldkeel',1.631)
        o.block((s*47.481,8.631,-364.),(5.031,2.179,225.21),'cutwater',.893)
        for z in (-467.,-397.,-318.43,-269.74):
            o.fastener((s*50.271,-3.141,z),-q,3.914,'marina')
        for h in [-1,1]:
            o.trail([V((w*s,-30.41+4.173*h,z)) for z,w,*_ in body[2:9]],.761,'oldbrown',7,Y)
    o.block((0.,47.166,-364.),(62.72,15.61,248.714),'hull',6.221,steps=3)
    for s in (-1,1):
        o.barrel((s*17.64,55.,-482.),(s*17.64,55.,-238.),1.79,'oldkeel',8)
        o.barrel((s*22.48,54.24,-482.),(s*22.48,54.24,-238.),.943,'cutwater',8)
    plate(o,(0.,56.213,-355.),Y,X,18.219,226.631,3.241,'tipiron',6.41,.63)
    for j in range(13):
        o.block((0.,56.224,-461.+17.61*j),(14.733,1.241,1.814),'rib',.543,steps=1)
    # A broad copper nose band and a pair of steel ears.
    loft(o,[(-512.,37.,44.741,-57.,23.,29.,.073),
        (-508.,45.357,51.86,-64.,28.,30.,.711),(-504.,48.64,55.79,-69.711,30.,31.,.197),
        (-498.241,49.94,56.732,-72.811,32.,31.,.19),(-489.,51.077,57.271,-73.897,33.,31.7,.14),
        (-485.17,51.611,57.381,-74.251,33.,33.,.521),
        (-483.671,50.737,56.47,-73.227,32.,33.,.84),
        (-481.37,49.481,55.411,-71.93,32.,33.,.119)],'oldkeel',9)
    for s in (-1,1):
        o.fastener((s*50.731,-9.21,-495.48),s*X,4.87,'tarnish')
        o.fastener((s*14.412,57.311,-493.774),Y,3.24,'rib')
    for s in (-1,1):
        p=V((s*49.318,21.346,-505.74))
        o.block(p,(8.134,21.47,12.631),'marina',3.971)
        o.fastener(p+X*s*4.417,X*s,3.741,'oldkeel')
    o.block((0.,26.,-511.),(54.12,23.761,15.44),'tipiron',4.419)


def stern(o):
    stock_grip(o,'blackrope')
    # A long green weatherproof upper stock ribbed in brass. Its top falls
    # away under the cheek and is completely out of frame at the shoulder.
    stations=[
        (68.,41.,49.86,-14.,13.,8.,.16),
        (74.,44.,52.,-16.,14.,8.,.617),
        (89.,43.231,51.57,-16.31,14.,8.,.144),
        (108.,42.183,50.721,-17.612,14.,8.,.091),
        (126.,41.711,49.34,-19.31,13.61,8.,.07),
        (155.,40.266,46.84,-22.67,13.54,8.48,.113),
        (181.,39.111,44.217,-27.717,13.24,8.33,.183),
        (201.,38.611,39.161,-35.217,13.21,8.37,.136),
        (225.,38.619,29.071,-48.618,13.11,9.21,.087),
        (248.,39.977,14.138,-77.91,13.18,11.,.11),
        (263.,40.471,-1.796,-103.716,12.,11.42,.09),
        (282.,42.157,-28.814,-135.91,12.,13.446,.14),
        (304.,44.113,-60.414,-171.311,13.,14.31,.24),
        (322.,44.26,-85.214,-196.31,13.,13.,.11,'cutwater'),
        (342.,44.731,-123.81,-231.14,12.,13.,.24,'blackrope')]
    rings=loft(o,stations,'hull',10)
    for i in [3,5,8,11]:
        line=rings[i][:22]
        o.trail(line,.776,'cutwater',7)
        o.trail([v+Z*.67 for v in line],.356,'oldkeel',7)
    for s in [-1,1]:
        lip=[V((s*(w-.61),t-r-9.17,z)) for z,w,t,b,r,*_ in stations[:12]]
        o.trail(lip,2.13,'oldkeel',10)
        o.trail([p-Y*2.613 for p in lip],.692,'cutwater',7)
        o.trail([p+Y*2.947 for p in lip],.437,'ivorystripe',7)
        top=[V((s*(w-r-6.331),t,z)) for z,w,t,b,r,*_ in stations[:12]]
        o.trail(top,.893,'cutwater',7)
        o.trail([p+X*1.41*s-Y*.11 for p in top],.527,'oldkeel',7)
    for i,k,width in [(2,'oldkeel',6.331),(6,'tarnish',4.64),(9,'marina',7.71),(12,'oldkeel',8.831)]:
        row=[]
        for q,a,w in [(-1.,-.613,.09),(-1.,1.211,.741),(-.843,2.313,.881),
                (-.521,2.71,.133),(.554,2.71,.147),(.867,2.213,.736),(1.,1.417,.217),(1.,-.371,.071)]:
            p=stations[i]
            b=stations[i+(-1 if q<0 else 1)]
            z=p[0]+width*q
            amt=(z-p[0])/(b[0]-p[0])
            shape=[mix(r,t,amt) for r,t in zip(p[:6],b[:6])]
            row.append((z,shape[1]+a,shape[2]+a,shape[3]-a,shape[4],shape[5],w))
        parts=loft(o,row,k,9,close=False)
        for j in [2,5]:
            o.trail(parts[j]+[parts[j][0]],.611,'marina',7)
        for s in [-1,1]:
            z,l,h,b,*_=stations[i]
            o.fastener((s*(l+2.61),(h+b)*.5,z),X*s,3.54,'marina')
            if i in (2,9):
                o.fastener((s*18.,h+2.38,z),Y,3.82,'tarnish')
    # A broken dash and crossing channel marks from the old water patrol.
    for j in (0,1,2):
        z=119.713+j*10.627
        y=49.826-j*.817
        pos=V((.0,y,z))
        for s in [-1,1]:
            a=pos+V((s*12.761,.372,-2.712))
            b=pos+V((.0,-.17,4.611))
            o.barrel(a,b,1.31 if j==0 else .927,'ivorystripe',8,r2=1.173)
    for s in (-1,1):
        p=V((s*42.321,.0,116.417))
        o.fastener(p,X*s,4.61,'oldkeel')
    o.block((.0,-13.737,282.7),(61.231,19.74,62.871),'blackrope',8.974,spin(X,.941),steps=4)

def build():
    reset()
    R.seed(65379)
    o=Metal('Frame')
    m=Metal('Magazine',BASE)
    lever=Metal('Action')
    portside(o)
    breech(o)
    boxmag(o,m)
    lamps=meter(o)
    catch(lever)
    compass(o)
    flue(o)
    gallery(o)
    stern(o)
    from loading_lips import finish_magazine
    return [o,m,lever,*lamps]+finish_magazine(m,True)

def save():
    finish("boatswain",build(),.034,48)

if __name__=="__main__":
    save()
