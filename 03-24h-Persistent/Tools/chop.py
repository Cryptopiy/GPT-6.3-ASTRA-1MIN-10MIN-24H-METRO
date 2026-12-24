"""Two periodic wave slopes and a breaking-crest field for the river.
Each square holds a deterministic wind spectrum in metres. Only the small
capillary patterns travel with this map; long gravity waves run in the shader.
"""
from pathlib import Path
import numpy as np
from PIL import Image
base=Path(__file__).resolve().parents[1]
def spectrum(n=1024,metres=12.4,wind=.19):
    rnd=np.random.default_rng(20264762)
    f=np.fft.fftfreq(n,metres/n)*np.pi*2.
    x,z=np.meshgrid(f,f)
    k=np.hypot(x,z).clip(.01)
    alignment=(np.cos(wind)*z+np.sin(wind)*x)/k
    # Finite fetch. Wind steepens the short crests and keeps most aligned.
    power=np.exp(-1./(k*.113)**2)*np.exp(-(k*.0097)**2)*(.081+.981*alignment**6)/(k**4)
    h=np.fft.fft2(rnd.normal(size=(n,n)))*np.sqrt(power)
    def wave(f): return np.fft.ifft2(f*h).real
    def q(v,spread): return .5+v/(v.std()*spread)
    surges=wave(1.)
    sx=wave(1j*x)
    sz=wave(1j*z)
    roll=wave(k)
    normalization=np.hypot(sx,sz).std()*14.1
    packed=np.stack([.5+sx/normalization,.5+sz/normalization,q(surges,6.6),q(roll,6.3)],axis=-1)
    return (np.clip(packed,0.,1.)*255.).round().astype(np.uint8)
if __name__=="__main__":
    Image.fromarray(spectrum()).save(base/'Source'/'materials'/'fetch.png')
