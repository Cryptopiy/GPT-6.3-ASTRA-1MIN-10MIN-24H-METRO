"""Source texture and depth slices of the yard skylight field.
The packed voxels are ordered X, Z, Y so the engine uploads horizontal slices.
"""
from pathlib import Path
import numpy as np
from PIL import Image
import struct
import argparse
import zstandard
from scipy.ndimage import gaussian_filter
root=Path(__file__).resolve().parents[1]
src=root/"Source"
qa=root/"QA"
def packed(a):
    assert np.isfinite(a).all()
    return np.clip(np.round(a*255.),0.,255.).astype("uint8")

def texture(save):
    data=np.load(qa/"sky_road.npy")
    x=gaussian_filter(data[...,:3],sigma=(.83,.83,0.))
    contact=packed(x)
    out=(src/"materials" if save else qa)/"skylight_road.png"
    Image.fromarray(contact).save(out,compress_level=4)
    print("Sky on the ground",contact.shape,out.stat().st_size)

def volume(save):
    data=np.load(qa/"sky_volume.npy")
    # Compact and filter a fraction of a cell to avoid angular sampling stripes.
    a=packed(gaussian_filter(data,sigma=(.291,.306,.306,0.)))
    y,z,x,_=a.shape
    out=(src/"terrain" if save else qa)/"skylight.bin"
    stream=zstandard.ZstdCompressor(level=10,write_content_size=True).compress(a.tobytes())
    with out.open("wb") as file:
        file.write(struct.pack("<4sIIII",b"ZSK1",x,z,y,len(stream)))
        file.write(stream)
    print("Sky field",a.shape,out.stat().st_size)
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--save",action="store_true")
    parser.add_argument("--field",default="all",choices=["road","volume","all"])
    args=parser.parse_args()
    if args.field!="volume":texture(args.save)
    if args.field!="road":volume(args.save)
