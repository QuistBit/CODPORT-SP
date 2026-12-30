"""Prepare the E0402 movement publication over the exact E0401 layer."""
from pathlib import Path
import hashlib,json,shutil

w=Path('build/native-game-runtime/iteration-0400')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0399/candidate-src'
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
    assert aggregate(source)['sha256']=='67420153668633e050a1aa033e61b88a7da1dd26efad4352f81133126c5a2208'
    if not stage.exists():shutil.copytree(base,stage)
    def host(name):
        return 'gsc_host/g_cod1_actor_'+name+'.inc'
    vm='cod1_gsc/'
    def impl(name):
        return (e/name).read_text(encoding="utf-8").strip()
    def before(anchor,name):
        return (anchor,impl(name)+'\n\n'+anchor)
    apply(host('locomotion_resources'),[before('static int MotionWireExitDistance(', 'publish.inc')])
    apply(host('reserve'),[
        ('    int unavailable;', '    int unavailable,alive;'),
        ('        a->desiredAngleUnavailable=f->unavailable;', '        a->desiredAngleUnavailable=f->unavailable;\n        a->alive=f->alive;'),
        ('        f->unavailable=a->desiredAngleUnavailable;', '        f->unavailable=a->desiredAngleUnavailable;\n        f->alive=a->alive;'),
        ('static int ActorPredictionStep(', 'static int ActorPredictionPublish(C1GARecord *,const GscActorMethodRequest *,uint64_t,void *);\nstatic int ActorPredictionStep('),
        ('q->method!=GSC_ACTOR_LERP_POSITION) ||','q->method!=GSC_ACTOR_LERP_POSITION && q->method!=GSC_ACTOR_PREDICT_ORIGIN_ANGLES) ||'),
        ('    begin=q->method==GSC_ACTOR_BEGIN_PREDICTION;', '''    if(q->method==GSC_ACTOR_PREDICT_ORIGIN_ANGLES) {
        if(!ActorReserveMatches(r,frame,&first,topology))return "PredictOriginAndAngles reserve unavailable";
        return ActorPredictionPublish(r,q,frame,context)?NULL:"PredictOriginAndAngles publication refused";
    }
    begin=q->method==GSC_ACTOR_BEGIN_PREDICTION;''')])
    def proto(file,name,anchor):
        signature=impl(name).split(' {',1)[0]+';'
        if file=='g_cod1_actor_read_phase.h':signature=signature.replace('const GscActorMethodRequest','const struct GscActorMethodRequest')
        apply(file,[(anchor,signature+'\n'+anchor)])
    proto('g_cod1_actor_read_phase.h','game_ground.inc','int G_Cod1GamePredictionNote(')
    proto(vm+'gsc_fixture.h','vm_ground.inc','int gsc_runtime_actor_method_note(')
    proto(vm+'gsc_session.h','session_ground.inc','int gsc_session_actor_method_note(')
    apply(vm+'gsc_vm_actor_methods.inc',[
        ('    int checking, retired;', '    int checking, retired, groundSent, line;'),
        ('    lease.runtime = runtime;', '    lease.line=line;\n    lease.runtime = runtime;'),
        before('/* Stage owned strings', 'vm_ground.inc')])
    apply(vm+'gsc_session_actor_methods.inc',[before('int gsc_session_actor_method_note(', 'session_ground.inc')])
    apply(host('methods_game'),[before('int G_Cod1GamePredictionNote(', 'game_ground.inc')])
    apply(vm+'gsc_fixture.c',[('BASE + GSC_ACTOR_LERP_POSITION ?', 'BASE + GSC_ACTOR_PREDICT_ORIGIN_ANGLES ?'),
        ('"predictanim", "lerpposition"};', '"predictanim", "lerpposition", "predictoriginandangles"};')])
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
