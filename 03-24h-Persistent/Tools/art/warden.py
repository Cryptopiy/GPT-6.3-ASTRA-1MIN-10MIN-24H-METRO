"""Shelter and pennant bar for the outside emergency station.
Origin is shared by the wall cabinet. Y up. +Z toward the approaching player.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from smithy import *

def roof(p):
    p.block((.0,12.,-8.),(479.,684.,33.),"edgeiron",13.1,steps=4)
    p.block((.0,-54.,3.),(445.,515.,4.7),"plate",1.94)
    # Rain cap. Returned edges at both gables and a shallow drip channel.
    for s in (-1,1):
        p.block((229.*s,-3.,11.),(22.,637.,24.),"cage",5.2)
        for y in (-273.,-89.,91.,289.):
            p.fastener((229.*s,y,23.),Z,6.1,"nut")
        d=X*s
        p.face2((s*258.,.0,.0),d,Z,[(z,y*s) for z,y in [(1.,-219.),(4.,-337.),(279.,-317.),(291.,-298.),
                (203.,-293.),(56.,-283.),(26.,-266.)]],"staysail",9.6,2.,5.,4)
        foot=V((s*235.,272.,82.))
        p.block(foot,(19.,13.,127.),"iron",5.)
        p.barrel(foot-Y*4.,foot+Y*38.,7.1,"nut",13,lip=2.1)
    p.block((.0,318.,129.),(553.,16.,308.),"staysail",6.,spin(X,.087))
    p.block((.0,345.,-4.),(541.,51.,21.),"cage",6.)
    p.barrel((-267.,301.,278.),(267.,301.,278.),8.7,"edgeiron",16)
    p.block((.0,291.,282.),(535.,22.,6.1),"staysail",2.4)
    for x in (-249.,-89.,89.,249.):
        p.fastener((x,348.,8.),Z,5.6,"tin")
        p.fastener((x,292.,286.),Z,3.8,"edgeiron")
    # Cable sleeve running into the concrete footing.
    line=cubic((-174.,-314.,13.),(-185.,-446.,41.),(-48.,-422.,34.),(-46.,-548.,22.),17)
    line+=cubic(line[-1],(-42.,-668.,21.),(-117.,-824.,35.),(-83.,-1223.,22.),33)[1:]
    p.trail(line,12.41,"braid",14)
    for j in range(1,len(line)-1,2):
        p.rim(line[j],line[j+1]-line[j-1],12.31,1.411,"rubber",16,6)
    for j in (13,24,43):
        q=line[j]
        p.block(q+Z*14.,(62.,18.,6.41),"iron",2.1)
        for s in [-1,1]:
            v=q+X*24.*s
            p.barrel(v-Z*46.,v+Z*17.,5.73,"iron",14,lip=1.1)
            p.fastener(v+Z*17.,Z,4.1,"nut")

def overhang(p):
    # Tension stays are behind the pennant. The top rail runs through
    # five loose brass rings exactly at the simulated attachment points.
    h=1788.
    depth=-247.
    p.block((252.,h-188.,depth),(25.,572.,153.),"edgeiron",9.)
    for a in [-402.,-247.,-73.,47.]:
        for u in (-52.,52.):p.fastener((267.,h+a,depth+u),X,11.3,"tin")
    p.block((281.,h,depth),(35.,94.,96.),"plate",6.)
    p.barrel((282.,h,depth),(1234.,h,depth),18.731,"staysail",22,lip=2.461)
    for x in [309.,335.,1196.,1219.]:
        p.rim((x,h,depth),X,19.1,3.11,"nut",24,7)
    p.bead((1235.,h,depth),(11.,23.,23.),"brass",15,9)
    p.barrel((278.,h-374.,depth-28.),(769.,h-27.,depth-36.),15.212,"edgeiron",15,lip=3.)
    p.block((289.,h-367.,depth-31.),(51.,76.,43.),"plate",8.6)
    p.fastener((288.,h-369.,depth-4.),Z,7.44,"tin")
    p.block((762.,h-24.,depth-21.),(73.,47.,52.),"iron",3.7)
    for i in range(5):
        x=386.+i*194.
        p.rim((x,h-12.,depth),X,33.,4.64,"brass",27,8)
        p.rim((x,h-55.,depth),Z,14.,4.617,"nut",24,7)
        for s in (-1,1):
            p.rim((x+s*8.351,h,depth),X,19.,1.776,"plate",19,6)

def build():
    reset()
    R.seed(7132)
    p=Metal("Pavilion")
    colors.update(dict(staysail='436961',cage='55473e',nut='8d7e63'))
    roof(p)
    overhang(p)
    finish("warden",[p],.112,39)

if __name__=="__main__":build()
