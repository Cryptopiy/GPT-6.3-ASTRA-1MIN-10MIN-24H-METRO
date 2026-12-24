"""Enamel guide signs for the passenger quay and the final outbound bus."""
from ink import *

enamel='#124858'
navy='#193f51'
cloud='#f9edd4'
yellow='#ffc858'
def boat(p,x,y,s,c,base):
    def pt(i,j):return (x+s*i,y+s*j)
    def fill(pts,col):p.poly([pt(i,j) for i,j in pts],col)
    fill([(-70,4),(-26,-6),(0,-18),(26,-6),(70,4),(43,37),(-43,37)],c)
    fill([(-34,-12),(-34,-42),(34,-42),(34,-12),(0,-24)],c)
    fill([(-14,-42),(-14,-61),(14,-61),(14,-42)],c)
    for i in [-2,-1,0,1,2]:
        p.box(*pt(i*12-4,-38),*pt(i*12+4,-28),base)
    for level in [37,51]:
        p.line([pt(i,level+6*cos(i*.102)) for i in range(-73,74)],base,11*s)
        p.line([pt(i,level+6*cos(i*.102)) for i in range(-73,74)],c,5.7*s)
def arrow(p,x,y,direction,sz,c):
    pts=[(-1.,0),(-.176,-.83),(.07,-.589),(-.306,-.196),(.97,-.196),(.97,.196),(-.306,.196),(.07,.589),(-.176,.83)]
    if direction=='left':p.poly([(x+i*sz,y+j*sz) for i,j in pts],c)
    else:p.poly([(x-j*sz,y+i*sz) for i,j in pts],c)
def pontoon(direction):
    w=1464;h=346
    p=Paper(w,h,enamel)
    p.border(cloud,12,8,14)
    start=direction=='left'
    a=169 if start else 1291
    b=1291 if start else 169
    boat(p,b,174,1.421,cloud,enamel)
    p.line([(289,55),(289,291)],cloud,5)
    p.line([(1173,55),(1173,291)],cloud,5)
    p.label(660,169,'ПРИЧАЛ',188,cloud,'bahnschrift',span=671,outline=2)
    p.label(1071,169,'3',188,yellow,'bahnschrift',span=123,outline=3)
    arrow(p,a,174,direction,102,yellow)
    return p.finish()
def departure():
    p=Paper(470,585,navy)
    p.border(cloud,7,5,12)
    p.box(24,22,445,377,cloud,None,r=6)
    p.box(88,93,382,296,navy,None,r=39)
    p.box(122,130,348,215,cloud,None,r=8)
    p.box(231,130,239,215,navy)
    for side in (-1,1):
        p.line([(235+side*35,98),(235+side*91,50)],navy,12)
        p.line([(235+side*91,50),(235+side*109,50)],navy,7)
        p.box(235+side*92-18,274,235+side*92+18,327,navy,None,r=7)
        p.ring(235+side*91,254,13,cloud,2,cloud)
    p.label(235,427,'ЗАТОНСКАЯ',55,cloud,'bahnschrift')
    p.label(80,514,'7',78,yellow,'bahnschrift',outline=1)
    p.line([(141,471),(141,554)],cloud,5)
    p.label(292,518,'В ПАРК',59,cloud,'bahnschrift')
    return p.finish()
def closing():
    p=Paper(456,598,'#f3d9a1')
    p.border(red,11,8,9)
    p.label(228,87,'ПАССАЖИРЫ!',52,red,'arialbd',span=408)
    p.line([(45,137),(411,137)],red,8)
    for j,s in enumerate(['ПЕРЕПРАВА','ДЕЙСТВУЕТ','ДО ЛЕДОСТАВА','ВЫХОД НА ЛЁД','ЗАПРЕЩЁН']):
        p.label(228,197+58*j,s,42,soot if j<3 else red,'bahnschrift',span=368)
    p.box(37,499,419,560,red)
    p.label(228,531,'СЛУЖБА ПЕРЕПРАВЫ',28,cloud,'arialbd',span=355)
    return p.finish()
def main():
    atlas('port_signs',dict(ahead=pontoon('ahead'),follow=pontoon('left'),estate_stop=departure(),icewarn=closing(),
        plate_pier=nameplate(512,138,'ПРИЧАЛ  3',navy,cloud,'bahnschrift',.699,4),
        heatmark=nameplate(311,121,'ТМ   12–А','#b44930',cloud,'consolab',.673,5)),2048,1408)
if __name__=="__main__":main()
