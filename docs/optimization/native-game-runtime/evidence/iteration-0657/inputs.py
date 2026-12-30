from pathlib import Path
import sys,json,hashlib,subprocess,runpy
w=Path('build/native-game-runtime/iteration-0657').resolve()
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
parent=w.parent/'iteration-0653'
approved=old(653,'PAIR.json')
prev=old(647,'PAIR.json')
assert approved==read(parent/'PAIR.json') and approved['experiment']=='E0655'
assert prev==read(base/'PAIR.json') and prev['experiment']=='E0649'
tr=read(where/'TRANSFER.json')
added=read(where/'ADDITIONS.json')
for k in ('QUESTION.txt','LIVE_QUESTION.txt','live.py','inputs.py','prepare.py','timeline.py','launch_local.py',
          'game.py','game.cmd','GAME.json','source.json','ABI_GAME.txt','ABI_PAIR.txt','TRANSFER.json','ADDITIONS.json',
          'DELTA.json','BASE_DELTA.json','base.json','isolate.py','extra.py','seals.py','guard.py','guard.cmd','fixture.c',
          'bound.inc','observe.inc','refusal.inc','GUARD.json',*tr['inputs'],*added['inputs']):
    assert (where/k).read_text('utf-8-sig').strip()==(w/k).read_text('utf-8-sig').strip(),k
runpy.run_path(str(where/'prepare.py'),run_name='verify')
game=runpy.run_path(str(where/'game.py'),run_name='verify')
record=game['record']
accepted=old(652,'pose-source.json')
assert accepted==approved['source'] and record['source']['before']==accepted['after']
assert len(record['source']['changes'])==8 and len(record['compiled'])==5 and record['linked_old_objects']==55
assert record['abi']==approved['abi']==prev['abi']==[86,61] and record['protocol']==approved['protocol']==prev['protocol']==61
assert record['source']['revision_headers']==approved['source']['revision_headers']==prev['source']['revision_headers']
engine=old(653,'audio-a23/RESULT.json')
assert engine==approved['engine'] and not any(engine['return_codes'].values())
assert engine['engine']['sha256']=='d94f9cd4050911cb20237f3fb52ddafcf7145a50b42279f24466f850f5586e63'
assert prev['audio']['inputs']==1055 and prev['audio']['bindings']==494
loops={k:h for k,h in prev['audio']['outputs'].items()if k.startswith('src/game/')}
assert set(loops)=={'src/game/gsc_host/g_cod1_loop_'+s+'_host.inc' for s in ('delivery','sound')}
assert not record['defines']
normal=read(w.parent/'iteration-0652/pose-inputs.json')
current=read(w/'game-inputs.json')
for k,h in loops.items():
    assert h==approved['observed_source']['changes'][k] and h!=normal[k]
    assert seal(w/'candidate-src'/k)==normal[k]==current[k]
    assert all(k not in read(w/(u+'-inputs.json')) for u in ('cgame','ui','wolf'))
    assert b'CODPORT_A06' not in (w/'candidate-src'/k).read_bytes()
r=dict(experiment='E0659',parent='c6af21f43a86d31d00851dcc78d672e306462c5f',source=accepted,observed_source=record['source'],game=record,engine=engine,abi=record['abi'],protocol=61,
    reuse=pin((parent/'PAIR.json').read_bytes()),previous=accepted['after']['sha256'],game_iteration=w.name,observer_iteration=base.name,
    trial='e0659-init-binding',artifacts={},candidate=record['source']['after']['sha256'])
if __name__!='verify':
    assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==r['parent']
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='optimization/native-game-runtime'
    assert not subprocess.check_output(['git','status','--porcelain'])
r['audio']=approved['audio']
r['plain_game_loops']={k:current[k]for k in loops}
r['transfer']=tr
r['additions']=added
assert record['exports']==['dllEntry','vmMain']
for k,digest in approved['artifacts'].items():
    if k=='qagamex86.dll':
        p=w/'game-fields/bin'/k
        assert seal(p)==record['artifacts'][k]!=digest
        assert seal(p)['sha256']=='21eca5394149404625b756cd1abeab1a91ae79637fad1b5f05ac257333c15dbf'
    elif k=='WolfSP.exe':
        p=w/'audio/bin'/k
        if __name__!='verify' and where==w and not p.exists():
            origin=parent/'audio/bin'/k
            assert seal(origin)==engine['engine']
            p.parent.mkdir(parents=True,exist_ok=True)
            with p.open('xb') as f:f.write(origin.read_bytes())
        assert seal(p)==engine['engine']==digest
        assert seal(p)==seal(parent/'audio/bin'/k)
    else:
        p=base/'audio/bin'/k
        assert seal(p)==prev['audio']['unchanged'][k]==digest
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
