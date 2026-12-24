"""Cable numbering plates and high-voltage circuit markings."""
from ink import *

if __name__=="__main__":
    plates={f"lamp{i}":nameplate(221,122,"ГС–"+str(17+i),"#1c272d",ivory,"bahnschrift",.562,0) for i in range(10)}
    atlas('supply_labels',plates,1024,432)
