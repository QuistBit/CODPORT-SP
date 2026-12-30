/* Production server excerpts with controlled VM returns and one registered
 * model. The adapter supplies a snapshot, not an actual renderer. */
#define Com_Error ReaderError
#define Com_Printf ReaderPrint
#include "server.h"
#include "../qcommon/vm_local.h"
#include "../qcommon/cod1_actor_dobj_pose14.h"
#include <assert.h>
#include <limits.h>
#include <stdlib.h>
#include <stdio.h>
#include <stdarg.h>
server_t sv;
serverStatic_t svs;
static cvar_t shared,game;
cvar_t *sv_c1SharedDObj=&shared,*sv_gametype=&game;
static vm_t vm;
vm_t *gvm=&vm,*currentVM;
extern int fault,wide;
static int disposed,transfers,phase,callbacks;
static uint64_t previous;
void QDECL ReaderError(int code,const char*fmt,...){fprintf(stderr,"server %d %s\n",code,fmt);abort();}
void QDECL ReaderPrint(const char*fmt,...){abort();}
void Z_Free(void*p){assert(p);++disposed;free(p);}
void *Z_Malloc(int n){return calloc(1,n);}
static int CS_TableReady(void);
#include "sv_cod1_dobj_pool.h"
#define CD_BLOB_MAX (16 * 1024 * 1024)
static int CD_ScriptEligible(const cod1ScriptModelRequest_t*q,sharedEntity_t**e){abort();return 0;}
static int reads,loading,cancelled;
static cod1SpatialActorKey_t original,newKey;
static uint64_t topology;
extern void OnRead(void);
int FS_ReadFile(const char*path,void**out){
    int n=0;
    assert(out&&!(*out));
    printf("?%s\n",path);
    assert(fread(&n,4,1,stdin)==1&&n>0);
    *out=malloc(n);assert(*out&&fread(*out,1,n,stdin)==(size_t)n);
    ++reads;
    if(loading&&reads==3)OnRead();
    return n;
}
void FS_FreeFile(void*p){assert(p);free(p);}
static int CD_QueryResourcesValid(const void*p){return p!=NULL;}
void SV_C1SP_ResetDraw(void){}
qboolean CM_HasV59(void){return qtrue;}
#include "sv_cod1_dobj_frame_work.h"
#include "server.inc"
static void CDPA_Release(cdAssets_t*a){assert(!a);}
#include "history.inc"
static int transfer(void){
    assert(!SV_Cod1DObjFrameWorkCurrent().generation&&!currentVM&&!cdChangedCount&&!cdRetired);
    ++transfers;
    return SV_Cod1TransferEntityTrees();
}
#define SV_Cod1TransferEntityTrees transfer
#include "frame.inc"
#undef SV_Cod1TransferEntityTrees
static c1spRead_t history;
static c1spRow_t expected[10];
static c1spObject_t old;
static entityState_t packet;
static int enabled;
static void check_old(int current){
    c1spRead_t q=history;
    c1spObject_t result;
    c1spModels_t model;
    c1spRow_t rows[10];
    assert(C1SP_ClientCurrent(original.slot,&q,&result)==current);
    if(current)assert(result.key.topology==topology);
    q=history;
    if(!enabled){assert(!C1SP_ClientRead(&q,&result,NULL,0));return;}
    assert(C1SP_ClientRead(&q,&result,rows,10)&&!memcmp(&result,&old,sizeof(old)));
    assert(!memcmp(rows,expected,old.count*sizeof(*rows))&&C1SP_ClientModel(&q,&model));
    assert(model.topology==topology&&model.count==1&&!strcmp(model.models[0].model,"xmodel/character_airborne"));
    ++q.generation;assert(!C1SP_ClientRead(&q,&result,NULL,0)&&!C1SP_ClientModel(&q,&model));
}
extern void SetInitial(const cod1DObjSummary_t*);
static int frees,buildStatus;
static cod1DObjFree_t oldFree;
static void initial(cod1SpatialActorKey_t key){
    unsigned slot=key.slot;
    sharedEntity_t*e=SV_GentityNum(slot),*out=NULL;
    cod1DObjBuild_t q={0};cod1DObjSummary_t r={0};
    q.version=COD1_DOBJ_VERSION;q.bytes=sizeof(q);q.key=key;q.modelCount=1;
    strcpy(q.models[0].model,"xmodel/character_airborne");
    assert(SV_Cod1DObjBuild(&q,&r)==COD1_DOBJ_OK&&r.topologySerial&&reads==2&&r.boneCount);
    SetInitial(&r);topology=r.topologySerial;
    cod1SpatialEpoch=key.epoch;cod1SpatialActive=1;
    cod1SpatialActors[slot].active=1;cod1SpatialActors[slot].key=key;cod1SpatialActors[slot].entity=e;
    e->r.linked=qtrue;
    if(fault==6){e->r.contents=CONTENTS_BODY;e->s.solid=(32<<16)|(1<<8)|1;}
    assert(CD_OwnedHull(slot,e)&&CD_Eligible(&key,&out)==COD1_DOBJ_OK&&out==e);
    assert(CDT_Select(&key,topology,0,17,4)==COD1_DOBJ_INVALID&&!cdChangedCount);
    oldFree.version=COD1_DOBJ_VERSION;oldFree.bytes=sizeof(oldFree);oldFree.key=key;
}
void OldDuringLoad(void){
    assert(cod1DObjBuildBusy&&CS_KeyEqual(&cod1DObjPendingKey,&newKey));
    assert(SV_Cod1DObjFree(&oldFree)==COD1_DOBJ_STALE&&!cod1DObjBuildCancelled);
}
int server_build(const cod1DObjBuild_t*q,cod1DObjSummary_t*r){
    unsigned slot=q->key.slot;
    sharedEntity_t*e=SV_GentityNum(slot),*out=NULL;
    assert(q->key.slot==original.slot&&q->key.epoch==original.epoch&&
        q->key.generation==original.generation&&q->key.lease>original.lease);
    assert(!cod1DObjInstances[slot]&&!cod1SpatialActive&&!e->r.linked);
    newKey=q->key;loading=1;
    assert(CD_OwnedHull(slot,e)==(fault!=6));
    assert(CD_Eligible(&q->key,&out)==(fault==6?COD1_DOBJ_INVALID:COD1_DOBJ_OK));
    buildStatus=SV_Cod1DObjBuild(q,r);
    loading=0;
    if(buildStatus==COD1_DOBJ_OK){
        assert(cod1DObjInstances[slot]&&r->topologySerial>topology&&r->boneCount);
        assert(SV_Cod1DObjFree(&oldFree)==COD1_DOBJ_STALE);
        assert(CD_Eligible(&original,&out)==COD1_DOBJ_STALE);
        assert(CD_Eligible(&newKey,&out)==COD1_DOBJ_OK&&out==e);
    }else assert(!cod1DObjInstances[slot]);
    check_old(1);
    return buildStatus;
}
int ServerEvent(int op,const void*p,int reject){
    int rc;
    if(op==G_COD1_DOBJ_FREE){
        const cod1DObjFree_t*v=p;
        assert(CS_KeyEqual(&v->key,&original)||CS_KeyEqual(&v->key,&newKey));
        rc=SV_Cod1DObjFree(p);++frees;
        if(loading){assert(cod1DObjBuildCancelled);++cancelled;}
    }else{
        assert(op==G_COD1_SPATIAL_ACTOR_UNLINK&&!cod1DObjInstances[original.slot]);
        rc=SV_Cod1SpatialActorUnlink(p);assert(rc==COD1_SPATIAL_OK&&!cod1SpatialActive);
        if(fault==6)assert(!CD_OwnedHull(original.slot,SV_GentityNum(original.slot)));
    }
    if(spLatest==7)check_old(1);
    return rc;
}
static int success(void){return fault==0||fault==3||fault==7;}
extern void ReleaseActor(void);
extern int EndBoundary(void);
int QDECL VM_Call(vm_t*v,int command,...){
    va_list ap;int now;
    va_start(ap,command);now=va_arg(ap,int);va_end(ap);
    assert(v==gvm&&now==17050&&!currentVM);
    currentVM=v;
    svCod1DObjFrameWork_t receipt=SV_Cod1DObjFrameWorkCurrent();
    assert(receipt.generation>previous&&receipt.gameTime==now&&receipt.command==command);
    previous=receipt.generation;++callbacks;
    if(!phase)ReleaseActor();
    assert(!cod1SpatialActive&&!!cod1DObjInstances[original.slot]==success()&&!cdChangedCount&&!cdRetired);
    check_old(enabled);
    int result=phase==0?COD1_FRAME_MORE:phase==1?COD1_FRAME_TAIL:EndBoundary()?COD1_FRAME_DONE:COD1_FRAME_MORE;
    currentVM=NULL;
    return result;
}
static int QDECL entry(int command,...){abort();return 0;}
void ReaderCase(void*base,int stride,cod1SpatialActorKey_t key,c1spObject_t input,const c1spRow_t*rows){
    clientSnapshot_t f={0};

    unsigned slot=key.slot;
    assert(!spPending.session&&!cod1DObjEpoch&&!cod1SpatialActive);
    callbacks=disposed=transfers=0;original=key;enabled=1;reads=loading=frees=cancelled=0;
    sv.state=SS_GAME;sv.serverId=51;game.integer=GT_SINGLE_PLAYER;
    vm.dllHandle=&vm;vm.entryPoint=entry;
    sv.num_entities=145;sv.gentities=base;sv.gentitySize=stride;
    svs.snapshotEntities=&packet;svs.numSnapshotEntities=1;
    shared.integer=enabled;
    initial(key);input.key.topology=topology;
    packet=(entityState_t){0};
    packet.number=slot;packet.cod1TurretActorGeneration=key.generation;packet.cod1TurretEpochLo=(int)key.epoch;
    packet.cod1TurretActorVersion=input.version;packet.cod1TurretActorConfig=input.config;
    packet.cod1TurretActorTick=input.actorTick;packet.cod1TurretActorFlags=input.flags;
    sv.configstrings[input.config]="c1ta1|character_airborne@";
    f.num_entities=1;
    old=input;memcpy(expected,rows,input.count*sizeof(*rows));
    SV_C1SP_Begin(7,17050,&f);
    assert(SV_C1SP_Open()==enabled);
    history=(c1spRead_t){0};
    if(enabled){
        assert(C1SP_ServerPut(&input,rows)==1&&SV_C1SP_End()==1);
        c1spObject_t returned;
        assert(C1SP_ClientCurrent(slot,&history,&returned)&&history.message==7);
        history.current=0;
    }
    assert(cod1DObjInstances[slot]->references==1+enabled);
    check_old(enabled);
    for(phase=0;phase<3;phase++){
        svFrameSlice.running=qtrue;
        int code=SV_CallDObjFrameWork(phase<2?GAME_RUN_FRAME_SLICE:GAME_RUN_FRAME,17050,3);
        svFrameSlice.running=qfalse;
        assert(code==(phase==0?COD1_FRAME_MORE:phase==1?COD1_FRAME_TAIL:COD1_FRAME_DONE));
        assert(transfers==(phase==2)&&!SV_Cod1DObjFrameWorkCurrent().generation);

        check_old(enabled);
    }
    assert(callbacks==3);
    assert(buildStatus==(fault==6?COD1_DOBJ_INVALID:fault==2?COD1_DOBJ_STALE:COD1_DOBJ_OK));
    assert(cancelled==(fault==2));
    assert(reads==(fault==6||fault==7?2:fault==2?3:4));
    assert(frees==1+(!success()&&fault!=6));
    if(success()){
        cod1DObjInstance_t*m=cod1DObjInstances[slot];
        assert(CD_Associated(m)&&CS_KeyEqual(&m->key,&newKey)&&m->serial!=topology);
        assert(!CDT_Active(slot)&&!cdChangedCount);
        sv.configstrings[input.config]=fault==7?"c1ta1|character_airborne@":"c1ta1|character_airborne_101@";
        input.key.topology=m->serial;
        SV_C1SP_Begin(8,17100,&f);
        assert(C1SP_ServerPut(&input,rows)==1&&SV_C1SP_End()==1);
        c1spRead_t q;
        c1spObject_t latest;
        assert(C1SP_ClientCurrent(slot,&q,&latest)&&q.message==8&&latest.key.topology==m->serial);
        assert(latest.key.generation==old.key.generation&&latest.key.tree==old.key.tree);
        assert(latest.key.topology!=old.key.topology);
        c1spModels_t nowModel,oldModel;
        assert(C1SP_ClientModel(&q,&nowModel)&&C1SP_ClientModel(&history,&oldModel));
        assert(nowModel.topology==m->serial&&oldModel.topology==topology);
        assert(!strcmp(nowModel.models[0].model,fault==7?"xmodel/character_airborne":"xmodel/character_airborne_101"));
        assert(!strcmp(oldModel.models[0].model,"xmodel/character_airborne"));
        c1spObject_t retained;
        assert(C1SP_ClientRead(&history,&retained,NULL,0)&&retained.key.topology==topology);
        assert(SV_Cod1DObjFree(&oldFree)==COD1_DOBJ_STALE&&m==cod1DObjInstances[slot]);
        extern void ProbeReleaseBodyModel(void);
        ProbeReleaseBodyModel();
        assert(!cod1DObjInstances[slot]&&C1SP_ClientRead(&q,&latest,NULL,0));
        assert(C1SP_ClientModel(&history,&oldModel)&&oldModel.topology==topology);
    }
    SV_C1SP_Reset();
    for(unsigned j=0;j<CD_RESOURCE_MAX;j++)assert(!cod1DObjResources[j].references&&!cod1DObjResources[j].resource);
    assert(!cod1DObjEpoch&&!cod1SpatialEpoch&&!cod1DObjBuildBusy);
    printf("owner %d %d %d %d %d %d %d %d %d\n",wide,fault,success(),buildStatus,reads,frees,cancelled,callbacks,transfers);
}
