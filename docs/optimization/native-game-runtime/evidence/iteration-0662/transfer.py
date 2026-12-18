from pathlib import Path
import os,json,sys,hashlib,runpy,subprocess,re
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0662'
base=w.parent/'iteration-0657'
pristine=base/'candidate-src'
stage=w/'candidate-src'
work=Path(__file__).parent.resolve()
active='5ce825f4a3a0d8ca2055551ee51560e830866e92'
tools='e2aeb4adb7c33cf432dc95191586918807836693'
parent='f8d9b19797d97bb1bfe781534aa82006f28d86dc'
def read(p):return json.loads(p.read_bytes())
def git(*a):return subprocess.check_output(['git',*a])
def rev(value):return git('rev-parse',value).decode().strip()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def old(n,f):
    p=ev/f'iteration-{n:04d}'
    b=lf((p/f).read_bytes())
    assert pin(b)==read(p/'MANIFEST.json')['files'][f],f
    return b
def previous(n,f):return json.loads(old(n,f))
def put(p,b):
    if __name__!='verify' and not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
def write(p,m):put(p,(json.dumps(m,sort_keys=True,indent=2)+'\n').encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():seal(p)for p in (folder/'src').rglob('*') if p.is_file()}
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
def confirmed():
    meta=previous(657,'source.json')
    assert read(base/'source.json')==meta and meta['after']['sha256']=='d2d0c8b59b33f7e9411f63bffa87b0c249a6ef9cbf80b46ec490dd4b57b74741'
    pair=previous(657,'BUILD_INPUTS.json')
    assert pair==read(base/'PAIR.json')==read(base/'BUILD_INPUTS.json')
    assert pair['candidate']==meta['after']['sha256'] and pair['experiment']=='E0659'
    assert pair['game']==previous(657,'GAME.json')==read(base/'GAME.json')
    assert pair['abi']==[86,61] and pair['protocol']==61
    return meta,pair
check_base()
meta,pair=confirmed()
assert seal(w/'helpers661.json')['sha256']=='f5d297d32dda96532abbc6efff1eade1e1c851e7d784debbfe86eaf4c4f0e67d'
assert read(w/'helpers661.json')['sha661']==parent
motion,xanim=map(Path,sys.argv[1:])
commits={'motion':'d8e5dc564a1dae8ad12e57c86d6fcc5ffbe48fdd','xanim':'3d3e50379bc8cab066cf54acc7957f6f2bf79098'}
sources={'motion':motion,'xanim':xanim}
for role,sha in commits.items():git('-C',str(sources[role]),'merge-base','--is-ancestor',sha,'HEAD')
items=["motion-m25/owner.inc","motion-m30/motion.inc","motion-m38/contact.inc","motion-m58/native.inc","motion-m58/stage.py","motion-m58/timer.inc","motion-m58/wrapper.inc","motion-m59/decl.inc","motion-m59/g.inc","motion-m59/host.inc","motion-m59/stage.py","motion-m59/visit.inc","motion-m60/birth.inc","motion-m60/probe.inc","motion-m60/stage.py","motion-m61/consume.inc","motion-m61/frame.inc","motion-m61/gate.inc","motion-m61/stage.py","motion-m62/receipt.json","motion-m62/stage.py","motion-m62/x52.json","motion-m63/close.inc","motion-m63/handoff.inc","motion-m63/receipt.json","motion-m63/stage.py","motion-m64/inspect.inc","motion-m64/receipt.json","motion-m64/stage.py","motion-m65/begin.inc","motion-m65/publish.inc","motion-m65/receipt.json","motion-m65/stage.py","motion-m66/observe.inc","motion-m66/receipt.json","motion-m66/stage.py","motion-m67/observe.inc","motion-m67/stage.py","motion-m67/check.py","motion-m67/receipt.json","motion-m67/README.md","motion-m70/geometry.py","motion-m70/tests.py","motion-m70/README.md","motion-m72/contacts.py","motion-m72/tests.py","motion-m72/README.md","motion-m76/visit.py","motion-m76/tests.py","motion-m76/README.md","motion-m77/touch.py","motion-m77/tests.py","motion-m77/README.md","motion-m81/verify.py","motion-m81/tests.py","motion-m81/README.md","x51/overlay.py","x51/receipt.json","x51/request.inc","x51/session.inc","x51/vm.inc","x51/witness.inc","x52/host.inc","x52/overlay.py","x52/receipt.json","x52/session.inc"]
sealed={}
for k in items:
    role='xanim' if k.startswith('x') else 'motion'
    folder=sources[role]
    p='docs/coordination/work/'+k
    data=git('-C',str(folder),'show',commits[role]+':'+p)
    assert data==lf((folder/p).read_bytes()) and b'\x00' not in data,k
    put(w/k,data)
    sealed[k]=pin(data)
assert len(sealed)==66
pins=read(w/'motion-m67/receipt.json')
assert {k:len(v)for k,v in pins.items()}=={'game':36,'xwork':10,'motion':38,'overlay':12}
for logical in ('motion','xwork'):
    for path,sha in pins[logical].items():assert sealed[path]['sha256']==sha,path
game=pristine/'src/game'
for k,h in pins['game'].items():assert seal(game/k)['sha256']==h,k
preflight=runpy.run_path(str(w/'motion-m81/verify.py'))['preflight'](game,w)
assert preflight['counts']=={k:len(v)for k,v in pins.items()}
before=scan(pristine)
assert meta['after']==aggregate(before) and len(before)==1999
former=read(ev/'iteration-0657/MANIFEST.json')
assert rev(former['source_head']+':src')==former['active_src']
latest=previous(661,'BUILD_INPUTS.json')
assert latest['src_tree']==active and latest['tools_tree']==tools and latest['abi'].find('GAME_ABI=77 CGAME_ABI=59')>=0
changes=git('diff','--name-only',former['source_head'],parent,'--','src').decode().splitlines()
assert set(changes)=={k for n in (659,660,661)for k in previous(n,'BUILD_INPUTS.json')['files']if k.startswith('src/')}
write(w/'TRANSFER.json',dict(question=pin(lf((w/'QUESTION.txt').read_bytes())),parent=parent,production_src_tree=active,
     production_tools_tree=tools,previous_active=former['active_src'],ordinary_changes=changes,commits=commits,
     previous_candidate=meta['after'],previous_game=pair['artifacts']['qagamex86.dll'],worker_inputs=sealed,
     preflight=preflight,worker_input_counts={k:len(pins[k])for k in ('game','motion','xwork')},game_overlay=pins['overlay']))
print('E0664 preflight',preflight,'Git verified',len(items),'ordinary changes excluded',len(changes))
