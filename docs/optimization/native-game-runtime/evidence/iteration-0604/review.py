from pathlib import Path
import runpy,re,json,hashlib
source=Path(__file__).parent
ns=runpy.run_path(str(source/'set.py'),run_name='verify')
top,w,c,s,seen=(ns[k] for k in ('t','w','src','stage','seen'))
pin,agg,lf=(ns[k] for k in ('pin','agg','lf'))
changes=ns['ns']['edits']
b=top/'sample-sound'
d=Path('docs/optimization/native-game-runtime/evidence')
def read(p):return json.loads(p.read_bytes())
def digest(p):return pin(p.read_bytes())
def put(p,x):
 t=(json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
 if __name__!='verify' and not p.exists():
    with p.open('xb') as f:f.write(t)
 assert p.read_bytes()==t,p
def prior(n,item):
 p=d/('iteration-%04d'%n)/item
 body=lf(p.read_bytes())
 assert pin(body)==read(p.parent/'MANIFEST.json')['files'][item]
 return json.loads(body)
proof=prior(589,'BUILD_INPUTS.json')
prev=read(w.parent/'PAIRED_BUILD.json')
assert prev['source_set']==ns['ns']['aggregate'](ns['ns']['before'])
assert prev['parent']=='12466608eefa295154686b389c2b01b0a53d8ab6'
assert read(w/'SET.json')==ns['record']
for k in ('tools/build_windows.py','tools/build_windows.ps1','tools/windows-headers.json','tools/windows-x86.json'):
    assert digest(s/k)==prev['tools'][k]
for k in ('abi.exe','pair.exe'):
    assert digest(top.parent/'iteration-0458'/k)==prev['tools'][k]
assert (top/'sample-sound-abi.txt').read_text('utf-8-sig').strip()=='GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0'
for key in ('game','abi'):
    assert (top/f'sample-sound-{key}.txt').read_text('utf-8-sig')==(top/f'paired-{key}.txt').read_text('utf-8-sig')
assert b'#define COD1_STATE_PROTOCOL 61 ' in (s/'src/game/q_shared.h').read_bytes()
final=dict(parent=prev['parent'],abi=[85,61],protocol=61,source=read(w/'sources.json'),source_set=ns['record']['raw'],
    tools=prev['tools'],targets={},artifacts={},service=read(w/'service.json'),paired=read(w/'SET.json'))
headers=read(s/'tools/windows-headers.json')
targets=read(s/'tools/windows-x86.json')
allfiles={k.lower():k for k in seen}
bindings={k.lower()for view in headers.values()for k in view}
updated={k.lower()for k in changes}
uses={k:[]for k in updated}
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
            if not p.is_relative_to(inputs):continue
            local=p.relative_to(inputs).as_posix().lower()
            a=view.get(local,local)
            k=allfiles[a]
            if a in updated and name not in uses[a]:uses[a].append(name)
            if a in raw:continue
            if local not in bindings:assert digest(p)==seen[k],p
            x=(c/k).read_bytes()
            assert pin(lf(x))==seen[k]
            if local=='src/game/q_shared.h':assert x==(c/local).read_bytes()
            norm[a]=seen[k];raw[a]=pin(x)
    assert not groups and count==proof['targets'][name]['tu']
    old=prev['targets'][name]
    logs=b'\n'.join(p.read_bytes()for p in sorted(zone.glob('*.log')))
    assert not any(word in logs for word in (b'C4013',b'C4098',b'error C',b'error LNK',b'error D'))
    issues=logs.count(b'warning C')
    final['targets'][name]=dict(tu=count,warnings=issues,previous_warnings=old['warnings'],local_inputs=len(raw),revision_aware_inputs=agg(raw),normalized=agg(norm),compiler_logs=pin(logs))
    print(name,count,len(raw),issues,old['warnings'],flush=True)
    assert (agg(norm)!=old['inputs'])==(name in ('game','wolf','cgame')),name
    put(w/(name+'-inputs.json'),raw)
assert all(uses.values()),uses
final['consumers']=uses
assert sum(v['tu'] for v in final['targets'].values())==299
final['warnings']=sum(v['warnings']for v in final['targets'].values())
for k in ('qagamex86.dll','cgamex86.dll','WolfSP.exe','uix86.dll'):
    final['artifacts'][k]=digest(b/'bin'/k)
    print(k,final['artifacts'][k]['sha256'])
put(w/'BUILD.json',final)
