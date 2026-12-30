"""Verify E0662 GAME source consumption using only receipts and component inputs."""
import json,sys,hashlib,subprocess
from pathlib import Path
assert __debug__
here=Path(__file__).resolve().parent
tree=Path('build/worker/x66/tree').resolve()
stage=Path(sys.argv[1]).resolve()
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def aggregate(d):return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
game=read(stage/'GAME.json')
change=read(stage/'CHANGE.json')
assert game['experiment']=='E0662' and game['src_tree']==change['src_tree']=='9d66bea94e061e91efea75827a624a7f76b5706e'
assert game['compile']['exit_code']==game['link']['exit_code']==0
inventory=read(stage/'ordinary-inputs.json')
stagefiles=inventory['overlay']
inputs=inventory['game']
assert aggregate(inputs)==game['command_inputs']==change['game']
assert aggregate(stagefiles)==change['stage']
host=game['consumer']
held=read(stage.parent/'iteration-0659/retained.json')
deps=read(stage/'ordinary/obj/game/dependencies/g_cod1_entity_host.c.json')['Data']
names=held['dependencies'][host]['inputs']
root=stage/'ordinary-src'
actual={Path(p).relative_to(root).as_posix().lower() for p in [deps['Source'],*deps['Includes']] if Path(p).is_relative_to(root)}
assert actual=={k.lower() for k in names} and len(actual)==game['files']
assert aggregate({k:stagefiles[k] for k in names})==game['consumed']
reuse=read(stage/'REUSE.json')
assert aggregate(reuse)==game['reused']
parser='src/game/cod1_gsc/gsc_fixture.c'
assert reuse[parser]==held['objects'][parser]
catalog='src/game/cod1_gsc/gsc_animation_catalog.inc'
assert catalog in held['dependencies'][parser]['inputs'] and inputs[catalog]==held['inputs'][catalog]
keys=['src/game/gsc_host/g_cod1_'+k+'.inc' for k in ('turret_animation_host','actor_generic_host','actor_aim_at_pos')]
keys+=['src/qcommon/cod1_actor_'+k+'14.h' for k in ('aim_weight','generic_tree','tree_clock','definition')]
keys+=['src/game/cod1_gsc/gsc_fixture.h']
assert all(k in names for k in keys)
keys.append(catalog)
for k in keys:assert pin((tree/k).read_bytes())==inputs[k]==stagefiles[k]
receipt=tree/'build/native-game-runtime/head/eye-face-inputs.json'
def atr(path):
 row,=[r for r in read(path)['resources'] if r['path']=='animtrees/generic_human.atr']
 return {k:row[k] for k in ('archive','archive_bytes','archive_sha256','path','bytes','sha256')}
record=atr(receipt)
assert record==atr(Path('build/worker/x63/t4/setanim-inputs.json'))
old=subprocess.check_output(['git','show',change['parent']+':docs/optimization/native-game-runtime/evidence/iteration-0028/asset-helper-checks.json']).decode()
for k in ('sha256','archive_sha256'):
 assert record[k] in old and record[k] in (here/'trace.py').read_text()
result=dict(src_tree=game['src_tree'],consumer=host,files=game['files'],parser=parser,parser_receipt=reuse[parser],sources={k:inputs[k] for k in keys},atr=record)
p=here/'receipt.json'
if '--record' in sys.argv:
 with p.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
else:assert result==read(p)
print(game['experiment'],len(names),'host inputs, reused catalog object, pinned source files',len(keys),'ATR confirmed')
