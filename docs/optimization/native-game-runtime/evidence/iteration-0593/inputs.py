from pathlib import Path
import sys,json,hashlib,subprocess
def pin(data):
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def read(p):return json.loads(p.read_bytes())
def write(p,b):p.write_bytes((json.dumps(b,indent=2,sort_keys=True)+'\n').encode())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
w=Path(__file__).parent.resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
prior=w.parent/sys.argv[1]
assert w.parent==Path('build/native-game-runtime').resolve() and prior.parent==w.parent
s=prior/'candidate-src'
approved=read(ev/prior.name/'BUILD_INPUTS.json')
assert approved==read(prior/'BUILD_INPUTS.json')
assert pin((ev/prior.name/'BUILD_INPUTS.json').read_bytes().replace(b'\r\n',b'\n'))==read(ev/prior.name/'MANIFEST.json')['files']['BUILD_INPUTS.json']
def scan(folder):return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
original=scan(s)
overlay=read(w/'observer/overlay.json')
assert aggregate(original)==overlay['before']==approved['source']['after']
assert set(overlay['changes'])=={'src/cgame/cg_e0330_route.inc','src/cgame/cg_draw.c','src/cgame/cg_view.c','src/cgame/cg_cod1_voice.inc','src/ui/ui_main.c'}
assert aggregate({**original,**overlay['changes']})==overlay['after']
targets=read(s/'tools/windows-x86.json')
sets=read(s/'tools/windows-headers.json')
for k in ('tools/windows-x86.json','tools/windows-headers.json'):assert pin((s/k).read_bytes())==approved['inputs'][k]
source={'changed':{k.lower():v for k,v in overlay['changes'].items()}}
used=set()
r=dict(candidate=overlay['before']['sha256'],overlay=overlay,targets={},game_iteration=prior.name,
    experiment=sys.argv[2],trial=sys.argv[3],parent=sys.argv[4],artifacts={})
assert r['parent']==subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
for name in ['cgame','ui']:
    dest=w/'observer'
    obj=dest/'obj'/name
    root=dest/'obj/inputs'
    seen={}
    groups={}
    for i,group in enumerate(targets[name]['compile']):
        for a in group['sources']:
            assert a.lower() not in groups
            groups[a.lower()]=(i,group.get('headers'))
    for p in (obj/'dependencies').glob('*.json'):
        data=json.loads(p.read_bytes())['Data']
        key=Path(data['Source']).relative_to(root).as_posix().lower()
        i,h=groups.pop(key)
        headers={k.lower():v for k,v in sets.get(h,{}).items()}
        for entry in [data['Source'],*data['Includes']]:
            path=Path(entry)
            if not path.is_relative_to(root):continue
            local=path.relative_to(root).as_posix().lower()
            actual=headers.get(local,local)
            if local=='src/game/q_shared.h':assert (s/actual).read_bytes()==(s/local).read_bytes()
            if actual not in seen:
                digest=source['changed'].get(actual) or pin((s/actual).read_bytes())
                if all(local not in {x.lower() for x in hset.keys()} for hset in sets.values()):
                    assert pin(path.read_bytes())==digest,(actual,digest)
                seen[actual]=digest
            if actual in source['changed']:
                assert seen[actual]==source['changed'][actual]
                used.add(actual)
    assert not groups,groups
    if name in ('game','cgame'):assert 'src/game/bg_cod1_prone_pitch.h' in seen and 'src/game/bg_public.h' in seen
    if name=='wolf':assert 'src/client/cl_cod1_stance.h' in seen
    log=b'\n'.join(p.read_bytes() for p in sorted(obj.glob('*.log')))
    assert b'C4013' not in log and b'C4098' not in log and b'error C' not in log
    r['targets'][name]={'tu':len(list((obj/'dependencies').glob('*.json'))),'local_inputs':len(seen),
                        'revision_aware_inputs':aggregate(seen),'warnings':log.count(b'warning C')}
    write(w/(name+'-inputs.json'),seen)
    print(name,r['targets'][name]['tu'],len(seen),r['targets'][name]['warnings'])
assert set(source['changed'])==used,set(source['changed'])-used

for name in ('WolfSP.exe','qagamex86.dll','cgamex86.dll','uix86.dll'):
    if name=='qagamex86.dll':folder=prior/'game-fields/bin'
    elif name=='WolfSP.exe':folder=w.parent/'iteration-0589/game-fields/bin'
    else:folder=w/'observer/bin'
    item=pin((folder/name).read_bytes())
    if name in ('WolfSP.exe','qagamex86.dll'):assert item==approved['artifacts'][name]
    r['artifacts'][name]=item
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'#define COD1_STATE_PROTOCOL 61 ' in (s/'src/game/q_shared.h').read_bytes()
write(w/'PAIR.json',r)
