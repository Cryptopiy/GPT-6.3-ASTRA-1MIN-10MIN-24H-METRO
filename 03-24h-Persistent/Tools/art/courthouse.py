"""Two weathered offices either side of the water entrance. The projecting
ends have narrower, paired casements and a higher skyline than the wings."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from river_port import *
TEAL="portframe"
DUST="oldglass"
VOID="blindspot"
PINE="agedwood"
SILL="coasttin"
BRICK="wharftile"
DRY="dormer"
WH=2.136
WW=1.647
PX=2.823
PY=3.186
STOOL=1.042
WX=PX*3
colors.update(dict(portframe='364f50',coasttin='655f56',wharftile='995036',dormer='b28a5e'))

def casing():
    b=Part("Office")
    w=WW
    half=PX*.5
    space=(PX-WW)*.5
    # Deep reveal and stuccoed lintel band. The sill kick ends with a zinc lip.
    for s in [-1,1]:
        b.box((s*(half-space*.5),STOOL+WH*.5,.221),(space,WH,.636),YELLOW,.009,steps=1)
        b.box((s*(w*.5+.031),STOOL+WH*.5,.378),(.077,WH,.344),SALTS,.006,steps=1)
        b.box((s*(w*.5+.035),STOOL+WH*.5,.544),(.117,WH,.053),REVEAL,.007,steps=1)
    b.box((.0,STOOL*.5,.221),(PX+.004,STOOL,.636),YELLOW,.009,steps=1)
    b.box((.0,STOOL+.012,.451),(w+.184,.137,.474),LINTEL,.023)
    b.box((.0,STOOL+.067,.468),(w+.207,.038,.484),SILL,.008,spin(X,.057))
    b.box((.0,STOOL+WH,.45),(w+.192,.105,.23),SALTS,.013)
    b.box((.0,STOOL+.012,.706),(w+.204,.063,.029),SILL,.006,steps=1)
    for k in (-1,1):
        p=V((k*.663,STOOL-.189,.559))
        b.box(p,(.138,.254,.193),LINTEL,.012)
        b.box(p+Y*.114,(.226,.074,.271),REVEAL,.014)
    return b
def plinth():
    b=Part("Plinth")
    for j in range(3):
        x=(j-1)*PX/3.
        b.box((x,.418,.544),(PX/3.-.009,.901,.153),BASE,.012)
        b.box((x,.889,.588),(PX/3.-.006,.083,.176),STONE,.008)
        b.box((x,.081,.641),(PX/3.-.009,.194,.113),STONE,.009)
        for k in [-1.,1.]:
            b.tube((x+k*.356,.73,.613),(x+k*.356,.73,.627),.018,TRUSS,7)
    return b


def frame(n):
    b=Part("OfficeFrame"+str(n))
    w,h=WW,WH
    p=Y*(STOOL+WH*.5)
    b.box(p+Z*.213,(WW,.987*WH,.064),VOID,.005,steps=1)
    for s in [-1,1]:
        b.box(p+Y*s*(h*.5-.084)+Z*.293,(w,.099,.097),PINE,.008,steps=1)
        b.box(p+X*s*(w*.5-.054)+Z*.302,(.091,h,.124),TEAL,.007,steps=1)
        b.box(p+Y*s*(h*.5-.047)+Z*.333,(w,.101,.083),TEAL,.008,steps=1)
        b.box(p+X*s*.268+Z*.367,(.083,h,.109),TEAL,.005,steps=1)
    b.box(p+Y*.432+Z*.38,(w,.088,.099),TEAL,.008,steps=1)
    b.box(p+Y*.409+Z*.439,(w,.036,.034),SILL,.008,steps=1)
    for i in range(3):
        center=p+X*(i-1)*.517+Z*.335
        for j in range(2):
            c=center+Y*(.731 if j==1 else -.25)
            key=Y*.241 if j else Y*.684
            u=X*(.203 if i!=1 else .218)
            code=(n*31+i*4+j*7+int(un(0.,3.)))%5
            if (n==3 and i==0 and j==0) or (n==4 and i==2 and j==0):continue
            if n>0 and code in [1,3]:
                for a,d,f in [(c-key,u,key),(c+key,-u,-key),(c-u,-key,u),(c+u,key,-u)]:
                    if R.random()>.8:continue
                    corners=[a-d,a+d,a+.899*d+f*.391,a+.411*d+f*.081,
                        a+d*.329+f*un(.013,.492),a-d*.177+f*.186,a-d*.687+f*.109,a-d*.919+f*un(.196,.624)]
                    polygon(b,corners,Z,DUST)
                    beam(b,corners[3],corners[4],.011,.008,"glint")
            else:
                polygon(b,[c+u+key,c-u+key,c-u-key,c+u-key],Z,DUST)
            for s in [-1,1]:
                beam(b,c+s*u-key,c+s*u+key,.033,.049,PINE)
                beam(b,c+s*key-u,c+s*key+u,.041,.039,TEAL)
        if i!=1 and n>2:continue
        for s in [-1,1]:
            c=center-Y*.127+X*.226*s+Z*.11
            b.tube(c+Y*.082,c-Y*.082,.011,TRUSS,7,bevel=.004)
    if n in [2,3,5]:
        levels=[-.529,.121,.618] if n==5 else [-.549,.276]
        for j,y in enumerate(levels):
            a=p+Y*y+Z*(.569+.041*j)
            t=un(-.37,.371)
            if j==1 and n!=5:t=-.58
            length=un(1.974,2.067)
            b.box(a,(length,un(.139,.202),.054),PINE,.008,spin(Z,t))
            for s in [-1,1]:
                b.tube(a+spin(Z,t)@(X*(s*.881))+Z*.021,a+spin(Z,t)@(X*(s*.881))+Z*.038,.016,TRUSS,9)
            if n==2 and j==0:
                c=a+spin(Z,t)@(X*length*.46)
                for k in range(9):
                    root=c+Y*un(-.078,.076)+Z*un(-.027,.023)
                    b.tube(root,root+X*un(.083,.321)+Y*.111,.012,DRY,5,.002)
    return b


def frieze():
    b=Part("Frieze")
    for h,size,z,k in [
            (.052,.142,.671,SALTS),(.126,.106,.71,LINTEL),(.231,.147,.632,REVEAL),
            (.392,.197,.641,YELLOW),(.572,.187,.736,LINTEL),(.734,.136,.823,REVEAL),
            (.817,.077,.913,COPPER),(.901,.097,.933,OCHRE)]:
        b.box((0.,h,z*.5),(PX+.012,size,z),k,.012,steps=1)
    for j in range(7):
        x=(j-3)*PX/7
        b.box((x,.417,.719),(.167,.301,.348),LINTEL,.017)
        b.box((x,.293,.713),(.203,.098,.328),REVEAL,.012)
    b.tube((-PX*.5,.899,.91),(PX*.5,.899,.91),.091,COPPER,14)
    b.torus((PX*.5,.899,.91),X,.092,.008,OCHRE,14,6)
    b.box((0,1.763,.184),(PX+.009,1.826,.376),YELLOW,.009,steps=1)
    b.box((0,2.658,.277),(PX+.011,.112,.613),LINTEL,.017)
    b.box((0,2.733,.279),(PX+.009,.064,.63),COPPER,.012)
    return b


def fins():
    b=Part("EndTrim")
    for s in [-1,1]:
        x=s*(PX*.5-.036)
        b.box((x,6.077,.328),(.336,12.206,.773),REVEAL,.021)
        b.box((x+.073*s,6.14,.704),(.074,11.967,.117),YELLOW,.019)
        for h,w,d,k in [(.519,1.123,.844,BASE),(1.142,.177,.869,STONE),
                        (11.725,.193,.867,REVEAL),(11.966,.264,.951,LINTEL),
                        (12.196,.181,1.128,REVEAL),(12.343,.138,1.187,OCHRE)]:
            b.box((x,h,.372),(.508,w,d),k,.016)
    return b
def drainage():
    b=Part("RoofDrain")
    y=PY*3+.901
    d=.613
    path=[(.0,.159,.867),(.0,.281,.711),(.0,.445,d),(.0,y-.511,d),(.0,y-.16,.882),(.0,y,.914)]
    line(b,rounded_line(path,.118,5),.087,SILL,12)
    start=V(path[0])
    direction=axis(V(path[1])-start)
    b.torus(start,direction,.087,.009,OCHRE,14,6)
    b.tube(start,start+direction*.019,.08,VOID,12)
    for j in range(7):
        p=V((0.,j*1.516+.76,d))
        b.tube(p-Y*.027,p+Y*.036,.097,OCHRE,12)
        b.torus(p+Y*.063,Y,.086,.009,TEAL,12,5)
        for s in [-1,1]:
            q=p+X*.123*s-Z*.077
            b.box(q,(.117,.064,.043),TRUSS,.008)
            stud(b,q+Z*.02,Z,.017)
    bands(b,COPPER,Y,(0.,y,.869),[(-.359,.086),(-.272,.134),(-.219,.171),
          (-.059,.172),(-.043,.213),(-.01,.213),(.016,.197)],14)
    return b

def scar(index):
    b=Part("WallFall"+str(index))
    count=R.randint(5,9)
    rows=R.randint(6,11)
    drift=un(-.51,.55)
    for i in range(rows):
        bias=sin(pi*(i+.33)/rows)
        number=int(.395*count+count*.618*bias)
        for j in range(number):
            if R.random()>.896:continue
            y=(i-.5*rows)*.091
            x=(j-number*.5+.5*(i%2))*.264+drift*y
            p=V((x,y,.0))
            edge=un(.052,.109) if j==0 or j+1==number else un(.101,.134)
            b.box(p-Z*.032,(.262,.093,.083),SALTS)
            if (i==0 or i+1==rows) and R.random()>.337:continue
            if (j==0 or j==number-1) and R.random()>.536:continue
            rot=spin(Y,un(-.064,.068))@spin(Z,un(-.024,.027))
            b.box(p-Z*.022,(edge*2.,.081,.089),choice([BRICK,BRICK,BRICK,DRY]),.01,rot,steps=1)
            if j==0 or j+1==number:
                rock(b,p+X*(edge if j else -edge),(.053,.073,.052),LINTEL,None,6)
    return b
def dangling(i):
    b=Part("OurIvy"+str(i))
    for j in range(7):
        p=V((un(-.576,.551),-un(-.114,.024),un(-.011,.088)))
        ivy(b,p,un(.63,2.038),r=.012,scale=un(.743,1.518))
    return b

if __name__=="__main__":
    library('courthouse',[casing,plinth,frieze,fins,drainage,
            *(lambda i=i:frame(i) for i in range(6)),
            *(lambda i=i:scar(i) for i in range(4)),*(lambda i=i:dangling(i) for i in range(3))],.241,26)
