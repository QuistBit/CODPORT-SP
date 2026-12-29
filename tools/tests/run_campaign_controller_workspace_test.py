"""x86 MSVC. Replay the campaign controller lifetime with isolated providers."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"

HEAD = r"""
#include <assert.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#define COD1_ACTOR_CAPACITY 2
#define C1GA_COUNT 2
#define G_Printf(...) ((void)0)
enum {C1CP_NONE,C1CP_CLOCK_SELECT,C1CP_RECORD_UPDATE,C1CP_FRAME_ENTER,GSC_MAP_DEATH};
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;uint64_t serial;unsigned actorIndex,sentientIndex;} cod1ActorLease_t;
typedef struct {GscEntityRef entity;uint64_t runtime_identity,catalog_identity;int locomotion_source;} GscActorControllerRequest;
typedef GscActorControllerRequest GscActorInitReturnRequest;
typedef struct {int initialized,invalid;uint64_t actorSerial,revision;} cod1ActorScriptedController_t;
typedef struct {GscEntityRef owner;cod1ActorScriptedController_t scriptedController;unsigned char bytes[14560];} cod1ActorRecord_t;
typedef struct {unsigned char bytes[2000];} gentity_t;
typedef struct {int used;uint64_t runtime,catalog;cod1ActorLease_t lease;
 int *nodes,*names;struct Notify {unsigned nameCount;uint64_t ownerIdentity;} *notify;
} C1GARecord;
typedef struct {int value;} C1NormalRecord,cod1EntityNativeStaticRecord_t;
typedef struct {struct {uint64_t program;} bank;} C1ControllerMap;
typedef struct {size_t nonzero;} C1ControllerFrame;
typedef struct {unsigned char bytes[32];} C1ControllerNotes;
typedef struct {size_t n;unsigned char bytes[32];} C1FaceFrame;
typedef struct {void*context;int(*run)(void*,int,uint64_t,int(*)(void*),void*);} GscMainReplacementService;

static C1ControllerNotes cod1ControllerNotes;
static cod1ActorRecord_t cod1Actors[2];
static gentity_t g_entities[4];
static C1GARecord cod1GenericActors[2];
static C1NormalRecord *cod1NormalRecords[2],record;
static C1FaceFrame cod1FaceFrames[2];
static cod1EntityNativeStaticRecord_t native;
static int g_cod1AIDebugThreat,cod1SpawnControllerScope,cod1PlacedControllerScope;
static int cod1PlacedInitBusy,cod1PlacedInitCancelled,cod1ControllerHost;
static struct {int time,spawning,restarted;} level;
static uint64_t cod1EntityEpoch=19,cod1GenericEpoch=19;
static int cod1EntityReady=1;
static struct {uint64_t revision;} cod1ScriptedResources={11},cod1FaceResources={23};
static int fault,callbackCount,prepared,disposed,freedTree,animationBusy,allowLease=1;
static int node[2],name;
static struct Notify notify={1,99};
static GscActorControllerRequest request;
static cod1ActorLease_t lease;
static int context;
static int ActorControllerAnimationMutationAllowed(void){return !animationBusy;}
static int ActorControllerAnimationGenericAllowed(void){return !animationBusy;}
static int ActorControllerAnimationFrameEnter(const GscEntityRef*r,int n,int(*cb)(void*),void*c){return !animationBusy;}
static void ActorControllerAnimationReset(void){}
static void ActorControllerAnimationCancelOwner(const GscEntityRef*r){}
static int ActorControllerAnimationPrivate(const void*p,size_t n){return 0;}
static int ActorGenericNamesPrivate(const void*p,size_t n,const C1GARecord*g){return 0;}
static void ActorGenericFreeOwned(C1GARecord*g){++freedTree;}
static int ActorDeathLifetime(const cod1ActorRecord_t*a){return 1;}
static int ActorGoalLease(const GscEntityRef*r,cod1ActorLease_t*l){
 if(!allowLease||memcmp(r,&lease.entity,sizeof(*r)))return 0;
 *l=lease;return 1;
}
#define ActorClockLease ActorGoalLease
static int ActorInheritedCertificate(const GscEntityRef*r,uint64_t serial){return serial==lease.serial;}
static int ActorScriptedReady(uint64_t e){return e==cod1EntityEpoch;}
#define ActorFaceReady ActorScriptedReady
#define R242ExactATRBytesEqual(a,b,n) (memcmp((a),(b),(n))==0)
static const cod1EntityNativeStaticRecord_t*NativeStaticFind(const GscEntityRef*r){return &native;}
static void ActorControllerFrameStore(C1ControllerFrame*f,const C1FaceFrame*v){
 f->nonzero=v->n;memcpy(&cod1ControllerNotes,v->bytes,v->n);
}
static int ActorControllerFrameSame(const C1ControllerFrame*f,const C1FaceFrame*v){
 return f->nonzero==v->n&&!memcmp(&cod1ControllerNotes,v->bytes,v->n);
}

