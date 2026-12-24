"""Spatial index for precise skin contacts. Trace surface data follows
the imported vertices and skeleton order emitted by cut_mesh.gd.
"""
from pathlib import Path
import numpy as np
import json,struct,io,time

here=Path(__file__).parent
root=here.parent
qa=root/'QA'

def sources(key):
    path=qa/(key+'_shape')
    book=json.loads(path.with_suffix('.json').read_text('utf8'))
    xyz=[];joints=[];weights=[];tris=[];materials=[]
    n=0
    known=[]
    with path.with_suffix('.dat').open('rb') as f:
        for name,count,indices in book['surfaces']:
            if name not in known:known.append(name)
            xyz.append(np.fromfile(f,'<f4',count*3).reshape(-1,3))
            joints.append(np.fromfile(f,'<i4',count*4).reshape(-1,4))
            weights.append(np.fromfile(f,'<f4',count*4).reshape(-1,4))
            tris.append(np.fromfile(f,'<i4',indices).reshape(-1,3)+n)
            materials.append(np.full(indices//3,known.index(name),'u1'))
            n+=count
        assert not f.read(1)
    xyz=np.concatenate(xyz)
    joints=np.concatenate(joints)
    weights=np.concatenate(weights)
    tris=np.concatenate(tris)
    materials=np.concatenate(materials)
    print(key,n,'vertices',len(tris),'faces',len(known),'tags')
    return xyz,joints,weights,tris,materials,book['bones'],known

def rigid(tris,joints,weights):
    j=joints[:,0][tris]
    return np.all(weights[:,0][tris]>.99999,axis=1)&np.all(j==j[:,0:1],axis=1)


def hierarchy(points,tris,bone_id,wts,n,goal):
    # For any pose, a weighted vertex is a convex combination of the
    # transformed resting positions, all inside this node's box. Factor
    # the common minimum influence per joint out of the bounds in advance.
    faces=points[tris]
    lo=faces.min(axis=1)
    hi=faces.max(axis=1)
    centres=.5*(lo+hi)
    vweights=np.zeros((len(points),n),'f4')
    np.add.at(vweights,(np.arange(len(points))[:,None],bone_id),wts)
    assert np.all(wts[:,:-1]>=wts[:,1:]-1.e-7)
    tf=vweights[tris]
    minimum=tf.min(axis=1)
    f=np.c_[centres,tf.mean(axis=1)*(.231 if n>15 else .324)]
    def divide(tris_in):
        # Prefer narrow boxes with similar joint weights. These stay
        # tight in other poses, notably where forearm passes ribcage.
        span=len(tris_in)
        pos=f[tris_in]
        width=np.ptp(pos,axis=0)
        axes=np.argpartition(width,-3)[-3:]
        groups=tris_in[np.argsort(pos[:,axes].T,axis=1)]
        def prefix(group):
            lower=np.minimum.accumulate(lo[group],axis=1)
            upper=np.maximum.accumulate(hi[group],axis=1)
            blends=np.minimum.accumulate(minimum[group],axis=1)
            distance=.178 if n<=15 else .118
            pad=distance*np.maximum(0.,1.-blends.sum(axis=2))
            x,y,z=np.moveaxis(upper-lower+pad[:,:,None],2,0)
            return (x*y+x*z+y*z)*(np.arange(span)+1)
        cost=prefix(groups)[:,:-1]+prefix(groups[:,::-1])[:,:-1][:,::-1]
        ends=max(1,int(.131*span))
        row,cut=divmod(np.argmin(cost[:,ends-1:span-ends]),span-ends*2+1)
        return groups[row],cut+ends
    leaves=[]
    order=[]
    nodes=[]
    ids=[]
    values=[]
    mins=[]
    sizes=[]
    def visit(tris_in):
        k=len(nodes)
        nodes.append(None)
        gl=lo[tris_in].min(axis=0)
        gh=hi[tris_in].max(axis=0)
        mins.append(gl)
        sizes.append(gh-gl)
        table=vweights[tris[tris_in].ravel()]
        least=table.min(axis=0)
        sel=np.flatnonzero(table.max(axis=0)>0)
        first=len(ids)
        ids.extend(sel)
        values.extend(least[sel])
        start=len(order)
        span=len(tris_in)
        if span<=goal:
            leaves.append(span)
            order.extend(tris_in)
        else:
            seq,cut=divide(tris_in)
            visit(seq[:cut])
            visit(seq[cut:])
            span=0
        nodes[k]=(len(nodes),first,len(sel),start,span)
    visit(np.arange(len(tris)))
    print('nodes',len(nodes),'influences/node',round(len(ids)/len(nodes),3),'leaf',round(np.mean(leaves),3))
    return np.array(order),[np.asarray(nodes,'<i4'),np.asarray(ids,'u1'),np.asarray(values,'<f4'),np.asarray(mins,'<f4'),np.asarray(sizes,'<f4')]

def encode(key,output,goal=8):
    start=time.perf_counter()
    xyz,bones,weights,tris,tags,links,coat=sources(key)
    hard=rigid(tris,bones,weights)
    out=io.BytesIO()
    def block(b):
        out.write(struct.pack('<i',len(b)))
        out.write(b)
    def array(a):
        block(np.ascontiguousarray(a).tobytes())
    block(json.dumps({'version':1,'joints':links,'tissues':coat,'count':int(len(tris))}).encode())
    for i in range(len(links)):
        ids=np.nonzero(hard & (bones[tris[:,0],0]==i))[0]
        array(xyz[tris[ids]])
        array(tags[ids])
    keys,local=np.unique(tris[~hard].ravel(),return_inverse=True)
    table=local.reshape(-1,3).astype('<i4')
    p=xyz[keys]
    b=bones[keys]
    w=weights[keys]
    w=w/np.maximum(np.sum(w,axis=1,keepdims=True),.00001)
    order,rows=hierarchy(p,table,b,w,len(links),goal)
    for a in [p,b.astype('u1'),w,table[order],tags[~hard][order],*rows]:array(a)
    output.write_bytes(out.getvalue())
    print('output',output.name,'bytes',out.tell(),'time',round(time.perf_counter()-start,3))

if __name__=="__main__":
    import sys
    for key in ["zvonar","strizh"]:
        dest=qa if here==qa else root/'Source'/'terrain'
        encode(key,dest/(key+'_skin.bin'),int(sys.argv[1]) if len(sys.argv)>1 else 8)
