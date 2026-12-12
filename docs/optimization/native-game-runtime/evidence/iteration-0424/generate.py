from pathlib import Path
import hashlib,json
d=Path("docs/optimization/native-game-runtime/evidence")
old=d/'iteration-0423'
w=Path('build/native-game-runtime/iteration-0424')
base=w.parent/'iteration-0423'
src=base/'candidate-src/src'
here=Path(__file__).resolve().parent
def read(p):return p.read_text(encoding="utf-8-sig")
def emit(name,data):
    if isinstance(data,str):data=(data.rstrip()+'\n').encode()
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
def span(s,a,b=''):
    p=s.index(a)
    return s[p:s.index(b,p) if b else s.index('\n}',p)+2]
def body(name,a,b=''):return span(read(src/'game/gsc_host'/('g_cod1_'+name+'.inc')),a,b)
def actor(name,a,b=''):return body('actor_'+name,a,b)
def change(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
extract=read(old/'extract.py')
exec(extract,{'__name__':'verify'})
for line in extract.splitlines():
    if line.startswith("emit('"):
        filename=line.split("'")[1]
        emit(filename,(base/filename).read_bytes())
emit('inspectB.c',read(old/'inspectB.c'))
cmd=read(old/'join.cmd').replace('0423','0424').replace('G=candidate-src',r'G=..\iteration-0423\candidate-src')
emit('join.cmd',cmd)
emit('placed.inc','\n'.join([
 actor('bootstrap_host','static int Cod1ActorPrefixOwner(void){','static int Cod1ActorPrefixHeaderCurrent('),
 actor('bootstrap_host','int G_Cod1ActorBootstrapPlacedMatch('),
 actor('scripted_prefix','static int FreshBootstrapTarget(')]))
emit('runner.inc','\n'.join([
 actor('generic_host','int G_Cod1ActorGenericPresent('),
 actor('generic_host','int G_Cod1ActorGenericFrame('),
 actor('locomotion_select','static int ActorLocomotionAnimationScope('),
 body('turret_host','static int CourseClockRunner(')]))
emit('role.inc','\n'.join([
 body('training_turret_host','static int TrainingRunnerIndex('),
 body('training_turret_host','static int TrainingNoteOwner(')]))
emit('accept.inc',actor('xanim','static void ActorXAnimAcceptMetadata('))
face=lambda a,b='':actor('face_frame',a,b)
emit('advance.inc','\n'.join([
 actor('generic_host','static int ActorGenericDt('),
 face('static int ActorFrameCadence('),
 actor('locomotion_resources','static int ActorLocomotionKernel46(','static int ActorLocomotionDecodeFrame('),
 actor('locomotion_resources','static int ActorLocomotionFrameAdvance('),
 actor('locomotion_resources','static int ActorXAnimFrameAdvance('),
 face('static int ActorXAnimFrameStart(','static int ActorReserveClock('),
 face('static int ActorXAnimFrameCommit(','static int ActorFaceClockCommit('),
 face('static int ActorFaceClockCommit(','static int ActorFaceFrameAdvanceLeaf('),
 face('int G_Cod1ActorFaceFrameStep(','static void ActorFaceFramePoison('),
 face('static void ActorFaceFramePoison(','int G_Cod1ActorFaceFrameDrain('),
 face('int G_Cod1ActorFaceFrameDrain('),
 body('turret_host','static const cod1ActorFaceNote_t *foleyDelivering;','static int MoodyIdleTree('),
 body('training_turret_host','int FoleySessionQueueFrameNote(')]))
p=read(old/'physical.c')
p=p[:p.index('static c1atl14Node_t *tree;')]+p[p.index('#include "cod1_xanim_clock.h"'):p.index('static void ordinaryWatch(')]+p[p.index('void setup('):p.index('void observe(')]
p=change(p,'#define FreshBootstrapTarget(l) ((l)->serial==901||(l)->serial==902)','')
p=change(p,'#include "record.inc"',read(here/'bootstrap.inc')+'\n#include "record.inc"')
p=change(p,'loadClock();chooseClock(n);','placed();loadClock();chooseClock(n);')
p=change(p,'#define ActorXAnimAcceptMetadata(a,b) abort()','')
p=change(p,'#include "sparse.inc"','#include "sparse.inc"\n#include "accept.inc"')
p=change(p,'static c1anm14Metadata_t bank','static unsigned target;\nstatic c1anm14Metadata_t bank')
p=change(p,'first=NULL;tree=NULL;','first=NULL;')
p=change(p,'original=allocs;','')
p=change(p,'else if(n>=33)stopSetup(n);','')
p=change(p,'uint64_t revision;} cod1FaceResources;', 'uint64_t revision;c1anm14Metadata_t metadata[1];} cod1FaceResources;')
p=change(p,'#define trap_Cvar_VariableIntegerValue(k) 1','#define trap_Cvar_VariableIntegerValue(k) 0')
p=change(p,'level.time=n==32?17050:17100;','level.time=17100;level.framenum=0;')
emit("physical.c",p+read(here/'probe.inc').replace('abort(),0','fprintf(stderr,"unexpected path line %d case %d\\n",__LINE__,scenario),exit(4),0'))
s=read(old/'integrate.c')
s=change(s,'extern void observe(void),setup(int,uint64_t,uint64_t),finish(int);',
'''extern void setup(int,uint64_t,uint64_t);
extern void advance(void*,uint64_t,uint64_t);
extern void cleanup(void);''')
s=change(s,' if(scenario>=20&&r->slot==145)observe();','')
s=change(s,span(s,' if(scenario>=55){',' strcat(source,"}\\n#using_animtree'),read(here/'wait.inc')+'\n')
s=change(s,span(s,' for(when=17050',' CHECK(assoc==1'),''' for(when=17050;when<=17300&&s->view.state==GSC_SESSION_RUNNING;when+=50){
  CHECK(gsc_session_r237_frame_begin(s,id,when,&gen,error,sizeof(error)));
  if(when==17150)advance(s,id,gen);
  CHECK(gsc_session_r237_run_current_bucket(s,id,gen,error,sizeof(error)));
  CHECK(gsc_session_r237_advance_exclusive(s,id,gen,error,sizeof(error)));
 }
 CHECK(s->view.state==GSC_SESSION_COMPLETED);cleanup();
 printf("vm=%d case=%d done=%d roles=%d\\n",backend,scenario,when-50,observations);
''')
s=change(s,'scenario=0;scenario<66','scenario=66;scenario<74')
s=change(s,'for(scenario=66;scenario<74;scenario++)run();','for(scenario=66;scenario<74;scenario++)for(int k=0;k<2;k++){extern void selectTree(int); selectTree(k);run();}')
s=change(s,'CHECK(guards>0);','')
emit("integrate.c",s.replace('abort();','{fprintf(stderr,"unselected VM line %d case %d\\n",__LINE__,scenario);exit(3);}'))
