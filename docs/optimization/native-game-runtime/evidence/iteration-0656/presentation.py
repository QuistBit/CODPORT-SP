"""Verify the frozen A41 result and M51 inputs. Preserve the observed interval without relaunching the game."""
from pathlib import Path
import sys,json,hashlib,subprocess,zipfile
if not __debug__:raise RuntimeError('assertions required')
w=Path('build/native-game-runtime/iteration-0656')
where=Path(__file__).parent
files=["audio-a41/check.py","audio-a41/e0658.py","audio-a41/pack.py","audio-a41/trace41.py","audio-a41/RESULT.json","motion-m51/compare.py"]
audio_commit='bc824203235c2250890b5020a1ffd4308b86a004'
motion_commit='b362dcadddb40e3f6972d290bb88ca437def2548'
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def lf(p):return p.read_bytes().replace(b'\r\n',b'\n')
def put(p,b):
    if __name__!='verify' and not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
if __name__!='verify':
    audio,motion=map(Path,sys.argv[1:])
    for root,commit,branch in [(audio,audio_commit,'optimization/sp-audio-loop'),(motion,motion_commit,'optimization/sp-actor-goals')]:
        def git(*args):return subprocess.check_output(['git','-C',root,*args])
        assert git('merge-base','--is-ancestor',commit,'HEAD')==b''
        assert git('branch','--show-current').decode().strip()==branch
        for k in files:
            if k.startswith('audio-')!=(root==audio):continue
            local='docs/coordination/work/'+k
            blob=git('show',commit+':'+local).replace(b'\r\n',b'\n')
            assert blob==lf(root/local)
            put(w/k,blob)
    case=audio/'build/worker/a41'
    cp=case/'CHECKPOINT.json'
    assert sha(cp.read_bytes())=='2ec9aad2eecabf23a543760f97bd2fa785e19d92367a8c4a6dd03d628ea8d0ed'
    assert read(cp)['head_sha']==audio_commit
    result=read(w/'audio-a41/RESULT.json')
    paths=["build/worker/a38/set01/inputs/src/cgame/cg_cod1_turret_actor.inc","build/worker/a38/set01/inputs/src/cgame/cg_ents.c","build/worker/a38/set01/inputs/src/cgame/cg_cod1_face_unmounted_actor.inc","build/worker/a38/set01/inputs/src/cgame/cg_cod1_shared_client_frame.inc","build/worker/a38/set01/inputs/src/cgame/cg_cod1_source_pose.inc","build/worker/a38/set01/inputs/src/cgame/cg_cod1_anim_profile32.inc","build/worker/a38/set01/inputs/src/qcommon/cod1_actor_source_pose14.h","build/worker/a38/set01/inputs/src/qcommon/cod1_actor_source_pose_payload14.h","build/worker/a38/set01/inputs/src/qcommon/cod1_actor_sparse_tree14.h","build/native-game-runtime/iteration-0653/candidate-src/src/cgame/cg_snapshot.c","build/worker/a09/stage02/src/cgame/cg_view.c","build/native-game-runtime/iteration-0653/candidate-src/src/cgame/cg_syscalls.c","build/native-game-runtime/iteration-0653/candidate-src/src/client/cl_cgame.c","build/native-game-runtime/iteration-0653/candidate-src/src/renderer/tr_cod1_turret_actor_submission.inc","build/worker/a10/inputs.json","build/native-game-runtime/iteration-0653/cgame-inputs.json","docs/coordination/work/audio-a38/RESULT.json","build/worker/a38/set01/cl.rsp","build/worker/a38/training38.pyz","build/worker/a38/link38.pyz","build/worker/a38/synthetic.txt","build/worker/a38/logs/accept.log","docs/coordination/work/audio-a33/RESULT.json","build/native-game-runtime/iteration-0653/renderer-inputs.json"]
    inputs=[Path(k) if k.startswith('build/native-') else audio/k for k in paths]
    assert [dict(name=p.name,sha256=sha(p.read_bytes()))for p in inputs]==result['inputs']
    logs=case/'logs'
    for k,rc in result['returns'].items():
        t=read(logs/(k+'.json'));log=logs/(k+'.log')
        assert t['actual']==rc==t['expected']==0 and sha(log.read_bytes())==t['log']['sha256']
    assert read(logs/'evidence.log')==result['E0658'] and read(logs/'fixture4.log')==result['checks']
    assert sha((logs/'A38basis.log').read_bytes())==sha((w/'full38.json').read_bytes())
    original=logs/'E0658v4.log'
    assert sha(original.read_bytes())==result['private_output']['sha256']
    put(w/'full41.json',original.read_bytes())
    put(w/'sequence41-v4.pyz',(case/'sequence41-v4.pyz').read_bytes())
result=read(where/'audio-a41/RESULT.json')
pyz=w/'sequence41-v4.pyz'
assert sha(pyz.read_bytes())==result['reader']['sha256']=='c6162e30a959136ee9415e80062bef58e639ca91d0e32400e1e9fcd39adc15a2'
assert sha((w/'full41.json').read_bytes())==result['private_output']['sha256']
assert result['checks']['refusals']==76 and result['checks']['synthetic']
with zipfile.ZipFile(w/'training38.pyz') as raw,zipfile.ZipFile(pyz) as z:
    expected={k:raw.read(k) for k in raw.namelist()}
    gate,sep,_=expected.pop('__main__.py').partition(b'try:data=train()')
    assert sep
    expected['gate38.py']=gate
    expected['__main__.py']=lf(where/'audio-a41/trace41.py')
    assert z.namelist()==sorted(expected) and all(z.read(k)==b for k,b in expected.items())
def run(*a):
    t=subprocess.run([sys.executable,'-I','-B',*a],capture_output=True,timeout=60)
    if t.stderr:print(t.stderr.decode(errors='replace')[-600:])
    assert t.returncode==0 and not t.stderr
    return t.stdout.replace(b'\r\n',b'\n')
summary=json.loads(run(where/'audio-a41/e0658.py',w/'full41.json'))
assert summary==result['E0658']
leader=read(w/'ENTRY.json')
proof=leader['measures']['wire']
assert leader['private_hashes']['console.log']['sha256']==summary['interval']
assert summary['tracked']==proof['insertions']==501 and summary['both']==proof['paired']==394
assert summary['proof']['tracked_pose_reads']==summary['blends']+summary['tracked']
assert summary['proof']['unique_first_reads']==proof['observed']
for s,v in summary['owners'].items():
    z=proof['owners'][s]
    assert v['overlap']==z['client_frames'] and v['ticks273']==z['clips'][1]['keys']
group=run(where/'motion-m51/compare.py',w)
assert group.rstrip().endswith(b'checks passed')
put(w/'WINDOWS.txt',group)
meta=dict(verified=dict(A41=audio_commit,M51=motion_commit),drivers={k:sha(lf(where/k))for k in files},sequence=summary,
    archive=sha(pyz.read_bytes()),input=result['private_output']['sha256'],windows=sha(group))
put(w/'PRESENTATION.json',(json.dumps(meta,sort_keys=True,indent=2)+'\n').encode())
print('A41/M51',summary['clock'],summary['proof']['tracked_build_bounds'],sha(group))