@REGISTRY@
@OPERATION@
static C1ControllerExpected predicted;
static void dispose(void*p){
 assert(cod1ControllerWorkspace.held==1);
 assert(p==&predicted);++disposed;
}
#define free(p) dispose(p)
@PRIVATE@
#undef free
/* Keep the real envelope and overlap checks. Other private subtrees
 * are outside this model; query the controller branch directly. */
static int ActorGoalPrivate(const void*p,size_t n){
 return n&&(!p||n>UINTPTR_MAX-(uintptr_t)p||ActorControllerPrivate(p,n));
}
@GOAL@
static int ActorControllerMapSame(const C1ControllerOperation*o,uint64_t graph){return 1;}
static int ActorControllerMapCapture(C1ControllerOperation*);
@CONTROLLER@

static int probe(void*);
static int start(int kind){
 return ActorControllerBegin(&request,sizeof(request),kind,&request.entity,level.time,probe,&context);
}
static int ActorControllerMapCapture(C1ControllerOperation*o){
 assert(!o->busy&&ActorControllerWorkspaceBound(o));
 ++prepared;
 switch(fault){
 case 1:return 0;
 case 2:assert(!start(C1CTRL_SELECT));break;
 case 3:ActorControllerReset();break;
 case 4:ActorControllerRetire(lease.actorIndex,&lease.entity);break;
 case 5:assert(!ActorControllerForeignMutationAllowed());break;
 case 6:assert(!ActorControllerProviderEnter(C1CP_CLOCK_SELECT,&lease.entity,level.time,probe,&context));break;
 case 7:assert(!ActorControllerProviderArmFrame(C1CP_RECORD_UPDATE,&lease.entity,level.time,probe,&context));break;
 case 8:o->stage=o->before;break;
 case 9:cod1ControllerWorkspace.held=2;break;
 }
 return 1;
}
static int probe(void*ctx){
 C1ControllerOperation*o=&cod1ControllerOperation;
 assert(ctx==&context&&o->busy&&o->checking&&ActorControllerWorkspaceBound(o));
 ++callbackCount;
 switch(fault){
 case 10:return 0;
 case 11:assert(!start(C1CTRL_UPDATE));break;
 case 12:assert(!ActorControllerCurrent(o));break;
 case 13:ActorControllerReset();break;
 case 14:ActorControllerRetire(lease.actorIndex,&lease.entity);break;
 case 15:o->before=o->stage;break;
 case 16:o->stage=cod1Actors+1;break;
 case 17:o->entity=g_entities+1;break;
 case 18:cod1ControllerWorkspace.held=2;break;
 case 19:cod1Actors[lease.actorIndex].bytes[14559]^=1;break;
 case 20:g_entities[lease.entity.slot].bytes[1999]^=1;break;
 case 21:request.runtime_identity++;break;
 case 22:cod1ControllerNotes.bytes[0]^=1;break;
 case 23:record.value++;break;
 case 24:native.value++;break;
 case 25:cod1FaceResources.revision++;break;
 case 26:assert(!ActorControllerProviderArm(C1CP_CLOCK_SELECT,&lease.entity,level.time,probe,ctx));break;
 case 27:assert(!ActorControllerProviderEnter(C1CP_RECORD_UPDATE,&lease.entity,level.time,probe,ctx));break;
 case 28:o->entity=NULL;break;
 case 29:o->before=(cod1ActorRecord_t*)(uintptr_t)1;break;
 case 30:cod1ControllerWorkspace.held=0;break;
 case 31:++lease.entity.generation;break;
 }
 return 1;
}

