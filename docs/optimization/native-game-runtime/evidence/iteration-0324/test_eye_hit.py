"""Exercise the proposed x86 GetEye cache and deferred snapshot bodies."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
import types

import eye_hit_sources as candidate

ROOT=candidate.ROOT
DOCS=candidate.DOCS
sys.path.insert(0,str(ROOT/"tools/tests"))
from run_actor_eye_query_test import function

REGISTRY="src/game/gsc_host/g_cod1_actor_registry.inc"
GENERIC="src/game/gsc_host/g_cod1_actor_generic_host.inc"
POSE="src/game/gsc_host/g_cod1_actor_pose_read.h"

PRELUDE=r'''
#define COD1_GSC_TEST_WIP 1
#include "src/game/g_local.h"
#include "src/game/g_cod1_actor.h"
#include "src/game/g_cod1_node_host.h"
#define COD1_TOWER_GREETING
#include "src/qcommon/cod1_actor_scripted_bank14.h"
#include "src/qcommon/cod1_actor_frame_weights14.h"
#include "src/qcommon/cod1_actor_named_clock14.h"
#include "src/qcommon/cod1_actor_flagged_leaf14.h"
#include "src/qcommon/cod1_xanim_instance.h"
#include "src/qcommon/cod1_exact_bytes_r242.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
'''

STATE=r'''
static void check(int ok,const char*expr,int line){
 if(!ok){fprintf(stderr,"line %d: %s\n",line,expr);exit(1);}
}
#define CHECK(expr) check(!!(expr),#expr,__LINE__)

level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];
static C1GARecord cod1GenericActors[COD1_ACTOR_CAPACITY];
static uint64_t cod1EntityEpoch=19,cod1TurretAnimationReceipt=2;
static int cod1EntityReady=1,leaseValid=1,poseAllowed=1,poseTyped=1,stageAllowed=1;
static unsigned allocs,bytesAllocated,frees,live,matrices,prepare,stageCalls,currentCalls;
static int allocationFails;
static float matrixX=5.5f;
static cod1ActorLease_t fixtureLease;
static GscSpatialComplete completion;
static void *completionPayload;
static GscSpatialNativeRequest request;
static GscSpatialNativeResult reply;

static int ActorOverlap(const void *p,size_t n,const void *q,size_t m){
 uintptr_t a=(uintptr_t)p,b=(uintptr_t)q;
 return p&&q&&n&&m&&(a<=b?b-a<n:a-b<m);
}
static int ActorGoalBuffers(const void*p,size_t n,void*out,size_t bytes,char*error,size_t cap){
 return p&&n&&!ActorOverlap(p,n,out,bytes)&&!ActorOverlap(p,n,error,cap)&&
  !ActorOverlap(out,bytes,error,cap);
}
static int ActorMapAvailable(void){return cod1EntityReady;}
static int TurretAnimationMapCurrent(uint64_t receipt){return receipt==cod1TurretAnimationReceipt;}
static int ActorGoalLease(const GscEntityRef*ref,cod1ActorLease_t*out){
 if(!leaseValid||!ref||memcmp(ref,&fixtureLease.entity,sizeof(*ref)))return 0;
 *out=fixtureLease;
 return 1;
}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 return leaseValid&&!memcmp(l,&fixtureLease,sizeof(*l));
}
static int ActorPoseReadAllowed(const C1GARecord*r,int now,const C1ActorPoseRead*read){
 return poseAllowed&&r==cod1GenericActors&&now==level.time&&read->spatial!=NULL;
}
static int ActorPoseReadPublicationCurrent(const C1GARecord*r,int now,const C1ActorPoseRead*read){
 return poseAllowed&&r==cod1GenericActors&&now==level.time&&read->identity==41&&
  !read->spatial&&!read->spatialCurrent&&!read->spatialContext;
}
static int ActorLookPrepareQuery(C1ALCall*c,C1ActorPoseRead*read,const GscSpatialNativeRequest*spatial){
 ++prepare;
 memset(read,0,sizeof(*read));read->spatial=spatial;read->identity=41;
 read->spatialCurrent=c->current;read->spatialContext=c->ctx;
 if(poseTyped)c->poseRead=read;
 return 1;
}
static int ActorLookTagMatrix(C1ALCall*c,const char*name,float matrix[16]){
 unsigned i;
 CHECK(c->entity.slot==fixtureLease.entity.slot&&!strcmp(name,"BIP01 HEAD"));
 ++matrices;
 for(i=0;i<16;++i)matrix[i]=0;
 matrix[12]=matrixX;matrix[13]=8;matrix[14]=2;
 return 1;
}
const GscSpatialNativeHost*G_Cod1SpatialNativeHost(void){return NULL;}
int G_Cod1StandingNode(const float*p,const GscNodeRef*prior,GscNodeRef*out){
 (void)p;(void)prior;(void)out;return 0;
}
void QDECL G_Printf(const char*fmt,...){(void)fmt;}
static void*count_alloc(size_t bytes){
 void*p;
 ++allocs;bytesAllocated+=(unsigned)bytes;
 if(allocationFails)return NULL;
 p=malloc(bytes);if(p)++live;
 return p;
}
static void count_free(void*p){CHECK(p&&live);++frees;--live;free(p);}
#define malloc count_alloc
#define free count_free
'''

CALLS=r'''
#undef malloc
#undef free

static int injectAt,mode;
static int invoke(void);
static int current(void *ctx){
 CHECK(ctx==&request);
 ++currentCalls;
 if(currentCalls!=(unsigned)injectAt)return 1;
 switch(mode){
 case 1: ((unsigned char*)&cod1Actors[0])[sizeof(cod1Actors[0])-1]^=1;break;
 case 2: ((unsigned char*)&g_entities[1])[sizeof(g_entities[1])-1]^=1;break;
 case 3: ++fixtureLease.serial;break;
 case 4: ActorLookReset();break;
 case 5: CHECK(!invoke());break;
 case 6: ++level.time;break;
 /* Controlled classification changes to exercise both storage transitions.
  * The real cache writer still cannot enter while Look is busy. */
 case 7: cod1ActorEyes[0].valid=0;break;
 case 8: cod1ActorEyes[0].valid=1;break;
 case 9: return 0;
 }
 return 1;
}
int G_Cod1GscSpatialStageCompletion(const GscSpatialNativeRequest*q,int(*f)(void*),void*ctx,
 GscSpatialComplete finish,void*p,size_t bytes){
 ++stageCalls;
 CHECK(q==&request&&f==current&&ctx==q);
 CHECK(!completion&&!ActorOverlap(p,bytes,&cod1ActorEyeSync,sizeof(cod1ActorEyeSync)));
 CHECK(G_Cod1ActorEyeOwnsCompletion(finish,p,bytes));
 CHECK(!G_Cod1ActorEyeOwnsCompletion(finish,p,bytes-1));
 CHECK(!G_Cod1ActorEyeOwnsCompletion(finish,&cod1ActorEyeSync,sizeof(C1ALEyeSnapshot)));
 if(!stageAllowed)return 0;
 completion=finish;completionPayload=p;
 return 1;
}
static int publish(const GscSpatialNativeResult*out){
 const GscSpatialComplete f=completion;void*p=completionPayload;
 CHECK(f&&p&&live==1&&!cod1ActorLookOperation.busy&&!cod1ActorLookOperation.stage);
 completion=NULL;completionPayload=NULL;
 return f(p,out);
}
static int invoke(void){return ActorEyeInvoke(NULL,&request,&reply,NULL,0,current,&request);}

static void setup(void){
 CHECK(!live&&!completion&&!cod1ActorLookOperation.busy);
 ActorLookReset();
 allocs=bytesAllocated=frees=matrices=prepare=stageCalls=currentCalls=0;
 allocationFails=injectAt=mode=0;
 leaseValid=poseAllowed=poseTyped=stageAllowed=1;
 level.time=1050;matrixX=5.5f;
 memset(cod1Actors,0,sizeof(cod1Actors[0]));
 memset(g_entities+1,0,sizeof(g_entities[1]));
 memset(&fixtureLease,0,sizeof(fixtureLease));
 fixtureLease.entity.slot=1;fixtureLease.entity.epoch=cod1EntityEpoch;fixtureLease.entity.generation=3;
 fixtureLease.serial=11;
 memset(&request,0,sizeof(request));
 request.kind=GSC_SPATIAL_GET_EYE;request.now_ms=level.time;request.receiver=fixtureLease.entity;
}
static void warm(void){
 CHECK(invoke()&&live==1&&!cod1ActorEyes[0].valid&&publish(&reply)&&live==0);
 CHECK(reply.kind==GSC_SPATIAL_RESULT_VECTOR&&reply.vector[0]==5.5f&&cod1ActorEyes[0].valid);
 CHECK(allocs==1&&bytesAllocated==sizeof(C1ALEyeSnapshot)&&frees==1&&stageCalls==1);
 CHECK(matrices==1&&prepare==1);
}
int main(void){
 unsigned i,j;
 GscSpatialNativeResult untouched;
 C1ActorEyeCache cache;
 CHECK(ActorLookPrivate(&cod1ActorEyeSync,sizeof(cod1ActorEyeSync)));
 setup();warm();
 allocationFails=1;matrixX=999;poseAllowed=0;
 for(i=0;i<100;i++){
  CHECK(invoke()&&reply.vector[0]==5.5f&&allocs==1&&frees==1&&!live);
  CHECK(matrices==1&&prepare==1&&stageCalls==1);
 }
 memset(&untouched,0xa7,sizeof(untouched));
 for(i=1;i<=6;++i)for(j=1;j<=2;++j){
  setup();warm();reply=untouched;mode=i;injectAt=j;currentCalls=0;
  CHECK(!invoke()&&!memcmp(&reply,&untouched,sizeof(reply)));
  CHECK(allocs==1&&frees==1&&matrices==1&&stageCalls==1&&!live&&!cod1ActorLookOperation.stage);
 }
 setup();warm();mode=7;injectAt=1;currentCalls=0;matrixX=42;
 CHECK(invoke()&&allocs==2&&stageCalls==2&&matrices==2&&live==1&&reply.vector[0]==42);
 CHECK(publish(&reply)&&cod1ActorEyes[0].origin[0]==42);
 setup();warm();mode=7;injectAt=1;currentCalls=0;allocationFails=1;reply=untouched;
 CHECK(!invoke()&&!memcmp(&reply,&untouched,sizeof(reply))&&!live&&stageCalls==1);
 setup();warm();cod1ActorEyes[0].valid=0;mode=8;injectAt=1;currentCalls=0;
 CHECK(invoke()&&reply.vector[0]==5.5f&&stageCalls==1&&matrices==1&&allocs==2&&frees==2&&!live);
 setup();poseTyped=0;CHECK(invoke()&&cod1ActorEyes[0].valid&&stageCalls==0&&allocs==1&&frees==1);
 setup();stageAllowed=0;reply=untouched;
 CHECK(!invoke()&&!memcmp(&reply,&untouched,sizeof(reply))&&stageCalls==1&&live==0&&!cod1ActorEyes[0].valid);
 setup();CHECK(invoke());cache=cod1ActorEyes[0];poseAllowed=0;
 CHECK(!publish(&reply)&&!memcmp(&cache,&cod1ActorEyes[0],sizeof(cache))&&!live);
 setup();CHECK(invoke());cache=cod1ActorEyes[0];
 CHECK(!publish(NULL)&&!memcmp(&cache,&cod1ActorEyes[0],sizeof(cache))&&!live);
 setup();CHECK(invoke());cache=cod1ActorEyes[0];((unsigned char*)&g_entities[1])[0]^=1;
 CHECK(!publish(&reply)&&!memcmp(&cache,&cod1ActorEyes[0],sizeof(cache))&&!live);
 setup();allocationFails=1;reply=untouched;
 CHECK(!invoke()&&!memcmp(&reply,&untouched,sizeof(reply))&&stageCalls==0&&matrices==0);
 setup();warm();reply=untouched;injectAt=2;currentCalls=0;mode=9;
 CHECK(!invoke()&&!memcmp(&reply,&untouched,sizeof(reply))&&allocs==1&&stageCalls==1);
 CHECK(!ActorEyeInvoke(NULL,&request,(GscSpatialNativeResult*)&cod1ActorEyeSync,NULL,0,current,&request));
 printf("EYE_HIT_RESULT sync=%u deferred=%u hits=100 hit_alloc=0 hit_pose=0 callback_refusals=13 changes=3 cold_refusals=5 private_range=1 retained=0\n",
  (unsigned)sizeof(C1ALEyeState),(unsigned)sizeof(C1ALEyeSnapshot));
 return 0;
}
'''


def source():
    files=candidate.all_sources()
    look=files[candidate.LOOK]
    registry=(ROOT/REGISTRY).read_text(encoding="utf-8").split("static cod1ActorCriticalState_t ActorStateQueueKernel",1)[0]
    generic=(ROOT/GENERIC).read_text(encoding="utf-8")
    a=generic.index("typedef struct {c1afl14State_t flags")
    b=generic.index('#include "g_cod1_actor_pose_read.h"',a)
    game=files["src/game/g_cod1_spatial_borrow.h"]
    gsc=files["src/game/cod1_gsc/gsc_spatial_borrow.h"]
    gsc=gsc.replace('#include "gsc_fixture.h"','#include "src/game/cod1_gsc/gsc_fixture.h"')
    game=game.replace('#include "cod1_gsc/gsc_fixture.h"','#include "src/game/cod1_gsc/gsc_fixture.h"')
    game=game.replace('#include "g_cod1_actor_read_phase.h"','#include "src/game/g_cod1_actor_read_phase.h"')
    game=game.replace('#include "cod1_gsc/gsc_spatial_borrow.h"',gsc)
    pose=files[POSE].replace('#include "../g_cod1_spatial_borrow.h"',game)
    layouts="#define C1GA_COUNT 2078u\n"+generic[a:b]+pose
    a=look.index("static struct {int busy")
    b=look.index("static int ActorLookScope(",a)
    look_layouts=look[a:b]
    marker=STATE.index("static int ActorLookPrepareQuery(")
    next_block=STATE.index("const GscSpatialNativeHost*G_Cod1SpatialNativeHost",marker)
    declarations=STATE[:marker]+STATE[next_block:]
    providers=STATE[marker:next_block]
    a=look.index("typedef struct {\n C1ALEyeState state;")
    b=look.index("const GscSpatialNativeHost*G_Cod1ActorSpatialNativeHost",a)
    eye=look[a:b]
    scopes="".join(function(look,"static int "+name+"(") for name in ("ActorLookScope","ActorLookFence","ActorLookBegin"))
    return PRELUDE+registry+layouts+declarations+look_layouts+scopes+providers+eye+CALLS


def pin(path):
    data=path.read_bytes()
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",required=True,type=Path)
    parser.add_argument("--asan",action="store_true")
    args=parser.parse_args()
    out=args.out.resolve()
    assert out.is_relative_to(ROOT/"build/native-game-runtime") and not out.exists()
    out.mkdir(parents=True)
    file=out/"eye_hit_test.c"
    look=out/"g_cod1_actor_look_host.inc"
    file.write_text(source(),encoding="utf-8",newline="\n")
    look.write_text(candidate.all_sources()[candidate.LOOK],encoding="utf-8",newline="\n")
    sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=candidate.all_sources)
    runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"))["msvc_environment"]()
    exe=out/"eye_hit_test.exe"
    dependencies=out/"dependencies.json"
    values=["cl","/nologo","/std:c11","/Od","/Gy","/Zi","/arch:SSE2","/D_CRT_SECURE_NO_WARNINGS",
            "/I"+str(ROOT),"/I"+str(ROOT/"src/game/gsc_host"),"/sourceDependencies",str(dependencies),str(file),"/Fe:"+str(exe),
            "/link","/OPT:REF","/STACK:8388608","/INCREMENTAL:NO"]
    if args.asan:
        values.insert(1,"/fsanitize=address")
    built=subprocess.run(values,cwd=out,capture_output=True)
    log=built.stdout+built.stderr
    (out/"compile.log").write_bytes(log)
    if built.returncode:
        print(log.decode(errors="replace")[-3800:])
        built.check_returncode()
    run=subprocess.run([exe],cwd=out,capture_output=True)
    (out/"stdout.log").write_bytes(run.stdout)
    (out/"stderr.log").write_bytes(run.stderr)
    print(run.stdout.decode(errors="strict").strip())
    if run.returncode:
        print(run.stderr.decode(errors="replace"))
        run.check_returncode()
    assert not run.stderr
    rows=json.loads(dependencies.read_text(encoding="utf-8-sig"))["Data"]
    includes={}
    for name in rows["Includes"]:
        p=Path(name)
        if p.is_relative_to(ROOT/"src"):
            includes[p.relative_to(ROOT).as_posix()]=pin(p)
    includes.update({REGISTRY:pin(ROOT/REGISTRY),GENERIC:pin(ROOT/GENERIC),candidate.LOOK:pin(look)})
    result=dict(asan=args.asan,exit_code=run.returncode,output=run.stdout.decode().strip(),
        stderr=pin(out/"stderr.log"),compiled_inputs=includes,counted_fixture=pin(file),exe=pin(exe),
        scope="Exact x86 ActorEyeInvoke, Look fences, Actor cache and completion bodies. Controlled external pose/lease/world callbacks.")
    (out/"receipt.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
