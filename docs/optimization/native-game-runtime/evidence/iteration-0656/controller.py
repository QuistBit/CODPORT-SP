"""Verify the X44 test inputs and active pose packet at the 7 first publications. Preserve the observed interval without relaunching the game."""
from pathlib import Path
import sys,json,hashlib,subprocess,zipfile
if not __debug__:raise RuntimeError('assertions required')
w=Path('build/native-game-runtime/iteration-0656')
where=Path(__file__).parent
files=['x44/unit.c','x44/probe.py','x44/receipt.json']
commit='6e28cb0a97d83536802303336bdae48ff46fc8c9'
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def lf(p):return p.read_bytes().replace(b'\r\n',b'\n')
def put(p,b):
    if __name__!='verify' and not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
from collections import Counter
import runpy
tree=w/'profile-src/src'
if __name__!='verify':
    root,audio=map(Path,sys.argv[1:])
    kit=root/'build/worker/x44'
    assert subprocess.check_output(['git','-C',root,'branch','--show-current']).decode().strip()=='optimization/sp-xanim-events'
    assert subprocess.check_output(['git','-C',root,'merge-base','--is-ancestor',commit,'HEAD'])==b''
    for k in files:
        p='docs/coordination/work/'+k
        data=subprocess.check_output(['git','-C',root,'show',commit+':'+p]).replace(b'\r\n',b'\n')
        assert data==lf(root/p)
        put(w/k,data)
    code=(w/'x44/probe.py').read_text()
    old="work=Path('build/worker/x44').resolve()"
    assert code.count(old)==1
    old_argv=sys.argv
    try:
        sys.argv=['probe.py',str(tree.parent),'verify','trial1']
        exec(compile(code.replace(old,'work=kit.resolve()'),'probe.py','exec'),dict(__file__=str(root/'docs/coordination/work/x44/probe.py'),kit=kit))
    finally:sys.argv=old_argv
receipt=read(where/'x44/receipt.json')
assert len(receipt['inputs'])==40 and all(sha((tree/k).read_bytes())==v for k,v in receipt['inputs'].items())
unit=lf(where/'x44/unit.c')
assert unit.endswith(b'\n') and sha(unit[:-1]+b'\r\n')==receipt['unit']
assert receipt['outputs']['run.rc']==receipt['outputs']['build.rc']==sha(b'0')
# Compare the actual CGAME inputs, where the effective source files come from A38.
client=read(where/'audio-a38/RESULT.json')['inputs']
retained=Path('docs/optimization/native-game-runtime/evidence/iteration-0655')
prev=runpy.run_path(str(retained/'prepare.py'),run_name='verify')
v=prev['computed']['cgame']
def effective(k):
    key='src/'+k
    data=v[key] if key in v else lf(prev['cbase']/prev['bindings']['cgame'][key]['origin'])
    if sha(data)!=client[key]['sha256']:
        raise ValueError(k)
    return data
different=[]
for k in receipt['inputs']:
    if 'src/'+k not in client:continue
    if effective(k)!=lf(tree/k):different.append(k)
assert sorted(different)==['cgame/cg_cod1_face_unmounted_actor.inc','qcommon/cod1_actor_generic_tree14.h','qcommon/cod1_actor_source_pose14.h']
def function(text,sig):
    assert text.count(sig)==1
    i=text.index(sig)
    return text[i:text.index(b'\n}',i)+2]
face=different[0]
blend=b'static void CG_BlendActorPose('
assert function(effective(face),blend)==function(lf(tree/face),blend)
for k in ('qcommon/cod1_actor_source_pose_payload14.h','qcommon/cod1_actor_prone_pose_apply14.h','cgame/cg_cod1_source_pose.inc','cgame/cg_cod1_shared_pose.inc','game/source_pose_wire.h'):
    assert effective(k)==lf(tree/k)
codec=w.parent/'iteration-0653/candidate-src/src/qcommon/msg.c'
assert lf(codec)==lf(tree/'qcommon/msg.c') and sha(codec.read_bytes())==read(where/'TRANSFER.json')['codec']['source']['sha256']
entry=read(w/'ENTRY.json')
trial=read(w/'PAIR.json')['trial']
log=(Path('build/native-campaign-runtime')/trial/'profile/main/console.log').read_bytes()
assert sha(log)==entry['private_hashes']['console.log']['sha256']
unpack=runpy.run_path(str(where/'phase.py'))['unpack']
server,client_words=[unpack(log.splitlines(True),x) for x in (b'S',b'C')]
count=Counter()
for item in entry['measures']['wire']['different']:
    key=tuple(item[k]for k in ('slot','gen','tick'))
    x,y=[t[key][7:]for t in (server,client_words)]
    assert len(x)==len(y)==190 and x[:186]==y[:186] and x[187:]==y[187:]
    assert x[181:186]==[0x3f800000,0,0,0,0x3f800000]
    assert x[186]==0x80000000 and not y[186]
    assert x[4:6]==y[4:6] and item['indices']==[140+25+21]
    count[key[0]]+=1
assert set(count)=={141,220,221,222,223,224,225} and set(count.values())=={1}
result=dict(commit=commit,verified_inputs=len(receipt['inputs']),drivers={k:sha(lf(where/k))for k in files},interval=sha(log),
            effective_file_differences=sorted(different),blend=sha(function(effective(face),blend)),unmodified_payload_and_controller=True,
            active_controller_slots=sorted(count),field=186,axis='tag_origin Z',server_negative_zero=7,client_positive_zero=7,
            synthetic_blends=909,numerical_test_only=True,full_cgame_equivalence=False,packet_bit_trace=False)
put(w/'CONTROLLER.json',(json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
print('X44 active controller axis vertical in seven keys, numeric tests synthetic, CGAME full files differing',different)
