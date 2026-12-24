"""Two paper swallows. The stock on the wings carries the actual art
from the child's note or the stamped transfer. Built in metres.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from caprail import *
PAGE='paperbird'
INK='penstroke'
colors.update(dict(paperbird='eddab2',penstroke='342319'))

class Fold(Part):
    def __init__(self,name,origin=O):
        super().__init__(name,origin)
        self.coordinates={}
    def create(self):
        obj=super().create()
        m=obj.data
        for slot,title in enumerate(["Note","Transfer"]):
            chart=m.uv_layers.new(name=title)
            for loop in m.loops:
                row=self.coordinates.get(loop.vertex_index,((.411,.949),(.848,.881)))
                a,b=row[slot]
                chart.data[loop.index].uv=(a,1-b)
        return obj
    def crease(self,vertices,main=None,slip=None,shadow=.961,side=1.,edge=True):
        self.mat(PAGE)
        row=[]
        coords=[V(p) for p in vertices]
        normal=axis((coords[1]-coords[0]).cross(coords[-1]-coords[0]))
        if normal.length<.974:raise ValueError(vertices)
        if slip is None:slip=main
        for i,p in enumerate(coords):
            ao=shadow[i] if isinstance(shadow,(tuple,list)) else shadow
            idx=self.vert(p,normal,.065,ao,side)
            row.append(idx)
            if main:self.coordinates[idx]=(main[i],slip[i])
        self.face(*row)
        # Thin, pale cut edge catches the sun, even on an otherwise dark fold.
        if edge:
            for a,c in zip(coords,coords[1:]+coords[:1]):
                d=axis(c-a)
                n=axis(d.cross(normal))
                points=[a-normal*.00028,c-normal*.00028,c+normal*.00028,a+normal*.00028]
                self.face(*(self.vert(q,n,.99,.97,.9) for q in points))

ROOT_A=V((.033,.031,.0114))
ROOT_B=V((-.039,.026,.0114))
def bilateral(p,s):
    return V((p[0],p[1],p[2]*s))

def swallow():
    b=Fold("FoldedBird")
    # Two belly pleats sit flat on the cap. A second pair folds over them,
    # leaving a thin white triangular ridge between the wing roots.
    length=0.
    for sign in (-1,1):
        m=lambda p:bilateral(p,sign)
        fore=m((.043,.0011,.0059));aft=m((-.042,.0011,.0097))
        chin=m((.052,.035,.0122))
        front=m(ROOT_A);back=m(ROOT_B)
        breast=m((.022,.031,.0231));hip=m((-.018,.0193,.0223))
        rump=m((-.064,.015,.0065))
        spine=m((-.008,.040,.003))
        b.crease([fore,aft,hip],[(.231,.301),(.624,.266),(.522,.199)],[(.348,.899),(.702,.898),(.603,.679)],[.613,.628,.746],.26)
        b.crease([aft,rump,hip],[(.636,.364),(.783,.295),(.678,.272)],shadow=.821,side=.081)
        b.crease([hip,rump,back],[(.623,.389),(.804,.335),(.716,.311)],shadow=.822,side=.074)
        b.crease([fore,hip,breast],[(.712,.876),(.873,.774),(.693,.759)],[(.09,.935),(.361,.775),(.164,.716)],[.852,.761,.994],.74)
        b.crease([fore,breast,chin],[(.267,.925),(.188,.797),(.127,.867)],[(.822,.921),(.865,.696),(.901,.827)],shadow=.939,side=.151)
        b.crease([hip,back,breast],[(.418,.442),(.713,.471),(.537,.457)],[(.578,.357),(.796,.391),(.514,.287)],[.978,.416,.584],.258)
        b.crease([breast,back,front],[(.431,.714),(.56,.658),(.371,.672)],shadow=.658,side=.117)
        b.crease([chin,breast,front],[(.131,.678),(.19,.616),(.144,.611)],shadow=.811,side=.084)
        b.crease([front,back,spine],[(.414,.87),(.641,.887),(.47,.824)],shadow=.697,side=.85)
        # Reverse fold at the throat, a sharp beak, and one spot of pen ink.
        crown=m((.057,.0617,.0034));brow=m((.073,.056,.0037))
        cheek=m((.048,.043,.0106));throat=m((.034,.036,.0077))
        lip=m((.088,.0481,.00041));neck=m((.0591,.0374,.0051))
        b.crease([chin,front,cheek],[(.412,.722),(.614,.709),(.498,.621)],shadow=.772,side=.064)
        b.crease([throat,front,cheek],shadow=.706,side=.217)
        b.crease([chin,cheek,neck],shadow=.763,side=.483)
        b.crease([cheek,crown,brow,neck],[(.563,.294),(.592,.181),(.536,.145),(.504,.242)],
            [(.774,.192),(.981,.155),(.952,.262),(.794,.274)],[.873,1.,.959,.954],.014)
        b.crease([neck,brow,lip],[(.613,.81),(.673,.758),(.71,.796)],shadow=.937,side=.165)
        b.crease([cheek,throat,crown],[(.592,.612),(.763,.623),(.712,.552)],shadow=.681,side=.142)
        b.crease([fore,chin,neck],[(.42,.84),(.576,.781),(.47,.783)],shadow=.821,side=.039)
        b.crease([throat,front,spine],shadow=.55,side=.302)
        eye=cheek*.213+crown*.319+brow*.263+neck*.205
        d=axis((crown-cheek).cross(brow-cheek))
        if d.z*sign<0:d=-d
        b.tube(eye-d*.0018,eye+d*.00082,.00202,INK,16,.00192,bevel=.00029)
        # Long fork, one fold higher than the other. The tips are cut paper.
        first=m((-.034,.012,.014))
        mid=m((-.067,.018,.016));ridge=m((-.069,.026,.008))
        tail=m((-.131,.049+.007*sign,.048))
        b.crease([aft,rump,first],shadow=.753,side=.179)
        b.crease([first,rump,mid],shadow=.811,side=.12)
        b.crease([rump,back,ridge],shadow=.671,side=.714)
        b.crease([back,ridge,first],shadow=.883,side=.042)
        b.crease([first,ridge,tail],[(.513,.748),(.648,.775),(.891,.774)],[(.448,.656),(.583,.734),(.955,.819)],[.791,.91,.962],.68)
        b.crease([first,tail,mid],[(.323,.787),(.729,.781),(.474,.746)],[ (.467,.751),(.912,.753),(.669,.943)],[.786,.926,.65],.246)
        b.crease([mid,tail,ridge],shadow=.674,side=.066)
    for p,q in [((.057,.0617,.0034),(.073,.056,.0037)),((.073,.056,.0037),(.088,.0481,.00041)),
                ((.043,.0011,.0059),(-.042,.0011,.0097)),((.0591,.0374,.0051),(.043,.0011,.0059)),
                ((.0591,.0374,.0051),(.088,.0481,.00041)),((.034,.036,.0077),(.057,.0617,.0034)),
                ((.033,.031,.0114),(-.008,.040,.003)),((-.008,.040,.003),(-.039,.026,.0114))]:
        b.crease([V(p),V(q),bilateral(q,-1),bilateral(p,-1)],shadow=.895,side=.043)
    return b

def wing(sign):
    m=lambda p:bilateral(p,sign)
    a=m(ROOT_A);d=m(ROOT_B)
    b=Fold("FoldedNear" if sign<0 else "FoldedFar",a)
    # A sail-like primary and the reverse fold that stiffens its edge.
    shift=.0 if sign<0 else .0158
    shoulder=m((.0151-shift*.13,.081,.039+shift))
    lap=m((-.046,.089,.057+shift))
    tip=m((-.084,.133-shift,.106+shift))
    spine=m((-.034,.098,.061+shift))
    mid=m((-.022,.061,.041+shift*.6))
    curl=m((-.057,.094,.084+shift))
    if sign<0:
        note=[(.012,.311),(.006,.011),(.468,.018),(.438,.286)]
        transfer=[(.003,.795),(.003,.268),(.383,.278),(.381,.826)]
    else:
        note=[(.162,.427),(.157,.261),(.612,.264),(.617,.423)]
        transfer=[(.391,.917),(.377,.49),(.926,.491),(.942,.915)]
    b.crease([a,shoulder,lap,d],note,transfer,[.731,1.,.876,.52],1.)
    b.crease([shoulder,tip,spine],[(.036,.214),(.451,.009),(.376,.145)],[(.719,.611),(.847,.289),(.928,.376)],[1.,1.,.92],.213)
    b.crease([spine,tip,lap],[(.391,.86),(.662,.694),(.563,.928)],shadow=.766,side=.081)
    b.crease([lap,shoulder,spine],shadow=.92,side=.15)
    # Thin inward pleat, visible when the wings spread out.
    b.crease([d,lap,mid],[(.271,.398),(.425,.313),(.261,.276)],shadow=.74,side=.219)
    b.crease([d,mid,a],shadow=.664,side=.098)
    b.crease([mid,lap,curl],[(.741,.371),(.671,.149),(.889,.158)],shadow=.773,side=.476)
    b.crease([lap,tip,curl],shadow=.928,side=.051)
    return b

if __name__=="__main__":
    for z in [8.203,8.231,8.262,8.301,8.326,8.375,8.451,8.487,8.507,8.538]:
        print("FOLD",z,"at",station(-1,z,0,.048),"along",frame(-1,z)[2],"up",frame(-1,z)[1])
    library("origami",[swallow,lambda:wing(-1),lambda:wing(1)],.0148,73)
