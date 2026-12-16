from pathlib import Path
import sys,json,hashlib,subprocess,runpy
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
origin=w.parent/'iteration-0593'
def old(name):
    p=ev/origin.name/name
    data=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(data)==read(p.parent/'MANIFEST.json')['files'][name]
    return data
pair=json.loads(old('PAIR.json'))
assert pair==read(origin/'PAIR.json') and pair['experiment']=='E0595'
legacy=ev/'iteration-0595'
last=read(legacy/'PAIR.json')
assert pin((legacy/'PAIR.json').read_bytes().replace(b'\r\n',b'\n'))==read(legacy/'MANIFEST.json')['files']['PAIR.json']
assert last==read(w.parent/legacy.name/'PAIR.json')
audio=runpy.run_path(str(w/'dma.py'),run_name='verify')
assert read(w/'PCM.json')['engine']==audio['record']['engine']
assert read(w/'DMA.json')==audio['test']
before=runpy.run_path(str(origin/'controls.py'),run_name='verify')['compose'](sys.argv[3])
current=runpy.run_path(str(w/'controls.py'),run_name='verify')['compose'](sys.argv[3])
assert {k for k in before if before[k]!=current[k]}=={'range_driver.py'}
assert b'[R227] sound completion failed:' in current['range_driver.py']
assert approved['experiment']=='E0596' and approved['source']['before']==pair['overlay']['before']
assert aggregate(original)==approved['source']['after']
assert len(approved['source']['changes'])==9
assert approved['observed']['calls']==44 and approved['observed']['course']==20
assert read(origin/'observer/overlay.json')==pair['overlay']
overlay=dict(before=aggregate(original),changes=pair['overlay']['changes'])
assert set(overlay['changes'])=={'src/cgame/cg_e0330_route.inc','src/cgame/cg_draw.c','src/cgame/cg_view.c','src/cgame/cg_cod1_voice.inc','src/ui/ui_main.c'}
overlay['after']=aggregate({**original,**overlay['changes']})
r=dict(candidate=overlay['before']['sha256'],overlay=overlay,targets=pair['targets'],game_iteration=prior.name,
    observer_iteration=origin.name,experiment=sys.argv[2],trial=sys.argv[3],parent=sys.argv[4],artifacts={})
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
    elif name=='WolfSP.exe':folder=w/'pcm/bin'
    else:folder=origin/'observer/bin'
    item=pin((folder/name).read_bytes())
    if name=='WolfSP.exe':
        assert item==audio['record']['engine'] and item!=last['artifacts'][name]
        assert last['artifacts'][name]==audio['record']['base_engine']
    else:assert item==last['artifacts'][name]
    if name=='qagamex86.dll':assert item==approved['artifacts'][name]
    r['artifacts'][name]=item
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'#define COD1_STATE_PROTOCOL 61 ' in (s/'src/game/q_shared.h').read_bytes()
assert r['overlay']==last['overlay'] and r['candidate']==last['candidate']
r['diagnostic_engine']=dict(base='E0591',pcm=pin((w/'PCM.json').read_bytes()),dma=pin((w/'DMA.json').read_bytes()))
write(w/'PAIR.json',r)
