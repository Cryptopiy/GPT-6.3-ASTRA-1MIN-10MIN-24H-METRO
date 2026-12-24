"""Бурун. Hand-built stylised maritime prop for the ferryman.
The scalloped copper cover is inspired by the seam of a battered diving helmet.
The raised wave, wooden ribs, red paper and leather pockets echo study 05."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from loft import *

colors.update(dict(brazier='9a543b',rosebay='623e2e',tealoxide='324944',tipiron='272f3a',
    tarnish='946334',oldbrown='44261a',elmwood='754126',tarwood='2e1b14',paperred='9d211b',
    leafred='d54a31',carmine='4a1116',wakebeam='ffdb75',pearl='ddc184',sable='26201e'))

def fairing(o):
    # z, half width, shoulders and keel, top and bottom curves, edge wear.
    x=[
        (-213.,39.,49.,-54.,28.,14.,.2,'marina'),
        (-211.,43.1,52.,-56.5,31.,12.,.46,'marina'),
        (-205.,45.11,53.174,-57.,34.,9.,.753,'marina'),
        (-197.,45.311,53.471,-57.,34.,9.,.19,'marina'),
        (-194.,45.77,53.861,-57.,34.,9.,.078,'gunblack'),
        (-193.3,46.13,54.171,-57.,34.,9.,.31),
        (-192.8,46.784,54.861,-57.,35.,9.,.619),
        (-188.,47.,55.16,-57.,36.,9.,.29),
        (-181.,47.,55.89,-57.,37.,9.,.0),
        (-168.,47.,56.472,-57.,37.,9.,.06),
        (-149.,47.,56.691,-57.,37.,9.,.03),
        (-126.,47.,56.839,-57.,37.,9.,.07),
        (-104.,47.,57.,-57.,37.,9.,.072),
        (-87.,47.,57.,-49.,37.,8.,.034),
        (-73.,47.,57.,-30.,37.,8.,.087),
        (-63.,47.,57.,-20.,37.,6.,.092),
        (-55.,47.,57.,-15.,37.,5.,.04),
        (-43.,47.,57.,-13.,37.,5.,.02),
        (-34.,47.,57.,-13.,37.,5.,.03),
        (-14.,47.,57.,-13.,37.,5.,.05),
        (0.,47.,57.,-13.,37.,5.,.047),
        (12.,47.,56.92,-13.,37.,5.,.076),
        (26.,46.92,56.74,-13.,37.,5.,.042),
        (34.,46.623,56.5,-13.,37.47,5.,.084),
        (41.,46.412,56.201,-13.,38.,5.,.047),
        (49.,46.,55.68,-13.,38.,5.,.052),
        (61.,45.689,54.612,-13.21,38.,5.,.046),
        (72.,45.227,53.27,-13.61,38.,5.,.071),
        (81.,44.815,51.57,-13.24,38.,5.,.107),
        (87.,44.36,49.935,-12.1,38.,5.,.132),
        (91.11,44.01,48.02,-11.631,38.,5.,.266),
        (92.52,43.53,47.41,-11.24,37.88,5.,.73),
        (93.67,42.736,46.787,-10.572,37.46,5.,.881),
        (94.15,41.47,45.732,-9.957,36.73,5.,.556),
        (94.472,40.31,44.471,-8.517,35.42,5.,.057,'rosebay')]
    def weather(p,i,j):
        ding=sin(p.z*.247+p.x*.428+p.y*.319)
        return (.964+.035*ding,.146*max(.0,ding))
    ring=loft(o,x,'brazier',12,fade=weather)
    # The rear cap turns around the stock in two visible lips.
    loft(o,[(89.,42.76,45.,-11.,36.,6.,.241),
            (94.,41.14,44.411,-10.432,36.,6.,.387),
            (96.,41.,44.31,-10.21,36.,6.,.12),
            (96.811,40.,43.41,-9.36,36.,6.,.66),
            (98.,39.,42.16,-8.,36.,6.,.147)],'marina',10)
    # Rolled seams run across the upper quarters of the hull.
    for i,small in [(8,False),(12,True),(21,True),(26,False),(31,False)]:
        row=ring[i][:26]
        o.trail(row,.521 if small else .811,'rosebay',7)
        o.trail([v+Z*.817 for v in row],.272 if small else .493,'tarnish',6)
        for side in (-1,1):
            p=V((x[i][1]*side,x[i][2]-x[i][4],x[i][0]))
            o.barrel(p,V((p.x,x[i][3]+6.,p.z)),.539 if small else .715,'rosebay',6)
    for side in (-1,1):
        a,b=X*side,-Z*side
        o.trail([V((w*side,y+5.,z)) for z,w,t,y,r,lo,*_ in x[5:-2]],1.57,'rosebay',9)
        o.trail([V(((w-.12)*side,y+8.66,z)) for z,w,t,y,r,lo,*_ in x[5:-2]],.629,'tarnish',7)
        for z,y,r in [(-181.,9.,4.71),(-36.,7.14,5.21),(31.,6.,3.84),(77.,1.61,4.267)]:
            p=V((side*(47. if z<32. else 45.1),y,z))
            o.fastener(p,a,r,'tarnish')
        # A pair of narrow brass witness stripes and punched rivets trace the arch.
        for j in [2,3,7,10]:
            px=[r[25-j if side<0 else j] for r in ring[8:30]]
            if j<4:
                o.trail(px,.461,'rosebay' if j==2 else 'tarnish',6,Y)
            if j==7:
                for i in [8,20,27]:
                    p=ring[i][25-j if side<0 else j]
                    o.fastener(p,axis(X*side*.633+Y*.77),2.073,'marina')
    o.block((0.,-23.,-145.),(78.,73.,117.),'tipiron',7.4,steps=4)
    for side in [-1,1]:
        o.block((34.14*side,-58.1,-145.),(9.73,11.44,114.),'rib',4.37,steps=3)
    o.block((0,-60.4,-142.),(51.37,6.17,105.),'gunblack',2.45)
    # Small worn rib on the crown.
    sel=[V((.0,t+.111,z)) for z,w,t,*_ in x[7:26]]
    o.trail(sel,1.321,'rosebay',10)
    for s in (-1,1):o.trail([v+X*s*2.39 for v in sel],.65,'ochre',7)

def coupling(o):
    # The cast bow collar has darker nested strips and a projecting key.
    loft(o,[(-226.,39.,54.,-57.,26.,24.,.078),
        (-225.67,42.872,55.16,-58.11,28.,23.,.56),
        (-224.,45.,56.14,-59.2,31.,21.,.873),
        (-222.,45.41,56.54,-59.4,31.,20.,.187),
        (-214.,45.41,56.54,-59.4,31.,20.,.173),
        (-212.,45.76,55.961,-58.61,32.,17.,.712),
        (-208.,45.87,55.62,-57.91,33.,16.,.08,'rosebay'),
        (-205.71,46.12,56.17,-58.18,34.,15.,.41,'tarnish'),
        (-204.,46.633,56.71,-58.566,34.,14.,.66,'tarnish'),
        (-197.,47.,56.97,-59.07,35.,12.,.16,'tarnish'),
        (-195.,47.,56.87,-58.76,35.,11.,.69,'tarnish'),
        (-193.,46.,55.02,-57.,35.,10.,.02,'gunblack')],'tipiron',11)
    for s in [-1,1]:
        o.block((s*45.44,-17.33,-213.92),(4.36,46.,15.341),'tipiron',2.13)
        o.fastener((s*47.73,-3.18,-214.),s*X,4.481,'tarnish')
        o.fastener((s*47.82,-29.41,-214.),s*X,3.813,'rib')
    for s in [-1,1]:
        o.fastener((s*8.867,56.51,-217.824),Y,3.12,'tarnish')


def wheel(o,origin,normal,right,diameter,spokes=8):
    # A knurled helm crest under the wave emblem. Raised, not printed.
    d,u=axis(normal),axis(right)
    p=V(origin)
    v=d.cross(u)
    unit=diameter/28.
    def place(x,y,z):
        return p+(x*u+y*v+z*d)*unit
    o.barrel(place(0,0,-1.47),place(0,0,.57),12.71*unit,'rosebay',40,lip=.64*unit)
    o.rim(place(0,0,.464),d,11.93*unit,.53*unit,'tarnish',38,7)
    o.barrel(place(0,0,.13),place(0,0,.74),11.28*unit,'tealoxide',40,lip=.281*unit)
    for i in range(spokes):
        a=tau*i/spokes
        e=u*cos(a)+v*sin(a)
        o.barrel(place(.0,.0,1.08)+e*2.7*unit,place(.0,.0,1.08)+e*13.4*unit,.55*unit,'tarnish',8)
        f=place(0,0,1.08)+e*13.4*unit
        o.barrel(f-e*2.41*unit,f+e*.841*unit,1.033*unit,'ochre',10,lip=.391*unit)
    o.rim(place(0,0,1.14),d,8.739*unit,1.17*unit,'ochre',38,8)
    o.rim(place(0,0,1.73),d,8.328*unit,.483*unit,'firebrass',38,6)
    o.barrel(place(0,0,.46),place(0,0,2.117),3.29*unit,'ochre',19,lip=.667*unit)
    o.barrel(place(0,0,1.53),place(0,0,2.431),1.473*unit,'marina',16,lip=.423*unit)

def surf(o):
    # Port side bears the wave. A second low embossed curl completes the crest.
    p=V((-47.06,9.23,1.1))
    wheel(o,p,-X,Z,27.383)
    for s in (-1,1):
        for j in range(3):
            pts=[]
            for q in arc(.0,1.,17):
                x=14.32+(17.37 if s<0 else 31.7)*q-j*2.11
                y=-1.613+3.377*sin(q*1.7*pi-.447)-j*3.13+q*q*4.143
                pts.append((s*x,y))
            ribbon(o,p-X*.267,-X,Z,pts,'ochre' if j==0 else 'tarnish','rosebay',.781-j*.109)
    # The reverse face is interrupted by the sliding polished cheek.
    plate(o,(47.91,3.8,-126.),X,-Z,107.,36.,3.31,'rosebay',7.31,.733)
    plate(o,(48.17,3.8,-126.),X,-Z,101.,31.,2.34,'gunblack',6.73,.46)
    for y in (-9.771,17.832):
        o.barrel((48.11,y,-176.21),(48.11,y,-76.52),1.144,'rib',9)
    for x in (-32.573,32.573):
        for z in (-146.7,-169.37):
            o.fastener((x,48.91,z),axis(Y*.77+X*.59*(1 if x>0 else -1)),2.971,'marina')

def moving(o):
    plate(o,(48.433,3.8,-129.),X,-Z,89.3,25.79,4.,'cool',6.61,.611)
    plate(o,(48.874,3.8,-127.),X,-Z,78.,19.391,2.,'nickel',4.1,.434)
    o.barrel((46.,4.18,-122.386),(59.17,4.18,-122.386),6.713,'marina',19,lip=1.073)
    o.barrel((57.21,4.18,-122.386),(71.289,4.18,-122.386),5.622,'rib',18,r2=7.117,lip=1.341)
    o.barrel((66.771,4.18,-122.386),(75.31,4.18,-122.386),8.712,'rosebay',26,lip=1.814)
    for j in range(3):
        o.rim((69.21+j*1.93,4.18,-122.386),X,8.739,.594,'tarnish',24,6)
    o.fastener((75.24,4.18,-122.386),X,4.351,'marina')
    o.block((0.,-63.,-146.),(49.83,6.531,86.722),'cool',2.847)
    for x in [-18.,18.]:
        o.block((x,-66.16,-151.),(4.791,3.24,67.43),'rib',1.494)
    plate(o,(0.,-66.53,-131.),-Y,X,20.,38.,3.21,'rib',7.21,1.14)

def stock(o):
    stock_grip(o,'oldbrown')
    body=[
        (51.,31.,39.52,-41.,.87,1.,.232),
        (77.,35.,41.37,-35.,.87,1.,.238),
        (94.,36.67,41.02,-31.,.85,1.,.391),
        (103.,37.46,40.31,-29.,.82,.937,.166),
        (115.,36.11,38.,-31.71,.84,.933,.147),
        (127.,34.13,33.76,-38.41,.844,.883,.063),
        (135.,33.44,30.77,-42.118,.84,.851,.123),
        (149.,34.32,25.86,-50.21,.81,.865,.07),
        (164.,35.16,19.732,-59.87,.817,.845,.074),
        (183.,36.882,11.64,-71.14,.73,.81,.18),
        (209.,39.16,-1.17,-98.38,.713,.784,.094),
        (231.,42.731,-9.61,-128.166,.667,.714,.086),
        (254.,44.812,-23.331,-153.34,.653,.685,.089),
        (278.,46.446,-44.3,-186.2,.631,.676,.187),
        (301.,46.446,-65.3,-208.24,.631,.676,.087),
        (341.,46.12,-97.312,-238.61,.582,.661,.176),
        (362.,45.6,-112.43,-256.14,.552,.652,.412,'tarwood')]
    loft(o,body,'elmwood',10,oval)
    def clamp_at(idx,width,key):
        row=[]
        for t,extra,w in [(-1.,-.51,.0),(-1.,1.33,.241),(-.851,2.111,.871),(-.483,2.41,.11),
                (.493,2.41,.06),(.812,2.187,.676),(1.,1.39,.721),(1.,-.41,.11)]:
            k=idx+(-1 if t<0 else 1)
            p=body[idx]
            b=body[k]
            z=p[0]+width*t
            amt=(z-p[0])/(b[0]-p[0])
            shape=[mix(a,q,amt) for a,q in zip(p,b)]
            row.append((z,shape[1]+extra,shape[2]+extra,shape[3]-extra,shape[4],shape[5],w))
        rings=loft(o,row,key,10,oval,False)
        for i in (2,5):
            o.trail(rings[i]+[rings[i][0]],.651,'tarnish',6)
        for s in [-1,1]:
            q=V((s*(body[idx][1]+2.37),(body[idx][2]+body[idx][3])*.5,body[idx][0]))
            o.fastener(q,X*s,3.13,'tarnish')
    clamp_at(3,5.741,'rosebay')
    clamp_at(9,8.811,'marina')
    clamp_at(12,9.614,'rosebay')
    # Knotted cord and iron D-ring at the stock.
    o.barrel((0.,-96.,237.),(0.,-131.71,237.),7.34,'gunblack',16,lip=.733)
    o.rim((0.,-134.41,237.),X,8.967,2.473,'tarnish',24,8)
    # A short row of uneven tally cuts on one side of the wooden wrist.
    for j in range(4):
        z=132.+4.741*j
        t=(z-127.)/22.
        y=mix(33.76,25.86,t)
        a=V((-16.14,y-3.1,z))
        b=V((-24.3,y-8.42,z+1.41))
        q=cubic(a,a+V((-3.44,-1.23,.27)),b+V((2.21,2.1,-.43)),b,7)
        o.trail(q,.513,'tarwood',7)
        o.trail([v+Z*.46 for v in q],.261,'oldbrown',5)

def bow(o):
    # The pair of blued tubes read as one clean silhouette from the rear.
    p=Y*24.
    o.lathe(p,Z,[(-851.,24.74,.19,'gunblack'),(-851.,27.431,.714),
      (-850.43,28.481,.92),(-848.76,29.042,.554),(-844.77,29.056,.174),
      (-843.51,28.131,.17),(-840.67,28.144,.143),(-838.77,28.992,.811),
      (-822.146,29.,.224),(-821.266,28.479,.842),(-818.,27.86,.13),
      (-814.,26.77,.174),(-801.,26.276,.091),(-774.,26.228,.09),
      (-643.,26.871,.0),(-509.,27.66,.0),(-316.,28.384,.0),
      (-293.,28.467,.194),(-251.,29.26,.14),(-220.,29.67,.411),(-203.,28.717,.151)],
        'tipiron',52)
    o.rim(p-Z*849.,Z,28.711,1.12,'rib',45)
    o.rim(p-Z*823.,Z,28.787,.712,'marina',45)
    o.lathe(p,Z,[(-783.,17.43,.0,'gunblack'),(-837.,17.44,.0,'gunblack'),
        (-848.,17.993,.17,'rib'),(-850.83,18.733,.927,'rib'),
        (-851.54,20.247,.471),(-851.471,24.872,.719),(-850.73,25.39,.14)],'cool',48)
    o.barrel(p-Z*789.,p-Z*786.,18.7,'gunblack',40,ao=.17)
    m=-Y*42.
    o.barrel(m-Z*777.,m-Z*179.,22.87,'rib',38,r2=23.91,lip=2.16)
    o.barrel(m-Z*753.,m-Z*697.,24.11,'marina',36,lip=1.41)
    o.lathe(m,Z,[(-794.41,16.076,.27),(-793.6,18.337,.683),(-788.12,21.173,.094),
        (-783.2,23.12,.14),(-782.3,25.114,.931),(-780.1,25.863,.4),(-757.713,25.81,.192),
        (-754.31,26.721,.54),(-743.3,26.72,.811),(-741.87,26.18,.81),(-740.36,23.211,.216)],'rosebay',36)
    for i in range(7):
        o.rim(m-Z*(777.4-i*3.073),Z,25.791,.826,'tipiron' if i%2 else 'marina',32,6)
    o.barrel(m-Z*794.413,m-Z*785.,16.22,'marina',28,lip=1.487)
    o.fastener(m-Z*794.27,-Z,7.14,'tarnish')
    for z in [-726.5,-242.461]:
        loft(o,[(z-11.21,29.,54.381,-66.2,27.,23.,.257),
                (z-10.4,30.117,55.317,-67.47,28.,23.61,.812),
                (z-8.47,31.291,56.097,-68.49,29.1,24.27,.291),
                (z+8.47,31.291,56.097,-68.49,29.1,24.27,.142),
                (z+10.4,30.117,55.317,-67.47,28.,23.61,.673),
                (z+11.21,29.,54.381,-66.2,27.,23.,.211)],'marina',8)
        o.rim(p+Z*z,Z,31.411,1.394,'tarnish',36,7)
        o.rim(m+Z*z,Z,26.871,1.34,'tarnish',36,7)
        for s in (-1,1):
            o.fastener((s*31.17,-10.761,z),X*s,5.429,'ochre')
    # Fine raised rib and anti-glare lines.
    o.block((0,55.751,-521.31),(12.641,3.737,575.73),'rib',1.693,steps=3)
    for j in range(12):
        z=-272.-j*46.2
        o.block((0,51.271,z),(8.542,10.81,10.426),'tipiron',1.843)
        o.block((0,55.681,z),(10.84,3.931,18.44),'marina',1.653)
        for offset in range(3):
            o.block((0,57.816,z+offset*2.761),(9.437,.517,1.04),'gunblack',.21,wear=.111,steps=1)
    for s in (-1,1):
        o.barrel((s*4.178,57.54,-817.),(s*4.178,57.54,-255.),.49,'cool',6,caps=False)
    o.block((0.,54.,-795.),(23.,10.,46.),'marina',3.371,steps=3)
    o.block((0.,58.37,-797.),(18.731,6.239,36.374),'tarnish',2.077)
    o.block((0.,66.64,-797.),(9.2,22.,22.16),'tipiron',2.18,steps=3)
    o.block((0.,73.711,-801.472),(6.379,12.137,18.614),'rosebay',2.161)
    o.gem((0.,79.,-789.21),Z,4.76,'tarnish','capsule','wakebeam',28)

def backsight(o):
    # The notch stays open even when wet highlights cross its rear edge.
    plate(o,(0.,60.684,-51.341),Y,X,48.872,53.617,5.81,'rosebay',7.261,1.11)
    plate(o,(0.,63.77,-51.78),Y,X,47.41,46.94,4.723,'tipiron',5.31,1.211)
    plate(o,(0.,65.74,-47.73),Y,X,44.73,33.11,4.921,'rib',5.173,.98)
    o.block((0.,66.81,-49.76),(41.737,7.11,25.12),'marina',2.473,steps=3)
    for s in (-1,1):
        p=V((s*15.421,75.741,-48.12))
        o.block(p,(15.37,20.871,28.319),'tipiron',3.791,steps=4)
        o.barrel(p+Z*9.371,p+Z*14.77,6.39,'marina',18,lip=.721)
        o.fastener(p+Z*14.71,Z,3.721,'tarnish',angle=-.541*s)
        o.fastener(p+X*s*7.346,X*s,3.211,'cool')
        for j in range(6):
            o.block(p+Y*10.416+Z*(-8.686+j*3.081),(9.98,.862,1.382),'rib',.391,steps=1)
        o.block((s*9.311,79.,-33.93),(1.942,5.64,.745),'pearl',.312)
    o.fastener((0.,60.826,-71.541),Y,3.44,'tarnish')
    for z in (-115.,-161.,17.87):
        p=V((0.,57.013,z))
        o.barrel(p-Y*.71,p+Y*1.677,7.16,'rosebay',28,lip=1.13)
        o.fastener(p+Y*1.76,Y,4.944,'tarnish',angle=.421+z*.017)
    o.fastener((0.,53.017,72.1),axis(Y+Z*.156),5.41,'marina')

def rollers(o):
    # Turned walnut ribs with round shoulders and inset dark grooves.
    c=-Y*42.
    for s in (-1,1):
        q=c+X*s*29.831
        o.block(q-Z*244.,(11.423,17.74,213.),'cool',3.181,steps=3)
        o.block(q-Z*244.+X*5.7*s,(1.937,6.114,196.),'marina',.819)
    o.barrel(c-Z*557.,c-Z*305.321,39.273,'tarwood',32,lip=3.271)
    section=[]
    for i in range(16):
        r=44.717+sin(i*pi/15.)*3.462+.673*sin(i*1.718)
        z=-544.72+i*14.112
        for a,b,w,k in [(-7.056,-5.11,.03,'tarwood'),(-6.419,-3.13,.14,'oldbrown'),(-5.648,-1.47,.391,'elmwood'),
                (-4.414,-.712,.467,'elmwood'),(-2.87,-.261,.216,'elmwood'),(.34,.0,.117,'elmwood'),
                (3.64,-.182,.187,'elmwood'),(5.1,-.647,.412,'elmwood'),(6.141,-2.116,.271,'elmwood'),(6.82,-4.33,.056,'oldbrown')]:
            section.append((z+a,r+b,w,k))
    o.lathe(c,Z,section,'elmwood',42)
    for z in (-556.844,-315.713):
        o.lathe(c+Z*z,Z,[(-9.,36.74,.16),(-8.57,41.71,.66),(-6.1,43.72,.816),
           (-4.47,44.03,.311),(4.13,44.04,.146),(6.87,43.42,.911),
           (8.34,41.647,.417),(8.467,38.17,.064),(6.11,25.74,.016),(-8.11,25.74,.018)],'rosebay',40,closed=True)
        for s in (-1,1):
            o.rim(c+Z*(z+s*3.),Z,44.118,.971,'tarnish',43,6)
            o.fastener(c+X*s*43.91+Z*z,X*s,3.116,'rib',flange=False)


POCKETS=[V((-71.31,-12.843,-59.241)),V((-71.38,-12.821,-104.224)),V((-71.316,-12.33,-149.27))]
LOOSE=V((0.,-82.1,-142.17))

def parcel(o,p,d,idx):
    # Red paper, a folded rosette and a worn bronze cap with a wheel stamp.
    u,v=perps(d,-X)
    o.lathe(p,d,[(-49.312,14.61,.24,'carmine'),(-49.23,15.92,.723,'leafred'),
        (-48.272,16.334,.61),(-46.282,16.431,.422),(-38.234,16.431,.19),
        (-21.41,16.492,.217),(16.413,16.589,.12),(30.417,16.594,.116)],'paperred',32)
    o.barrel(p-d*49.11,p-d*43.74,15.311,'carmine',26,lip=.415)
    for i in range(8):
        a=tau*i/8.
        e=u*cos(a)+v*sin(a)
        end=u*cos(a+.19)+v*sin(a+.19)
        o.barrel(p-d*49.163+e*1.41,p-d*49.119+end*14.77,.714,'paperred',6,r2=1.27)
    for i in range(12):
        a=tau*i/12.
        e=u*cos(a)+v*sin(a)
        o.barrel(p+e*16.442-d*46.722,p+e*16.562+d*26.744,.139,'carmine',5,caps=False)
    for t,col,r in [(-42.11,'leafred',.528),(-34.11,'carmine',.753),(-29.171,'carmine',.631),
                (15.11,'carmine',.671),(23.17,'pearl',.541)]:
        o.rim(p+d*t,d,16.48,r,col,31,5)
    o.lathe(p,d,[(25.1,16.434,.11,'marina'),(25.21,17.146,.84),(26.42,17.511,.63),
         (27.41,17.66,.08),(29.39,17.433,.09),(42.217,17.619,.163),
         (43.43,17.377,.243),(45.71,17.117,.18,'marina'),(46.183,17.808,.477),
         (46.54,18.644,.836),(47.96,19.11,.361),(49.74,19.022,.31),
         (50.442,18.44,.817),(50.871,17.27,.641),(50.863,15.261,.119),
         (50.29,14.38,.42,'rosebay'),(50.06,13.879,.14,'marina'),
         (50.39,13.371,.341),(50.816,12.67,.66),(50.874,6.11,.13),
         (50.76,5.17,.617),(49.941,4.71,.123,'marina')],'tarnish',34)
    o.barrel(p+d*48.432,p+d*50.467,4.91,'marina',21,lip=.61)
    o.barrel(p+d*49.114,p+d*50.731,3.911,'cool',21,lip=.416)
    o.rim(p+d*51.,d,6.44,.42,'ochre',24,5)
    o.rim(p+d*28.352,d,17.48,.35,'rosebay',30,5)
    for i in range(8):
        a=tau*(i+.1+idx*.231)/8
        e=u*cos(a)+v*sin(a)
        b=d.cross(e)
        q=p+d*50.887+e*9.826
        o.barrel(q-e*1.944,q+e*1.774,.424,'marina',6)
        o.barrel(q-e*1.831+b*1.21,q+e*1.24+b*1.21,.38,'ochre',6)

def pockets(o):
    plate(o,(-52.723,-14.141,-107.623),-X,Z,147.235,68.981,8.361,'marina',10.7,1.837)
    plate(o,(-55.72,-15.473,-107.16),-X,Z,139.76,55.468,6.573,'harness_dark',7.131,1.746)
    for z in (-36.6,-173.6):
        o.fastener((-55.61,-15.41,z),-X,4.11,'tarnish')
    for p in POCKETS:
        # A half-loop of leather goes around the visible side of the pocket.
        cords=[]
        for y,r,w,mat in [(-21.41,16.94,.118,'harness_dark'),(-21.17,19.71,.381,'harness_dark'),
           (-20.34,20.247,.622,'welt'),(-18.91,20.41,.481,'welt'),(-16.46,19.919,.177,'harness'),
           (4.11,19.943,.212,'harness'),(7.071,20.312,.412,'welt'),(8.42,20.214,.539,'welt'),
           (9.21,19.877,.683,'welt'),(9.482,17.161,.118,'harness_dark')]:
            row=[]
            for a in arc(-2.141,2.141,27):
                e=-cos(a)*X+sin(a)*Z
                q=p+e*r+Y*y
                row.append(o.point(q,e,w))
            if cords:
                o.mat(mat)
                o.connect([cords[-1],row],False)
            cords.append(row)
        for h in [-15.471,4.14]:
            for a in arc(-2.,1.937,20):
                tangent=lambda k:p+Y*h+(-cos(k)*X+sin(k)*Z)*20.11
                o.barrel(tangent(a),tangent(a+.114),.467,'linenwax',5,caps=False)
        for a in (-1.768,1.768):
            e=-cos(a)*X+sin(a)*Z
            q=p+e*17.974-Y*5.87+X*6.11
            o.block(q,(19.524,28.811,4.71),'harness_dark',1.871)
        q=p-X*20.17-Y*6.21
        plate(o,q-X*.677,-X,Z,13.63,23.41,3.7,'rosebay',3.76,.831)
        o.fastener(q-X*.86,-X,3.631,'tarnish')

def build():
    reset()
    R.seed(732426)
    o=Metal('Frame')
    fairing(o)
    coupling(o)
    stock(o)
    bow(o)
    backsight(o)
    surf(o)
    pockets(o)
    handle=Metal('Action')
    rollers(handle)
    carriage=Metal('Carrier')
    moving(carriage)
    shell=Metal('Shell',LOOSE)
    parcel(shell,LOOSE,Z,1)
    spares=[]
    for j,p in enumerate(POCKETS):
        row=Metal('Spare'+str(j),p)
        parcel(row,p,Y,j)
        spares.append(row)
    return [o,handle,carriage,shell,*spares]

def save():
    finish("burun",build(),.034,52)

if __name__=="__main__":
    save()
