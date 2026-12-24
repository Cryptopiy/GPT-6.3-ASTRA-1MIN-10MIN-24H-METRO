"""Tileable, three-dimensional density for cold vapour and smoke."""
from pathlib import Path
import numpy as np
from scipy import fft
from scipy.ndimage import map_coordinates
base=Path(__file__).resolve().parents[1]
n=128
rng=np.random.default_rng(411862)
xy=fft.fftfreq(n,1./n)
az=fft.rfftfreq(n,1./n)
k=xy[:,None,None]**2+xy[None,:,None]**2+az[None,None,:]**2
def volume(cut,high,exponent):
    spectrum=fft.rfftn(rng.normal(size=(n,n,n)).astype(np.float32))
    shape=np.exp(-k/(high*high))*(k+cut**2)**(-exponent*.5)
    field=fft.irfftn((spectrum*shape).astype(np.complex64))
    return (field-field.mean())/field.std()

if __name__=="__main__":
    # A curl warp bends the rolls without converging to artificial knots.
    a,b,c=(volume(1.7,9.,2.) for i in range(3))
    def diff(x,i):return (np.roll(x,-1,i)-np.roll(x,1,i))*.5
    curl=np.stack([diff(c,1)-diff(b,2),diff(a,2)-diff(c,0),diff(b,0)-diff(a,1)])
    curl*=3.831/curl.std()
    index=np.indices((n,n,n),dtype=np.float32)+curl
    broad=volume(2.83,33.,2.182)
    billows=map_coordinates(broad,index,order=2,mode='grid-wrap')
    fine=volume(8.341,49.,1.932)
    data=billows+.213*fine
    data=np.clip((data-data.mean())*(48.11/data.std())+128.,0.,255.).astype('uint8')
    (base/'Source'/'terrain'/'vapor.bin').write_bytes(data.tobytes())
    print('mist',data.shape,data.mean(),data.std())
