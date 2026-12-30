from pathlib import Path
import sys,json,hashlib,subprocess
def pin(data):
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def read(p):return json.loads(p.read_bytes())
def write(p,b):p.write_bytes((json.dumps(b,indent=2,sort_keys=True)+'\n').encode())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
folder=Path(__file__).parent.resolve()
w=Path('build/native-game-runtime/iteration-0605').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
prior=w
s=w/'candidate-src'
approved=read(w/'BUILD_INPUTS.json')
assert approved['experiment']=='E0607' and approved['observed']['file_admissions_after']==7
def old(n,k):
    folder=ev/f'iteration-{n:04d}'
    data=(folder/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(data)==read(folder/'MANIFEST.json')['files'][k]
    return json.loads(data)
entry=old(604,'ENTRY.json')
assert entry['failed'] is None and len(entry['pathfinder']['ambience_refused'])==1
assert old(604,'BUILD_INPUTS.json')['source']['after']==entry['source_set']==approved['source']['before']
engine=read(w/'ENGINE.json')
assert engine['pcm']['sha256']=='f09bce9b435fe9fbe7a20aa27ea4ea4fff7a3542fef0663ed7c935827bf02a1d'
assert engine['legacy_ring']==old(604,'PCM.json')['rebuilt']
assert len(approved['source']['changes'])==2
for k in ('LIVE_QUESTION.txt','live.py','inputs.py','ABI_OBSERVER.txt','observer.py','observe.cmd'):
    assert (folder/k).read_text('utf-8-sig').strip()==(w/k).read_text('utf-8-sig').strip()
def scan(folder):return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
original=scan(s)
overlay=read(w/'observer/overlay.json')
assert aggregate(original)==overlay['before']==approved['source']['after']
assert set(overlay['changes'])=={'src/cgame/cg_e0330_route.inc','src/cgame/cg_draw.c','src/cgame/cg_view.c','src/cgame/cg_cod1_voice.inc','src/ui/ui_main.c','src/cgame/cg_cod1_loop_sound.inc','src/cgame/cg_cod1_ambient.inc'}
assert aggregate({**original,**overlay['changes']})==overlay['after']
targets=read(s/'tools/windows-x86.json')
sets=read(s/'tools/windows-headers.json')
for k in ('tools/windows-x86.json','tools/windows-headers.json'):assert pin((s/k).read_bytes())==approved['inputs'][k]
source={'changed':{k.lower():v for k,v in overlay['changes'].items()}}
used=set()
r=dict(candidate=overlay['before']['sha256'],overlay=overlay,targets={},game_iteration=prior.name,
    experiment='E0607',trial='e0607-ambient-loop',parent=approved['parent'],artifacts={},observer_iteration=w.name,previous=entry['source_set'],diagnostic_engine=True,diagnostic_record=pin((w/'ENGINE.json').read_bytes()))
assert r['parent']=='41c79ea146271f636cc721438353ee5218b1eb59'
if __name__!='verify':assert r['parent']==subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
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
    if folder==w and not (w/(name+'-observer.json')).exists():write(w/(name+'-observer.json'),seen)
    assert read(w/(name+'-observer.json'))==seen
    print(name,r['targets'][name]['tu'],len(seen),r['targets'][name]['warnings'])
assert set(source['changed'])==used,set(source['changed'])-used

for name in ('WolfSP.exe','qagamex86.dll','cgamex86.dll','uix86.dll'):
    if name=='qagamex86.dll':folder=prior/'game-fields/bin'
    elif name=='WolfSP.exe':folder=w/'pcm/bin'
    else:folder=w/'observer/bin'
    item=pin((folder/name).read_bytes())
    if name=='qagamex86.dll':assert item==approved['artifacts'][name]
    if name=='WolfSP.exe':assert item==engine['pcm']!=approved['artifacts'][name]
    r['artifacts'][name]=item
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_OBSERVER.txt').read_bytes()
assert b'#define COD1_STATE_PROTOCOL 61 ' in (s/'src/game/q_shared.h').read_bytes()
if Path(__file__).parent.resolve()==w and not (w/'PAIR.json').exists():write(w/'PAIR.json',r)
assert read(w/'PAIR.json')==r
print(r['experiment'],r['candidate'],r['trial'])
