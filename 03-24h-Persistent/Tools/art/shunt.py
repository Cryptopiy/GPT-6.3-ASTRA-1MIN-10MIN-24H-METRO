"""Bayonet connection set on the leather gauntlet beside the brass dial.
The +Y axis coincides with the cartridge axis, the top surface is at 0.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from smithy import *

def build():
    reset()
    R.seed(7132)
    s=Metal("Shunt")
    spring=Metal("Check",(0.,-2.,0.),s)
    # Back plate and tapered collar above the stitched cuff.
    s.block((-4.,-16.416,.0),(51.,14.6,41.81),'harness_dark',5.127,steps=4)
    s.block((-1.,-11.33,.0),(42.17,7.761,37.94),'placket',3.391,steps=4)
    for i in [-1,1]:
        s.block((-20.,-9.314,11.76*i),(31.,5.42,10.67),'marina',2.4)
        s.fastener((-19.732,-6.186,11.76*i),Y,2.382,'ochre')
    s.barrel(-Y*15.3,-Y*8.,19.26,'gunblack',40,lip=2.15)
    s.lathe(O,Y,[(-13.,17.2,.0),(-11.,19.1,.272),(-10.,20.3,.871),(-8.,20.476,.836),(-7.,19.6,.176),
        (-6.,17.632,.041),(-5.141,17.716,.086),(-4.84,18.127,.629),(-3.76,18.383,.199),
        (-2.141,18.073,.176),(-1.38,17.52,.779),(-.49,16.851,.517),(.0,15.46,.146),
        (-.083,13.43,.431),(-.39,12.681,.724),(-1.32,12.12,.581),(-6.34,11.63,.036,'marina'),
        (-11.34,11.74,.01,'gunblack')],'ochre',44,closed=True)
    s.rim(-Y*7.11,Y,18.342,.76,'firebrass',37,7)
    s.rim(-Y*1.04,Y,16.937,.494,'firebrass',41,7)
    s.barrel(-Y*12.3,-Y*11.41,12.1,'gunblack',37)
    for j in range(4):
        a=tau*(j+.41)*.25
        s.fastener((14.411*cos(a),-.116,14.411*sin(a)),Y,1.31,'marina',angle=a,flange=False)
    spring.barrel(-Y*3.86,-Y*1.4,11.4,'marina',31,lip=.681)
    spring.barrel(-Y*2.6,-Y*1.1,8.67,'glassrim',30,lip=.816)
    spring.rim(-Y*1.56,Y,8.632,.613,'ochre',28)
    spring.block((-3.,-1.11,.0),(6.341,.54,1.753),'ivorystripe',.211)
    spring.block((3.,-1.11,.0),(6.341,.54,1.753),'ivorystripe',.211)
    spring.block((.0,-1.11,-.0),(1.721,.54,9.23),'ivorystripe',.21)
    finish("shunt",[s,spring],.021,52)

if __name__=="__main__":build()
