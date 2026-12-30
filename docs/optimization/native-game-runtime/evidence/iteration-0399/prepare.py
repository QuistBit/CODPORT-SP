"""Prepare the E0401 prediction graph over the exact E0400 layer."""
from pathlib import Path
import hashlib,json,shutil

w=Path('build/native-game-runtime/iteration-0399')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0398/candidate-src'
stage=w/'candidate-src'
game=Path('src/game')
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
if __name__=='__main__':
    source=index(base)
    assert aggregate(source)['sha256']=='f954afbe8feede754e9066473db46978082be1062f7151150b7b3355c36429d8'
    if not stage.exists():shutil.copytree(base,stage)
    def host(name):
        return 'gsc_host/g_cod1_actor_'+name+'.inc'
    vm='cod1_gsc/'
    def impl(name):
        return (e/name).read_text(encoding="utf-8").strip()
    def before(anchor,name):
        return (anchor,impl(name)+'\n\n'+anchor)
    old=Path("docs/optimization/native-game-runtime/evidence/iteration-0398/prediction_physics.inc")
    apply(host('locomotion_resources'),[(old.read_text().strip(),impl("prediction_physics.inc"))])
    apply('g_cod1_actor_read_phase.h',[before('int G_Cod1GamePredictionCurrent(', 'prediction_api.inc')])
    apply(vm+'gsc_fixture.h',[('GSC_ACTOR_LERP_POSITION };',
        'GSC_ACTOR_LERP_POSITION, GSC_ACTOR_PREDICT_ORIGIN_ANGLES };')])
    apply(vm+'gsc_session.h',[before('int gsc_session_actor_method_bound(', 'session_api.inc')])
    apply(vm+'gsc_session_actor_methods.inc',[before('int gsc_session_actor_method_note(', 'session_graph.inc')])
    apply(host('methods_game'),[('int now, previous_time, frame, checked;', 'int now, previous_time, frame, checked, reading;'),
        before('int G_Cod1GamePredictionNote(', 'game_graph.inc'),
        ('request->method == GSC_ACTOR_LERP_POSITION) {',
         'request->method == GSC_ACTOR_LERP_POSITION ||\n        request->method == GSC_ACTOR_PREDICT_ORIGIN_ANGLES) {')])
    apply('g_cod1_node_graph_stage.inc',[before('static int Cod1OptPrepared(', 'node_graph.inc')])
    for name in ['build_frame.cmd','extract.py','build_game.cmd']:
        path=e/name
        if path.exists() and path.resolve()!=(w/name).resolve():
            # PowerShell terminated the compiler fixtures with one CRLF.
            data=path.read_text().rstrip('\n').encode()+b'\r\n'
            dest=w/name
            if dest.exists():
                if dest.read_bytes()!=data:
                    raise RuntimeError(f'Preserving different local file {dest}')
            else:
                dest.write_bytes(data)
    candidate=index(stage)
    manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
              'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
    (w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
    print(len(manifest['changed']),manifest['source_hash_set'])
