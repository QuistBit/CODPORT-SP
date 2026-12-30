from pathlib import Path
import sys,json,hashlib,subprocess,runpy
w=Path('build/native-game-runtime/iteration-0647').resolve()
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
approved=old(646,'BUILD_INPUTS.json')
pair=old(605,'PAIR.json')
entry=old(605,'ENTRY.json')
assert entry['failed'] is None and entry['source_set']['sha256']==pair['candidate']
assert pair==read(base/'PAIR.json')
assert pair['artifacts']['WolfSP.exe']==old(605,'ENGINE.json')['pcm']
assert approved['observed']['event']['assignments']==86 and approved['observed']['event']['closed']==12
assert approved['components']['plain']['output']==approved['components']['asan']['output']
normal=old(624,'BUILD_INPUTS.json')
assert old(644,'BUILD_INPUTS.json')['source']['after']==approved['source']['before']
assert normal['abi']==approved['abi']==[86,61] and normal['protocol']==approved['protocol']==61
assert approved['artifacts']['WolfSP.exe']==normal['artifacts']['WolfSP.exe']
assert approved['source']['after']['sha256']=='8f4d74345d150d9dab6ddaba8f33b4f170a17bc2d04a9798a6b98ccd8d2ddbf9'
for k in ('LIVE_QUESTION.txt','QUESTION.txt','live.py','inputs.py','prepare.py','observe.py','early.inc','node.inc','A10.json','PEERS.json','timeline.py','game.py','game.cmd','GAME.json','GAME_A06.json','enable.py','enable.cmd','ABI_A06_GAME.txt','ABI_A06_PAIR.txt','source.json','ABI_GAME.txt','ABI_PAIR.txt'):
    assert (where/k).read_text('utf-8-sig').strip()==(w/k).read_text('utf-8-sig').strip(),k
runpy.run_path(str(where/'observe.py'),run_name='verify')
# Read the verified local copy alongside the byte-checked generated edits.json.
runpy.run_path(str(w/'prepare.py'),run_name='verify')
verified=runpy.run_path(str(where/'enable.py'),run_name='verify')
game=verified['g']
record=verified['record']
pcm=w.parent/'iteration-0626'
engine=runpy.run_path(str(ev/'iteration-0626/pcm.py'),run_name='verify')['record']
assert engine==old(626,'PCM.json')==old(626,'BUILD_INPUTS.json')['engine']
assert read(pcm/'wolf-inputs.json')==read(w/'wolf-inputs.json')
assert len(read(w/'wolf-inputs.json'))==304
assert engine['linked_old_objects']==61 and engine['warnings']==0
previous=old(641,'BUILD_INPUTS.json')
assert previous['source']['after']==old(644,'BUILD_INPUTS.json')['source']['before']
assert record['source']['before']==approved['source']['after']
assert len(record['source']['changes'])==14 and len(record['compiled'])==5 and record['linked_old_objects']==55
first=old(640,'ENTRY.json')
assert previous['experiment']=='E0643' and first['failed']['tick']==24700 and first['failed']['slot']==178 and first['failed']['node']==996
assert record['abi']==[86,61] and record['protocol']==61
before=approved['source']['after']
s=dict(before=before,after=before,changes={},revision_headers=approved['source']['revision_headers'])
r=dict(experiment='E0649',parent='f54bbabebf87b68acfb42e7433635d2ebe9e181e',source=s,observed_source=record['source'],game=record,engine=engine,abi=record['abi'],protocol=61,
    reuse=pin((base/'PAIR.json').read_bytes()),previous=pair['candidate'],game_iteration=w.name,observer_iteration=w.name,
    trial='e0649-placed-loop',artifacts={},candidate=record['source']['after']['sha256'])
if __name__!='verify':
    assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==r['parent']
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='optimization/native-game-runtime'
    assert not subprocess.check_output(['git','status','--porcelain'])
a10=read(where/'A10.json')
proof=read(where/'audio-a10/RESULT.json')
assert a10['engine']==engine and proof['input_digest']==a10['input_digest']
assert proof['abi']==[86,61] and proof['protocol']==61 and not any(proof['return_codes'].values())
assert a10['unchanged']=={k:v for k,v in proof['files'].items()if k!='qagamex86.dll'}
assert a10['outputs']==read(where/'audio-a09/PLAN.json')['outputs']
assert all(a10['outputs'][k]==h for k,h in engine['changed'].items())
assert a10['input_digest']['sha256']=='31241a5fc23e9b06a1f53312e7ae4beabcdcfa2300915dc6679377f5a3909d32'
assert a10['inputs']==1055 and a10['bindings']==494
for k,h in a10['outputs'].items():
    if k.startswith('src/game/'):assert h==record['source']['changes'][k]
r['audio']=a10
for k,digest in pair['artifacts'].items():
    if k=='qagamex86.dll':
        p=w/'game-a06/bin'/k
        assert seal(p)==record['artifacts'][k]!=approved['artifacts'][k]
        assert a10['peer_game']!=seal(p) and seal(p)['sha256']=='a0228377190c764173dfffc9dbfff3fb6c74167f543a5b72068d33ded428e2de'
        for token in (b'[E0649 birth]',b'[E0649 peer]',b'[E0649 assign]',b'[M07 I]',b'[M13]',b'[M15 area]',b'[X11]',b'[X12]',b'[A06 G] %s n=%llu j=%u total=%u lost=%u'):
            assert token in p.read_bytes(),token
    else:
        p=w/'audio/bin'/k
        assert seal(p)==a10['unchanged'][k]!=digest
    r['artifacts'][k]=seal(p)
assert set(r['artifacts'])==set(proof['files'])
abi=w.parent/'iteration-0624/pair.exe'
assert seal(abi)==game['replay']['tests']['PAIR']['driver']
check=w/'ABI_OBSERVER.txt'
if __name__!='verify' and where==w and not check.exists():
    a=subprocess.run([abi,w/'game-a06/bin/qagamex86.dll',w/'audio/bin/cgamex86.dll'],capture_output=True,timeout=60,check=True)
    assert not a.stderr
    check.write_bytes(a.stdout)
assert check.read_bytes().strip()==(w/'ABI_PAIR.txt').read_bytes().strip()
assert check.read_bytes().strip()==(where/'ABI_OBSERVER.txt').read_bytes().strip()
assert b'GAME=86 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in check.read_bytes()
r['observer_abi']=seal(check)
write(w/'PAIR.json',r)
write(w/'BUILD_INPUTS.json',r)
runpy.run_path(str(w/'live.py'),run_name='review')
print(r['experiment'],r['candidate'],r['trial'],r['artifacts']['qagamex86.dll']['sha256'])
