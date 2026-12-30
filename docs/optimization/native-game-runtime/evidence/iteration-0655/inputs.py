from pathlib import Path
import sys,json,hashlib,subprocess,runpy
w=Path('build/native-game-runtime/iteration-0655').resolve()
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
for k in ('QUESTION.txt','live.py','inputs.py','prepare.py','controls.py','DELTA.json','game.py','game.cmd','GAME.json','source.json','ABI_GAME.txt','ABI_PAIR.txt','TRANSFER.json',*tr['carried']):
    assert (where/k).read_text('utf-8-sig').strip()==(w/k).read_text('utf-8-sig').strip(),k
runpy.run_path(str(where/'prepare.py'),run_name='verify')
game=runpy.run_path(str(where/'game.py'),run_name='verify')
record=game['record']
accepted=old(652,'pose-source.json')
assert record['source']['before']==accepted['after']
assert len(record['source']['changes'])==17 and len(record['compiled'])==4 and record['linked_old_objects']==56
assert record['abi']==approved['abi']==[86,61] and record['protocol']==approved['protocol']==61
assert record['source']['revision_headers']==approved['source']['revision_headers']
engine=read(where/'audio-a33/RESULT.json')
assert not any(tr['codes'].values()) and len(tr['codes'])==4
assert engine['plan']['base']==old(653,'PAIR.json')['artifacts']['WolfSP.exe']
assert approved['audio']['unchanged']['uix86.dll']==approved['artifacts']['uix86.dll']
assert approved['audio']['inputs']==1055 and approved['audio']['bindings']==494
control=read(w.parent/'iteration-0652/pose-inputs.json')
legacy={k for k in approved['audio']['outputs']if k.startswith('src/game/')}
assert legacy=={'src/game/gsc_host/g_cod1_loop_'+k+'_host.inc'for k in ('delivery','sound')}
for k in legacy:
    assert seal(w/'candidate-src'/k)==game['updated'][k]==control[k]!=approved['audio']['outputs'][k]
    assert k not in record['source']['changes']
assert record['defines']=={} and b'[A06 G]' not in game['binary']
for k,meta in record['source']['additional']['git_lf'].items():
    assert pin((where/k).read_bytes().replace(b'\r\n',b'\n'))==meta
    assert (where/k).read_text('utf-8-sig').strip()==(w/k).read_text('utf-8-sig').strip(),k
r=dict(experiment='E0657',parent='d7a433efb4904ca258fe7dae78998220418464a7',source=accepted,observed_source=record['source'],game=record,engine=engine,abi=record['abi'],protocol=61,
    reuse=pin((base/'PAIR.json').read_bytes()),previous=accepted['after']['sha256'],game_iteration=w.name,observer_iteration=w.name,
    trial='e0657-training-prone',artifacts={},candidate=record['source']['after']['sha256'])
if __name__!='verify':
    assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==r['parent']
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='optimization/native-game-runtime'
    assert not subprocess.check_output(['git','status','--porcelain'])
r['audio']=dict(provenance=tr,previous=approved['audio']['input_digest'])
for k,digest in approved['artifacts'].items():
    if k=='qagamex86.dll':
        p=w/'game-fields/bin'/k
        assert seal(p)==record['artifacts'][k]!=digest
        assert seal(p)['sha256']=='b1a33e784ac408b3c2f716018f23bc3f89a9494eb6a173f0b30a7c1c7a0f4120'
    else:
        p=w/'observer/bin'/k
        assert seal(p)==tr['modules'][k]
        if k=='uix86.dll':assert seal(p)==digest==seal(base/'audio/bin'/k)
        else:
            assert seal(p)!=digest
            key='audio-a'+('31' if k=='cgamex86.dll' else '33')
            val=read(where/key/'RESULT.json')
            script=where/key/'verify.py'
            test=subprocess.run([sys.executable,'-B',script,p],capture_output=True,timeout=60,check=True)
            assert not test.stderr and json.loads(test.stdout)==(val['dll']if key=='audio-a31' else val['diagnostic'])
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
