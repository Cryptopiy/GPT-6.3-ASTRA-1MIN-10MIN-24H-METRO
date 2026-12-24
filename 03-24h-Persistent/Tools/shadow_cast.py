"""Make one position-only depth stream per sector of the estate.
Only the opaque static instances enumerated by penumbra.gd participate.
The input includes each mesh's own reduction levels from Godot.
"""
from pathlib import Path
from collections import defaultdict, Counter
import argparse, struct
import numpy as np
from io import BytesIO

root=Path(__file__).resolve().parents[1]
src=root/"QA"/"shadow_source.bin"
dest=root/"Source"/"terrain"/"block_shadow.bin"
names=["housing","roof","foyer","cars","transit","heating","fence","wire","signs"]
FORMAT=0x3344535a
PRODUCT=0x3444535a
# The beam can graze filigree at arm's length. Keep finer silhouettes on
# those thin solids and the interior parts of the trolley and the vestibule.
weight=dict(foyer=.46,cars=.75,transit=.57,fence=.32,wire=.8,heating=.79)

class Reader:
    def __init__(self,path):
        self.b=memoryview(path.read_bytes())
        self.pos=0
    def read(self,t):
        size=struct.calcsize("<"+t)
        a=struct.unpack_from("<"+t,self.b,self.pos)
        self.pos+=size
        return a if len(a)>1 else a[0]
    def data(self,size,dtype):
        block=np.frombuffer(self.b,dtype=dtype,count=size,offset=self.pos)
        self.pos+=size*block.itemsize
        return block
    def geom(self):
        points=self.data(3*self.read("I"),"<f4").reshape(-1,3)
        lods=[]
        for j in range(self.read("I")):
            scale,n=self.read("fI")
            indices=self.data(n,"<i4").reshape(-1,3)
            assert indices.min()>=0 and indices.max()<len(points)
            lods.append((scale,indices))
        lods.sort(key=lambda x:x[0])
        return points,lods
    def unpack(self):
        assert self.read("I")==FORMAT
        sig=self.data(self.read("I"),"<i4")
        models=[]
        for _ in range(self.read("I")):
            mesh=[self.geom() for _ in range(self.read("I"))]
            models.append(mesh)
        batches=[]
        for k in range(len(sig)):
            family,layer,reach,ident,count=self.read("IIfII")
            sides=self.data(len(models[ident]),"<i4")
            matrices=self.data(count*12,"<f4").reshape(-1,4,3)
            batches.append((family,layer,reach,ident,matrices,sides))
        assert self.pos==len(self.b)
        return sig,models,batches

def simplify(points,lods,unit):
    candidates=[indices for scale,indices in lods if scale<=unit]
    return candidates[-1] if candidates else lods[0][1]

def weld(entries):
    # The renderer only reads positions in this pass. Join independent
    # normals, UVs and hard edges without moving the chosen vertices.
    points=[]
    faces=[]
    pos=0
    for v,i in entries:
        points.append(v)
        faces.append(i+pos)
        pos+=len(v)
    p=np.concatenate(points).astype("<f4")
    f=np.concatenate(faces)
    codes=np.ascontiguousarray(np.rint(p*4096).astype("<i4")).view("V12").ravel()
    _,sel,reassign=np.unique(codes,return_index=True,return_inverse=True)
    v=p[sel]
    i=reassign[f].astype("<i4")
    good=(i[:,0]!=i[:,1])&(i[:,2]!=i[:,1])&(i[:,0]!=i[:,2])
    i=i[good]
    # Drop unused vertices of the discarded LODs. Keep the active records
    # in order of first index access for contiguous vertex fetches.
    used,first,where=np.unique(i.ravel(),return_index=True,return_inverse=True)
    order=np.argsort(first)
    remap=np.empty_like(order,dtype="<i4")
    remap[order]=np.arange(len(order),dtype="<i4")
    v=np.ascontiguousarray(v[used[order]])
    i=remap[where].reshape(-1,3)
    assert np.isfinite(v).all() and (len(i)==0 or i.max()<len(v))
    return v,i

def assemble(path,threshold,sector):
    sig,models,batches=Reader(path).unpack()
    levels=np.array([scale for m in models for v,l in m for scale,indices in l if scale>0])
    if len(levels):print("Levels",len(levels),"errors",np.percentile(levels,[0,10,25,50,75,90,100]).round(6))
    cells=defaultdict(list)
    stats=defaultdict(Counter)
    for family,layer,reach,model,matrices,sides in batches:
        group=stats[names[family]]
        per_asset=threshold*weight.get(names[family],1.)
        group["draws"]+=len(models[model])
        for mat in matrices:
            key=tuple(np.floor(mat[3]/np.array([sector,sector*2.7,sector])).astype(int))
            # An upper bound for the world-space displacement error.
            factor=float(np.max(np.linalg.norm(mat[:3],axis=1)))
            unit=per_asset/max(1e-8,factor)
            invert=np.linalg.det(mat[:3])<0.
            for (points,lods),side in zip(models[model],sides):
                indices=simplify(points,lods,unit)
                v=points@mat[:3]+mat[3]
                if invert:indices=indices[:,::-1]
                cells[(family,layer,reach,side,key)].append((v,indices))
                group["full"]+=len(lods[0][1])
                group["picked"]+=len(indices)
    result=[]
    for (family,layer,reach,side,_),entries in sorted(cells.items()):
        vertices,faces=weld(entries)
        if not len(faces):continue
        row=stats[names[family]]
        row["cells"]+=1
        row["kept"]+=len(faces)
        row["vertices"]+=len(vertices)
        result.append((family,layer,reach,side,vertices,faces))
    total=Counter()
    for name,row in stats.items():
        total.update(row)
        print("%10s"%name,"calls",row["draws"],"->",row["cells"],"faces",row["full"],"->",row["kept"])
    print("Combined",dict(total))
    buffer=BytesIO()
    buffer.write(struct.pack("<II",PRODUCT,len(sig)))
    buffer.write(sig.tobytes())
    buffer.write(struct.pack("<II",total["full"],len(result)))
    for family,layer,reach,side,v,i in result:
        buffer.write(struct.pack("<IIfIII",family,layer,reach,side,len(v),i.size))
        buffer.write(v.tobytes())
        buffer.write(i.tobytes())
    return buffer.getvalue()

def audit(data):
    path=dest.parent/"block_shadow.bin"
    assert len(data)>16 and len(data)%4==0
    print("Depth stream",len(data),"bytes")
    path.write_bytes(data)
if __name__=="__main__":
    args=argparse.ArgumentParser()
    args.add_argument("--threshold",type=float,default=.34)
    args.add_argument("--sector",type=float,default=15.)
    args.add_argument("--stats",action="store_true")
    opts=args.parse_args()
    geo=assemble(src,opts.threshold,opts.sector)
    if not opts.stats:audit(geo)
