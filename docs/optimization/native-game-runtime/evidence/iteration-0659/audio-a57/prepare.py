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
    f = root/'build/native-game-runtime/iteration-0303/plain-v4'
    e = root/'docs/optimization/native-game-runtime/evidence/iteration-0303'
    leader = root/'build/native-game-runtime/iteration-0659'
    change = read(leader/'CHANGE.json')
    assert change['before'] == TREE
    host = 'src/game/gsc_host/g_cod1_actor_'
    aim = host+'aim_at_pos.inc'
    weight = 'src/qcommon/cod1_actor_aim_weight14.h'
    assert set(change['files']) == {weight, aim}
    deps = [Path(p) for p in read(f/'final-dependencies.json')['Data']['Includes']]
    names = {p.relative_to(root).as_posix() for p in deps
             if p.is_relative_to(root/'src') or p.is_relative_to(root/'tools')}
    names.update([aim, weight, 'src/qcommon/cod1_actor_aim_math14.h',
                  'src/game/bg_cod1_active_prone14.h',host+'immediate_host.inc','src/game/bg_cod1_actor_immediate14.h','src/game/g_cod1_actor_immediate.h',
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
        if p.name=='eye_face_setanim.inc':
            line, = [l for l in text.splitlines() if l.startswith('static void *SAReadFile(')]
            text = text.replace(line,'#include "pipe.h"')
        if p.name=='eye_head_face_fixture.inc':
            lines = text.splitlines()
            lines[189] = lines[189].split('FILE*f=')[0]+'Load57();Copy57("witness.bin",&efWitness,sizeof(efWitness));CHECK(efWitness.magic==0x31574154&&efWitness.models==4&&efWitness.bones==104&&efWitness.bone==77);SAAssets();'
            lines[128] = lines[128].split('efFile=fopen')[0]+'n=Open57(local);efFile=stdin;*f=1;EFFS(\'O\');return(int)n;}'
            lines[129] = lines[129].replace('fread(p,1,(size_t)n,efFile)','Read57(p,n)')
            lines[130] = lines[130].replace('!fclose(efFile)','Closed57()')
            text='\n'.join(lines)+'\n'
        if p.name=='setanim_ActorGenericTransactionCore.inc':
            assert text.strip().encode() in files[host+'generic_host.inc']
        if p.name=='setanim_ActorLocomotionClosure.inc':
            assert text.strip().encode() in files[host+'locomotion_resources.inc']
        (out/p.name).write_text(text)
    header, rest = files[aim].decode().split('typedef struct',1)
    assert ('#define C1AAW14_PRIVATE_TREE 1' in header)==bool(candidate)
    code = ('#ifdef COD1_ACTOR_AIM_WEIGHT14_H\n#error prior_include\n#endif\n'
            +header+'#include "count.h"\ntypedef struct'+rest
            +segment(host+'immediate_host.inc',4,5)+segment(host+'immediate_host.inc',9,13)
            +segment(host+'immediate_host.inc',15,123)+segment(host+'look_host.inc',149,208))
    (out/'src/game/gsc_host/owner.inc').write_text(code)
    fixture = (e/'query_provider_test.c').read_text()
    (out/'world.inc').write_text(fixture[fixture.index('static c1ar14Root_t'):fixture.index(' CHECK(EFQuery(0,native)')]+' cod1NativeDObjEnabled=native;\n}\n')
    for name in ('pipe.h','count.h','test.c'):
        (out/name).write_bytes((HERE/name).read_bytes())
    print(json.dumps({p.relative_to(out).as_posix():sha(p.read_bytes())
                      for p in sorted(out.rglob('*')) if p.is_file()}))
if __name__=='__main__':
    prepare(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),int(sys.argv[3]))
