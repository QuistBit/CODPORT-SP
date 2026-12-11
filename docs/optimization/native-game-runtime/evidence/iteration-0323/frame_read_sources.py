"""Compose the typed empty-queue FrameRead proposal with E0324."""
import difflib
import importlib.util
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
PREVIOUS=DOCS/"iteration-0322"
sys.path.insert(0,str(PREVIOUS))
import task_index_sources as indexed
HOST=indexed.parent.HOST
VM=indexed.VM
FRAME=HOST+"g_cod1_actor_face_frame.inc"
WORKSPACE=HOST+"g_cod1_face_frame_workspace45.h"
LOOK=indexed.parent.early.parent.LOOK
ENTITY=HOST+"g_cod1_entity_host.c"
SPATIAL=VM+"gsc_vm_spatial_natives.inc"


def all_sources(observe=False):
    files=indexed.all_sources(observe)

    def update(name,old,new,count=1):
        content=files.get(name)
        if content is None:
            content=(ROOT/name).read_text(encoding="utf-8")
        assert content.count(old)==count,(name,old[:120],content.count(old))
        files[name]=content.replace(old,new)

    update(FRAME,"} C1FaceFrame;\nstatic int ActorLocomotionFrameAdvance(",
        """} C1FaceFrame;

_Static_assert(offsetof(C1FaceFrame,notes)+sizeof(((C1FaceFrame*)0)->notes)==sizeof(C1FaceFrame),
 "FrameRead metadata must precede the entire queue payload");

static size_t ActorFaceFrameSnapshotBytes(int poseOnly){
 return poseOnly?offsetof(C1FaceFrame,notes):sizeof(C1FaceFrame);
}

static int ActorFaceFrameSnapshotTake(C1FaceFrame*saved,const C1FaceFrame*live,int poseOnly){
 if(poseOnly&&(live->count||live->nextNote))return 0;
 memcpy(saved,live,ActorFaceFrameSnapshotBytes(poseOnly));
 return 1;
}

static int ActorFaceFrameSnapshotCurrent(const C1FaceFrame*saved,const C1FaceFrame*live,int poseOnly){
 return R242ExactATRBytesEqual(live,saved,ActorFaceFrameSnapshotBytes(poseOnly));
}

static int ActorLocomotionFrameAdvance(""")
    update(FRAME,
        """ C1FaceFrame frame;cod1ActorRecord_t*actor;gentity_t*entity;
 uint64_t epoch,faceRevision,scriptedRevision;int now;const GscEntityRef*borrowed;int(*current)(void*);void*ctx;
} C1FaceFrameCall;""",
        """ cod1ActorRecord_t*actor;gentity_t*entity;
 uint64_t epoch,faceRevision,scriptedRevision;int now,poseOnly;const GscEntityRef*borrowed;int(*current)(void*);void*ctx;
 C1FaceFrame frame;
} C1FaceFrameCall;
_Static_assert(offsetof(C1FaceFrameCall,frame)+sizeof(C1FaceFrame)==sizeof(C1FaceFrameCall),
 "The frame must end the private workspace");""")
    update(WORKSPACE,"static C1FaceFrameCall *ActorFaceFrameAllocate(void){",
        "static C1FaceFrameCall *ActorFaceFrameAllocate(int poseOnly){")
    update(WORKSPACE," memset(&a->call,0,sizeof(a->call));",
        """ memset(&a->call,0,offsetof(C1FaceFrameCall,frame)+ActorFaceFrameSnapshotBytes(poseOnly));
 a->call.poseOnly=poseOnly;""")
    update(FRAME,"R242ExactATRBytesEqual(cod1FaceFrames+c->lease.actorIndex,&c->frame,sizeof(c->frame))",
        "ActorFaceFrameSnapshotCurrent(&c->frame,cod1FaceFrames+c->lease.actorIndex,c->poseOnly)")
    update(FRAME,"static C1FaceFrameCall *ActorFaceFrameBorrow(const GscEntityRef *input,int now,int(*current)(void*),void *ctx){",
        "static C1FaceFrameCall *ActorFaceFrameBorrow(const GscEntityRef *input,int now,int(*current)(void*),void *ctx,int poseOnly){")
    update(FRAME," c=ActorFaceFrameAllocate();"," c=ActorFaceFrameAllocate(poseOnly);")
    old=" c->frame=cod1FaceFrames[c->lease.actorIndex];"
    new=" if(!ActorFaceFrameSnapshotTake(&c->frame,cod1FaceFrames+c->lease.actorIndex,poseOnly))goto refused;"
    if observe:
        old+="E0324_ADD(frameMetadataBytes,sizeof(c->frame));"
        new+="\n E0324_ADD(frameMetadataBytes,ActorFaceFrameSnapshotBytes(poseOnly));"
    update(FRAME,old,new)
    update(FRAME," return ActorFaceFrameBorrow(input,now,current,ctx);",
        " return ActorFaceFrameBorrow(input,now,current,ctx,0);")
    update(FRAME," c=ActorFaceFrameBorrow(input,now,current,ctx);",
        " c=ActorFaceFrameBorrow(input,now,current,ctx,1);")
    update(FRAME,
        """/* Only a typed synchronous ASB read enters here. The workspace and fences
 * are shared with the clock path. This entry cannot consume a frame permit. */""",
        """/* The typed ASB borrow keeps the complete metadata and requires an
 * empty notification queue. The clock entry keeps its full payload snapshot
 * and is the only one with frame-permit authority. */""")

    if observe:
        observe_callbacks(files,update)
    return files