static void setup(unsigned round){
 unsigned i=round&1,slot=i+1;
 C1GARecord*g=cod1GenericActors+i;
 cod1ActorRecord_t*a=cod1Actors+i;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 level.time=1400+(int)round;
 memset(&request,0,sizeof(request));
 lease.entity=(GscEntityRef){19,slot,round+1};lease.serial=round+51;lease.actorIndex=i;
 request.entity=lease.entity;request.catalog_identity=52;request.runtime_identity=77;
 memset(a,round+3,sizeof(*a));a->owner=lease.entity;
 m->initialized=1;m->invalid=0;m->revision=4;m->actorSerial=lease.serial;
 memset(g_entities+slot,155-round,sizeof(gentity_t));
 memset(g,0,sizeof(*g));g->nodes=node;g->names=&name;g->notify=&notify;
 g->used=1;g->runtime=77;g->catalog=52;g->lease=lease;
 cod1FaceFrames[i].n=7;memset(cod1FaceFrames[i].bytes,0x71,7);
 record.value=(int)round;native.value=(int)round+19;cod1NormalRecords[i]=&record;
 callbackCount=prepared=fault=0;
}
static void zeros(const void*block,size_t n){
 const unsigned char*p=(const unsigned char*)block;
 for(size_t i=0;i<n;++i)assert(!p[i]);
}
static void idle(void){
 zeros(&cod1ControllerOperation,sizeof(cod1ControllerOperation));
 zeros(&cod1ControllerProviderGate,sizeof(cod1ControllerProviderGate));
 zeros(&cod1ControllerNotes,sizeof(cod1ControllerNotes));
 assert(!cod1ControllerWorkspace.held);
}
static void privacy(void){
 C1ControllerWorkspace*w=&cod1ControllerWorkspace;
 unsigned char*p=(unsigned char*)w;
 size_t n=sizeof(*w);
 assert(!ActorControllerPrivate(p,0)&&ActorControllerPrivate(p,n));
 assert(ActorControllerPrivate((void*)((uintptr_t)p-1),2));
 assert(ActorControllerPrivate(p+n-1,2));
 assert(!ActorControllerWorkspacePrivate((void*)((uintptr_t)p-1),1));
 assert(!ActorControllerWorkspacePrivate(p+n,1));
 assert(!ActorControllerPrivate(&request,sizeof(request)));
 for(size_t i=0;i<n;++i)assert(ActorControllerPrivate(p+i,1));
 assert(!ActorGoalBuffers(&request,sizeof(request),p+n-1,1,NULL,0));
 assert(!ActorGoalBuffers(&request,sizeof(request),NULL,0,(char*)&w->entity,1));
 assert(!ActorGoalBuffers(&w->before,1,NULL,0,NULL,0));
 assert(!ActorGoalBuffers(&w->stage,1,NULL,0,NULL,0));
}
static int replacements;
static int replace(void*ctx,int phase,uint64_t serial,int(*fence)(void*),void*game){
 assert(ctx==&context&&game==&cod1ControllerOperation&&serial==87&&phase==replacements);
 ++replacements;return fence(game);
}
static void successful(unsigned round){
 C1ControllerOperation*o=&cod1ControllerOperation;
 C1ControllerWorkspace*w=&cod1ControllerWorkspace;
 GscMainReplacementService s={&context,replace};
 unsigned i=round&1;
 int parent=i?C1CP_RECORD_UPDATE:C1CP_CLOCK_SELECT;
 setup(round);idle();
 memset(&w->before,0xa7,sizeof(w->before));memset(&w->stage,0x61,sizeof(w->stage));
 memset(&w->entity,0xe3,sizeof(w->entity));
 if(round%3==1)request.locomotion_source=GSC_MAP_DEATH;
 assert(start(C1CTRL_INIT+round%3)&&callbackCount==1&&prepared==1);
 assert(o->before==&w->before&&o->stage==&w->stage&&o->entity==&w->entity);
 assert(!memcmp(o->before,cod1Actors+i,sizeof(*o->before)));
 assert(!memcmp(o->stage,o->before,sizeof(*o->stage)));
 assert(!memcmp(o->entity,g_entities+lease.entity.slot,sizeof(*o->entity)));
 if(round<3)privacy();
 o->stage->bytes[14559]^=1;
 assert(memcmp(o->stage,o->before,sizeof(*o->stage))&&!memcmp(o->before,cod1Actors+i,sizeof(*o->before)));
 assert(ActorControllerCurrent(o));
 replacements=0;
 assert(ActorControllerReplacement(&s,0,87,o));
 s.context=&w->entity;assert(!ActorControllerReplacement(&s,1,87,o)&&replacements==1);
 s.context=&context;assert(ActorControllerReplacement(&s,1,87,o)&&replacements==2);
 assert(ActorControllerProviderArm(parent,&lease.entity,level.time,probe,&context));
 assert(ActorControllerProviderEnter(parent,&lease.entity,level.time,probe,&context));
 assert(ActorControllerProviderArmFrame(parent,&lease.entity,level.time,probe,&context));
 assert(ActorControllerProviderEnter(C1CP_FRAME_ENTER,&lease.entity,level.time,probe,&context));
 assert(ActorControllerProviderFinish(parent,1));
 memset(&predicted,0,sizeof(predicted));
 predicted.readTreeRevision=i;predicted.generic=cod1GenericActors[i];predicted.actor=cod1Actors[i];
 predicted.frame=cod1FaceFrames[i];predicted.recordPointer=&record;predicted.record=record;
 predicted.nativeStatic=native;predicted.nativeStaticPresent=1;predicted.entity=g_entities[lease.entity.slot];
 o->expected=&predicted;
 assert(ActorControllerPrivate(&predicted,sizeof(predicted)));
 ActorControllerExpectedRebase(o,i);
 assert(!o->expected&&!ActorControllerPrivate(&predicted,sizeof(predicted)));
 assert(!!memcmp(o->stage,o->before,sizeof(*o->stage))==!i);
 assert(ActorControllerCurrent(o));
 ActorControllerEnd();idle();
}
int main(void){
 C1ControllerWorkspace*w=&cod1ControllerWorkspace;
 assert(sizeof(cod1ActorRecord_t)==14600&&sizeof(gentity_t)==2000);
 idle();setup(0);privacy();
 assert(!ActorControllerBegin(&w->stage,sizeof(request),C1CTRL_SELECT,&request.entity,level.time,probe,&context));
 assert(!ActorControllerBegin(&request,sizeof(request),C1CTRL_SELECT,(const GscEntityRef*)&w->entity,level.time,probe,&context));
 assert(!ActorControllerBegin(&request,sizeof(request),C1CTRL_SELECT,&request.entity,level.time,probe,&w->before));
 assert(!prepared&&!callbackCount);idle();
 allowLease=0;assert(!start(C1CTRL_SELECT));allowLease=1;idle();
 animationBusy=1;assert(!start(C1CTRL_SELECT));animationBusy=0;idle();
 cod1GenericActors[0].notify=NULL;assert(!start(C1CTRL_INIT));idle();
 for(int n=1;n<=31;++n){
  setup(n);fault=n;
  assert(!start(C1CTRL_UPDATE));
  assert(prepared==1&&callbackCount==(n>=10));idle();
  successful(n);
 }
 for(int n=32;n<=256;++n)successful(n);
 assert(disposed==256&&freedTree==128);
 setup(0);assert(start(C1CTRL_SELECT));
 assert(ActorControllerProviderArm(C1CP_CLOCK_SELECT,&lease.entity,level.time,probe,&context));
 assert(!ActorControllerProviderEnter(C1CP_CLOCK_SELECT,&lease.entity,level.time,probe,w));
 assert(cod1ControllerOperation.cancelled);
 ActorControllerEnd();idle();privacy();
 puts("PASS controller workspace: 256 reuses, 31 failed captures/callbacks, private spans and provider grants");
 return 0;
}
"""


def span(src, left, right):
    start = src.index(left)
    return src[start:src.index(right, start)]


def function(src, left):
    start = src.index(left)
    return src[start:src.index("\n}", start)+2]


def fixture():
    source = (HOST / "g_cod1_actor_scripted_controller.inc").read_text(encoding="utf-8")
    locomotion = (HOST / "g_cod1_actor_locomotion_select.inc").read_text(encoding="utf-8")
    animation = (HOST / "g_cod1_actor_controller_animation.inc").read_text(encoding="utf-8")
    registry = (HOST / "g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    goal = (HOST / "g_cod1_actor_goal.inc").read_text(encoding="utf-8")
    types = span(source, "enum {C1CTRL_INIT=", "typedef struct {")
    body = span(source, "typedef struct {\n int busy,cancelled,checking,kind,now,replacing9;",
                "/* REQUIRED REAL service")
    helper = span(source, "static int ActorControllerPrivate(", "/* This identity-only portion")
    functions = span(source, "static int ActorControllerLease(", "/* +11B0")
    functions += "\n" + function(source, "static void ActorControllerExpectedRebase(")
    functions += "\n" + function(source, "static int ActorControllerReplacement(")
    assert source.count("!ActorControllerBegin(") == 3 and locomotion.count("!ActorControllerBegin(") == 1
    assert source.count("ActorControllerEnd();") == 4 and locomotion.count("ActorControllerEnd();") == 1
    assert "malloc(" not in functions and "free(" not in functions
    assert "ActorControllerWorkspacePrivate(input,sizeof(*input))" in source
    assert "ActorControllerWorkspacePrivate(service,sizeof(*service))" in source
    assert "cod1ControllerOperation.busy||cod1ControllerWorkspace.held" in animation
    assert source.count("ActorControllerReplacement(service,") == 3
    assert locomotion.count("ActorControllerReplacement(service,") == 2
    assert "o->before->" not in locomotion[locomotion.index("static int ActorLocomotionSelect("):].split("done:")[-1]
    core = "\n".join((function(registry, "static int ActorRefEqual("),
                      function(registry, "static inline int ActorOverlap("),
                      function(registry, "static int ActorArguments(")))
    return (HEAD.replace("@REGISTRY@", core)
            .replace("@OPERATION@", types + body)
            .replace("@PRIVATE@", helper)
            .replace("@GOAL@", span(goal, "static int ActorGoalRanges(", "static int ActorClockLease("))
            .replace("@CONTROLLER@", functions))


def run(asan=False):
    flags = ["/Od", "/fsanitize=address", "/Zi"] if asan else ["/O2"]
    code = fixture()
    with tempfile.TemporaryDirectory() as work:
        source = Path(work) / "workspace.c"
        source.write_text(code, encoding="utf-8")
        for batch in (0, 1):
            subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                            f"/DCOD1_ACTOR_FACE_BATCH={batch}", source.name,
                            "/link", "/incremental:no"], cwd=work, check=True)
            subprocess.run([source.with_suffix(".exe")], cwd=work, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    run(parser.parse_args().asan)
