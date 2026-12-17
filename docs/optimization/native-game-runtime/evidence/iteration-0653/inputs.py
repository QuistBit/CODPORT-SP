from pathlib import Path
import sys,json,hashlib,subprocess,runpy
w=Path('build/native-game-runtime/iteration-0653').resolve()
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
for k in ('QUESTION.txt','live.py','inputs.py','prepare.py','first.inc','entry.inc','m31.inc','audio_delta.py','DELTA.json','timeline.py','game.py','game.cmd','GAME.json','source.json','ABI_GAME.txt','ABI_PAIR.txt','TRANSFER.json',*tr['carried']):
    assert (where/k).read_text('utf-8-sig').strip()==(w/k).read_text('utf-8-sig').strip(),k
runpy.run_path(str(where/'prepare.py'),run_name='verify')
game=runpy.run_path(str(where/'game.py'),run_name='verify')
record=game['record']
accepted=old(652,'pose-source.json')
assert record['source']['before']==accepted['after']
assert len(record['source']['changes'])==7 and len(record['compiled'])==3 and record['linked_old_objects']==57
assert record['abi']==approved['abi']==[86,61] and record['protocol']==approved['protocol']==61
assert record['source']['revision_headers']==approved['source']['revision_headers']
engine=read(where/'audio-a23/RESULT.json')
assert engine['units']==tr['units'] and engine['engine']==tr['engine']
assert not any(engine['return_codes'].values()) and engine['abi']==[86,61] and engine['protocol']==61
assert tr['git_lf']['audio-a23/RESULT.json']['sha256']=='e37c02f0d759f94de0805b57fc902232495e411fa065059501b93afccd0a6d2f'
assert engine['engine']['sha256']=='d94f9cd4050911cb20237f3fb52ddafcf7145a50b42279f24466f850f5586e63'
assert approved['audio']['unchanged']['WolfSP.exe']==approved['artifacts']['WolfSP.exe']
assert approved['audio']['inputs']==1055 and approved['audio']['bindings']==494
for k,h in approved['audio']['outputs'].items():
    if k.startswith('src/game/'):assert h==seal(w/'candidate-src'/k)
assert len(runpy.run_path(str(where/'audio_delta.py'))['review']())==58
r=dict(experiment='E0655',parent='0bc693d9026399e2ebd2b127e6d350ce20af921a',source=accepted,observed_source=record['source'],game=record,engine=engine,abi=record['abi'],protocol=61,
    reuse=pin((base/'PAIR.json').read_bytes()),previous=accepted['after']['sha256'],game_iteration=w.name,observer_iteration=base.name,
    trial='e0655-first-visitor',artifacts={},candidate=record['source']['after']['sha256'])
if __name__!='verify':
    assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==r['parent']
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='optimization/native-game-runtime'
    assert not subprocess.check_output(['git','status','--porcelain'])
r['audio']=dict(provenance=tr,previous=approved['audio']['input_digest'])
for k,digest in approved['artifacts'].items():
    if k=='qagamex86.dll':
        p=w/'game-fields/bin'/k
        assert seal(p)==record['artifacts'][k]!=digest
        assert seal(p)['sha256']=='ce1234c9a140975749bb03e0876eed00acbadab6df153870f1aa3499f46ae399'
    elif k=='WolfSP.exe':
        p=w/'audio/bin'/k
        if __name__!='verify' and where==w and not p.exists():
            origin=Path(sys.argv[1])
            assert seal(origin)==engine['engine']
            p.parent.mkdir(parents=True,exist_ok=True)
            with p.open('xb') as f:f.write(origin.read_bytes())
        assert seal(p)==tr['engine']!=digest
        assert runpy.run_path(str(where/'audio-a23/verify.py'))['inspect'](p)==engine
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
