"""Run a private scripted GetEye inside a genuine issued partial VM drain."""
import importlib.util
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
previous_file=DOCS/"iteration-0314/foreign_pose_sources.py"
spec=importlib.util.spec_from_file_location("e0316_proposal",previous_file)
previous=importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
VM="src/game/cod1_gsc/"
HOST="src/game/gsc_host/"


def all_sources(inspect=False):
    files=previous.all_sources()
    def replace(name,before,after):
        files[name]=previous.change(files.get(name,(ROOT/name).read_text(encoding="utf-8")),before,after)
    replace(VM+"gsc_session.c",
        "    if(s->owned_wait_delivery_enabled&&!gsc_program_select_owned_wait_delivery(s->program))",
        """    {
        extern int G_Cod1DiagPartialEyeEnabled(void);
        static const char probe[] =
            "probe(target){ source = self geteye(); chosen = target geteye(); return chosen; }";
        if(G_Cod1DiagPartialEyeEnabled()&&
           !gsc_module_compile(s->program,"diag/partial_eye",probe,why,sizeof(why)))
            return session_failed(s,why[0]?why:"diagnostic module refused",err,cap);
    }
    if(s->owned_wait_delivery_enabled&&!gsc_program_select_owned_wait_delivery(s->program))""")
    replace(VM+"gsc_vm_r237_frame_buckets.inc",
        "static int r237_dispatch_task53(GscRuntime *r,Task *chosen,int *budget,uint64_t stamp,GscR237Profile53 *p){",
        """/* Add a single diagnostic child to an actual waiter executing inside the
 * real issued drain. No Runtime phase, owner certificate or clock is forged. */
static int diag_partial_eye(GscRuntime*r,Task*chosen){
 extern int G_Cod1DiagPartialEyeTarget(const GscEntityRef*,uint64_t,GscEntityRef*);
 int module,fn;Value self={0},target={0},result={0};
 if(!r->r243_spatial_bucket_step||!chosen->certificate.serial||!chosen->depth)return 1;
 module=find_module(r->program,"diag/partial_eye");
 if(module<0)return 1;
 fn=find_func(r->program,module,"probe");
 if(fn<0)return rfail(r,0,"partial observer lost its diagnostic function");
 self.kind=V_ENTITY;self.entity=chosen->certificate.owner;
 target.kind=V_ENTITY;
 if(!G_Cod1DiagPartialEyeTarget(&self.entity,r->r237_frame_generation,&target.entity))return 1;
 fprintf(stderr,"[E0317 CHILD] parent=%llu owner=%u target=%u frame=%llu tick=%d bucket=%d open=%d\\n",
   (unsigned long long)chosen->serial,self.entity.slot,target.entity.slot,
   (unsigned long long)r->r237_frame_generation,r->now_ms,r237_bucket(r),r->r237_frame_open);
 fflush(stderr);
 if(!r243_spawn_initial(r,fn,&target,1,&self,0,&result))return 0;
 fprintf(stderr,"[E0317 RETURN] parent=%llu owner=%u target=%u result=%d\\n",
   (unsigned long long)chosen->serial,self.entity.slot,target.entity.slot,result.kind);
 fflush(stderr);
 if(result.kind!=V_VECTOR)return rfail(r,0,"partial observer failed to receive a GetEye vector");
 return 1;
}
static int r237_dispatch_task53(GscRuntime *r,Task *chosen,int *budget,uint64_t stamp,GscR237Profile53 *p){""")
    replace(VM+"gsc_vm_r237_frame_buckets.inc",
        "   if(p&&p->source_breakdown)ok=r55_run_source_breakdown(r,chosen,budget,p);",
        """   if(!diag_partial_eye(r,chosen))ok=0;
   else if(p&&p->source_breakdown)ok=r55_run_source_breakdown(r,chosen,budget,p);""")
    replace(HOST+"g_cod1_actor_look_host.inc",
        "static int ActorEyeInvoke(", """/* Diagnostic reads only the real rows already published by GAME. The
 * selected receiver still travels through the ordinary GetEye dispatch. */
int G_Cod1DiagPartialEyeEnabled(void){return trap_Cvar_VariableIntegerValue("g_cod1DiagPartialEye")==1;}
int G_Cod1DiagPartialEyeTarget(const GscEntityRef*owner,uint64_t generation,GscEntityRef*out){
 static uint64_t epochObserved;
 const C1ControllerAnimationOperation*operation=&cod1ControllerAnimation;
 const C1ActorEyeCache*cache;
 unsigned i,prior=0,current=0,asb=0,cold=0;
 GscEntityRef choice;
 if(!G_Cod1DiagPartialEyeEnabled()||!owner||!out||!operation->readIteration||
    !operation->vm_running||operation->q.frame_generation!=generation||
    !ActorRefEqual(owner,&operation->q.entity)||!ActorControllerAnimationScope(operation)||
    epochObserved==cod1EntityEpoch)return 0;
 epochObserved=cod1EntityEpoch;choice=*owner;
 for(i=0;i<COD1_ACTOR_CAPACITY;i++){
  const cod1ActorRecord_t*a=cod1Actors+i;
  const C1GARecord*r=cod1GenericActors+i;
  const C1FaceFrame*frame=cod1FaceFrames+i;
  cod1ActorLease_t lease;
  if(i==operation->lease.actorIndex||!ActorGoalLease(&a->owner,&lease)||
     !r->used||a->turretMount.mounted||!frame->selected||!frame->scripted||
     frame->open||!frame->done||frame->poisoned||frame->count||frame->nextNote)continue;
  if(r->tick<operation->now){++prior;continue;}
  if(r->tick!=operation->now||frame->tick!=r->tick||
     frame->frame!=generation||frame->gameFrame!=level.framenum||
     r->runtime!=operation->q.runtime_identity)continue;
  ++current;
  if((TrainingJumperAllocation(&a->owner)?ActorJumperSourceTagSelected(r):ActorSourcePoseSelection(r))!=0)continue;
  ++asb;
  cache=cod1ActorEyes+i;
  if(cache->valid&&cache->tick==operation->now&&!memcmp(&cache->lease,&lease,sizeof(lease)))continue;
  if(!cold)choice=a->owner;
  ++cold;
 }
 *out=choice;
 G_Printf("[E0317 ROWS] owner=%u frame=%llu tick=%d prior=%u current=%u asb=%u cold=%u target=%u\\n",
   owner->slot,(unsigned long long)generation,operation->now,prior,current,asb,cold,choice.slot);
 return 1;
}
static int ActorEyeInvoke(""")
    replace(HOST+"g_cod1_actor_look_host.inc",
        " if(hit)memcpy(reply.vector,cache->origin,12);", """ if(cod1ControllerAnimation.readIteration)
  G_Printf("[E0317 EYE] receiver=%u owner=%u frame=%llu tick=%d hit=%d\\n",
   q.receiver.slot,cod1ControllerAnimation.q.entity.slot,
   (unsigned long long)cod1ControllerAnimation.q.frame_generation,c.now,hit);
 if(hit)memcpy(reply.vector,cache->origin,12);""")
    replace(HOST+"g_cod1_actor_look_host.inc",
        "  cod1ActorEyes[lease->actorIndex]=s->cache;\n  ok=1;", """  cod1ActorEyes[lease->actorIndex]=s->cache;
  if(read->readIteration)G_Printf("[E0317 COMMIT] receiver=%u owner=%u frame=%llu tick=%d\\n",
   lease->entity.slot,read->controller.controller.owner.slot,
   (unsigned long long)read->controller.generation,s->cache.tick);
  ok=1;""")
    replace(HOST+"g_cod1_actor_controller_animation.inc",
        "   o->readIteration=iterations;\n   o->vm_running=1;", """   G_Printf("[E0317 PARTIAL] owner=%u frame=%llu tick=%d iteration=%d\\n",
    owner.slot,(unsigned long long)o->q.frame_generation,o->now,iterations);
   o->readIteration=iterations;
   o->vm_running=1;""")
    replace(HOST+"g_cod1_actor_controller_animation.inc",
        "   o->readIteration=0;\n   if(!ok||!ActorControllerAnimationCurrent(o))goto done;", """   o->readIteration=0;
   if(!ok||!ActorControllerAnimationCurrent(o))goto done;
   G_Printf("[E0317 RESUME] owner=%u frame=%llu tick=%d iteration=%d\\n",
    owner.slot,(unsigned long long)o->q.frame_generation,o->now,iterations);""")
    if inspect:
        replace(HOST+"g_cod1_actor_look_host.inc",
            'return trap_Cvar_VariableIntegerValue("g_cod1DiagPartialEye")==1;',
            'return trap_Cvar_VariableIntegerValue("g_cod1DiagPartialEye")>0;')
        replace(VM+"gsc_vm_r237_frame_buckets.inc",
            "static int diag_partial_eye(GscRuntime*r,Task*chosen){",
            """static int diagPartialEyeChild;
int G_Cod1DiagPartialEyeChild(void){return diagPartialEyeChild;}
static int diag_partial_eye(GscRuntime*r,Task*chosen){""")
        replace(VM+"gsc_vm_r237_frame_buckets.inc",
            " if(!r243_spawn_initial(r,fn,&target,1,&self,0,&result))return 0;",
            """ diagPartialEyeChild=1;
 {
  const int ok=r243_spawn_initial(r,fn,&target,1,&self,0,&result);
  diagPartialEyeChild=0;
  if(!ok)return 0;
 }""")
        replace(HOST+"g_cod1_actor_look_host.inc",
            " C1ActorPoseRead read;C1ActorEyeCache cache;uint64_t lookSerial;",
            " C1ActorPoseRead read;C1ActorEyeCache cache;uint64_t lookSerial;int observeOnly;")
        replace(HOST+"g_cod1_actor_look_host.inc",
            """  cod1ActorEyes[lease->actorIndex]=s->cache;
  if(read->readIteration)G_Printf("[E0317 COMMIT] receiver=%u owner=%u frame=%llu tick=%d\\n",
   lease->entity.slot,read->controller.controller.owner.slot,
   (unsigned long long)read->controller.generation,s->cache.tick);
  ok=1;
 }
 free(s);""",
            """  if(s->observeOnly)ok=!memcmp(cod1ActorEyes+lease->actorIndex,&s->cache,sizeof(s->cache));
  else{
   cod1ActorEyes[lease->actorIndex]=s->cache;
   if(read->readIteration)G_Printf("[E0317 COMMIT] receiver=%u owner=%u frame=%llu tick=%d\\n",
    lease->entity.slot,read->controller.controller.owner.slot,
    (unsigned long long)read->controller.generation,s->cache.tick);
   ok=1;
  }
 }
 if(s->observeOnly)G_Printf("[E0317 INSPECT_FINAL] receiver=%u frame=%llu tick=%d cache_preserved=%d\\n",
  lease->entity.slot,(unsigned long long)read->controller.generation,s->cache.tick,ok);
 free(s);""")
        replace(HOST+"g_cod1_actor_look_host.inc",
            " unsigned i,prior=0,current=0,asb=0,cold=0;",
            " unsigned i,prior=0,current=0,asb=0,cold=0,source=0,invalid=0;")
        replace(HOST+"g_cod1_actor_look_host.inc",
            "  cod1ActorLease_t lease;\n  if(i==operation->lease.actorIndex",
            "  cod1ActorLease_t lease;int route;\n  if(i==operation->lease.actorIndex")
        replace(HOST+"g_cod1_actor_look_host.inc",
            "  if((TrainingJumperAllocation(&a->owner)?ActorJumperSourceTagSelected(r):ActorSourcePoseSelection(r))!=0)continue;",
            """  route=TrainingJumperAllocation(&a->owner)?ActorJumperSourceTagSelected(r):ActorSourcePoseSelection(r);
  if(route!=0){if(route>0)++source;else ++invalid;continue;}""")
        replace(HOST+"g_cod1_actor_look_host.inc",
            """ G_Printf("[E0317 ROWS] owner=%u frame=%llu tick=%d prior=%u current=%u asb=%u cold=%u target=%u\\n",
   owner->slot,(unsigned long long)generation,operation->now,prior,current,asb,cold,choice.slot);""",
            """ G_Printf("[E0317 ROWS] owner=%u frame=%llu tick=%d prior=%u current=%u asb=%u source=%u invalid=%u cold=%u target=%u\\n",
   owner->slot,(unsigned long long)generation,operation->now,prior,current,asb,source,invalid,cold,choice.slot);""")
        replace(HOST+"g_cod1_actor_look_host.inc",
            "static int ActorEyeInvoke(", """int G_Cod1DiagPartialEyeChild(void);
static int ActorEyeInvoke(""")
        replace(HOST+"g_cod1_actor_look_host.inc",
            "float matrix[16];int hit=0,ok=0;(void)unused;",
            "float matrix[16];static uint64_t inspectedEpoch;int hit=0,ok=0,observe=0;(void)unused;")
        replace(HOST+"g_cod1_actor_look_host.inc",
            " s=malloc(sizeof(*s));if(!s)return 0;memcpy(&s->actor",
            " s=malloc(sizeof(*s));if(!s)return 0;s->observeOnly=0;memcpy(&s->actor")
        replace(HOST+"g_cod1_actor_look_host.inc",
            " if(hit)memcpy(reply.vector,cache->origin,12);",
            """ if(hit){
  memcpy(reply.vector,cache->origin,12);
  if(cod1ControllerAnimation.readIteration&&inspectedEpoch!=cod1EntityEpoch&&
     trap_Cvar_VariableIntegerValue("g_cod1DiagPartialEye")==2&&G_Cod1DiagPartialEyeChild()){
   float ignored[3];
   const C1GARecord*r=cod1GenericActors+c.lease.actorIndex;
   const int path=TrainingJumperAllocation(&c.entity)?ActorJumperSourceTagSelected(r):ActorSourcePoseSelection(r);
   int prepared;
   inspectedEpoch=cod1EntityEpoch;
   prepared=ActorLookPrepareQuery(&c,&read,input)&&c.poseRead==&read&&read.readIteration>0;
   observe=prepared&&ActorLookTagMatrix(&c,"BIP01 HEAD",matrix)&&ActorEyeMatrixOrigin(matrix,ignored);
   G_Printf("[E0317 INSPECT] receiver=%u tick=%d path=%d prepared=%d sampled=%d\\n",
    q.receiver.slot,c.now,path,prepared,observe);
   if(!observe){c.poseRead=NULL;cod1ActorLookOperation.readStage=NULL;cod1ActorLookOperation.readBytes=0;}
  }
 }""")
        replace(HOST+"g_cod1_actor_look_host.inc",
            " if(!hit){\n  memset(&next,0,sizeof(next));",
            " if(!hit||observe){\n  memset(&next,0,sizeof(next));")
        replace(HOST+"g_cod1_actor_look_host.inc",
            "   s->read=*c.poseRead;s->cache=next;s->lookSerial=c.serial;",
            "   s->read=*c.poseRead;s->cache=next;s->lookSerial=c.serial;s->observeOnly=observe;")
    return files


if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1] in ("build","build-inspect"):
        inspect=sys.argv[1]=="build-inspect"
        del sys.argv[1]
        selected=all_sources(inspect)
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
    else:
        previous.previous.initial.prior.prior.prior.write_patch(Path(sys.argv[1]),all_sources(len(sys.argv)>2 and sys.argv[2]=="inspect"))
