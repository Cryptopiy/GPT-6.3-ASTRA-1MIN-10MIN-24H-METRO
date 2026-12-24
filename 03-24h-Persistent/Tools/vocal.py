"""Source/filter model for the bell animal's folds and a pair of fluttering
gill vents. Every call exports a matching animation of the jaw and throat."""
from dsp import *
from scipy.interpolate import PchipInterpolator
u=rng.uniform
TAU=2*pi
def line(x,points):
    return PchipInterpolator(*np.asarray(points).T)(x)

def resonate(excitation,f,r):
    # Shift a moving resonance to baseband, integrate its envelope with
    # exponential decay, then shift back. Phase is continuous across samples.
    c=np.exp(1j*TAU/sr*np.cumsum(f))
    a=np.exp(-pi*r/sr)
    y=signal.lfilter([1.-a],[1.,-a],excitation*c.conj())
    return np.real(2.*c*y)

def air(t,scale):
    stream=noise(t,245,2812)*.79+noise(t,1648,6537)*.421
    turbulence=np.tanh(.37*noise(t,0,47)+.57*noise(t,34,136))
    return stream*(1.+turbulence*.67)*scale

def folds(t,f,aperture,roughness):
    # A thin band of cartilage opens slowly and snaps shut. The two sides
    # move nearly in phase until a sudden increase in air pressure.
    phase=np.cumsum(f)/sr
    phase+=roughness*(noise(t,0,61)*.018+noise(t,11,312)*.004)
    p=phase%1.
    width=.41+.248*aperture+.064*noise(t,0,16)
    width=np.clip(width,.267,.771)
    rise=.72*width+.02*noise(t,0,38)
    start=.5-.5*np.cos(pi*np.clip(p/rise,0.,1.))
    end=np.cos(.5*pi*np.clip((p-rise)/(width-rise),0.,1.))
    w=start*end**.81
    alternating=1.+roughness*(.334*np.sin(pi*phase+.833)+.126*np.cos(TAU/3.*phase))
    attack=np.gradient(w)*sr/np.maximum(f,11.)*.337
    return band((attack+.733*w-.22)*alternating,31,9463)

def bell(t,f,p,h,grain):
    a=folds(t,f,h,grain)
    half=folds(t,f*(.498+.029*noise(t,0,13)),h*.774,grain)
    fry=folds(t,f*(.251+.024*noise(t,0,42)),h*.941,grain*1.25)
    turbulent=air(t,.077+.136*grain)
    mass=np.tanh(a*1.14+.416*half+.37*fry+turbulent*.574)
    amp=np.clip(1.+grain*(.23*noise(t,0,44)+.132*tone(t,f*.41)),.18,1.671)
    core=mass*amp
    wane=noise(t,0,9)
    windpipe=tone(t,f*1.004)*.419+tone(t,f*2.013)*.276+tone(t,f*3.014)*.157
    windpipe+=tone(t,f*.493)*.236
    core+=windpipe*(.847+.154*wane)
    out=band(core,32,368)*.734+band(half,34,164)*.53
    out+=.141*band(fry,52,720)+.063*core
    for v,l,bw,g in [(171,121,63,.931),(301,341,97,1.353),(581,417,123,.991),(1134,245,172,.479),(1993,243,237,.21),(2894,211,377,.145)]:
        mod=noise(t,0,14)*.017
        freq=(v+h*l)*(1.+mod)
        out+=g*resonate(core+turbulent*.39,freq,bw)
    # A secondary skin sac hangs between the armoured mandibles. At peak
    # pressure it couples to the edge of two overlapping nacre shells.
    out+=resonate(half+core,88.+h*30.,31.)*.371
    out+=resonate(core,683.+52.*h+11.*p,28.)*.218
    out+=resonate(core,714.+59.*h+16.*p,27.)*.192
    out+=noise(t,34,141)*(.071+.097*grain)
    out+=turbulent*.183
    chime=tone(t,296.+h*62.+3.*wane)+.713*tone(t,315.+h*63.+1.72*wane)
    out+=chime*h*h*.263+tone(t,142.+h*31.+4.*wane)*h*.251
    return np.tanh(out*.716)

def swift(t,f,p,h,grain):
    phase=np.cumsum((18.+17.*h+7.*noise(t,0,17)))/sr
    flutter=.57+.43*np.sin(TAU*phase)
    a=folds(t,f,h,grain)
    b=folds(t,f*(1.363+.064*noise(t,0,23)),1.-h*.614,grain*1.094)
    dry=tone(t,f*(2.734+.17*noise(t,0,13)))
    buzz=air(t,.091+.134*grain)
    core=np.tanh(.741*a+.593*b+buzz*.474)*(.416+.741*flutter)
    edge=core+.294*dry*flutter+air(t,.084)
    out=core*.13+buzz*.394+band(b,117,470)*.26
    for v,l,bw,g in [(271,209,127,.891),(633,587,136,.842),(1197,726,217,.918),(2392,712,287,.774),(3917,623,346,.39)]:
        freq=(v+h*l)*(1.+.013*noise(t,0,14)+.012*flutter)
        out+=g*resonate(edge,freq,bw)
    out+=resonate(edge,f*(3.073+.124*noise(t,0,17)),157.)*.68
    out+=noise(t,2610,10428)*.065*grain*(1.+flutter)
    whistle=tone(t,f*2.19)+.581*tone(t,f*4.389)+.247*tone(t,f*6.569)
    out+=whistle*.296*(.47+.53*flutter)*h+tone(t,f)*.226
    return np.tanh(out*1.031)

