"""Extend the pinned X99 generated fixture in a new private directory."""
from pathlib import Path
import hashlib, json, re, subprocess, sys
if not __debug__:
    raise RuntimeError("checks required")
worker = Path('build/worker').resolve()
out = Path(sys.argv[1]).resolve()
assert out.parent == worker/'x100'
prior = worker/'x99/b'
base = worker/'x87'
rev = '9ac023f63f760d4de3f3733bccf8baa3caafea53'
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def get(path):
    raw = subprocess.check_output(['git','show',rev+':src/'+path])
    print(path, hashlib.sha256(raw).hexdigest())
    return raw.decode()
def host(name):
    return get('game/gsc_host/g_cod1_actor_'+name+'.inc')
def block(s, name, stop='\n}'):
    i = s.index(name)
    return s[i:s.index(stop,i)+len(stop)]+'\n'
def sub(a,b):
    global s
    assert s.count(a)==1, a
    s=s.replace(a,b)
assert digest(prior/'probe.c')=='c9de4f34052cf1bf35ca10c72a531d846df0e50728ee5d235dc852417ae90eb6'
assert digest(base/'inputs.json')=='0e672b266200ddb6e884704c267ab7e84ba82c2e2ac2b147477abe9a86625832'
inputs=json.loads((base/'inputs.json').read_bytes())
for name,sha in inputs.items():
    assert digest(base/name)==sha,name
pins=json.loads((prior/'deps.json').read_bytes())['Data']['Includes']
assert digest(base/'stand/types.inc')=='658c47d420051208c11f323d27533ab8fbc02c669afaf93b112b28ccfe77894e'
assert digest(base/'stand/baseline.inc')=='08d3fc4c3881e4681ba020cb94bea8b5c51994d3c10816fe8e03cd181c5199ce'
assert digest(base/'stand/candidate.inc')=='a152ace66be72084787f201447dfbcb4d5b9320855b655433c8bc440223efa83'
assert digest(base/'stand/fence.inc')=='a14ac8ef0f1e03db7e02c4cbcf08a914679da5dd061a182891ce5395078298a7'
extras={}
def add(name):
    if name in extras or (base/'src/qcommon'/name).exists():
        return
    assert re.fullmatch(r'\w+\.h',name)
    extras[name]=get('qcommon/'+name)
    for h in re.findall(r'^#include "([^"]+)"',extras[name],re.M):
        add(h)
add('cod1_xanim_clock.h')
s=(prior/'probe.c').read_text()
face=host('face_frame')
loco=host('locomotion_resources')
core=block(host('generic_host'),'static int ActorGenericDt(')
core+=block(host('xanim'),'static void ActorXAnimAcceptMetadata(')
core+=block(loco,'static int ActorLocomotionDecodeFrame(')
core+=block(loco,'static int ActorXAnimFrameAdvance(')
for name in ['int ActorFaceFrameCommitMetadata','int ActorFrameCadence','int ActorXAnimFrameStart',
             'void ActorXAnimFrameMirror','int ActorXAnimFrameCommit','int ActorXAnimRunFrame','void ActorFaceFramePoison']:
    core+=block(face,'static '+name+'(')
core+=block(face,'int G_Cod1ActorFaceFrameDrain(')
test=Path(__file__).with_name('events.inc').read_text('utf-8-sig')
assert test.count('/*CORE*/')==1
sub('static void setup(void){',test.replace('/*CORE*/',core)+'\nstatic void setup(void){')
sub('cod1ScriptedResources.bank.metadata[i].loop=loop;', '''bank[i].bones=1;
  CHECK(C1ANM14_Build(bank+i,cod1ScriptedResources.bank.metadata+i));
  install(n,cod1ScriptedResources.bank.metadata+i);''')
sub('seed99(r,1660,"outside");', '''seed99(r,1660,"outside");
 const c1anm14Metadata_t *other=cod1LocoResources.metadata[1660];
 CHECK(other);
 if(!invalid)r->notify->flags[1660].cursor=(int16_t)C1ANC14_Cursor(other->notes,other->count,0);''')
sub('  free(cod1NormalRecords[1]);','  exercise(k,old,clip);\n  free(cod1NormalRecords[1]);')
s=s[:s.index('  printf("%u->%u revision=18')]+'''
  compare(pairs[i][0],pairs[i][1]);
 }
 invalid=1;
 for(j=0;j<2;j++)run(j,900,888,0);
 puts("both reject missing cursor");
 return 0;
}
'''
files={**extras,'probe.c':s}
if len(sys.argv)==2:
    out.mkdir()
    for name,val in files.items():
        (out/name).write_bytes(val.encode())
else:
    for name,val in files.items():
        assert (out/name).read_bytes()==val.encode()
    data=json.loads((out/'deps.json').read_bytes())['Data']
    assert Path(data['Source'])==out/'probe.c'
    paths=set(map(Path,data['Includes']))
    assert all(out/name in paths for name in extras)
    for p in paths:
        if p.parent==out:
            assert p.name in extras
        elif p.is_relative_to(base):
            assert p in set(map(Path,pins)) or p.relative_to(base).as_posix() in inputs
        else:
            assert any(p.is_relative_to(Path(x)) for x in ('C:/Program Files','C:/Program Files (x86)')),p
    print('includes',len(paths))
print('probe',digest(out/'probe.c'))
