"""Build a standalone projection. No engine linkage or resources."""
from pathlib import Path
import hashlib, json, re, subprocess, sys
if not __debug__:
    raise RuntimeError('checks required')
here=Path(__file__).parent
out=Path(sys.argv[1]).resolve()
assert out.parent==Path('build/worker/x103').resolve()
base='9ac023f63f760d4de3f3733bccf8baa3caafea53'
def digest(raw):
    return hashlib.sha256(raw).hexdigest()
def get(name):
    raw=subprocess.check_output(['git','show',base+':src/'+name])
    print(name,digest(raw))
    return raw.decode()
def host(name):
    return get('game/gsc_host/g_cod1_actor_'+name+'.inc')
def cut(s,a,b):
    return s[s.index(a):s.index(b,s.index(a))]

patch=(here.parent/'x86/clear.patch').read_bytes().replace(b'\r\n',b'\n')
assert digest(patch)=='ca38d8d21e32fd768c9578411be099e8a0ffa11515c0bcc3f2f82a3bddf40318'
print('diff',digest(patch))
stand=Path('build/worker/x87/stand')
candidate=(stand/'candidate.inc').read_bytes()
assert digest(candidate)=='a152ace66be72084787f201447dfbcb4d5b9320855b655433c8bc440223efa83'
c=candidate.decode()
sparse=cut(c,'static void ActorGenericNamedCancelCell','static int ActorScriptedMutate')
fast=cut(c,'static int ActorNormalClearInner','static int ActorNormalConstruct')
added='\n'.join(line[1:] for line in patch.decode().splitlines() if line.startswith('+') and not line.startswith('+++'))
assert fast.strip() in added and sparse.split('static void ActorGenericNamedCancelSubtree')[0].strip() in added
old=host('named_notify')
cancel=cut(old,'static void ActorGenericNamedCancelSubtree','static int ActorGenericNamedLeafStage')
r=host('scripted_record')
loop=cut(r,' for(i=1;i<C1GA_COUNT;i++)if(cod1GenericDefinitions[i].parent==root){',' memset(&request,0')
assert len(loop.splitlines())==4 and all('-'+line in patch.decode().splitlines() for line in loop.splitlines())
names=cut(host('notify_names'),'static const char actorGenericEmptyName','static int ActorGenericNamesEqual')
prepared=cut(host('current_root'),'static const c1ago14Prepared_t *ActorCurrentRootPrepared','static int ActorCurrentRootOrder')
types=(stand/'types.inc').read_bytes()
assert digest(types)=='658c47d420051208c11f323d27533ab8fbc02c669afaf93b112b28ccfe77894e'
types='\n'.join(x for x in types.decode().splitlines() if x.endswith((' C1GANotifyState;',' C1GANameEntry;')))
fixture=(here/'fixture.inc').read_text('utf-8-sig')
core='#define ActorGenericNameSet traced\n#define ActorGenericNamedCancelSubtree oldCancel\n'+cancel
core+='static int reference(C1GARecord*r,unsigned root){unsigned i;\n'+loop+'return 1;}\n'
core+='#undef ActorGenericNamedCancelSubtree\n'+sparse+fast+'#undef ActorGenericNameSet\n'
s=fixture.replace('/*TYPES*/',types).replace('/*HELPERS*/',prepared+names).replace('/*CLEAR*/',core)
files={'probe.c':s}
def headers(text):
    for h in re.findall(r'^\s*#include "(\w+\.h)"',text,re.M):
        if h in files:
            continue
        files[h]=get('qcommon/'+h)
        headers(files[h])
headers(s)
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
    for p in paths:
        assert (p.parent==out and p.name in files) or any(p.is_relative_to(Path(x)) for x in ('C:/Program Files','C:/Program Files (x86)')),p
    assert {out/h for h in files if h.endswith('.h')}<=paths
print('probe',digest(s.encode()))