# Control points in seconds. Position in breath, pitch of the driven fold,
# pressure, gape, irregularity. The first call spans the two far lamps.
profiles={
 "foghorn":[(0,39,.0,.0,.61),(.041,52,.56,.11,1.),(.132,67,.432,.39,.61),(.241,94,.967,.94,.561),(.342,109,1.,1.,.51),(.453,87,.839,.914,.48),(.524,73,.39,.687,.731),(.574,86,.82,.862,.344),(.687,79,.947,.865,.411),(.863,68,.823,.72,.687),(1.043,71,.644,.423,.746),(1.192,52,.517,.29,.94),(1.379,46,.381,.237,1.),(1.495,51,.127,.121,.66),(1.834,38,.0,.0,.49)],
 "chase_bell":[(0,42,.0,.0,.6),(.046,55,.68,.216,.714),(.127,68,.81,.448,.913),(.209,64,.513,.404,1.),(.277,76,1.,.791,.79),(.34,73,.88,.724,.836),(.42,57,.661,.389,.72),(.59,46,.0,.0,1.)],
 "swipe":[(0,48,.0,.0,.68),(.091,42,.391,.12,.631),(.21,48,.564,.34,.756),(.349,64,.741,.561,.76),(.499,91,.964,.96,1.),(.623,75,1.,.832,.981),(.688,54,.391,.37,.817),(.77,58,.177,.16,.941),(.935,42,.0,.0,.8)],
 "grunt":[(0,54,.0,.0,.4),(.033,109,1.,.61,.881),(.117,84,.687,.428,.934),(.19,53,.47,.44,.69),(.335,46,.0,.0,.51)],
 "sink":[(0,57,.0,.0,.53),(.023,107,1.,.61,.662),(.138,133,.794,.96,.46),(.219,93,.387,.914,.561),(.314,84,.792,.719,.83),(.527,51,.613,.509,.71),(.597,38,.381,.439,.51),(.708,39,.22,.297,.781),(.806,43,.37,.281,.91),(1.297,28,.0,.0,.89)],
 "trill":[(0,147,.0,.0,.331),(.031,186,.14,.123,.267),(.089,264,.63,.391,.431),(.127,329,.751,.611,.33),(.173,181,.21,.391,.517),(.194,176,.114,.344,.622),(.242,287,.813,.61,.491),(.327,419,.94,.96,.349),(.487,382,.861,.891,.61),(.572,328,.634,.731,.91),(.738,247,.669,.679,.674),(.814,179,.323,.429,.646),(.944,153,.011,.09,.714),(1.122,136,.0,.0,.816)],
 "bite":[(0,113,.0,.0,.693),(.071,169,.36,.19,.81),(.163,244,.776,.66,.786),(.253,317,1.,.89,.561),(.318,247,.71,.85,.66),(.392,156,.677,.625,.87),(.444,126,.19,.241,1.),(.553,128,.0,.0,.471)],
 "squall":[(0,139,.0,.0,.761),(.018,442,.831,.45,.5),(.068,293,1.,.741,.617),(.121,231,.416,.521,.78),(.178,282,.398,.229,.881),(.243,163,.0,.0,.41)],
 "flounder":[(0,196,.0,.0,.461),(.044,393,1.,.861,.639),(.087,468,.814,.967,.64),(.228,229,.638,.781,.791),(.317,178,.479,.577,.448),(.339,151,.219,.463,.69),(.42,186,.349,.318,.807),(.551,113,.117,.124,.916),(.761,94,.0,.0,.387)]
}
small=["trill","bite","squall","flounder"]

def render(name):
    rows=np.asarray(profiles[name])
    t=time(rows[-1,0])
    f,p,h,grain=PchipInterpolator(rows[:,0],rows[:,1:],axis=0)(t).T
    slow=noise(t,0,9)
    f=f*(1.+.014*slow+.038*grain*noise(t,14,66))
    h=h+.023*noise(t,0,13)*p
    gentle=np.minimum(1.,np.sqrt(p+.00001)*2.1)
    tone=(swift if name in small else bell)(t,f,p,h,grain)
    drift=air(t,.069 if name in small else .037)*(.827+.425*noise(t,0,12))
    w=tone*np.sqrt(np.maximum(.0,p))+drift*gentle
    w=band(np.tanh(w*1.103),39,11267)
    w+=band(w,464 if name not in small else 1247,1289 if name not in small else 3712)*.319
    # A short diffuse tail only. The room-specific return is added later.
    w=np.pad(w,[0,int(sr*.37)])
    echo(w,.632,.247)
    save(name,w,.939)
    return rows

def main():
    root=Path(__file__).parent
    dest=root if root.name=="QA" else root.parent/"Source"
    rate=60
    table=["extends RefCounted", "# Generated by Tools/vocal.py from the articulatory score.",
           "const RATE:="+str(rate)+".","const CALLS:={"]
    for k in profiles:
        rows=render(k)
        t=np.minimum(np.arange(math.ceil(rows[-1,0]*rate)+1)/rate,rows[-1,0])
        vals=PchipInterpolator(rows[:,0],rows[:,1:],axis=0)(t)
        table.append('\t&"'+k+'":[')
        for f,p,h,grain in vals:
            table.append("\t\tVector3(%.5f,%.5f,%.4f),"%(p,h,f))
        table.append("\t],")
    table.append("}")
    (dest/"call_sheet.gd").write_text("\n".join(table)+"\n","utf8")

if __name__=="__main__":main()
