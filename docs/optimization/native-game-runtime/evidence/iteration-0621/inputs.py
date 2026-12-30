from pathlib import Path
import sys,json,hashlib,subprocess,runpy
w=Path('build/native-game-runtime/iteration-0621').resolve()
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
approved=old(620,'BUILD_INPUTS.json')
pair=old(605,'PAIR.json')
entry=old(605,'ENTRY.json')
assert entry['failed'] is None and entry['source_set']['sha256']==pair['candidate']
assert pair==read(base/'PAIR.json')
assert pair['artifacts']['WolfSP.exe']==old(605,'ENGINE.json')['pcm']
assert approved['observed']['vision']['head_visits']==20 and approved['observed']['vision']['refused']==28
assert approved['observed']['wake']['late_after']==0 and approved['observed']['wake']['retired']==3
assert approved['observed']['attachments']['completed']==28 and approved['observed']['attachments']['negative']==16
assert approved['observed']['coverage']['controller_refusals']==8 and approved['observed']['resume4_held']==24
assert approved['source']['after']['sha256']=='1bbd7b29080910db7fdeacf7bff31d0ccbc2c881278ac72f6d0b86aac555a14f'
for k in ('LIVE_QUESTION.txt','QUESTION.txt','live.py','inputs.py','prepare.py','observe.py','game.py','game.cmd','GAME.json','source.json','ABI_GAME.txt','ABI_PAIR.txt'):
    assert (where/k).read_text('utf-8-sig').strip()==(w/k).read_text('utf-8-sig').strip(),k
runpy.run_path(str(where/'observe.py'),run_name='verify')
# Read the verified local copy alongside the byte-checked generated edits.json.
runpy.run_path(str(w/'prepare.py'),run_name='verify')
game=runpy.run_path(str(where/'game.py'),run_name='verify')
record=game['record']
assert record['source']['before']==approved['source']['after']
assert len(record['source']['changes'])==19
assert record['abi']==[85,61] and record['protocol']==61
before=approved['source']['after']
s=dict(before=before,after=before,changes={},revision_headers=approved['source']['revision_headers'])
r=dict(experiment='E0623',parent='4609814b0f49e80919d83df7c25adf98a52d5eee',source=s,observed_source=record['source'],game=record,abi=record['abi'],protocol=61,
    reuse=pin((base/'PAIR.json').read_bytes()),previous=pair['candidate'],game_iteration=w.name,observer_iteration=base.name,
    trial='e0623-map-attachment',artifacts={},candidate=record['source']['after']['sha256'])
if __name__!='verify':
    assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==r['parent']
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='optimization/native-game-runtime'
    assert not subprocess.check_output(['git','status','--porcelain'])
for k,digest in pair['artifacts'].items():
    if k=='qagamex86.dll':
        p=w/'game-fields/bin'/k
        assert seal(p)==record['artifacts'][k]!=approved['artifacts'][k]
    else:
        p=base/('pcm/bin' if k=='WolfSP.exe' else 'observer/bin')/k
        assert seal(p)==digest
        assert approved['artifacts'][k]==record['artifacts'][k]
    r['artifacts'][k]=seal(p)
abi=w.parent/'iteration-0458/pair.exe'
assert seal(abi)==game['approved']['inputs']['pair.exe']
check=w/'ABI_OBSERVER.txt'
if __name__!='verify' and where==w and not check.exists():
    a=subprocess.run([abi,w/'game-fields/bin/qagamex86.dll',base/'observer/bin/cgamex86.dll'],capture_output=True,timeout=60,check=True)
    assert not a.stderr
    check.write_bytes(a.stdout)
assert check.read_bytes().strip()==(base/'ABI_OBSERVER.txt').read_bytes().strip()
assert check.read_bytes().strip()==(where/'ABI_OBSERVER.txt').read_bytes().strip()
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in check.read_bytes()
r['observer_abi']=seal(check)
write(w/'PAIR.json',r)
write(w/'BUILD_INPUTS.json',r)
print(r['experiment'],r['candidate'],r['trial'],r['artifacts']['qagamex86.dll']['sha256'])
