from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0505')
s=w/'candidate-src'
g=s/'src/game'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
raw=(g/'g_client.c').read_bytes()
assert b'\r' not in raw
parts=[]
def piece(a,z):
    parts.append([raw[:a].count(b'\n')+1,raw[:z].count(b'\n'),pin(raw[a:z])])
    return raw[a:z]
c=raw.index(b'char *ClientConnect( int clientNum,')
start=raw.index(b'void ClientSpawn( gentity_t *ent ) {')
d=raw.index(b'void ClientDisconnect( int clientNum ) {')
end=raw.index(b'\n}',d)+3
p=raw.index(b'\n}',raw.index(b'void ClientBegin( int clientNum ) {'))+3
assert c<p<start<d<end
assert raw.count(b'G_Cod1MapEntities( void )')==0
before=b'#define G_Cod1MapEntities ProbeMapEntities\n'
macro=b'''#include "surround.inc"
'''
names=[line.split(b'(')[0].split()[1] for line in (w/'surround.inc').read_bytes().splitlines() if line.startswith(b'#define ')]
restore=b''.join(b'#undef '+key+b'\n' for key in names)
body=(before+piece(0,c)+macro+piece(c,p)+restore+piece(p,d)+macro+piece(d,end)+restore+piece(end,len(raw)))
put('player.c',body)
put('ranges.json',(json.dumps(dict(parts=parts,source=pin(raw)),indent=2)+'\n').encode())
obj=w/'game-fields/obj/game'
skip={'g_client','g_cod1_entity_host'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==58
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())
