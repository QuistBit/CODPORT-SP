"""Pair the two E0660 GAME modules with the preserved A38 client and the original course controls."""
from pathlib import Path
import sys,json,hashlib,subprocess,runpy
if not __debug__:raise RuntimeError('assertions required')
work=Path('build/native-game-runtime/iteration-0658').resolve()
base=work.parent/'iteration-0656'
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
    if __name__!='verify' and where==work and not p.exists():p.write_bytes(buf)
    assert p.read_bytes()==buf,p

approved=old(656,'PAIR.json')
assert approved==read(base/'PAIR.json') and approved['experiment']=='E0658'
assert approved['candidate']=='46d6a95be57a1209e1898a9e610e5efcdd3e3b368b9679ed98ae3d45555c70b7'
engine=approved['engine']
accepted=approved['observed_source']
tr=approved['audio']['provenance']
assert tr['unchanged']['WolfSP.exe']==engine['diagnostic']['exe']
assert tr['codec']['words']==190 and tr['codec']['source']==seal(base.parent/'iteration-0653/candidate-src/src/qcommon/msg.c')
for k in ('training38.pyz','link38.pyz'):assert seal(base/k)==tr['readers'][k]
review=read(where/'REVIEW.json')
assert seal(work/'profile46-v2.pyz')['sha256']==review['expected']['a46/profile46-v2.pyz']
assert seal(work/'PLAN.json')['sha256']==review['expected']['a47/pair01/PLAN.json']
for k in ('QUESTION.txt','game.py','game.cmd','inputs.py','live.py','launch_local.py','timeline.py','controls.py','prepare.py','DELTA.json','PLAN.json','REVIEW.json','CLOSURE.json'):
    assert (where/k).read_text('utf-8-sig').strip()==(work/k).read_text('utf-8-sig').strip(),k
locked=runpy.run_path(str(where/'controls.py'))
official=ev/'iteration-0596'
proof=(official/'controls.py').read_bytes().replace(b'\r\n',b'\n')
assert pin(proof)==read(official/'MANIFEST.json')['files']['controls.py']
assert proof.strip()==(where/'controls.py').read_bytes().replace(b'\r\n',b'\n').strip()
records={}
for which in ('baseline','candidate'):
    w=work/which
    control=which=='baseline'
    game=runpy.run_path(str(where/'game.py'),run_name='verify',init_globals={'which':which})
    record=game['record']
    assert record['exports']==['dllEntry','vmMain']
    assert record['source']==read(w/'profile-source.json') and record['source']['before']==accepted['after']
    assert len(record['source']['changes'])==8 and len(record['compiled'])==(3 if control else 1)
    assert record['linked_old_objects']==(57 if control else 59)
    assert record['abi']==approved['abi']==[86,61] and record['protocol']==approved['protocol']==61
    assert record['source']['revision_headers']==accepted['revision_headers']
    assert record['defines']=={} and b'[A06 G]' not in game['binary']
    r=dict(experiment='E0660',parent='c84f39ca943a668ba16130e8de1b0002080ad905',side=which,source=accepted,observed_source=record['source'],game=record,engine=engine,abi=record['abi'],protocol=61,
        reuse=seal(base/'PAIR.json'),previous=accepted['after']['sha256'],game_iteration='iteration-0658/'+which,observer_iteration=base.name,
        trial='e0660-training-'+which,artifacts={},candidate=record['source']['after']['sha256'])
    if __name__!='verify':
        assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==r['parent']
        assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='optimization/native-game-runtime'
        assert not subprocess.check_output(['git','status','--porcelain'])
    r['audio']=approved['audio']
    r['profile46']=seal(work/'profile46-v2.pyz')
    for k,digest in approved['artifacts'].items():
        if k=='qagamex86.dll':
            p=w/'game-fields/bin'/k
            assert seal(p)==record['artifacts'][k]!=digest
            assert seal(p)['sha256']==('4922fb8f592c3ccbf703e6e4a2c112b10447bd8105667cc69ffd64501868dc53' if control else 'd40459a571584ea5481c865c131052be6aab1fad96071e12554d72503c4de2a0')
        else:
            p=base/'observer/bin'/k
            assert seal(p)==digest
            if k=='cgamex86.dll':
                assert seal(p)==tr['module'] and b'[A38C]' in p.read_bytes()
            else:assert seal(p)==tr['unchanged'][k]
        r['artifacts'][k]=seal(p)
    assert set(r['artifacts'])=={'qagamex86.dll','cgamex86.dll','uix86.dll','WolfSP.exe'}
    abi=work.parent/'iteration-0624/pair.exe'
    assert seal(abi)==game['replay']['tests']['PAIR']['driver']
    check=w/'ABI_OBSERVER.txt'
    if __name__!='verify' and where==work and not check.exists():
        a=subprocess.run([abi,w/'game-fields/bin/qagamex86.dll',base/'observer/bin/cgamex86.dll'],capture_output=True,timeout=60,check=True)
        assert not a.stderr
        check.write_bytes(a.stdout)
    assert check.read_bytes().strip()==(w/'ABI_PAIR.txt').read_bytes().strip()
    assert check.read_bytes().strip()==(where/which/'ABI_OBSERVER.txt').read_bytes().strip()
    assert b'GAME=86 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in check.read_bytes()
    r['observer_abi']=seal(check)
    target=work.parent/r['trial']/'controls'
    if __name__!='verify' and where==work and not target.exists():
        target.parent.mkdir(exist_ok=True)
        locked['export'](target,r['trial'])
    out=locked['compose'](r['trial'])
    stamps=read(target/'inputs.json')
    assert stamps['trial']==r['trial'] and stamps['locked']==locked['inputs']
    assert stamps['generated']=={k:pin(v)['sha256'] for k,v in out.items()}
    assert all((target/k).read_bytes()==v for k,v in out.items())
    r['controls']=stamps
    write(w/'PAIR.json',r)
    write(w/'BUILD_INPUTS.json',r)
    live=runpy.run_path(str(work/'live.py'),run_name='review',init_globals={'which':which})
    assert live['work']==w and live['observe']==base and live['b']==r
    assert live['a'].count('g_cod1VmProfile')==1
    records[which]=r
    print(r['experiment'],r['candidate'],r['trial'],r['artifacts']['qagamex86.dll']['sha256'])
x,y=records.values()
assert x['controls']['locked']==y['controls']['locked']
for name in x['controls']['generated']:
    def normalized(r):
        return (work.parent/r['trial']/'controls'/name).read_bytes().replace(r['trial'].encode(),b'E0660')
    assert normalized(x)==normalized(y)
assert {k for k,h in x['artifacts'].items() if y['artifacts'][k]!=h}=={'qagamex86.dll'}
assert x['observer_abi']==y['observer_abi']
write(work/'BUILD_INPUTS.json',records)
