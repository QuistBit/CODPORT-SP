from pathlib import Path
import sys,json,hashlib,subprocess,runpy
w=Path('build/native-game-runtime/iteration-0645').resolve()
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
approved=old(644,'BUILD_INPUTS.json')
pair=old(605,'PAIR.json')
entry=old(605,'ENTRY.json')
assert entry['failed'] is None and entry['source_set']['sha256']==pair['candidate']
assert pair==read(base/'PAIR.json')
assert pair['artifacts']['WolfSP.exe']==old(605,'ENGINE.json')['pcm']
assert approved['observed']['event']['preserved']==10 and approved['observed']['previous']['refused_select']==12
assert approved['observed']['event']['reuse']==4 and not approved['observed']['live_attempt']
assert approved['components']['plain']['output']==approved['components']['asan']['output']
normal=old(624,'BUILD_INPUTS.json')
assert old(641,'BUILD_INPUTS.json')['source']['after']==approved['source']['before']
assert normal['abi']==approved['abi']==[86,61] and normal['protocol']==approved['protocol']==61
assert approved['artifacts']['WolfSP.exe']==normal['artifacts']['WolfSP.exe']
assert approved['source']['after']['sha256']=='c91f137eface433d15b11f07f649fb1c0f4a5b6edaf557d1d1070b554ad04e56'
for k in ('LIVE_QUESTION.txt','QUESTION.txt','live.py','inputs.py','prepare.py','observe.py','top.inc','gate.inc','call.inc','end.inc','request.inc','session.inc','PEERS.json','timeline.py','game.py','game.cmd','GAME.json','source.json','ABI_GAME.txt','ABI_PAIR.txt'):
    assert (where/k).read_text('utf-8-sig').strip()==(w/k).read_text('utf-8-sig').strip(),k
runpy.run_path(str(where/'observe.py'),run_name='verify')
# Read the verified local copy alongside the byte-checked generated edits.json.
runpy.run_path(str(w/'prepare.py'),run_name='verify')
game=runpy.run_path(str(where/'game.py'),run_name='verify')
record=game['record']
pcm=w.parent/'iteration-0626'
engine=runpy.run_path(str(ev/'iteration-0626/pcm.py'),run_name='verify')['record']
assert engine==old(626,'PCM.json')==old(626,'BUILD_INPUTS.json')['engine']
assert read(pcm/'wolf-inputs.json')==read(w/'wolf-inputs.json')
assert len(read(w/'wolf-inputs.json'))==304
assert engine['linked_old_objects']==61 and engine['warnings']==0
previous=old(641,'BUILD_INPUTS.json')
assert previous['source']['after']==approved['source']['before']
assert record['source']['before']==approved['source']['after']
assert len(record['source']['changes'])==10 and len(record['compiled'])==4 and record['linked_old_objects']==56
first=old(640,'ENTRY.json')
assert previous['experiment']=='E0643' and first['failed']['tick']==24700 and first['failed']['slot']==178 and first['failed']['node']==996
assert record['abi']==[86,61] and record['protocol']==61
before=approved['source']['after']
s=dict(before=before,after=before,changes={},revision_headers=approved['source']['revision_headers'])
r=dict(experiment='E0647',parent='89acb51afe3ef8d0a8ce750ac23c268e822e5bdf',source=s,observed_source=record['source'],game=record,engine=engine,abi=record['abi'],protocol=61,
    reuse=pin((base/'PAIR.json').read_bytes()),previous=pair['candidate'],game_iteration=w.name,observer_iteration=base.name,
    trial='e0647-goal-route',artifacts={},candidate=record['source']['after']['sha256'])
if __name__!='verify':
    assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==r['parent']
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='optimization/native-game-runtime'
    assert not subprocess.check_output(['git','status','--porcelain'])
for k,digest in pair['artifacts'].items():
    if k=='qagamex86.dll':
        p=w/'game-fields/bin'/k
        assert seal(p)==record['artifacts'][k]!=approved['artifacts'][k]
    elif k=='WolfSP.exe':
        p=pcm/'pcm/bin'/k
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
