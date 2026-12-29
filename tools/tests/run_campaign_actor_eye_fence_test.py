"""Differential checks for the nested GetEye tag provider on Win32."""
import argparse
from pathlib import Path
import runpy
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
SETUP = r"""
typedef struct {GscEntityRef receiver,other;int kind,now_ms;} GscSpatialNativeRequest;
typedef struct {int(*current)(void*);void*context;int scripted,jumper;
 const GscEntityRef*borrowed;const C1ActorPoseRead*poseRead;
 int now;char copiedName[32];cod1ActorLease_t lease;
 uint64_t treeOwnerIdentity;C1GARecord genericBefore;
 int sourcePose;uint64_t sourceRevision,faceRevision,scriptedRevision,serial;
 GscEntityRef actor;int entityBefore;cod1ActorRecord_t actorBefore;const char*name;
} C1FActorTagCall;
static C1FActorTagCall tag,*cod1FaceTagOperation;
static C1ALCall call;
static GscSpatialNativeRequest source,copy;
static C1ActorPoseRead prior;
static struct {unsigned revision;} cod1FaceResources,cod1ScriptedResources;
static struct {int base;} cod1TurretWatches[2];
static struct {int busy,cancelled;uint64_t serial;} cod1ActorLookOperation;
static int cod1FaceTagExhausted,cod1NativeDObjEnabled,cod1EntityReady;static uint64_t cod1FaceTagSerial,cod1EntityEpoch;
static int cod1GenericMapPeer,cod1TurretAnimationReceipt,g_entities[2];
static int providerCalls,scopes,full,action,live,pendingChecks,localCount,partialCount;
static int ActorGoalLease(const GscEntityRef*ref,cod1ActorLease_t*out){
 if(!live||memcmp(ref,&cod1GenericActors[1].lease.entity,sizeof(*ref)))return 0;
 *out=cod1GenericActors[1].lease;return 1;
}
static int ActorLookAllocation(C1ALCall*c,cod1ActorLease_t*out){
 if(ActorGoalLease(&c->entity,out))return 1;
 ++pendingChecks;
 if(live)return 0;
 *out=cod1GenericActors[1].lease;return 1;
}
static int ActorMapAvailable(void){++scopes;return 1;}
static int ActorMapLookFrameCurrent(void*p){return p==&prior;}
static int ActorPoseReadAllowed(const C1GARecord*g,int tick,const C1ActorPoseRead*p){
 return tick==250&&(!p||p==&prior);
}
static int ActorFaceReady(uint64_t epoch){++full;return epoch==5;}
static int ActorMapSightEnclosed(const C1FActorTagCall*c){return c->sourcePose==2;}
#define ActorMapCommandCurrent(a,b,c,d,e) 0
#define G_Cod1ActorPlacedMapDataCurrent(a,b) 0
#define TurretAnimationMapCurrent(a) 0
#define ActorGoalBuffers(a,b,c,d,e,f) ((a)!=NULL)
#define ActorGoalRanges(p,n,q,m,r,k) (ActorGoalBuffers(p,n,NULL,0,NULL,0) && ActorGoalBuffers(q,m,NULL,0,NULL,0))
#define ActorLookPrivate(a,b) 0
#define ActorSightTagOwned(c,p) 1
#define ActorFaceInitialSight(c) 0
#define ActorFaceTagJumperCurrent(c) 0
#define ActorScriptedClockSelected(i) 1
#define ActorScriptedReady(e) 1
#define ActorSourceTagRevision(e) 1
#define ActorMapMountedPhysical(l) 1
#define ActorLeaseValid(l) ((l)->actorIndex==1)
#define R242ExactATRBytesEqual(a,b,n) (!memcmp(a,b,n))
#define ActorGenericReadOwnerCurrent(a,b,i) (!memcmp(a,b,sizeof(*(b))))
#define ActorMapLocalPoseOwned(c) ActorMapEyeTagOwned(c,NULL)
"""
CASES = r"""
static int original(C1FActorTagCall*c){
 int local=c->sourcePose==2;
 if(!ActorFaceTagCurrent(c))return 0;
 return c->current(c->context)==1&&(local||ActorFaceTagCurrent(c));
}
static int provider(void*ctx){
 assert(ctx==&providerCalls);++providerCalls;
 switch(action){
 case 1:return 0;
 case 2:return -1;
 case 3:cod1ActorLookOperation.cancelled=1;break;
 case 4:++cod1FaceTagSerial;break;
 case 5:++cod1ActorXAnim[1].tree.revision;break;
 case 6:++source.now_ms;break;
 case 7:++cod1GenericActors[1].revision;break;
 case 8:++cod1LocoResources.revision;break;
 case 9:++call.entity.generation;break;
 case 10:++call.lease.serial;break;
 case 11:++g_entities[1];break;
 case 12:++cod1Actors[1].dobj.busy;break;
 case 13:++call.eye.identity;break;
 case 14:tag.context=NULL;break;
 case 15:tag.sourcePose=2;break;
 case 16:cod1FaceTagOperation=NULL;break;
 case 17:tag.borrowed=&source.receiver;break;
 case 18:tag.copiedName[0]='X';break;
 case 19:tag.current=provider;break;
 case 20:cod1TurretWatches[1].base=1;break;
 case 21:live=0;break;
 case 22:cod1Actors[1].alive=0;break;
 case 23:cod1FaceFrames[1].open=1;cod1FaceFrames[1].done=0;break;
 case 24:call.poseRead=&prior;break;
 case 25:cod1Actors[1].turretMount.mounted=1;break;
 case 26:++level.time;break;
 case 27:++tag.sourceRevision;break;
 case 28:++tag.treeOwnerIdentity;break;
 case 29:++tag.lease.serial;break;
 case 30:cod1FaceTagExhausted=1;break;
 case 31:++call.serial;break;
 case 32:call.lease.actorIndex=COD1_ACTOR_CAPACITY;break;
 case 33:tag.poseRead=call.poseRead=&prior;break;
 case 34:tag.sourcePose=0;break;
 case 35:call.mapEye=0;break;
 case 36:inBucket=0;break;
 case 37:cod1FaceFrames[1].open=0;cod1FaceFrames[1].done=1;break;
 case 38:++cod1FaceFrames[1].identity;break;
 case 39:++cod1FaceFrames[1].frame;break;
 case 40:++cod1FaceFrames[1].gameFrame;break;
 }
 return 1;
}
static int runCase(int variant,int change,int patched){
 C1FaceFrame*f=cod1FaceFrames+1;cod1ActorRecord_t*a=cod1Actors+1;
 cod1ActorLease_t lease={{5,1,7},1,19};
 int ok;
 memset(a,0,sizeof(*a));memset(f,0,sizeof(*f));memset(&tag,0,sizeof(tag));memset(&call,0,sizeof(call));
 cod1FaceTagOperation=&tag;cod1FaceTagSerial=tag.serial=5;
 cod1FaceTagExhausted=cod1NativeDObjEnabled=g_entities[1]=0;
 cod1TurretWatches[0].base=cod1TurretWatches[1].base=0;
 cod1EntityEpoch=call.epoch=5;cod1EntityReady=1;level.time=250;
 cod1ActorLookOperation.busy=1;cod1ActorLookOperation.cancelled=0;
 cod1ActorLookOperation.serial=call.serial=8;
 source.receiver=lease.entity;source.now_ms=250;copy=source;
 cod1GenericActors[1].lease=lease;cod1GenericActors[1].used=1;cod1GenericActors[1].revision=4;
 cod1LocoResources.revision=7;cod1ActorXAnim[1].tree.revision=8;
 a->alive=a->dobj.present=1;
 f->frame=9;f->identity=8;f->tick=250;f->gameFrame=5;f->done=1;inBucket=1;
 call.entity=lease.entity;call.lease=lease;call.mapEye=1;
 call.current=provider;call.ctx=&providerCalls;call.now=250;
 call.source=&source;call.bytes=sizeof(source);call.copy=&copy;
 tag.actor=lease.entity;tag.lease=lease;tag.borrowed=&call.entity;
 tag.genericBefore=cod1GenericActors[1];tag.treeOwnerIdentity=8;
 tag.name="BIP01 HEAD";memcpy(tag.copiedName,tag.name,11);
 tag.sourcePose=3;tag.now=250;tag.scripted=1;tag.sourceRevision=7;
 tag.current=ActorLookFence;tag.context=&call;live=1;
 switch(variant){
 case 1:f->tick=200;f->gameFrame=4;tag.poseRead=call.poseRead=&prior;break;
 case 2:f->done=0;f->open=1;break;
 case 3:cod1TurretWatches[0].base=1;break;
 case 4:cod1NativeDObjEnabled=1;break;
 case 5:a->turretMount.mounted=1;break;
 case 6:live=0;break;
 case 7:tag.sourcePose=2;break;
 case 8:tag.sourcePose=0;break;
 case 9:--call.bytes;break;
 case 10:++tag.lease.serial;break;
 case 11:++tag.treeOwnerIdentity;break;
 case 12:++source.now_ms;break;
 case 13:cod1FaceTagOperation=NULL;break;
 case 14:tag.sourcePose=0;tag.current=provider;tag.context=&providerCalls;break;
 }
 assert(ActorMapEyeRead(&lease,250,&call.eye,0));
 tag.actorBefore=*a;
 action=change;providerCalls=full=scopes=pendingChecks=0;
 ok=patched?ActorFaceTagFence(&tag):original(&tag);
 if(variant==2&&!change){
  assert(ok&&providerCalls==1&&full==2);
  if(patched)partialCount=scopes;
  else assert(scopes==4);
 }
 if(variant==2&&change>=36)assert(!ok&&providerCalls==1);
 if(!change&&!variant){
  assert(ok&&providerCalls==1&&full==2);
  if(patched)localCount=scopes;
  else assert(scopes==4);
 }
 return ok;
}
int main(void){
 int n=0,v,k,ref,newValue,callbacks,checks,pending,oldScopes;
 for(v=0;v<=14;++v)for(k=0;k<=40;++k){
  ref=runCase(v,k,0);callbacks=providerCalls;checks=full;pending=pendingChecks;oldScopes=scopes;
  newValue=runCase(v,k,1);
  assert(newValue==ref&&callbacks==providerCalls&&providerCalls<=1);
  if(full!=checks||pending!=pendingChecks){printf("mismatch %d %d %d %d %d %d\n",v,k,full,checks,pending,pendingChecks);return 72;}
  if(v!=0&&v!=2)assert(scopes==oldScopes);
  ++n;
 }
 printf("%d matched cases, ordinary GetEye scope visits 4 -> %d, partial 4 -> %d\n",n,localCount,partialCount);
 return localCount==2&&partialCount==2?0:71;
}
"""


