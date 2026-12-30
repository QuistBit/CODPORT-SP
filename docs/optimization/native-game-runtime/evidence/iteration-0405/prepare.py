"""Private E0407 ENGINE change on the exact E0406 source."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0405')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0404/candidate-src'
stage=w/'candidate-src'
game=Path('src/server')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def apply(name, changes):
    p=game/name
    data=(base/p).read_bytes()
    for before,after in changes:
        x=before.encode()
        if x not in data:
            x=x.replace(b'\n',b'\r\n')
        assert data.count(x)==1,(p,before)
        y=after.encode()
        if b'\r\n' in x:y=y.replace(b'\n',b'\r\n')
        data=data.replace(x,y)
    if (stage/p).read_bytes() not in (data,(base/p).read_bytes()):
        raise RuntimeError(f'Preserving different local file {p}')
    (stage/p).write_bytes(data)
source=index(base)
assert aggregate(source)['sha256']=='883359152b84a7301b26bbea646066ebca572d3649f9f69a8e4c13bb1d242893'
if not stage.exists():shutil.copytree(base,stage)
banks=(e/'banks.inc').read_text(encoding='utf-8').strip()
def before(x,y):return x,y+'\n'+x
apply('sv_cod1_dobj.inc',[
    before('static void CD_CancelPending(void) {',banks+'\n'),
    before('    if ((cod1DObjEpoch && cod1DObjEpoch != key->epoch) ||',
           '    if (cdChangedEpoch && cdChangedEpoch != key->epoch) return COD1_DOBJ_STALE;'),
    before('        CD_DisposeInstance(object);','        CDT_ReplaceModel(i, NULL);'),
    before('    cod1DObjEpoch = 0;','    CDT_CommitTransfer();'),
    before('    CD_DisposeInstance(old);\n    *summary = result;','    CDT_ReplaceModel(input.key.slot, cod1DObjInstances[input.key.slot]);'),
    before('    cod1DObjInstances[input.key.slot] = NULL;', '    CDT_ReplaceModel(input.key.slot, NULL);'),
    ('    if (!cod1DObjEpoch && !cod1DObjBuildBusy) return COD1_DOBJ_OK;',
     '''    if (cdChangedEpoch && input.epoch != cdChangedEpoch) return COD1_DOBJ_STALE;
    if (!cod1DObjEpoch && !cod1DObjBuildBusy && !cdChangedCount) return COD1_DOBJ_OK;''')])
apply('sv_cod1_actor_model_apply.inc',[
    before('    status=CD_Eligible(&input.build.key,&entity);',
           '    if (CDT_Active(input.build.key.slot)) return COD1_DOBJ_UNAVAILABLE;'),
    before('    cod1DObjEpoch=input.build.key.epoch;CD_Mutated();CD_DisposeInstance(old);',
           '    CDT_ReplaceModel(input.build.key.slot,cod1DObjInstances[input.build.key.slot]);')])
apply('sv_cod1_spatial.inc',[
    before('static int CS_ModelLaneCurrent(int slot);','static int CDT_Active(unsigned slot);'),
    before('    if (input.hasDObj && (!cod1SpatialActors[input.key.slot].active ||',
           '    if (CDT_Active(input.key.slot)) return COD1_SPATIAL_UNAVAILABLE;')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
