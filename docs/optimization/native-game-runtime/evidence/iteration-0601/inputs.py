from pathlib import Path
import sys,json,hashlib,subprocess,runpy
def pin(data):
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def read(p):return json.loads(p.read_bytes())
def write(p,b):p.write_bytes((json.dumps(b,indent=2,sort_keys=True)+'\n').encode())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
source=Path(__file__).parent.resolve()
w=Path('build/native-game-runtime/iteration-0601').resolve()
s=w/'candidate-src'
ev=Path('docs/optimization/native-game-runtime/evidence')
origin=w.parent/'iteration-0593'
def old(n,k):
    folder=ev/f'iteration-{n:04d}'
    data=(folder/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(data)==read(folder/'MANIFEST.json')['files'][k]
    return data
for k in ('LIVE_QUESTION.txt','live.py','inputs.py','ABI_OBSERVER.txt'):
    assert (source/k).read_text('utf-8-sig').strip()==(w/k).read_text('utf-8-sig').strip()
prior=w
audio=runpy.run_path(str(ev/'iteration-0596/pcm.py'),run_name='verify')
assert json.loads(old(596,'PCM.json'))==audio['record']
assert json.loads(old(596,'DMA.json'))==read(w.parent/'iteration-0596/DMA.json')
last=json.loads(old(600,'PAIR.json'))
entry=json.loads(old(600,'ENTRY.json'))
approved=read(w/'BUILD_INPUTS.json')
assert entry['runtime_inputs']==last['artifacts'] and entry['failed']['script_line']==24
assert approved['source']['before']==entry['source_set']
assert approved['experiment']=='E0603' and approved['observed']['bsp_guards']==26 and approved['observed']['loader_guards']==14 and approved['observed']['mixed_refusals']==8
assert approved['parent']=='fa695eb8719a5b1f0195011987ca757e6a2bedc1'
assert last['artifacts']['qagamex86.dll']!=approved['artifacts']['qagamex86.dll']
assert approved['artifacts']['WolfSP.exe']==audio['record']['base_engine']
pair=json.loads(old(593,'PAIR.json'))
assert pair['targets']==last['targets']
original={p.relative_to(s).as_posix():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
assert aggregate(original)==approved['source']['after']
assert len(approved['source']['changes'])==4
assert not set(approved['source']['changes'])&set(audio['record']['changed'])
assert read(origin/'observer/overlay.json')==pair['overlay']
overlay=dict(before=aggregate(original),changes=pair['overlay']['changes'])
assert set(overlay['changes'])=={'src/cgame/cg_e0330_route.inc','src/cgame/cg_draw.c','src/cgame/cg_view.c','src/cgame/cg_cod1_voice.inc','src/ui/ui_main.c'}
overlay['after']=aggregate({**original,**overlay['changes']})
r=dict(candidate=overlay['before']['sha256'],overlay=overlay,targets=pair['targets'],game_iteration=prior.name,
    observer_iteration=origin.name,experiment='E0603',trial='e0603-placed-entry',parent=approved['parent'],artifacts={})
assert r['experiment']==approved['experiment']=='E0603' and r['trial'].startswith(r['experiment'].lower()+'-')
assert r['candidate']=='352714ae386ec62cdcb7db4c9dc86c671a48b61f92448c6d5a5ff131c2365275'
assert r['parent']==subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
for name in ['cgame','ui']:
    deps=read(origin/(name+'-inputs.json'))
    assert aggregate(deps)==pair['targets'][name]['revision_aware_inputs']
    assert not set(deps)&set(approved['source']['changes'])
    for k,v in deps.items():
        path=origin/'observer/obj/inputs'/k if k in overlay['changes'] else s/k
        assert pin(path.read_bytes())==v,k
    for k,v in overlay['changes'].items():
        if k.startswith('src/'+name+'/'):assert k in deps and deps[k]==v
    print(name,len(deps),'verified original observer input set')
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    assert pin((s/k).read_bytes())==approved['inputs'][k]
for name in ('WolfSP.exe','qagamex86.dll','cgamex86.dll','uix86.dll'):
    if name=='qagamex86.dll':folder=prior/'game-fields/bin'
    elif name=='WolfSP.exe':folder=w.parent/'iteration-0596/pcm/bin'
    else:folder=origin/'observer/bin'
    item=pin((folder/name).read_bytes())
    if name=='qagamex86.dll':assert item==approved['artifacts'][name]
    else:assert item==last['artifacts'][name]
    r['artifacts'][name]=item
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_OBSERVER.txt').read_bytes()
assert b'#define COD1_STATE_PROTOCOL 61 ' in (s/'src/game/q_shared.h').read_bytes()
assert r['overlay']['changes']==last['overlay']['changes']
r['diagnostic_engine']=last['diagnostic_engine']
r['previous']=entry['source_set']
if source==w and not (w/'PAIR.json').exists():write(w/'PAIR.json',r)
assert read(w/'PAIR.json')==r
print(r['experiment'],r['candidate'],r['trial'])
