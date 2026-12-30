from pathlib import Path
import sys,hashlib,struct
raw=Path(sys.argv[1]).read_bytes()
def fields(fmt,pos):return struct.unpack_from('<'+fmt,raw,pos)
header,=fields('I',0x3c)
n,=fields('H',header+6)
off,=fields('H',header+20)
magic,=fields('H',header+24)
assert magic==267
base,=fields('I',header+24+28)
sections=[fields('4I',header+24+off+i*40+8)for i in range(n)]
def pos(addr):
    for vs,rva,length,file in sections:
        if base+rva<=addr<base+rva+length:return file+(addr-base-rva)
    raise ValueError(addr)
def string(addr):
    p=pos(addr)
    return raw[p:raw.index(b'\x00',p,p+80)].decode('ascii')
def cell(rva):
    cache,k,v,flags,mod,track=fields('6I',pos(base+rva))
    return [cache,string(k),string(v),flags,mod,track]
assert __debug__ and base==0x20000000 and hashlib.sha256(raw).hexdigest()=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
def confirmed():
    assert cell(0xa50b0)==[0x2012f960,'g_gravity','800',0,0,1]
    assert cell(0xa5290)==[0x20294920,'g_ai','1',512,0,0]
    assert cell(0xa5590)[1:]==['bg_prone_softyawedge','1',512,0,0]
    assert cell(0xa5620)[1:]==['bg_fallDamageMinHeight','256',520,0,0]
    names='minspeed maxspeed slowinterval fastinterval resetinterval'.split()
    entries=[cell(0xa55a8+24*i) for i in range(len(names))]
    assert len({row[0] for row in entries})==5
    assert [row[1:] for row in entries]==[['bg_foliagesnd_'+k,v,512,0,0] for k,v in zip(names,['40','180','1500','500','500'])]
    return [(v[1],v[2])for v in entries]
if __name__=='__main__':print(confirmed())
