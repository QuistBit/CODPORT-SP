"""Independent check of the seven-target build from the reconstructed LF kit."""
from pathlib import Path
import json,sys,hashlib,runpy,subprocess
w=Path('build/native-game-runtime/iteration-0605').resolve()
s=w/'paired-replay'
c=w/'candidate-src'
b=w/'rebuilt'
def pin(t):return dict(bytes=len(t),sha256=hashlib.sha256(t).hexdigest())
def read(p):return json.loads(p.read_bytes())
def digest(p):return pin(p.read_bytes())
def agg(d):return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def lf(t):return t.replace(b'\r\n',b'\n')
def put(p,t):
    if not p.exists() and __name__!='verify':
        with p.open('xb') as f:f.write(t)
    assert p.read_bytes()==t,p
candidate=read(w/'BUILD_INPUTS.json')
seen=runpy.run_path(str(w/'portable/replay.py'),run_name='verify')['actual']
assert len(seen)==1999 and agg(seen)==read(w/'SET.json')['normalized']
assert seen['tools/build_windows.ps1']==candidate['inputs']['tools/build_windows.ps1']
assert b'Build complete.' in (w/'replay-compile.log').read_bytes() and not (w/'replay-compile.err').read_bytes()
final=dict(experiment='E0607',driver=seen['tools/build_windows.ps1'],inputs=agg(seen),targets={},artifacts={})
headers=read(s/'tools/windows-headers.json')
targets=read(s/'tools/windows-x86.json')
allfiles={k.lower():k for k in seen}
bindings={k.lower()for view in headers.values()for k in view}
changes=set(candidate['source']['changes'])
uses={k:[]for k in changes}
inputs=(b/'obj/inputs').resolve()
for name,info in targets.items():
    zone=b/'obj'/name
    groups={k.lower():g.get('headers')for g in info['compile']for k in g['sources']}
    raw={};norm={};count=0
    for f in (zone/'dependencies').glob('*.json'):
        count+=1
        data=read(f)['Data']
        key=Path(data['Source']).relative_to(inputs).as_posix().lower()
        chosen=groups.pop(key)
        view={k.lower():v.lower()for k,v in headers.get(chosen,{}).items()}
        for p in (Path(x)for x in [data['Source'],*data['Includes']]):
            if not p.is_relative_to(inputs):
                assert 'microsoft visual studio' in str(p).lower()or 'windows kits' in str(p).lower(),p
                continue
            local=p.relative_to(inputs).as_posix().lower()
            a=view.get(local,local)
            k=allfiles[a]
            if a in changes and key not in uses[a]:uses[a].append(key)
            if a in raw:continue
            if local not in bindings:assert digest(p)==seen[k],p
            x=(c/k).read_bytes()
            assert pin(lf(x))==seen[k]
            if local=='src/game/q_shared.h':assert x==(c/local).read_bytes()
            norm[a]=seen[k];raw[a]=pin(x)
    prior=candidate['targets'][name]
    assert not groups and count==prior['tu']
    assert agg(norm)==prior['normalized'] and agg(raw)==prior['revision_aware_inputs'],name
    assert raw==read(w/(name+'-inputs.json'))
    logs=b'\n'.join(p.read_bytes()for p in sorted(zone.glob('*.log')))
    assert not any(word in logs for word in (b'C4013',b'C4098',b'error C',b'error LNK',b'error D'))
    issues=logs.count(b'warning C')
    final['targets'][name]=dict(tu=count,warnings=issues,local_inputs=len(raw),revision_aware_inputs=agg(raw),normalized=agg(norm),compiler_logs=pin(logs))
    print(name,count,len(raw),issues,prior['warnings'],flush=True)
    assert issues==prior['warnings']
assert all(v==['src/client/snd_dma.c'] for v in uses.values())and len(uses)==2
final['consumers']=uses
assert sum(v['tu'] for v in final['targets'].values())==299
final['warnings']=sum(v['warnings']for v in final['targets'].values())
assert final['warnings']==2127
for k in ('qagamex86.dll','cgamex86.dll','WolfSP.exe','uix86.dll'):
    final['artifacts'][k]=digest(b/'bin'/k)
    print(k,final['artifacts'][k]['sha256'])
final['tests']={}
for k,names,label in [('abi.exe',['qagamex86.dll'],'GAME'),('pair.exe',['qagamex86.dll','cgamex86.dll'],'PAIR')]:
    p=w.parent/'iteration-0458'/k
    assert digest(p)==candidate['inputs'][k]
    dst=w/('REPLAY_'+label+'.txt')
    if not dst.exists() and __name__!='verify':
        r=subprocess.run([p]+[b/'bin'/name for name in names],capture_output=True,timeout=60,check=True)
        assert not r.stderr
        put(dst,r.stdout)
    assert lf(dst.read_bytes()).strip()==lf((w/('ABI_'+label+'.txt')).read_bytes()).strip()
    final['tests'][label]=digest(dst)
put(w/'REBUILT.json',(json.dumps(final,indent=2,sort_keys=True)+'\n').encode())
print('PASS independent rebuild',len(seen),len(final['targets']),final['warnings'])
