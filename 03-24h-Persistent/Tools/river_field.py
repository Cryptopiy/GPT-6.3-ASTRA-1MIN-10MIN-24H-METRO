"""Waterline, contact shadow, and sun projected onto the river.
Supply QA/Basin/river.bin using --headless --path Source -- --qa --run=floodchart.
"""
from pathlib import Path
import cv2,numpy as np
root=Path(__file__).resolve().parents[1]
folder=root/'QA'/'Basin'
src=root/'Source'/'materials'
origin=np.array([-87.,-260.],np.float32)
span=np.array([256.,128.],np.float32)
dims=span*16
sz=(int(dims[1]),int(dims[0]))
cv2.setNumThreads(5)

def clip(a,elevation):
    h=a[:,:,1]-elevation
    beneath=h<0.
    crossing=beneath.any(axis=1)&(~beneath).any(axis=1)
    intact=a[~beneath.any(axis=1)]
    cut=a[crossing]
    mask=beneath[crossing]
    # Rotate each triangle so the unique vertex comes first.
    pair=mask.sum(axis=1)==1
    i=np.where(pair,mask.argmax(axis=1),mask.argmin(axis=1))
    v0,v1,v2=np.take_along_axis(cut,((i[None]+np.arange(3)[:,None])%3).T[:,:,None],axis=1).transpose(1,0,2)
    def split(q):
        t=(elevation-v0[:,1])/(q[:,1]-v0[:,1])
        return v0+(q-v0)*t[:,None]
    p1,p2=split(v1),split(v2)
    edges=np.stack([p1,p2],axis=1)
    remain=np.stack([v0,p1,p2],axis=1)[~pair]
    quad=np.stack([p1,v1,v2,p2],axis=1)[pair]
    tri=np.concatenate([intact,remain,quad[:,:3],quad[:,[0,2,3]]],axis=0)
    return tri,edges

def fill(projected):
    # Draw opaque union. fillPoly on the entire batch uses an even-odd rule
    # inappropriate for overlapping faces of the same volume.
    m=np.zeros(sz,np.uint8)
    valid=np.all(projected.max(axis=1)>=origin,axis=1)&np.all(projected.min(axis=1)<origin+span,axis=1)
    xy=np.rint(((projected[valid]-origin)*16.-.5)*16.).astype(np.int32)
    for polygon in xy:
        cv2.fillConvexPoly(m,polygon,255,lineType=cv2.LINE_8,shift=4)
    return m

def main():
    data=np.fromfile(folder/'river.bin',dtype='<f4').reshape(-1,3)
    sun=data[0]
    level=data[1,1]
    tri=data[2:].reshape((-1,3,3))
    above,lines=clip(tri,level)
    print('level',level,'sun',sun,'triangles',len(tri),'above',len(above),'crossings',len(lines))
    proj=above-(above[:,:,1:2]-level)*(sun/sun[1])
    wet=fill(proj[:,:,[0,2]])
    soft=cv2.addWeighted(cv2.GaussianBlur(wet,(0,0),1.37),.617,cv2.GaussianBlur(wet,(0,0),4.119),.383,0)
    overhead=above[np.min(above[:,:,1],axis=1)<level+1.653]
    shore=fill(overhead[:,:,[0,2]])
    shade=cv2.addWeighted(cv2.GaussianBlur(shore,(0,0),3.16),.663,cv2.GaussianBlur(shore,(0,0),10.18),.337,0)
    empty=np.full(sz,255,np.uint8)
    xy=np.round((lines[:,:,[0,2]]-origin)*16.-.5).astype(np.int32)
    cv2.polylines(empty,list(xy),False,0,thickness=1)
    dist=cv2.distanceTransform(empty,cv2.DIST_L2,5)*.0625
    rim=np.rint(255.*np.exp(-dist/.82)).astype(np.uint8)
    raw=cv2.merge([rim,shade,soft])
    cv2.imwrite(str(src/'soundings.png'),raw,[cv2.IMWRITE_PNG_COMPRESSION,6])
    detail=raw[1140:,:]
    cv2.imwrite(str(folder/'chart.png'),cv2.resize(raw,(1280,640),interpolation=cv2.INTER_AREA))
    cv2.imwrite(str(folder/'site.png'),detail[:,1450:2830])
if __name__=="__main__":main()
