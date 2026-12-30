from pathlib import Path
from zipfile import ZipFile
from struct import unpack_from
import argparse
parser=argparse.ArgumentParser()
parser.add_argument("x0",type=float)
parser.add_argument("x1",type=float)
parser.add_argument("y0",type=float)
parser.add_argument("y1",type=float)
args=parser.parse_args()
place=Path("C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main")
for path in sorted(place.glob("pak*.pk3"),reverse=True):
    with ZipFile(path) as pak:
        if "maps/training.bsp" in pak.namelist():
            bsp=pak.read("maps/training.bsp")
            break
def lump(name):
    size,off=unpack_from("<ii",bsp,8+8*name)
    return bsp[off:off+size]
materials, sides, brushes, models=[lump(i) for i in (0,3,4,27)]
first,count=unpack_from("<2I",models,40)
side=0
for index in range(first+count):
    ns,mat=unpack_from("<2H",brushes,index*4)
    if index>=first and ns>=6 and (mat+1)*72<=len(materials):
        bounds=[unpack_from("<f",sides,8*(side+i))[0] for i in range(6)]
        x0,x1,y0,y1,z0,z1=bounds
        flags,contents=unpack_from("<2I",materials,mat*72+64)
        if x1>=args.x0 and x0<=args.x1 and y1>=args.y0 and y0<=args.y1 and z1>=-100 and z0<=30 and y1-y0<=320 and contents:
            name=materials[mat*72:mat*72+64].split(b"\0",1)[0].decode("ascii","replace")
            print(index,ns,*(round(v,1) for v in bounds),f"{flags:08x}",f"{contents:08x}",name)
    side+=ns
