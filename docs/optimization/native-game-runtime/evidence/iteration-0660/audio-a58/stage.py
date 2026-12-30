from pathlib import Path
import sys, json, contextlib, io, re
here = Path(__file__).resolve().parent
a57 = here.parent/'audio-a57'
sys.path.insert(0,str(a57))
from prepare import prepare, REV, sha, git

root = Path(sys.argv[1]).resolve()
d = Path(sys.argv[2]).resolve()
on = int(sys.argv[3])
assert on in (0,1)
patch = root/'docs/optimization/native-game-runtime/evidence/iteration-0331/prone-command.patch'
assert sha(patch.read_bytes())=='69b639ea93c24e4aa37578bfc6bf6676a6f3617503bf5c652b8e29ccb790c92e'
with contextlib.redirect_stdout(io.StringIO()):
    prepare(root,d,1)

def source(path):
    return git('show',REV+':'+path).decode('latin1')
def host(key):
    return source('src/game/gsc_host/g_cod1_actor_'+key+'.inc')
def once(text,old,new):
    assert text.count(old)==1,old[:120]
    return text.replace(old,new)
files={}
for chunk in patch.read_text().split('--- a/')[1:]:
    path=chunk.splitlines()[0]
    assert chunk.splitlines()[1]=='+++ b/'+path
    orig=(d/path).read_text() if path.endswith('aim_at_pos.inc') else source(path)
    text=orig
    for block in re.split(r'^@@ .*? @@\n',chunk,flags=re.M)[1:]:
        lines=block.splitlines(keepends=True)
        assert all(l[0] in ' +-' for l in lines)
        old=''.join(l[1:] for l in lines if l[0]!='+')
        new=''.join(l[1:] for l in lines if l[0]!='-')
        text=once(text,old,new)
    files[Path(path).stem]=(text if on else orig)
    (d/path).write_bytes(files[Path(path).stem].encode('latin1'))
assert len(files)==4
for name in ['src/game/bg_cod1_actor_prone14.h','src/game/bg_cod1_active_prone14.h',
             'src/qcommon/cod1_actor_may_move14.h','src/qcommon/cod1_actor_check_prone14.h']:
    (d/name).write_bytes(git('show',REV+':'+name))

def fragment(symbol):
    p=d/('setanim_'+symbol+'.inc')
    x=files['g_cod1_actor_generic_host']
    i=x.index('static int '+symbol+'(')
    body=x[i:x.index('\n}',i)+2]
    assert body.splitlines()[0]==p.read_text().splitlines()[0]
    p.write_text(body+'\n')
fragment('ActorGenericTransactionCore')
fragment('ActorGenericTransaction')
path=d/'eye_face_setanim.inc'
x=path.read_text()
for i in [109,110,139,140,141]:
    old=x.splitlines()[i-1]
    assert old.startswith('static ') and ('ActorPhaseCommand' in old or 'ActorFaceFrame' in old)
    x=once(x,old,old.split('{')[0]+';')
if on:
    x=once(x,'void *user){int ok;SAD_ENTER(SAD_RESIDUAL);','void *user,int vmAnimationCommand){int ok;SAD_ENTER(SAD_RESIDUAL);')
    x=once(x,'ok=SAOriginalCore(ref,runtime,catalog,now,borrowed,bytes,error,cap,current,ctx,mutate,user);',
           'ok=SAOriginalCore(ref,runtime,catalog,now,borrowed,bytes,error,cap,current,ctx,mutate,user,vmAnimationCommand);')
x=once(x,'#define ActorGenericTransactionCore SAOriginalCore','static int ActorFaceFrameClosure(const C1GARecord*);\n#define ActorGenericTransactionCore SAOriginalCore')
x=once(x,'ok=SAOriginalCore(', '++entries58;ok=SAOriginalCore(')
path.write_text('static int entries58;\n'+x)
p=d/'eye_head_face_fixture.inc'
p.write_text(once(p.read_text(),'static int ActorFaceFrameClosure(const C1GARecord*r){(void)r;CHECK(0);return 0;}',
                 'static int ActorFaceFrameClosure(const C1GARecord*);'))

def section(key,start,end):
    return '\n'.join(host(key).splitlines()[start-1:end])+'\n'
def add58():
    result=host('phase_command')+'\n'
    result+=section('face_frame',230,231)+' abort();\n}\n'
    result+=section('face_frame',290,299)+' return ok;\n}\n'+section('face_frame',122,139)
    return result
p=d/'src/game/gsc_host/owner.inc'
x=p.read_text()
if on:
    x=once(x, (root/'build/native-game-runtime/iteration-0659/ordinary-src/src/game/gsc_host/g_cod1_actor_aim_at_pos.inc').read_text().split('typedef struct',1)[1],
           files['g_cod1_actor_aim_at_pos'].split('typedef struct',1)[1])
assert x.count('ActorAimApply,m,0);')==on
x+='\n#include "../../qcommon/cod1_actor_may_move14.h"\n'
x+=section('may_move',4,4)+'static int ActorMayMoveHit(int a,int b,C1MayMoveHit*c){abort();}\n'+section('may_move',26,39)
x+=section('check_prone',1,35)
x+='#undef ActorProneInvoke\n'+files['g_cod1_actor_active_prone']
p.write_text(add58()+x)
test=(a57/'test.c').read_text().split('static SASnapshot before57')[0].replace('#include "src/game/gsc_host/owner.inc"','#include "count_forward.h"')
(d/'count_forward.h').write_text('static int writes;\n')
(d/'test.c').write_text('#define PATCHED '+str(on)+'\n'+test+(here/'cases.c').read_text().replace('static int Current58(', '#include "src/game/gsc_host/owner.inc"\nstatic int Current58('))
print(json.dumps({p.relative_to(d).as_posix():sha(p.read_bytes()) for p in sorted(d.rglob('*')) if p.is_file()}))
