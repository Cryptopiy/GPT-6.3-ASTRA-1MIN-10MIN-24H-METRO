"""Parametric view models for Zaton. Call in Blender after -- with an optional prop ID."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from forge import *

def bolt_band(obj,z,w,h,y,center,metal="brass"):
    obj.box((0,y,z),(w,h,center),metal,.004)
    for side in (-1,1):
        obj.screw((side*w*.5,y,z),X*side,.0033)
def trigger_and_handle(obj,style):
    # Grip heel follows a slight inclination to match the glove.
    obj.box((0,-.076,.007),(.05,.158,.068),style,.011,spin(X,-.162))
    obj.box((0,-.144,.018),(.057,.043,.073),'iron',.007,spin(X,-.12))
    for side in (-1,1):
        obj.box((.024*side,-.083,.01),(.011,.108,.058),'leather',.0053,spin(X,-.17))
        obj.screw((side*.032,-.109,.018),X*side,.004)
    obj.box((0,-.059,-.048),(.024,.012,.082),'iron',.005)
    obj.box((0,-.04,-.083),(.024,.049,.014),'blue',.005,spin(X,.15))
    obj.path([(0,-.012,-.052),(0,-.027,-.046),(0,-.04,-.046),(0,-.052,-.056)],.0052,'polish',9)
def pistol():
    from pilot import build,finish
    finish("lotsman",build(),.034,64)

def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if not args or 'pistol' in args:pistol()
    if not args or 'shotgun' in args:shotgun()
    if not args or 'carbine' in args:carbine()



def shotgun():
    from breaker import save
    save()


def carbine():
    from captain import save
    save()


if __name__=="__main__":main()
