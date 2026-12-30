"""Build a text-only x86 projection in an unused directory, with no asset readers."""
from pathlib import Path
import hashlib, json, subprocess, sys
if not __debug__:
    raise RuntimeError('checks required')
out = Path(sys.argv[1]).resolve()
assert out.parent == Path('build/worker/x99').resolve()
base = Path('build/worker/x87')
stand = base/'stand'
rev = '9ac023f63f760d4de3f3733bccf8baa3caafea53'
pins = dict(zip(('probe.c','types.inc','baseline.inc','candidate.inc','common.inc','fence.inc'), (
    'd6944ee2b24f2d23fb3bf676898eb8081b9fcfcccce49cb37de4e63d779bb5f8',
    '658c47d420051208c11f323d27533ab8fbc02c669afaf93b112b28ccfe77894e',
    '08d3fc4c3881e4681ba020cb94bea8b5c51994d3c10816fe8e03cd181c5199ce',
    'a152ace66be72084787f201447dfbcb4d5b9320855b655433c8bc440223efa83',
    '14f32995939dca64450d0e171da40d33c60891befd4ae2a843019e5a44347219',
    'a14ac8ef0f1e03db7e02c4cbcf08a914679da5dd061a182891ce5395078298a7')))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def inputs():
    assert sha(base/'inputs.json') == '0e672b266200ddb6e884704c267ab7e84ba82c2e2ac2b147477abe9a86625832'
    sources = json.loads((base/'inputs.json').read_bytes())
    for name, value in sources.items():
        assert sha(base/name)==value, name
    for name, value in pins.items():
        assert sha(stand/name)==value, (name, sha(stand/name))
    print('inputs',len(sources),len(pins))
    return sources

def host(name):
    raw = subprocess.check_output(['git','show',rev+':src/game/gsc_host/g_cod1_actor_'+name])
    print(name,hashlib.sha256(raw).hexdigest())
    return raw.decode()

def chunk(s, first, last):
    return s[s.index(first):s.index(last, s.index(first))]

sources=inputs()
if len(sys.argv)>2:
    deps=json.loads((out/'deps.json').read_bytes())['Data']
    assert Path(deps['Source']).resolve()==out/'probe.c'
    count=0
    for path in map(Path,deps['Includes']):
        path=path.resolve()
        if path.is_relative_to(base.resolve()):
            assert path.relative_to(base.resolve()).as_posix() in sources or path.name in pins, path
            count+=1
        else:
            assert any(path.is_relative_to(Path(p)) for p in ('C:/Program Files','C:/Program Files (x86)')),path
    print('local includes',count)
    sys.exit(0)

s=(stand/'probe.c').read_text()
face=host('face_frame.inc')
record=host('scripted_record.inc')
native=host('xanim.inc')
common=(stand/'common.inc').read_text()
head = s[:s.index('static size_t allocs')] + chunk(s, '#include "cod1_actor_generic_frequency14.h"', 'static unsigned char atr')
head += chunk(s,'static int ActorScriptedReady(', '#include "common.inc"')
head += common[common.index('static int ActorGenericBinding('):]
head += '#include "baseline.inc"\n#include "candidate.inc"\n'
fixture=base.parent/'x93/attempt2/probe.c'
assert sha(fixture)=='312f09da50059b6bed863d6f834ae412420468493ac13b546fdc1756f0478b31'
head += chunk(fixture.read_text(), 'static C1GARecord cod1GenericActors[2]', 'static int ActorFaceFrameClosure(')
head += '#define g_entities observedEntities\n#define level observedLevel\n'
head += host('clone_storage45.h')
head += '#include "cod1_exact_bytes_r242.h"\n'
head += chunk(native,'typedef struct {','static int ActorXAnimStoragePrivate(').replace('static int cod1NativeAnimEnabled;', '').replace('static int cod1NativeDObjEnabled;', '')
declaration='static C1ActorXAnim cod1ActorXAnim[COD1_ACTOR_CAPACITY];'
assert head.count(declaration)==1
head=head.replace(declaration, 'static unsigned side99;\nstatic C1ActorXAnim worlds99[2][COD1_ACTOR_CAPACITY];\n#define cod1ActorXAnim worlds99[side99]')
head += chunk(native,'typedef struct {\n    const c1XAnimTree_t *tree;', 'static uint64_t ActorXAnimReadRevision(')
head += chunk(native,'static C1ActorXAnim *ActorXAnimAcquire(', '/* A pure metadata publication')
head += chunk(face,'#if defined(_MSC_VER)', 'static void ActorFaceFrameWorkspaceClear(')
head += chunk(face,'static int ActorFaceLeafIndex(unsigned ordinal)', 'static const c1ar14Root_t*ActorFaceRoot')
head += chunk(face,'static int ActorStandingBody(const C1GARecord*r){','static int ActorLocomotionClosureView(')
head += chunk(face,'static int ActorFaceFrameClosureView(', 'typedef struct {\n GscEntityRef owner;')
head += '#include "fence.inc"\n'
tail = chunk(record, ' cod1NormalRecords[l.actorIndex]=record;record=NULL;', '\ndone:')
test=(Path(__file__).parent/'test.inc').read_text('utf-8-sig')
assert test.count('/*PRODUCTION*/')==test.count('/*TRANSFER*/')==1
result=test.replace('/*PRODUCTION*/',head).replace('/*TRANSFER*/',tail)
assert 'fopen(' not in result and 'ActorGenericBuild(' not in result
out.mkdir()
(out/'probe.c').write_bytes(result.encode())
print('probe',sha(out/'probe.c'))
