from pathlib import Path
import sys,json,hashlib,subprocess,runpy
w=Path('build/native-game-runtime/iteration-0651').resolve()
base=w.parent/'iteration-0647'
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
approved=old(647,'PAIR.json')
assert approved==read(base/'PAIR.json') and approved['experiment']=='E0649'
tr=read(where/'TRANSFER.json')
for k in ('QUESTION.txt','live.py','inputs.py','prepare.py','gate.inc','timeline.py','game.py','game.cmd','GAME.json','source.json','ABI_GAME.txt','ABI_PAIR.txt','TRANSFER.json',*tr['carried']):
    assert (where/k).read_text('utf-8-sig').strip()==(w/k).read_text('utf-8-sig').strip(),k
runpy.run_path(str(where/'prepare.py'),run_name='verify')
game=runpy.run_path(str(where/'game.py'),run_name='verify')
record=game['record']
assert record['source']['before']==approved['observed_source']['after']
assert len(record['source']['changes'])==5 and len(record['compiled'])==3 and record['linked_old_objects']==57
assert record['abi']==approved['abi']==[86,61] and record['protocol']==approved['protocol']==61
assert record['source']['revision_headers']==approved['source']['revision_headers']
engine=read(where/'audio-a19/RESULT.json')
assert engine['closure']==tr['closure'] and engine['engine']==tr['engine']
assert not any(engine['return_codes'].values()) and engine['abi']==[86,61] and engine['protocol']==61
assert tr['git_lf']['audio-a19/RESULT.json']['sha256']=='c6ddbcd0db34de099ef9d9e6dbb2ca3366c0e35e7b2c61352b1246ea5f564c01'
assert engine['engine']['sha256']=='a53eb8cd88e78e91407ce730211cd6042e83683558f53c8f626b1f8f925bac88'
assert approved['audio']['unchanged']['WolfSP.exe']==approved['artifacts']['WolfSP.exe']
assert approved['audio']['inputs']==1055 and approved['audio']['bindings']==494
for k,h in approved['audio']['outputs'].items():
    if k.startswith('src/game/'):assert h==seal(w/'candidate-src'/k)
r=dict(experiment='E0653',parent='8ebc011c324d2f73d86721bbc8b26447bca6fcd4',source=approved['source'],observed_source=record['source'],game=record,engine=engine,abi=record['abi'],protocol=61,
    reuse=pin((base/'PAIR.json').read_bytes()),previous=approved['candidate'],game_iteration=w.name,observer_iteration=base.name,
    trial='e0653-context-cycle',artifacts={},candidate=record['source']['after']['sha256'])
if __name__!='verify':
    assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==r['parent']
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='optimization/native-game-runtime'
    assert not subprocess.check_output(['git','status','--porcelain'])
r['audio']=dict(provenance=tr,previous=approved['audio']['input_digest'])
for k,digest in approved['artifacts'].items():
    if k=='qagamex86.dll':
        p=w/'game-fields/bin'/k
        assert seal(p)==record['artifacts'][k]!=digest
        assert seal(p)['sha256']=='8a907303ecfbe490b370ea8997098d5c9a314fb11d4e9b3bfb02936f9c76939e'
    elif k=='WolfSP.exe':
        p=w/'audio/bin'/k
        if __name__!='verify' and where==w and not p.exists():
            origin=Path(sys.argv[1])
            assert seal(origin)==engine['engine']
            p.parent.mkdir(parents=True,exist_ok=True)
            with p.open('xb') as f:f.write(origin.read_bytes())
        assert seal(p)==tr['engine']!=digest
        assert runpy.run_path(str(where/'audio-a19/verify.py'))['inspect'](p)==engine
    else:
        p=base/'audio/bin'/k
        assert seal(p)==approved['audio']['unchanged'][k]==digest
    r['artifacts'][k]=seal(p)
assert set(r['artifacts'])=={'qagamex86.dll','cgamex86.dll','uix86.dll','WolfSP.exe'}
abi=w.parent/'iteration-0624/pair.exe'
assert seal(abi)==game['replay']['tests']['PAIR']['driver']
check=w/'ABI_OBSERVER.txt'
if __name__!='verify' and where==w and not check.exists():
    a=subprocess.run([abi,w/'game-fields/bin/qagamex86.dll',base/'audio/bin/cgamex86.dll'],capture_output=True,timeout=60,check=True)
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
