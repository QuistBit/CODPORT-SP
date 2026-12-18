"""Build a native-only continuation fixture from verified A59 and Git text."""
from pathlib import Path
import hashlib, json, subprocess, sys
if not __debug__:
    raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
prior,inputs,d=map(Path,sys.argv[1:])
h=lambda b:hashlib.sha256(b).hexdigest()
rev='3783b4f67fa11f67f9269726a6442b6203378b70'
source={}
for n,target in json.loads((here/'pins.json').read_bytes()).items():
    b=subprocess.check_output(['git','show',rev+':'+n])
    assert h(b)==target
    source[Path(n).name]=b
subprocess.run([sys.executable,'-I','-B',here.parent/'audio-a59/stage.py',prior,inputs,d],
               stdout=subprocess.PIPE,check=True)
host=d/'src/game/gsc_host'
for n in ('cod1_xanim_clock.h','g_cod1_face_frame_workspace45.h'):
    (host.parent.parent/'qcommon'/n if n.startswith('cod1') else host/n).write_bytes(source[n])
def lines(name,a,b):
    return b''.join(source[name].splitlines(True)[a-1:b])
f=lambda a,b:lines('g_cod1_actor_face_frame.inc',a,b)
l=lambda a,b:lines('g_cod1_actor_locomotion_resources.inc',a,b)
def idle():
    # Keep only the real quiescent branch. Refuse all controller grants.
    a=lambda i,j:lines('g_cod1_actor_controller_animation.inc',i,j)
    c=lambda i,j:lines('g_cod1_actor_scripted_controller.inc',i,j)
    return (b'typedef struct {int busy;} C1ControllerAnimationOperation;\n'
            b'typedef struct {int busy;} C1ControllerOperation;\n'
            b'static C1ControllerOperation cod1ControllerOperation;\n'
            b'static int ActorControllerProviderDeny(void){return 0;}\n'
            +a(22,23)+b' return 0;\n}\n'+c(65,67)+c(69,69)+b' else return 0;\n'
            +c(71,71)+b' return 0;\n}\n')
# Clock profiling only reads timing and updates counters, omitted in the fixture.
lo=source['g_cod1_actor_locomotion_resources.inc']
decode=lo[lo.index(b'static int ActorLocomotionDecodeFrame('):lo.index(b'static int ActorLocomotionFrameAdvance(')]
assert decode.startswith(b'static int ActorLocomotionDecodeFrame')
clock=(b'#include "../../qcommon/cod1_xanim_clock.h"\n'+idle()+decode+
       l(450,452)+l(456,456)+l(460,462)+f(308,316)+f(333,390)+f(407,410)+f(433,507)+
       f(533,537)+b' else abort();\n'+f(544,545)+f(563,573)+b' abort();\n'+f(593,594))
assert clock.count(b'C1XAnimStep(')==clock.count(b'C1XAnimBegin(')==1
p=d/'test.c'
text=p.read_bytes().split(b'static void Action59(')[0]
text=text.replace(b'static struct {int busy;} cod1ControllerAnimation;',b'')
text=text.replace(b'#include "src/game/gsc_host/owner.inc"',b'typedef struct {int busy;} C1ControllerAnimationOperation;\nstatic C1ControllerAnimationOperation cod1ControllerAnimation;\n#include "src/game/gsc_host/owner.inc"\n#include "src/game/gsc_host/clock61.inc"')
(host/'clock61.inc').write_bytes(clock.replace(b'typedef struct {int busy;} C1ControllerAnimationOperation;\n',b''))
# Record the taken branches, including a reset that stores zero over zero.
for k,name in enumerate(('cod1_actor_generic_tree14.h','cod1_actor_aim_weight14.h')):
    header=d/'src/qcommon'/name
    data=header.read_text()
    pos=data.index('static int C1AGT14_SetAnimInner(' if not k else 'static int C1AAW14_SetWeightInner(')
    head,data=data[:pos],data[pos:]
    anchor='if(!sync){'
    assert data.count(anchor)==1
    data=data.replace(anchor,('if(target==282||target==284){unsigned j=target==284;'
                              f'++hits61[{k}][j];sync61[j]=sync;'
                              '}'+anchor))
    for j,key in enumerate(('target','sync')):
        anchor='{stage['+key+'].phase=stage['+key+'].oldPhase=0;'
        assert data.count(anchor)==1
        data=data.replace(anchor,'{if(target==282||target==284)++reset61['+str(k)+'][target==284]['+str(j)+'];'+anchor[1:])
    header.write_bytes((head+data).encode())
p.write_bytes(b'static unsigned hits61[2][2],reset61[2][2][2],sync61[2];\n'+text+(here/'cases.c').read_bytes())
print(json.dumps({p.relative_to(d).as_posix():h(p.read_bytes()) for p in sorted(d.rglob('*')) if p.is_file()}))
