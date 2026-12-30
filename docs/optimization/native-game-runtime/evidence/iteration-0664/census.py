from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0664'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='68afe4878cfd6a3533fe6a4725dbdac09ba9ed0a'
def git(*a):return subprocess.check_output(['git',*a])
def rev(value):return git('rev-parse',value).decode().strip()
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def put(p,b):
    if p.exists():assert p.read_bytes()==b,p
    else:
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
def write(p,m):put(p,(json.dumps(m,indent=2,sort_keys=True)+'\n').encode())


prev=w.parent/'iteration-0661'
retained=w.parent/'iteration-0659'
prior_ev=ev/'iteration-0661'
cadence=w.parent/'iteration-0663'
active='5ce825f4a3a0d8ca2055551ee51560e830866e92'
tools='e2aeb4adb7c33cf432dc95191586918807836693'
paths=["src/game/gsc_host/g_cod1_native_thread_frame.inc","tools/tests/actor_read_phase_test.c","tools/tests/run_actor_pose_read_test.py"]
frame,ctest,ptest=paths
where=Path(__file__).resolve().parent
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
def previous(n,f):
    folder=ev/f'iteration-{n:04d}'
    data=lf((folder/f).read_bytes())
    assert pin(data)==read(folder/'MANIFEST.json')['files'][f],f
    return json.loads(data)
prior=previous(661,'BUILD_INPUTS.json')
assert prior==read(prev/'BUILD_INPUTS.json')
assert prior['src_tree']==active and prior['tools_tree']==tools

import runpy
assert __debug__
verified={}
files=read(where/'MOTION_INPUTS.json')
assert {k:v['commit'] for k,v in files.items()}=={"motion-m89/stage.py":"abaae15ed9fd8db322659fb641f4994bf2072a4f","motion-m89/prepare.py":"abaae15ed9fd8db322659fb641f4994bf2072a4f","motion-m89/compare.c.in":"abaae15ed9fd8db322659fb641f4994bf2072a4f","motion-m89/README.md":"abaae15ed9fd8db322659fb641f4994bf2072a4f","motion-m90/stage.py":"12c3d626a29a98bb347e507e1917d16b35aec7ff","motion-m90/prepare.py":"12c3d626a29a98bb347e507e1917d16b35aec7ff","motion-m90/compare.c.in":"12c3d626a29a98bb347e507e1917d16b35aec7ff","motion-m90/README.md":"12c3d626a29a98bb347e507e1917d16b35aec7ff","motion-m90/sites.txt":"12c3d626a29a98bb347e507e1917d16b35aec7ff","motion-m90/inventory.py":"12c3d626a29a98bb347e507e1917d16b35aec7ff"}
if where==w:
    check_base()
for name,info in files.items():
    if where==w:
        key=info['commit']+':docs/coordination/work/'+name
        data=git('show',key)
        assert info['blob']==blob(data)==rev(key) and pin(data)==dict(bytes=info['bytes'],sha256=info['sha256'])
        put(w/name,data)
    data=lf((where/name).read_bytes())
    assert info==dict(blob=blob(data),commit=info['commit'],**pin(data))
    verified[name]=pin(data)
a=runpy.run_path(str(where/'motion-m90/stage.py'))
old=a['m89']
for name in paths:
    data=git('show',parent+':'+name)
    assert old['source'](name)==data
    if where==w:assert (root/name).read_bytes()==data
assert rev(old['BASE']+':src')==active and rev(old['BASE']+':tools')==tools
m89=old['candidate'](old['source'](frame),old['source'](ctest))
assert m89[frame]==a['parent']()
m90=a['candidate'](m89[frame])
assert pin(m90)['sha256']=='32b0dd4f3ff7a57e38470d842a53ee0f88beaefa407806a8113c72b88e1fe38d'
before=old['source'](frame)
owner=before.index(b'int G_Cod1GscActorReadPhase(')
assert m90[:owner]==before[:owner]
edited=before[owner:]
assert edited.count(b'gsc_session_snapshot(gscTestSession,&s)')==3
assert edited.count(b's.error[0]')==3 and edited.count(b'GscSessionSnapshot s;')==2
independent=edited.replace(b'GscSessionSnapshot s;',b'GscSessionTiming s;').replace(b's.error[0]',b's.has_error').replace(b'gsc_session_snapshot(gscTestSession,&s)',b'gsc_session_timing(gscTestSession,&s)')
assert m90==before[:owner]+independent

