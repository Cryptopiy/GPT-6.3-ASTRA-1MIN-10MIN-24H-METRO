"""Print-ready tickets and documents for in-world inspection."""
from ferries import *
from PIL import ImageFilter
def manifest():
    p=Paper(1040,1320,'#e4ceaa')
    blue='#354965'
    dull='#70503c'
    p.border(dull,36,3,2)
    p.border(dull,44,1,1)
    p.label(89,94,'ЗАТОНСКАЯ  /  РЕЧНАЯ ЛИНИЯ',38,dark,'bahnschrift','lm')
    p.label(956,94,'ФОРМА  07-Б',28,dull,'consolab','rm')
    p.line([(74,138),(966,138)],soot,3)
    p.label(519,205,'САНИТАРНЫЙ ПОЕЗД',67,dark,'bahnschrift',span=890)
    p.label(518,278,'ПУТЕВОЙ ЛИСТ   № 036',49,red,'consolab')
    p.line([(74,334),(966,334)],soot,3)
    p.line([(74,341),(966,341)],soot,1)
    rows=[('Вагон','03 – 017'),('Станция','ЗАТОНСКАЯ'),('Место сбора','Причал № 3 у моста'),('Последний рейс','18.40'),('Эвакуировано','64 человека'),('Остались','1  —  смотритель')]
    for j,(k,v) in enumerate(rows):
        y=394+79*j
        p.label(100,y,k,37,dark,'consola','lm')
        p.label(440,y-1,v,45,blue,'ariali','lm',span=495)
        p.line([(83,y+34),(953,y+34)],dull,1.3)
    p.line([(405,342),(405,823)],dull,1)
    p.line([(78,832),(962,832)],soot,4)
    p.label(84,880,'Примечание дежурного',32,dull,'consola','lm')
    for j,t in enumerate(['Уходите. Запру затвор','и догоню на пристани.']):
        y=946+j*72
        p.line([(83,y+36),(951,y+36)],dull,1.4)
        p.label(119,y,t,55,blue,'timesi','lm',span=798)
    # His line has been corrected in red pencil by the boat crew.
    p.line([(102,957),(271,939),(335,939)],red,5)
    p.line([(122,960),(287,949)],red,3)
    p.label(100,1117,'Вернусь за тобой.',52,red,'ariali','lm')
    p.label(159,1198,'Дай красный.      Н.',50,red,'ariali','lm')
    for r,w in [(117,6),(108,2),(73,4)]:p.ring(819,1136,r,red,w)
    p.label(820,1104,'ПОРТ',36,red,'bahnschrift')
    p.label(820,1157,'03',47,red,'arialbd')
    for i,ch in enumerate('ЗАТОНСКАЯ'):
        x,y=clock_point((819,1136),204+16.3*i,91)
        p.label(x,y,ch,21,red,'bahnschrift')
    for j in range(3):
        p.line([(785+j*3,1184+j*9),(814,1181+j*9),(826,1185+j*9),(859-j*4,1181+j*9)],red,2.4)
    return p.finish()

def distress(im,offset):
    w,h=im.size
    im=im.convert('RGBA')
    rng=Random(offset*37+13)
    # Contract in the corners, new border nicks and oil stains.
    stains=Image.new("RGBA",im.size,(0,0,0,0))
    d=ImageDraw.Draw(stains)
    for j in range(440):
        x,y=rng.randint(0,w-1),rng.randint(0,h-1)
        if rng.random()<.54:x=int((w-rng.randrange(150)) if x>w*.5 else rng.randrange(150))
        r=rng.randint(1,5)
        d.ellipse((x-r,y-r,x+r,y+r),(114,76,45,rng.randint(22,76)))
    im.alpha_composite(stains.filter(ImageFilter.GaussianBlur(1.63)))
    a=np.asarray(im).copy().astype(float)
    rand=np.random.default_rng(offset)
    xy=np.indices((h,w),np.float32)
    xx,yy=xy[1],xy[0]
    xedge=np.minimum(xx,w-xx)
    yedge=np.minimum(yy,h-yy)
    outer=np.minimum(xedge,yedge)
    def noise(s):
        raw=rand.standard_normal((max(h//s,2),max(w//s,2))).astype(np.float32)
        return np.asarray(Image.fromarray(raw).resize((w,h),Image.Resampling.BICUBIC))
    n=noise(51)*.65+noise(17)*.41+noise(3)*.33
    fold=abs(yy-h*.5+3*sin(offset)+xx*.007+n*.9)
    wrinkle=.64*np.exp(-fold/6)*np.sign(yy-h*.5+xx*.007)
    age=.991+.046*noise(91)+.027*n+.02*noise(1)-.37*np.exp(-outer/28)+.118*wrinkle
    age=np.clip(age,.4,1.11)
    a[:,:,:3]*=age[:,:,None]
    edge=outer<np.maximum(0,(n-.22)*1.46)
    a[edge,3]=.0
    return Image.fromarray(a.clip(0,255).astype('uint8'))
if __name__=="__main__":
    distress(manifest(),3).save(src/'manifest.png')
