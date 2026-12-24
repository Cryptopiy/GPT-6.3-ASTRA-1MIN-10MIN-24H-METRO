"""Measure only the stereo audio generated inside the current QA run."""
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
import csv,sys,re
base=Path(__file__).resolve().parents[1]
def db(x):return 20*np.log10(np.maximum(1e-8,x))
def loud(x,axis=None):return db(np.sqrt(np.mean(np.square(x,dtype=np.float64),axis=axis)))
def main(folder,focus):
    source=base/'QA'/folder
    log=source.with_suffix('.log').read_text('utf8',errors='ignore')
    sr=int(float(re.search('MIX rate=([0-9.]+)',log)[1]))
    mix=np.fromfile(source/'sound.f32',dtype='<f4').reshape(-1,2)
    if not len(mix) or not np.isfinite(mix).all():raise ValueError('invalid audio samples')
    print('MASTER',sr,len(mix),'frames',round(len(mix)/sr,3),'sec')
    print('stereo rms',loud(mix,0).round(2),'peak',round(float(db(abs(mix).max())),2),'dBFS','over',np.count_nonzero(abs(mix)>1.))
    if abs(mix).max()<.0001:raise ValueError('silent master')
    write(source/'stereo.wav',sr,(np.clip(mix,-1.,1.)*32767.).astype('int16'))
    timeline=list(csv.DictReader((source/'mix.csv').read_text(encoding='utf8').splitlines()))
    selected=focus.split(',') if focus else []
    print('time, effect, frames, before, strike, tail, late tail')
    for record in timeline:
        key=record['action']
        if selected and key not in selected:continue
        pos=int(record['sample'])
        if pos<sr*.01 or pos+sr*.08>len(mix):continue
        def rms(lo,hi):
            sample=mix[max(0,pos+round(sr*lo)):pos+round(sr*hi)]
            if not len(sample):return 0.
            return round(float(loud(sample)),2)
        print(f"{pos/sr:7.3f} {key:13} {record['frame']:6}",*(rms(a,b) for a,b in [(-.18,-.02),(.01,.161),(.22,.38),(.48,.69)]))
if __name__=="__main__":main(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else '')
