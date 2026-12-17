from pathlib import Path
import sys,json,hashlib,subprocess,runpy
w=Path('build/native-game-runtime/iteration-0656').resolve()
base=w.parent/'iteration-0655'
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
approved=old(655,'PAIR.json')
assert approved==read(base/'PAIR.json') and approved['experiment']=='E0657'
tr=read(where/'TRANSFER.json')
account=read(where/'ACCOUNT.json')
for k in ('QUESTION.txt','live.py','inputs.py','prepare.py','controls.py','DELTA.json','profile.py','PROFILE_DELTA.json','profile-source.json','ACCOUNT.json','game.py','game.cmd','GAME.json','source.json','ABI_GAME.txt','ABI_PAIR.txt','TRANSFER.json',*tr['drivers'],*account['drivers']):
    assert (where/k).read_text('utf-8-sig').strip()==(w/k).read_text('utf-8-sig').strip(),k
profile=runpy.run_path(str(where/'profile.py'),run_name='verify')
game=runpy.run_path(str(where/'game.py'),run_name='verify')
record=game['record']
accepted=approved['observed_source']
assert record['source']==profile['meta'] and record['source']['before']==accepted['after']
assert len(record['source']['changes'])==5 and len(record['compiled'])==3 and record['linked_old_objects']==57
assert record['abi']==approved['abi']==[86,61] and record['protocol']==approved['protocol']==61
assert record['source']['revision_headers']==accepted['revision_headers']
engine=approved['engine']
assert record['defines']=={} and b'[A06 G]' not in game['binary']
assert tr['unchanged']['WolfSP.exe']==engine['diagnostic']['exe']
assert tr['codec']['words']==190 and tr['codec']['source']==seal(w.parent/'iteration-0653/candidate-src/src/qcommon/msg.c')
for k in ('training38.pyz','link38.pyz'):assert seal(w/k)==tr['readers'][k]
assert seal(w/'profile39-v2.pyz')==tr['profile']
assert tr['profile']['sha256']==profile['result']['inputs'][0]['sha256']
r=dict(experiment='E0658',parent='32162bb255761c4de1023d34113acb7ac4851750',source=accepted,observed_source=record['source'],game=record,engine=engine,abi=record['abi'],protocol=61,
    reuse=pin((base/'PAIR.json').read_bytes()),previous=accepted['after']['sha256'],game_iteration=w.name,observer_iteration=w.name,
    trial='e0658-training-words',artifacts={},candidate=record['source']['after']['sha256'])
if __name__!='verify':
    assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==r['parent']
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='optimization/native-game-runtime'
    assert not subprocess.check_output(['git','status','--porcelain'])
r['audio']=dict(provenance=tr,profile=account,reader=seal(w/'profile40.pyz'),prior=seal(base/'PAIR.json'))
for k,digest in approved['artifacts'].items():
    if k=='qagamex86.dll':
        p=w/'game-fields/bin'/k
        assert seal(p)==record['artifacts'][k]!=digest
        assert seal(p)['sha256']=='ea4a90729cb6e6750c1a9332e34b566993741295a54e07df8a3ac3e05011c18e'
    else:
        p=w/'observer/bin'/k
        if k=='cgamex86.dll':
            assert seal(p)==tr['module']!=digest and b'[A38C]' in p.read_bytes()
        else:assert seal(p)==digest==seal(base/'observer/bin'/k)==tr['unchanged'][k]
    r['artifacts'][k]=seal(p)
assert set(r['artifacts'])=={'qagamex86.dll','cgamex86.dll','uix86.dll','WolfSP.exe'}
abi=w.parent/'iteration-0624/pair.exe'
assert seal(abi)==game['replay']['tests']['PAIR']['driver']
check=w/'ABI_OBSERVER.txt'
if __name__!='verify' and where==w and not check.exists():
    a=subprocess.run([abi,w/'game-fields/bin/qagamex86.dll',w/'observer/bin/cgamex86.dll'],capture_output=True,timeout=60,check=True)
    assert not a.stderr
    check.write_bytes(a.stdout)
assert check.read_bytes().strip()==(w/'ABI_PAIR.txt').read_bytes().strip()
assert check.read_bytes().strip()==(where/'ABI_OBSERVER.txt').read_bytes().strip()
assert b'GAME=86 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in check.read_bytes()
r['observer_abi']=seal(check)
locked=runpy.run_path(str(where/'controls.py'))
official=ev/'iteration-0596'
proof=(official/'controls.py').read_bytes().replace(b'\r\n',b'\n')
assert pin(proof)==read(official/'MANIFEST.json')['files']['controls.py']
assert proof.strip()==(where/'controls.py').read_bytes().replace(b'\r\n',b'\n').strip()
target=w/'controls'
if __name__!='verify' and where==w and not target.exists():locked['export'](target,r['trial'])
out=locked['compose'](r['trial'])
stamps=read(target/'inputs.json')
assert stamps['trial']==r['trial'] and stamps['locked']==locked['inputs']
assert stamps['generated']=={k:pin(v)['sha256'] for k,v in out.items()}
assert all((target/k).read_bytes()==v for k,v in out.items())
r['controls']=stamps
write(w/'PAIR.json',r)
write(w/'BUILD_INPUTS.json',r)
runpy.run_path(str(w/'live.py'),run_name='review')
print(r['experiment'],r['candidate'],r['trial'],r['artifacts']['qagamex86.dll']['sha256'])
