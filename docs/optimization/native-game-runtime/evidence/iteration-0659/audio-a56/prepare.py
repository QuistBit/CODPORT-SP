"""Materialize only the x86 component dependencies. No assets written."""
from pathlib import Path
import sys, subprocess, json, hashlib, io
HERE = Path(__file__).resolve().parent
REV = '3783b4f67fa11f67f9269726a6442b6203378b70'
TREE = '3ceeb3d9e35de33e46a14e4a81128693cc2e243b'
sha = lambda b: hashlib.sha256(b).hexdigest()
git = lambda *a: subprocess.check_output(['git', *a])
read = lambda p: json.loads(p.read_bytes())

def verify(root):
    if not __debug__:
        raise RuntimeError('Assertions required')
    assert git('rev-parse', REV + ':src').decode().strip() == TREE
    for name, value in read(HERE/'pins.json').items():
        assert sha((root/name).read_bytes()) == value, name

def prepare(root, out, candidate):
    verify(root)
    assert candidate in (0,1)
    f = root/'build/native-game-runtime/iteration-0301/candidate-final'
    e = root/'docs/optimization/native-game-runtime/evidence/iteration-0331'
    leader = root/'build/native-game-runtime/iteration-0659'
    change = read(leader/'CHANGE.json')
    assert change['before'] == TREE
    host = 'src/game/gsc_host/g_cod1_actor_'
    aim = host+'aim_at_pos.inc'
    weight = 'src/qcommon/cod1_actor_aim_weight14.h'
    assert set(change['files']) == {weight, aim}
    deps = [Path(p) for p in read(f/'dependencies.json')['Data']['Includes']]
    names = {p.relative_to(root).as_posix() for p in deps
             if p.is_relative_to(root/'src') or p.is_relative_to(root/'tools')}
    names.update([aim, weight, 'src/qcommon/cod1_actor_aim_math14.h',
                  'src/game/bg_cod1_active_prone14.h',host+'active_prone.inc',
                  host+'look_host.inc',host+'may_move.inc',host+'check_prone.inc',
                  host+'generic_host.inc',host+'locomotion_resources.inc',
                  'src/game/gsc_host/g_cod1_turret_animation_host.inc'])
    keys = {x.lower():x for x in git('ls-tree','-r','--name-only',REV,'src','tools/tests').decode().splitlines()}
    paths = sorted({keys[x.lower()] for x in names})
    stream = io.BytesIO(subprocess.check_output(['git','cat-file','--batch'],
                        input=''.join(REV+':'+x+'\n' for x in paths).encode()))
    files = {}
    for path in paths:
        obj,kind,n = stream.readline().split()
        assert kind==b'blob'
        files[path] = stream.read(int(n))
        assert stream.read(1)==b'\n'
    stock = files[weight]
    for path, pair in change['files'].items():
        target = (leader/'ordinary-src'/path).read_bytes().replace(b'\r\n',b'\n')
        assert sha(files[path]) == pair['before']['sha256']
        assert sha(target) == pair['after']['sha256']
        if candidate:
            files[path] = target
    out.mkdir()
    (out/'temp').mkdir()
    for path,b in files.items():
        dest = out/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(b)
    (out/'src/qcommon/reference.h').write_bytes(stock)
    def segment(key,a,b):
        return '\n'.join(files[key].decode('latin1').splitlines()[a-1:b])+'\n'
    for name in read(HERE/'pins.json'):
        if not name.endswith('.inc') or not (root/name).is_relative_to(f):
            continue
        p = root/name
        text = p.read_text().replace(root.as_posix()+'/',out.as_posix()+'/')
        if p.name=='phase_fixture.inc':
            line, = [l for l in text.splitlines() if l.startswith('static void *SAReadFile(')]
            text = text.replace(line,'#include "pipe.h"')
        if p.name=='setanim_ActorGenericTransactionCore.inc':
            assert text.strip().encode() in files[host+'generic_host.inc']
        if p.name=='setanim_ActorLocomotionClosure.inc':
            assert text.strip().encode() in files[host+'locomotion_resources.inc']
        (out/p.name).write_text(text)
    look = host+'look_host.inc'
    invoke = files[look].decode('latin1').split('static int ActorLookBegin(',1)[1].split('\n}',1)[0]
    active = files[host+'active_prone.inc'].decode('latin1')
    start = active.index('static __declspec(noinline) int ActorProneGround(')
    stop = active.index('static int ActorProneRun(')
    active = active[:start] + active[start:active.index('{',start)]+'{abort();}\n'+active[stop:]
    header = files[aim].decode('latin1').split('typedef struct',1)[0]
    assert ('#define C1AAW14_PRIVATE_TREE 1' in header)==bool(candidate)
    code = (segment('src/game/gsc_host/g_cod1_turret_animation_host.inc',80,83)
            +segment(look,8,28)+'static int ActorLookBegin('+invoke+'\n}\n'
            +segment(host+'may_move.inc',4,4)
            +'static int ActorMayMoveHit(int a,int b,C1MayMoveHit*c){abort();}\n'
            +segment(host+'may_move.inc',26,39)+segment(host+'check_prone.inc',2,2)
            +'#ifdef COD1_ACTOR_AIM_WEIGHT14_H\n#error prior_include\n#endif\n'
            +header+'#include "count.h"\n'+active)
    (out/'src/game/gsc_host/owner.inc').write_text(code)
    fixture = (e/'prone_command_test.c').read_text()
    (out/'world.inc').write_text(fixture[fixture.index('static c1ar14Root_t'):fixture.index('typedef struct {int calls')])
    for name in ('pipe.h','count.h','test.c'):
        (out/name).write_bytes((HERE/name).read_bytes())
    print(json.dumps({p.relative_to(out).as_posix():sha(p.read_bytes())
                      for p in sorted(out.rglob('*')) if p.is_file()}))
if __name__=='__main__':
    prepare(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),int(sys.argv[3]))
