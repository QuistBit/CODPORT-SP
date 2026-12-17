from pathlib import Path
import sys,json,hashlib,subprocess,runpy
w=Path('build/native-game-runtime/iteration-0626').resolve()
base=w.parent/'iteration-0605'
where=Path(__file__).parent.resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def old(n,k):
    folder=ev/f'iteration-{n:04d}'
    b=(folder/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(b)==read(folder/'MANIFEST.json')['files'][k]
    return json.loads(b)
def write(p,m):
    buf=(json.dumps(m,indent=2,sort_keys=True)+'\n').encode()
    if __name__!='verify' and where==w and not p.exists():p.write_bytes(buf)
    assert p.read_bytes()==buf,p
approved=old(625,'BUILD_INPUTS.json')
pair=old(605,'PAIR.json')
entry=old(605,'ENTRY.json')
assert entry['failed'] is None and entry['source_set']['sha256']==pair['candidate']
assert pair==read(base/'PAIR.json')
assert pair['artifacts']['WolfSP.exe']==old(605,'ENGINE.json')['pcm']
assert approved['observed']['selected']==dict(cases=400,accepted=384,with_graph_required=16,unchanged=188,changed=172,cleared=24,
          scored=486,differences=470,curves=406,delay=34,events=246,recipients_updated=738,negative=10)
assert approved['observed']['cycles']==dict(cases=8,frames=116,views=112,held=88,expired=4,early=4,cleared=8,acquired_again=8)
normal=old(624,'BUILD_INPUTS.json')
assert normal['source']['after']==approved['source']['before']
assert normal['abi']==approved['abi']==[86,61] and normal['protocol']==approved['protocol']==61
assert approved['artifacts']['WolfSP.exe']==normal['artifacts']['WolfSP.exe']
assert approved['source']['after']['sha256']=='124540113c21ae461d6e0d18bd5b714fbf158939142a54dbe79ee05d39d94636'
for k in ('LIVE_QUESTION.txt','QUESTION.txt','live.py','inputs.py','prepare.py','observe.py','game.py','game.cmd','GAME.json','pcm.py','pcm.cmd','PCM.json','source.json','ABI_GAME.txt','ABI_PAIR.txt'):
    assert (where/k).read_text('utf-8-sig').strip()==(w/k).read_text('utf-8-sig').strip(),k
runpy.run_path(str(where/'observe.py'),run_name='verify')
# Read the verified local copy alongside the byte-checked generated edits.json.
runpy.run_path(str(w/'prepare.py'),run_name='verify')
game=runpy.run_path(str(where/'game.py'),run_name='verify')
record=game['record']
engine=runpy.run_path(str(where/'pcm.py'),run_name='verify')['record']
assert engine['linked_old_objects']==61 and engine['warnings']==0
assert record['source']['before']==approved['source']['after']
assert len(record['source']['changes'])==22
assert record['abi']==[86,61] and record['protocol']==61
before=approved['source']['after']
s=dict(before=before,after=before,changes={},revision_headers=approved['source']['revision_headers'])
r=dict(experiment='E0628',parent='faa1e2d5724e2b519854e51b2dbcf5427cc29e72',source=s,observed_source=record['source'],game=record,engine=engine,abi=record['abi'],protocol=61,
    reuse=pin((base/'PAIR.json').read_bytes()),previous=pair['candidate'],game_iteration=w.name,observer_iteration=base.name,
    trial='e0628-actor-target',artifacts={},candidate=record['source']['after']['sha256'])
if __name__!='verify':
    assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==r['parent']
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='optimization/native-game-runtime'
    assert not subprocess.check_output(['git','status','--porcelain'])
for k,digest in pair['artifacts'].items():
    if k=='qagamex86.dll':
        p=w/'game-fields/bin'/k
        assert seal(p)==record['artifacts'][k]!=approved['artifacts'][k]
    elif k=='WolfSP.exe':
        p=w/'pcm/bin'/k
        assert seal(p)==engine['engine']!=digest
        assert approved['artifacts'][k]==record['artifacts'][k]==engine['base_engine']
    else:
        p=base/'observer/bin'/k
        assert seal(p)==digest
        assert approved['artifacts'][k]==record['artifacts'][k]
    r['artifacts'][k]=seal(p)
abi=w.parent/'iteration-0624/pair.exe'
assert seal(abi)==game['replay']['tests']['PAIR']['driver']
check=w/'ABI_OBSERVER.txt'
if __name__!='verify' and where==w and not check.exists():
    a=subprocess.run([abi,w/'game-fields/bin/qagamex86.dll',base/'observer/bin/cgamex86.dll'],capture_output=True,timeout=60,check=True)
    assert not a.stderr
    check.write_bytes(a.stdout)
assert check.read_bytes().strip()==(w/'ABI_PAIR.txt').read_bytes().strip()
assert check.read_bytes().strip()==(where/'ABI_OBSERVER.txt').read_bytes().strip()
assert b'GAME=86 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in check.read_bytes()
r['observer_abi']=seal(check)
write(w/'PAIR.json',r)
write(w/'BUILD_INPUTS.json',r)
print(r['experiment'],r['candidate'],r['trial'],r['artifacts']['qagamex86.dll']['sha256'])
