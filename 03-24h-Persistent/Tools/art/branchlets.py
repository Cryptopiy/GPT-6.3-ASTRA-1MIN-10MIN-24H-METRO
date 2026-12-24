"""Preserve the exact skeleton and seasonal values of the street trees.
The bole, fruit and large limbs keep their original, fully rounded meshes.
For the hair-thin twigs a pair of line-segment vertices carries the tangent,
the signed radius, the age phase and the accumulated length.
Run from Blender, like betula.py and sorbus.py.
"""
from pathlib import Path
import struct
import sys
import numpy as np
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).parent))
from sorbus import Botanical, birch, rowan, root, axis, mix

FORMAT=0x3152425a
record=defaultdict(list)
previous=Botanical.limb

def record_path(self,path,radius,n,paint="bole",flex=(0.,.03),phase=.0,luma=(.71,.931),twist=.164,rough=.121,caps=False):
    if self.name.endswith("Sprays"):
        assert paint in ["kink","fruitwood"] and not caps
        record[self.name].append((path,list(radius),paint,tuple(flex),phase,tuple(luma),n))
    # Advance all branch point and weather random streams just as before.
    return previous(self,path,radius,n,paint,flex,phase,luma,twist,rough,caps)

def segment(out,key):
    points=[]
    tangent=[]
    tex=[]
    colour=[]
    indices=[]
    before=0
    for path,radius,paint,flex,phase,light,sides in record[key]:
        start=len(points)
        dist=0.
        for j,p in enumerate(path):
            q=j/(len(path)-1)
            if j:dist+=(p-path[j-1]).length
            d=axis(path[min(j+1,len(path)-1)]-path[max(0,j-1)])
            assert d.length>.99
            # A regular triangular cross-section is narrower than its
            # circumscribing circle. Match the mean projected width.
            half=radius[j]*(.831 if sides==3 else .903 if sides==4 else .946)
            for sign in (-1,1):
                points.append(list(p))
                tangent.append(list(d))
                tex.append([sign*half,dist])
                colour.append([mix(*flex,q),mix(*light,q)*.944,phase,1. if paint=="fruitwood" else 0.])
            if j:
                a=start+2*j
                # In Godot the camera sees the clockwise face when the signed
                # cross product of tangent and eye is the local right edge.
                indices += [a-2,a,a-1,a,a+1,a-1]
                before+=2*sides
    assert len(indices)%6==0 and max(indices)<len(points)
    stream=[np.asarray(b,dtype="<f4") for b in (points,tangent,tex,colour)]
    assert all(np.isfinite(s).all() for s in stream)
    print(key,"twigs",len(record[key]),"triangles",before,"->",len(indices)//3)
    out.write(struct.pack("<4sIII",key[:2].encode("ascii"),len(points),len(indices),before))
    for block in stream:out.write(block.tobytes())
    out.write(np.asarray(indices,dtype="<i4").tobytes())

def main():
    Botanical.limb=record_path
    try:
        for i in range(4):birch(i)
        for i in range(3):rowan(i)
    finally:
        Botanical.limb=previous
    assert len(record)==7
    path=root/"Source"/"terrain"/"branchlets.bin"
    if "--study" in sys.argv:path=root/"QA"/"branchlets.bin"
    with path.open("wb") as file:
        file.write(struct.pack("<II",FORMAT,len(record)))
        for key in sorted(record):segment(file,key)
        print("BRANCHLETS",file.tell(),"bytes")

if __name__=="__main__":main()
