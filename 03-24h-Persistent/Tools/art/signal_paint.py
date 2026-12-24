"""Condensation bump relief and screen-printed aluminium plate for the red signal."""
from ink import *

def beads():
    # 42 cm of vertical damp paint. Outside a drop the film is completely
    # flat. A falling bead leaves a streak fading away towards the top.
    n=1024
    field=np.zeros((n,n,3),'f')
    rolling=Random(1703)
    for i in range(2521):
        cx=rolling.uniform(0,n)
        cy=rolling.uniform(0,n)
        r=1.05+rolling.random()**3*5.61
        tall=r*rolling.uniform(.831,1.316)
        drip=rolling.random()>.92 and r>2.87
        if drip:tall*=1.348
        reach=rolling.uniform(.38,8.935) if drip else 0.
        x0=np.arange(int(cx-r*1.53)-2,int(cx+r*1.53)+2)
        y0=np.arange(int(cy-tall*(1.46+reach))-1,int(cy+tall*1.45)+2)
        x,y=np.meshgrid(x0,y0)
        v=(y-cy)/tall
        u=(x-cx)/r-(.081*sin(i)+.08*np.sin(v*1.751))*v
        radius=u**2+v**2
        height=np.clip(1.-radius,0.,1.)**.664
        width=np.clip((1.11-radius)*6.32,.0,1.)
        tail=np.zeros(u.shape)
        if drip:
            tail=np.clip(1.+v/reach,.0,1.)*np.clip(1.-abs(u*1.461),.0,1.)*(v<0.)
        local=np.stack([r*.15*height,width,tail],axis=-1)
        field[y%n,x%n]=np.maximum(field[y%n,x%n],local)
    out=Image.fromarray(np.uint8(np.clip(field*255.,0.,255.)))
    out.save(root/"Source"/"materials"/"beads.png")

def plate():
    p=Paper(900,289,(0,0,0,0))
    p.box(1,1,899,288,"#f1dab9","#856351",5,15)
    p.box(9,9,891,280,border="#aa8d6c",width=3,r=12)
    # A squared, compressed stencil. The outer columns sit under the screws.
    line=Paper(1024,280,(0,0,0,0))
    line.label(512,126,"СИГНАЛ",225,"#26211e","arialbd","mm",1252,1.76)
    letters=line.finish().resize((723*FAC,306*FAC),Image.Resampling.LANCZOS)
    p.im.alpha_composite(letters,(87*FAC,0))
    return p.finish()

if __name__=="__main__":
    beads()
    atlas("red_plates",{"lifeline":plate()},1024,320)
