"""Recompose the two accepted Training contracts using this pair's actual sources."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path.cwd()
w=ROOT/'build/native-game-runtime/iteration-0594'
D=ROOT/'docs/optimization/native-game-runtime/evidence'
frozen=w.parent/'iteration-0301/candidate-final'
sys.path.insert(0,str(ROOT/'tools/tests'))
from run_actor_setanim_transaction_test import base
body=base.function
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def prior(n,f):
    p=D/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def text(f):return f.read_text(encoding="utf-8-sig")
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
def put(p,t):
    b=t.encode()
    if __name__=='verify':assert p.read_bytes()==b,p
    elif not p.exists() or p.read_bytes()!=b:p.write_bytes(b)
assert json.loads((frozen/"report.json").read_bytes())['status']=='PASS'
prone_proof=prior(331,'GAME_AND_COMPONENTS.json')
course_proof=json.loads(prior(334,'COURSE_RETIREMENT.json'))['plain_and_asan'][0]
def prone_case(out,s,candidate):
    h=s/'game/gsc_host'
    for f in frozen.glob('*.inc'):
        if f.name in ['phase_fixture.inc','setanim_ActorGenericTransactionCore.inc','setanim_ActorGenericTransaction.inc']:continue
        col=text(f).replace(ROOT.as_posix()+'/src/',s.as_posix()+'/')
        if f.name=='phase_command_actual.inc':
            assert text(h/'g_cod1_actor_phase_command.inc').strip() in col
        put(out/f.name,col)
    core=text(h/'g_cod1_actor_generic_host.inc')
    prone=text(h/'g_cod1_actor_active_prone.inc')
    f=body(core,"static int ActorGenericTransactionCore(")
    g=body(core,"static int ActorGenericTransaction(")
    put(out/'setanim_ActorGenericTransactionCore.inc',f+'\n')
    put(out/'setanim_ActorGenericTransaction.inc',g+'\n')
    t=text(frozen/'phase_fixture.inc')
    assert pin(t.encode())['sha256'] in prone_proof
    a='int(*mutate)(C1GARecord*,void*),void *user){int ok;SAD_ENTER(SAD_RESIDUAL);'
    b='ok=SAOriginalCore(ref,runtime,catalog,now,borrowed,bytes,error,cap,current,ctx,mutate,user);'
    if candidate:
        t=sub(t,a,a.replace("void *user)","void *user,int vmAnimationCommand)"))
        t=sub(t,b,b.replace("mutate,user);","mutate,user,vmAnimationCommand);"))
    decl=body(core,'static int ActorGenericBinding(').split('{',1)[0].rstrip()+';'
    anchor='static int ActorFaceMutate(C1GARecord*r,void*user){'
    t=sub(t,anchor,decl+'\n'+anchor)
    # Redirect the helper's relative includes as well as the generated absolute ones.
    tool=ROOT/'tools/tests/actor_float_query_test.c'
    parts=text(tool)
    assert parts.count('"../../src/')==8
    put(out/'actor_float_query_actual.inc',parts.replace('"../../src/','"'+s.as_posix()+'/'))
    t=sub(t,tool.as_posix(),'actor_float_query_actual.inc')
    runtime=text(h/'g_cod1_native_thread_frame.inc')
    assert body(runtime,'int G_Cod1GscActorReadPhase(').strip() in text(out/'phase_context_actual.inc')
    put(out/'phase_fixture.inc',t.replace(ROOT.as_posix()+'/src/',s.as_posix()+'/'))
    typedef=prone[prone.index("typedef struct {c1apr14State_t"):prone.index("static void ActorProneRead")]
    apply=body(prone,"static int ActorProneApply(")
    if candidate:
        for unit in (f,g,apply):assert pin(unit.encode())['sha256'] in prone_proof
    put(out/'prone_apply_actual.inc','#include "bg_cod1_active_prone14.h"\n'+typedef+apply+'\n')
    case=prior(331,'prone_command_test.c')
    case=sub(case,'if(fault==1)cod1FaceFrames[0].open=1;',"""if(fault==1)cod1FaceFrames[0].open=1;
 if(fault==4)++cod1FaceFrames[0].lease.entity.generation;
 if(fault==5)++cod1FaceFrames[0].frame;
 if(fault==6)++cod1FaceFrames[0].gameFrame;
 if(fault==7)++cod1FaceFrames[0].identity;
 if(fault==8)++level.previousTime;""")
    case=sub(case,'ProneCase(mode,1,1,3,0);',"""ProneCase(mode,1,1,3,0);
  for(int fault=4;fault<=8;fault++)ProneCase(mode,1,1,fault,0);
  ProneCase(mode,0,1,0,1);""")
    if not candidate:
        case=sub(case,'ActorProneApply,&change,scriptCall)','ActorProneApply,&change)')
        case=sub(case,'if(fault==2)CHECK(callback.calls==2);','if(fault==2)CHECK(callback.calls==1);')
        case=sub(case,'ProneCase(mode,1,1,0,1);','ProneCase(mode,1,1,0,0);')
        case=sub(case,'late_revocation_atomic=1','rejected_before_recheck=1')
    case=sub(case,'PRONE_COMMAND_RESULT cases=%u','PRONE_COMMAND_RESULT previous_script='+str(int(candidate))+' cases=%u')
    put(out/'prone.c',case)
def retired_case(out,s):
    h=s/'game/gsc_host'
    boot=text(h/'g_cod1_actor_bootstrap_host.inc')
    tx=text(h/'g_cod1_entity_delete_transaction.inc')
    receipts=text(h/'g_cod1_actor_delete_receipts.inc')
    selector=text(h/'g_cod1_training_turret_host.inc')
    course=text(h/'g_cod1_turret_host.inc')
    runtime=text(h/'g_cod1_native_thread_frame.inc')
    i=course.index("typedef struct {\n unsigned next,count,stage;")
    j=course.index("} CourseClockCursor;",i)+len("} CourseClockCursor;")
    units={
        "retirement_receipt_actual.inc":[body(boot,"static int Cod1ActorDeleteAuthorized("),body(tx,"int G_Cod1EntityDeleteRetiredIdentity("),
            body(receipts,"int G_Cod1ActorBootstrapReadCommittedDelete("),body(selector,"static int GscTestReadPlacedRetirement("),
            body(selector,"int FoleySameBucketRetirement(")],
        "course_cursor_actual.inc":[course[i:j]],
        "course_steps_actual.inc":[body(course,"static int TrainingCourseClockStepsCore("),body(course,"static int TrainingCourseClockSteps("),
            body(course,"int TrainingCourseClocksBeforeVmSlice(")],
        "course_entry_actual.inc":[body(runtime,"static int FoleyPrivateBeforeVm(")],
    }
    for name,pieces in units.items():
        data='\n'.join(pieces)+'\n'
        assert pin(data.encode())==course_proof['components'][name],name
        put(out/name,data)
    code=prior(334,'course_retirement_test.c')
    code=sub(code,'    epoch=9;level.time=2950;',"""    memset(cod1ActorByEntity,0,sizeof(cod1ActorByEntity));
    memset(cod1SentientByEntity,0,sizeof(cod1SentientByEntity));
    cod1ActorPrefixBusy=0;epoch=9;level.time=2950;""")
    code=sub(code,'static int expired_once(void)', 'static int after_instructor(void){return ++expiry==3;}\nstatic int expired_once(void)')
    put(out/'course.c',sub(code,'    puts("COURSE_RETIREMENT_RESULT cases=12 producer=controlled receipt_and_cursor=actual");',"""    reset(1);CHECK(G_Cod1ActorBootstrapReadCommittedDelete(&actor,55,&out));cod1ActorByEntity[actor.slot]=1;CHECK(!entry(0,NULL)&&!runnerBegin);
    reset(1);CHECK(G_Cod1ActorBootstrapReadCommittedDelete(&actor,55,&out));cod1SentientByEntity[actor.slot]=1;CHECK(!entry(0,NULL)&&!runnerBegin);
    reset(1);CHECK(G_Cod1ActorBootstrapReadCommittedDelete(&actor,55,&out));cod1ActorDeletes[0].receipt.transaction=0;CHECK(!entry(0,NULL)&&!runnerBegin);
    reset(1);CHECK(G_Cod1ActorBootstrapReadCommittedDelete(&actor,55,&out));cod1ActorPrefix.closed=1;CHECK(!entry(0,NULL)&&!runnerBegin);
    reset(1);CHECK(G_Cod1ActorBootstrapReadCommittedDelete(&actor,55,&out));cod1ActorPrefixBusy=1;CHECK(!entry(0,NULL)&&!runnerBegin);
    reset(1);CHECK(G_Cod1ActorBootstrapReadCommittedDelete(&actor,55,&out));gscTestTurret.instructorResolved=0;CHECK(!entry(0,NULL)&&!runnerBegin);
    reset(0);CHECK(entry(0,after_instructor)==2&&instructorSteps==1&&runnerBegin==1&&!runnerEnd);
    cod1ActorPrefix.rows[0].retired=1;cod1ActorDeletes[0].state=COD1_ACTOR_DELETE_RETIRED;
    cod1ActorDeletes[0].notified=1;g_entities[actor.slot].inuse=0;
    CHECK(entry(1,expired_once)==1&&runnerBegin==1&&runnerEnd==1&&instructorSteps==1);
    CHECK(!gscTestTurret.instructorDeleteTransaction);
    level.time+=50;CHECK(entry(0,NULL)==1&&runnerEnd==2&&instructorSteps==1&&gscTestTurret.instructorDeleteTransaction==51);
    reset(0);CHECK(entry(0,after_instructor)==2);g_entities[actor.slot].inuse=0;
    CHECK(!entry(1,after_instructor)&&runnerBegin==1&&!runnerEnd);
    puts("COURSE_RETIREMENT_RESULT cases=20 producer=controlled receipt_and_cursor=actual");"""))
for name,base_path in [('control',w.parent/'iteration-0592'),('candidate',w)]:
    folder=w/name
    if __name__!='verify':folder.mkdir(exist_ok=True)
    s=base_path/'candidate-src/src'
    prone_case(folder,s,name=='candidate')
    if name=='candidate':retired_case(folder,s)
print('Components prepared from the two exact candidates')
