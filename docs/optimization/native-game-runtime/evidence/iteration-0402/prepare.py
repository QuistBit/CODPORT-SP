"""Prepare the E0404 script method over the exact E0403 layer."""
from pathlib import Path
import hashlib,json,shutil

w=Path('build/native-game-runtime/iteration-0402')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0401/candidate-src'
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
    assert aggregate(source)['sha256']=='8e0b5d957ce1f74d737f132708723fa6c7d054f8fd7d6bcbf7f18191a4477050'
    if not stage.exists():shutil.copytree(base,stage)
    def host(name):
        return 'gsc_host/g_cod1_actor_'+name+'.inc'
    vm='cod1_gsc/'
    def impl(name):
        return (e/name).read_text(encoding="utf-8").strip()
    def before(anchor,name):
        return (anchor,impl(name)+'\n\n'+anchor)
    apply(vm+'gsc_fixture.h',[
        ('GSC_ACTOR_IS_DEFLECTED };','GSC_ACTOR_IS_DEFLECTED, GSC_ACTOR_MAGIC_MANUAL };'),
        ('        int notify;\n    } operand;', '''        struct { float origin[3], motion[3], seconds; int has_time; } manual;
        int notify;
    } operand;''')])
    apply(vm+'gsc_fixture.c',[
        ('BASE + GSC_ACTOR_IS_DEFLECTED ?', 'BASE + GSC_ACTOR_MAGIC_MANUAL ?'),
        ('"gethityaw", "isdeflected"};', '"gethityaw", "isdeflected", "magicgrenademanual"};')])
    apply(vm+'gsc_vm_actor_methods.inc',[
        ('    if (request.method == GSC_ACTOR_LERP_POSITION) {',
            '    '+impl('vm.inc')+' if (request.method == GSC_ACTOR_LERP_POSITION) {')])
    apply(host('methods_game'),[
        ('        why = G_Cod1ActorGrenadeInvoke(','''        if(request->method==GSC_ACTOR_MAGIC_MANUAL &&
           !gsc_session_actor_method_bound(call.session,request,current,context))return 0;
        why = G_Cod1ActorGrenadeInvoke(''')])
    apply(host('grenade'),[
        ('int now, ammo, throwing, health;', 'int now, ammo, throwing, health, manual;'),
        ('level.time != call->now || g_gravity.value != call->gravity ||',
         'level.time != call->now || (!call->manual && g_gravity.value != call->gravity) ||'),
        ('    if (!actor->grenadePreparation.busy || !actor->nativeDataInitialized ||', '''    if (call->manual)
        return actor->grenadePreparation.busy && actor->nativeDataInitialized &&
            actor->trainingFields.grenadeWeaponIndex==call->weaponIndex;
    if (!actor->grenadePreparation.busy || !actor->nativeDataInitialized ||'''),
        before('const char *G_Cod1ActorGrenadeInvoke(', 'actor.inc'),
        ('    case GSC_ACTOR_GRENADE_CHECK:', '''    case GSC_ACTOR_MAGIC_MANUAL:
        if(request->invalid_operands)return "MagicGrenadeManual expects two vectors and an optional number";
        result=ActorGrenadeManual(&receiver,request,current,context);
        reply.kind=GSC_ACTOR_METHOD_RESULT_VOID;
        break;
    case GSC_ACTOR_GRENADE_CHECK:''')])
    for name in ['build_game.cmd','build_probe.cmd']:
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