def fixture(read):
    look = read(HOST / "g_cod1_actor_look_host.inc")
    face = read(HOST / "g_cod1_actor_face_tags.inc")
    # Reuse the map reader's type definitions and minimal frame mocks.
    types = runpy.run_path(str(ROOT / "tools/tests/run_campaign_eye_test.py"))["FIXTURE"].split("/* reader */")[0]
    types = types.replace("} cod1ActorRecord_t;", """
 struct {int mounted;} turretMount;
 struct {int present,busy;struct {int skippedCount,modelCount;} summary;} dobj;
 struct {int descriptorCount;} modelComposition;
} cod1ActorRecord_t;""")
    types = types.replace("static struct { cod1ActorLease_t lease; uint64_t revision; } cod1GenericActors[2];",
                          "typedef struct {cod1ActorLease_t lease;uint64_t revision;int used;} C1GARecord;static C1GARecord cod1GenericActors[2];")
    parts = [types, look[look.index("/* The map owns a separate sparse graph."):look.index("static int ActorMapLookFrameCurrent(void*);")], SETUP]
    parts.append("""
enum {GSC_SPATIAL_GET_EYE=2};
#define MapSessionEyeReceiver(...) (assert(0),0)
#define MapSessionLookCaller(...) (assert(0),0)
#define MapSessionTagReader(...) (assert(0),0)
""")
    parts.append(runpy.run_path(str(ROOT / "tools/tests/run_campaign_eye_test.py"))["initial_request"](look))
    a = look.index("static int ActorLookScope(C1ALCall*c){")
    b = look.index("static int ActorLookFence(void*context){", a)
    parts.extend((look[a:look.index("\n", b)], look[look.index("static int ActorMapTagName("):look.index("static int ActorLookBeginScope(")]))
    a = face.index("static int ActorFaceTagCurrent(const C1FActorTagCall *c){")
    b = face.index("static int ActorFaceTagFence(C1FActorTagCall *c){", a)
    parts.append(face[a:b])
    if "ActorMapEyeTagStep(c)" in face:
        a = look.index("static int ActorMapEyeScopeLocal(")
        end = look.index("\n}", look.index("static int ActorMapEyeTagStep(", a))
        parts.append(look[a:end+2])
    return "\n".join(parts + [face[b:face.index("\n}", b)+2], CASES])


def run(path, read, asan, expected=0):
    (path / "fence.c").write_text(fixture(read), encoding="utf-8")
    flags = ["/Zi", "/Od", "/fsanitize=address"] if asan else ["/O2"]
    subprocess.run(["cl", "/nologo", "/W3", *flags, "fence.c"], cwd=path, check=True)
    rc = subprocess.run([str(path / "fence.exe")], cwd=path).returncode
    if rc != expected:
        raise RuntimeError(f"fence fixture returned {rc}, expected {expected}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        run(Path(work), lambda p: p.read_text(encoding="utf-8"), args.asan)