api=old['source']('src/game/cod1_gsc/gsc_session.c')
def extract(b,sig):
    i=b.index(sig)
    return b[i:b.index(b'\n}',i)+2]
snap=extract(api,b'int gsc_session_snapshot(')
timing=extract(api,b'int gsc_session_timing(')
assert b'if (!s || !out) return 0;' in snap and b'if(!s||!out)return 0;' in timing
assert b'*out = s->view; out->busy = s->busy;' in snap
assert b'gsc_active_threads(s->runtime)+gsc_active_threads(s->bsp_runtime)' in snap
assert b'gsc_runtime_native_stats(' in snap and b'gsc_runtime_fog_native_stats(' in snap
shared=['session_id','origin_host_ms','last_host_ms','state','logical_ms']
for k in shared:assert f'value.{k}=s->view.{k};'.encode() in timing
assert b'value.busy=s->busy;' in timing and b'value.has_error=s->view.error[0]!=0;' in timing
assert b'*out=value;return 1;' in timing
assert b'active_threads' not in timing and b'_stats(' not in timing
assert set(re.findall(rb'\bs\.(\w+)',independent))=={k.encode() for k in shared+['busy','has_error']}
worker='import sys,runpy;from pathlib import Path;p=Path(sys.argv.pop(1));sys.path.insert(0,str(p.parent));runpy.run_path(str(p),run_name="__main__")'
def invoke(name,*argv):
    return lf(subprocess.check_output([sys.executable,'-I','-B','-c',worker,str(where/name),*map(str,argv)]))
profile=cadence/'compile-game'/frame
data=invoke('motion-m90/inventory.py',cadence/'full46.json',profile)
assert data==lf((where/'motion-m90/sites.txt').read_bytes())
counts={k:len([l for l in data.splitlines() if l.startswith(k.encode()+b' ')])for k in ('fields','M89','M90','FULL')}
assert counts==dict(fields=38,M89=1,M90=2,FULL=13)
assert previous(663,'ENTRY.json')['private_hashes']['full46.json']==seal(cadence/'full46.json')

pairs={}
for n,name,h in [(89,'phase.c','aa5c5294845a027a940ecbcba407befa1fe5382920c1a6235eb00a8c34236aa5'),
                 (90,'frame.c','5ead99967fa4634d9c679b80310f923be172b79fe818c58c9b8193968de59488')]:
    folder=w/f'review-{n}'
    if where==w and not folder.exists():
        folder.mkdir()
        log=invoke(f'motion-m{n}/prepare.py',folder)
        put(folder/'prepare.log',log)
    assert seal(folder/name)['sha256']==h
    pairs[n]=dict(label=name,sha256=h,log=seal(folder/'prepare.log'))
    print(n,(folder/'prepare.log').read_text()[-160:].strip())
proof=read(cadence/'full46.json')
assert proof['interval']==previous(663,'INTERVAL.json')['sha256']
assert sum(r['ticks'] for r in proof['records']['native'])==2101
assert all(g['stages']['triggers']['calls']>0 for g in proof['A42']['rows'])
rec=dict(parent=parent,base=active,tools=tools,sites=counts,fields=shared+['busy','has_error'],
    source=pin(before),m89=pin(m89[frame]),m90=pin(m90),test=pin(m89[ctest]),snapshot=pin(snap),timing=pin(timing),
    files=verified,pairs=pairs,profile=seal(profile),full46=seal(cadence/'full46.json'),
    inferred=dict(native_ticks=2101,reads_on_success=4202,read_phase_not_counted=True),
    executed_in_current_game=False,frame_or_thread_cpu_proven=False)
write(w/'CENSUS.json',rec)
if where!=w:assert json.loads(json.dumps(rec))==read(where/'CENSUS.json')
print('verified',counts,pin(m90))
