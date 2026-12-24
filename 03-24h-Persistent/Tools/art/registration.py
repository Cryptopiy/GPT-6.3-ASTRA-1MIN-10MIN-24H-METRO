"""Tin registration plates used by the river port and its maintenance garage."""
from ink import *

def number(code):
    p=Paper(425,106,"#e7e0c8")
    n=code[:2]+"–"+code[2:]
    p.border("#221e1c",3,6,9)
    p.label(151,57,n,81,"#221e1c","bahnschrift",span=201)
    p.label(313,59,"ЗТМ",56,"#221e1c","bahnschrift",span=106)
    for x in [21,404]:
        p.ring(x,53,7,soot,3,"#504034")
    return p.finish()

def sticker():
    p=Paper(266,187,"#d4cda9")
    p.border("#2d473c",6,4,0)
    p.label(132,43,"РЕЧНОЙ ПОРТ",32,"#264033","bahnschrift",span=223)
    p.label(130,87,"ПРОПУСК",43,soot,"bahnschrift",span=221)
    p.line([(22,122),(242,122)],red,4)
    p.label(133,147,"ВЪЕЗД  3   •   10.79",23,red,"consolab")
    return p.finish()

def main():
    tags={f"reg{i+1}":number(n) for i,n in enumerate(["4718","0364","0159","1667","2553","7172","1956","7426","9006","2201","6248","4133"])}
    tags.update(dict(lot_card=sticker(),
                     dangerbat=nameplate(342,97,"6СТ  •  55   ЗАТОН",soot,"#c39652","bahnschrift",.72,4),
                     pressuretyre=nameplate(238,85,"165 / 70 R 13","#312721","#ab926c","bahnschrift",.53,3)))
    atlas('registration',tags,2048,768)
if __name__=="__main__":main()
