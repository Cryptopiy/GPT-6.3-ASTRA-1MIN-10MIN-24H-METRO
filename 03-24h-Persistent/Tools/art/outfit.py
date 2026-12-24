"""Build the deck mechanic, excluding the separately articulated head."""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from stormcoat import *
from plait import pigtail
from sleeves import arms
from tailor import kit

def assemble():
    reset()
    b=Garment("StormCoat")
    mesh_body(b)
    closure(b)
    collarbone(b)
    scarf(b)
    collar(b)
    parts=[b,pigtail(),arms(),kit()]
    dress("outfit",parts,0 if "fit" in sys.argv else 24)

if __name__=="__main__":assemble()
