from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0592')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
skip={'g_spawn','gsc_fixture','gsc_session'}
for name,prefix in [('objects',''),('base-objects','../iteration-0591/')]:
    obj=w/prefix/'game-fields/obj/game'
    objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
    assert len(objs)==57
    put(name+'.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
    put(name+'.rsp',('\n'.join('"'+prefix+'game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())
from pathlib import Path
import runpy,sys,hashlib,json,zipfile,struct,collections
from collections import Counter
d=Path('docs/optimization/native-game-runtime/evidence')
source=d/'iteration-0036/campaign_census.py'
def digest(b):return hashlib.sha256(b).hexdigest()
prior=json.loads((source.parent/'campaign-module-metadata.json').read_bytes())
assert prior['generator_sha256']==digest(source.read_bytes().replace(b'\r\n',b'\n'))
parse=runpy.run_path(str(source))['entities']
sp=sorted((r for r in prior['BSP_members']if r['map_category']!='mp-path'),key=lambda r:r['fs_key'])

assets=Path('C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/main')
rec=sp[12];l=rec['entity_lump']
with zipfile.ZipFile(assets/rec['archive']) as z:blob=z.read(rec['member'])
assert digest(blob)==rec['sha256']
raw=blob[l['offset']:l['offset']+l['bytes']]
assert digest(raw)==l['sha256']
def block(pairs):
    assert all(not set('"\r\n\x00')&set(t) for pair in pairs for t in pair)
    return '{\n'+''.join('"'+k+'" "'+v+'"\n' for k,v in pairs)+'}\n'
nodes=[(i,p) for i,p in enumerate(parse(raw)) if dict(p).get('classname') in ('info_vehicle_node','info_vehicle_node_rotate')]
assert len(nodes)==199
assert [(j,i) for j,(i,p) in enumerate(nodes) if dict(p).get('targetname')=='player plane']==[(104,1606)]
assert sum(dict(p).get('targetname')=='airplane' for _,p in nodes)==8
data=''.join(block(p) for _,p in nodes).encode('latin1')
put('vehicle-local.txt',data)
put('NODES.json',(json.dumps(dict(map_sha256=rec['sha256'],lump=l['sha256'],source=prior['generator_sha256'],count=199,local=pin(data),row=1606,index=104,array=8),sort_keys=True,indent=2)+'\n').encode())
inp=(w.parent/'iteration-0512'/'support.inc').read_bytes()
stamp=(d/'iteration-0512'/'BUILD_INPUTS.json').read_bytes().replace(b'\r\n',b'\n')
assert pin(stamp)==json.loads((d/'iteration-0512'/'MANIFEST.json').read_bytes())['files']['BUILD_INPUTS.json']
assert pin(inp)==json.loads(stamp)['generated']['support.inc']
put('support.inc',inp)
