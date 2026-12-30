from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0504')
g=w/'candidate-src/src/game'
ranges=[]
def use(name,*pairs):
 b=(g/name).read_bytes().splitlines(keepends=True)
 for a,z in pairs:
    part=b''.join(b[a-1:z])
    ranges.append([name,a,z,len(part),hashlib.sha256(part).hexdigest()])
    yield part
result=b'\n'.join([
 *use('q_shared.c',(715,720),(801,826),(847,849)),
 *use('g_cod1_node_registry.inc',(7,89),(119,157),(162,167),(250,350),(351,355)),
 *use('g_cod1_node_prepare.inc',(5,27),(58,98))])
def put(name,value):
 if __name__=='verify':assert (w/name).read_bytes()==value
 else:(w/name).write_bytes(value)
put('node.inc',result)
put('ranges.json',(json.dumps(ranges,indent=2)+'\n').encode())
import struct
d=json.loads((w/'RADII.json').read_bytes())['field']
assert list(d)==['absent','empty','integer','decimal','upper','repeat','negative','prefix','letter','D','plus','tiny','negative_zero','hex','exponent']
put('control.bin',struct.pack('<15I',*d.values()))
