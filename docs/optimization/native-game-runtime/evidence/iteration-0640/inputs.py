from pathlib import Path
import sys,json,hashlib,subprocess,runpy
w=Path('build/native-game-runtime/iteration-0640').resolve()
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
approved=old(638,'BUILD_INPUTS.json')
pair=old(605,'PAIR.json')
entry=old(605,'ENTRY.json')
assert entry['failed'] is None and entry['source_set']['sha256']==pair['candidate']
assert pair==read(base/'PAIR.json')
assert pair['artifacts']['WolfSP.exe']==old(605,'ENGINE.json')['pcm']
assert approved['observed']['normal']==468 and approved['observed']['early_refused']==50
assert approved['observed']['committed']==2 and approved['observed']['reused']==6
assert approved['observed']['vm_sessions_per_binary']==12 and not approved['observed']['live_attempt']
for a,b in [('plain','asan'),('probe','legacy')]:
    assert approved['components'][a]['log']==approved['components'][b]['log']
assert old(637,'ENTRY.json')['failed']==approved['observed']['previous_failure']
assert approved['observed']['previous_failure']['tick']==21450 and approved['observed']['previous_failure']['script_line']==541
normal=old(624,'BUILD_INPUTS.json')
assert old(636,'BUILD_INPUTS.json')['source']['after']==approved['source']['before']
assert normal['abi']==approved['abi']==[86,61] and normal['protocol']==approved['protocol']==61
assert approved['artifacts']['WolfSP.exe']==normal['artifacts']['WolfSP.exe']
assert approved['source']['after']['sha256']=='6fb74944918ae1b01c923f854d99d87d4e5fba7f0acf3b19bbcb7f4f845723a6'
for k in ('LIVE_QUESTION.txt','QUESTION.txt','live.py','inputs.py','prepare.py','observe.py','ordered.py','ordered.cmd','terms.json','ORDER.json','game.py','game.cmd','GAME.json','source.json','ABI_GAME.txt','ABI_PAIR.txt'):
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
previous=old(639,'BUILD_INPUTS.json')
assert previous['source']['after']==approved['source']['after']
assert record['source']['before']==previous['observed_source']['after']
assert len(record['source']['changes'])==3 and len(record['compiled'])==1 and record['linked_old_objects']==59
assert old(639,'ENTRY.json')['failed']['select']==21
runpy.run_path(str(where/'ordered.py'),run_name='verify')
assert record['abi']==[86,61] and record['protocol']==61
before=approved['source']['after']
s=dict(before=before,after=before,changes={},revision_headers=approved['source']['revision_headers'])
r=dict(experiment='E0642',parent='eea9262908d4fd5c3c4153bedf378b44af8c4173',source=s,observed_source=record['source'],game=record,engine=engine,abi=record['abi'],protocol=61,
    reuse=pin((base/'PAIR.json').read_bytes()),previous=pair['candidate'],game_iteration=w.name,observer_iteration=base.name,
    trial='e0642-controller-grant',artifacts={},candidate=record['source']['after']['sha256'])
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
