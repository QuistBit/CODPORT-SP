from pathlib import Path
import struct,json
f=Path('size/layout.obj').read_bytes()
a=struct.pack('<II',0x01561217,0x05601012)
assert f.count(a)==1
p=f.index(a)+len(a)
row=struct.unpack_from('<10I',f,p)
assert row[-1]==0x9ffca569 and row[7:9]==(256,8192)
print(json.dumps(dict(zip(['field','value','containers','entries','task','results','classic','min_fields','max_fields'],row[:9]))))