def observe_callbacks(files,update):
    update(LOOK,'int G_Cod1DiagPartialEyeEnabled(void){return trap_Cvar_VariableIntegerValue("g_cod1DiagPartialEye")==7;}',
        '''int G_Cod1DiagPartialEyeEnabled(void){
 const int mode=trap_Cvar_VariableIntegerValue("g_cod1DiagPartialEye");
 return mode==7||mode==11||mode==12;
}''')
    update(FRAME,'''static int ActorFaceFrameReadCurrent(C1FaceFrameCall *c){
 E0324_ADD(frame,1);
 return c->current(c->ctx)==1 && ActorFaceFrameFence(c);
}''',
        r'''static int ActorFaceFrameReadCurrent(C1FaceFrameCall *c){
 static uint64_t perturbedEpoch;
 int accepted;
 E0324_ADD(frame,1);
 if(c->current(c->ctx)!=1)return 0;
 if(c->poseOnly&&cod1EyeWork.active&&cod1EyeWork.controller&&
    c->epoch!=perturbedEpoch&&trap_Cvar_VariableIntegerValue("g_cod1DiagPartialEye")==11){
  C1FaceFrame*f=cod1FaceFrames+c->lease.actorIndex;
  perturbedEpoch=c->epoch;
  /* Controlled callback-edge perturbation, never an issued notification. */
  f->count=1;
  accepted=ActorFaceFrameFence(c);
  f->count=0;
  G_Printf("[E0325 QUEUE] target=%u tick=%d injected_count=1 restored_count=%u cursor=%u accepted=%d snapshot_bytes=%u\n",
   c->owner.slot,c->now,f->count,f->nextNote,accepted,(unsigned)ActorFaceFrameSnapshotBytes(c->poseOnly));
  return accepted;
 }
 return ActorFaceFrameFence(c);
}''')
    update(LOOK,"static int ActorEyeComplete(",
        r'''static struct {
 cod1ActorLease_t target;
 C1ActorEyeCache cache;
 uint64_t serial,generation;
 int now,active,fired;
} cod1FrameReadLate;

static void ActorFrameReadLateArm(const C1ALEyeSnapshot*s){
 const C1ActorPoseRead*read=&s->read;
 const cod1ActorLease_t*lease=&s->cache.lease;
 if(trap_Cvar_VariableIntegerValue("g_cod1DiagPartialEye")!=12||cod1FrameReadLate.serial||
    !read->readIteration||read->sourceRevision||s->observeOnly||
    ActorRefEqual(&lease->entity,&read->controller.controller.owner))return;
 cod1FrameReadLate.target=*lease;
 cod1FrameReadLate.cache=cod1ActorEyes[lease->actorIndex];
 cod1FrameReadLate.serial=s->lookSerial;cod1FrameReadLate.now=s->cache.tick;
 cod1FrameReadLate.generation=read->controller.generation;
 G_Printf("[E0325 STAGED] target=%u tick=%d\n",lease->entity.slot,s->cache.tick);
}
int G_Cod1DiagFrameReadLateBegin(const GscEntityRef*ref){
 if(!ref||!cod1FrameReadLate.serial||cod1FrameReadLate.fired||cod1FrameReadLate.active||
    cod1FrameReadLate.now!=level.time||cod1FrameReadLate.serial!=cod1ActorLookOperation.serial||
    !ActorRefEqual(&cod1FrameReadLate.target.entity,ref)||!ActorLeaseValid(&cod1FrameReadLate.target)||
    !cod1ControllerAnimation.readIteration||!cod1ControllerAnimation.vm_running||
    cod1ControllerAnimation.q.frame_generation!=cod1FrameReadLate.generation)return 0;
 cod1FrameReadLate.active=1;return 1;
}
void G_Cod1DiagFrameReadLateEnd(void){cod1FrameReadLate.active=0;}
static void ActorFrameReadLateValidate(const GscEntityRef*ref){
 const cod1ActorLease_t*lease=&cod1FrameReadLate.target;
 if(!cod1FrameReadLate.active||cod1FrameReadLate.fired||!ref||!ActorRefEqual(ref,&lease->entity)||
    !ActorLeaseValid(lease)||!G_Cod1EntitySameAllocation(ref))return;
 cod1FrameReadLate.fired=1;
 ActorFaceFrameRetire(lease->actorIndex,ref);
 G_Printf("[E0325 RETIRED] target=%u row=%d lease=%d\n",ref->slot,
  cod1FaceFrames[lease->actorIndex].selected,ActorLeaseValid(lease));
}
static int ActorEyeComplete(''')
    update(LOOK,' if(s->observeOnly)G_Printf("[E0317 INSPECT_FINAL]',
        r''' if(cod1FrameReadLate.fired&&s->lookSerial==cod1FrameReadLate.serial&&
    ActorRefEqual(&lease->entity,&cod1FrameReadLate.target.entity)){
  const C1ActorEyeCache*cache=cod1ActorEyes+lease->actorIndex;
  G_Printf("[E0325 FINAL] target=%u reply=%d accepted=%d cache_preserved=%d window=%d\n",
   lease->entity.slot,reply!=NULL,ok,!memcmp(cache,&cod1FrameReadLate.cache,sizeof(*cache)),
   ActorControllerAnimationPoseWindow(&read->controller));
 }
 if(s->observeOnly)G_Printf("[E0317 INSPECT_FINAL]''')
    update(LOOK,"   if(!G_Cod1GscSpatialStageCompletion(input,current,ctx,ActorEyeComplete,s,sizeof(*s)))goto done;\n   s=NULL;",
        """   if(!G_Cod1GscSpatialStageCompletion(input,current,ctx,ActorEyeComplete,s,sizeof(*s)))goto done;
   ActorFrameReadLateArm(s);
   s=NULL;""")
    update(ENTITY,"static int EntityValidate( void *user, const GscEntityRef *ref ) {\n    (void)user;",
        """static void ActorFrameReadLateValidate(const GscEntityRef*);
static int EntityValidate( void *user, const GscEntityRef *ref ) {
    (void)user;
    ActorFrameReadLateValidate(ref);""")
    update(SPATIAL,"int kind,finished,ok,j,taskIndex,status=0,measure=0;",
        "int kind,finished,ok,j,taskIndex,status=0,measure=0,trackedOutput=0;unsigned char before[sizeof(Value)];")
    update(SPATIAL,"    E0324_SET(controller,dispatch.receipt.controller.actor_serial!=0);",
        """    E0324_SET(controller,dispatch.receipt.controller.actor_serial!=0);
    trackedOutput=measure&&dispatch.receipt.controller.actor_serial&&out;
    if(trackedOutput)memcpy(before,out,sizeof(before));""")
    update(SPATIAL,"    if(measure){\n        const C1EyeWork *w=&cod1EyeWork;",
        r'''    if(trackedOutput&&!status){
        fprintf(stderr,"[E0325 VM] target=%u untouched=%d\n",expected.receiver.slot,!memcmp(out,before,sizeof(before)));
        fflush(stderr);
    }
    if(measure){
        const C1EyeWork *w=&cod1EyeWork;''')
    update(SPATIAL,"static int spatial_native_invoke(GscRuntime *r,const Value *receiver,int descriptor,",
        """int G_Cod1DiagFrameReadLateBegin(const GscEntityRef*);
void G_Cod1DiagFrameReadLateEnd(void);
static int spatial_native_invoke(GscRuntime *r,const Value *receiver,int descriptor,""")
    update(SPATIAL,"    finished=entity_method_finish(r,&expected.receiver,line);\n    if(finished>=0&&argc)finished=entity_method_finish(r,&expected.other,line);\n    if(finished<0){status=finished==-2;goto done;}",
        """    {
        const int report=dispatch.complete&&G_Cod1DiagFrameReadLateBegin(&expected.receiver);
        finished=entity_method_finish(r,&expected.receiver,line);
        if(report)G_Cod1DiagFrameReadLateEnd();
    }
    if(finished>=0&&argc)finished=entity_method_finish(r,&expected.other,line);
    if(finished<0){status=finished==-2;goto done;}""")


def write_increment(path):
    before=indexed.all_sources()
    changes=[]
    for name,text in all_sources().items():
        old=before.get(name)
        if old is None:
            old=(ROOT/name).read_text(encoding="utf-8")
        changes+=difflib.unified_diff(old.splitlines(True),text.splitlines(True),fromfile="a/"+name,tofile="b/"+name)
    path.write_text("".join(changes),encoding="utf-8",newline="\n")


if __name__=="__main__":
    observe="--observer" in sys.argv
    if observe:
        sys.argv.remove("--observer")
    if sys.argv[1]=="--increment":
        write_increment(Path(sys.argv[2]))
    else:
        selected=all_sources(observe)
        if sys.argv[1]=="build":
            del sys.argv[1]
            sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
            runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
        else:
            indexed.parent.early.parent.parent.earlier.previous.previous.initial.prior.prior.prior.write_patch(Path(sys.argv[1]),selected)
