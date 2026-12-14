/* Actual publication and manifest functions, controlled send and GAME inputs. */
#define Com_Error ReaderError
#define Com_Printf ReaderPrint
#include "server.h"
#include "sv_cod1_shared_api.h"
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

int FS_ReadFile(const char*path,void**out){
    int n=0;
    assert(out&&!(*out));
    printf("?%s\n",path);
    assert(fread(&n,4,1,stdin)==1&&n>0);
    *out=malloc(n);assert(*out&&fread(*out,1,n,stdin)==(size_t)n);
    ++reads;

    return n;
}
void FS_FreeFile(void*p){assert(p);free(p);}
static int CD_QueryResourcesValid(const void*p){return p!=NULL;}
void SV_C1SP_ResetDraw(void);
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
#include "sv_cod1_client_clock.h"
static cvar_t fps;
cvar_t *sv_fps=&fps;
static struct {uint64_t start;int split;} svTickProbe;
void SV_MasterHeartbeat(void){}
void SV_CheckTimeouts(void){}
static uint64_t SV_TickClock(void){abort();return 0;}
static void SV_TickReport(uint64_t a,uint64_t b){abort();}
static int kind,modeCode,ends,fails,freed;
static int finish_snapshot(void){
 int rc=SV_C1SP_End();
 ++ends;if(!rc)++fails;
 return rc;
}
#define SV_C1SP_End finish_snapshot
#include "publish.inc"
#undef SV_C1SP_End
static c1spObject_t fresh;
static c1spRow_t nextRows[10];
static void describe(c1spObject_t input,clientSnapshot_t*f){
 packet=(entityState_t){0};
 packet.number=input.key.slot;packet.cod1TurretActorGeneration=input.key.generation;
 packet.cod1TurretEpochLo=(int)input.key.epoch;
 packet.cod1TurretActorVersion=input.version;packet.cod1TurretActorConfig=input.config;
 packet.cod1TurretActorTick=input.actorTick;packet.cod1TurretActorFlags=input.flags;
 sv.configstrings[input.config]=packet.number==144?"c1ta1|character_airborne@":"c1ta1|character_airborne_101@";
 f->num_entities=1;f->first_entity=0;
}
static cvar_t one;
cvar_t *sv_maxclients=&one;
static client_t local;
static int SV_RateMsec(client_t*c,int n){abort();return 0;}
void SV_Netchan_TransmitNextFragment(netchan_t*c){abort();}
static qboolean SV_TrySendClientSnapshot(client_t*c){
 assert(c==&local&&svs.time==17050);
 int n=c->netchan.outgoingSequence++;
 describe(fresh,&c->frames[n&PACKET_MASK]);
 return qtrue;
}
#include "send.inc"
int server_build(const cod1DObjBuild_t*q,cod1DObjSummary_t*r){
 int rc=SV_Cod1DObjBuild(q,r);
 assert(rc==COD1_DOBJ_OK&&r->topologySerial&&r->boneCount);
 if(q->key.slot==144){original=q->key;topology=r->topologySerial;}
 else{assert(q->key.slot==145);newKey=q->key;assert(r->topologySerial>topology);}
 return rc;
}
int release_model(const cod1DObjFree_t*q){
 assert(CS_KeyEqual(&q->key,freed?&newKey:&original));
 ++freed;
 return SV_Cod1DObjFree(q);
}
void Supply(c1spObject_t input,const c1spRow_t*rows){
 if(input.key.slot==144){
    assert(input.count==10&&input.key.topology==topology);
    old=input;memcpy(expected,rows,input.count*sizeof(*rows));
    history=(c1spRead_t){0};
    if(enabled){
        c1spObject_t returned;
        clientSnapshot_t f={0};
        describe(input,&f);
        SV_C1SP_Begin(7,17050,&f);
        assert(SV_C1SP_Open());
        assert(C1SP_ServerPut(&input,rows)==1&&SV_C1SP_End());
        assert(C1SP_ClientCurrent(144,&history,&returned)&&history.message==7);
        history.current=0;
        check_old(1);
    }
 }else{
    assert(input.count==6&&input.key.slot==145);
    fresh=input;memcpy(nextRows,rows,input.count*sizeof(*rows));
 }
}
extern void Exchange(void);
extern int vmMain(int,int,int,int,int,int,int,int);
extern int TryDrain(int);
int QDECL VM_Call(vm_t*v,int command,...){
 va_list ap;int now,abi,rc;
 va_start(ap,command);now=va_arg(ap,int);
 assert(v==gvm&&!currentVM);
 currentVM=v;
 if(command==GAME_COD1_XANIM_PUBLISH){
    abi=va_arg(ap,int);va_end(ap);
    assert(now==1||now==2);
    modeCode=10*modeCode+now;
    assert(!SV_Cod1DObjFrameWorkCurrent().generation);
    rc=vmMain(command,now,abi,0,0,0,0,0);
    assert(rc==COD1_XANIM_PUBLISH_API);
    if(enabled){
        assert((uint32_t)abi==C1SP_ABI&&SV_C1SP_Open());
        c1spEntity_t *e=SP_Entity(&spPending,145);
        assert(e&&!e->clocks);
        if(kind!=3){
            assert(C1SP_ServerPut(&fresh,nextRows)==1);
            if(kind==2)assert(!C1SP_ServerPut(&fresh,nextRows));
        }
    }else assert(!abi&&!SV_C1SP_Open());
    assert(!TryDrain(0));
 }else{
    va_end(ap);
    svCod1DObjFrameWork_t receipt=SV_Cod1DObjFrameWorkCurrent();
    assert(receipt.generation>previous&&receipt.gameTime==17050&&receipt.command==command&&now==17050);
    previous=receipt.generation;++callbacks;
    if(!phase)Exchange();
    assert(!TryDrain(0));
    rc=phase==0?COD1_FRAME_MORE:phase==1?COD1_FRAME_TAIL:COD1_FRAME_DONE;
 }
 currentVM=NULL;return rc;
}
int Witness(uint64_t a,uint64_t b,uint64_t model,uint64_t rev){
 c1spRead_t q;
 c1spObject_t result;
 c1spRow_t rows[10];
 c1spModels_t models;
 if(!enabled||currentVM||spPending.session||transfers!=1||!svC1Clock.ready||!svC1DrawAllowed||
    a!=old.key.tree||b!=fresh.key.tree||model!=fresh.key.topology||rev!=fresh.treeRevision)return 0;
 if(C1SP_ClientCurrent(144,&q,&result)||!C1SP_ClientCurrent(145,&q,&result))return 0;
 if(q.message<=7||q.session!=history.session||memcmp(&result,&fresh,sizeof(result)))return 0;
 if(!C1SP_ClientRead(&q,&result,rows,10)||memcmp(rows,nextRows,fresh.count*sizeof(*rows)))return 0;
 if(!C1SP_ClientModel(&q,&models)||models.topology!=model)return 0;
 check_old(0);
 return 1;
}
static int QDECL entry(int command,...){abort();return 0;}
extern void EndMap(void);
void RunServer(void*base,int stride){
 c1spRead_t q;
 c1spObject_t result;
 assert(!spPending.session&&!cod1DObjEpoch&&!cod1SpatialActive);
 callbacks=disposed=transfers=reads=freed=modeCode=ends=fails=0;
 enabled=fault!=4;
 sv.state=SS_GAME;sv.serverId=51;game.integer=GT_SINGLE_PLAYER;
 vm.dllHandle=&vm;vm.entryPoint=entry;
 sv.num_entities=146;sv.gentities=base;sv.gentitySize=stride;
 svs.snapshotEntities=&packet;svs.numSnapshotEntities=1;
 shared.integer=enabled;fps.integer=20;
 SV_SetSharedDObjSupport(qtrue);SV_SetXAnimPublishSupport(qtrue);
 kind=fault;
 memset(&local,0,sizeof(local));svs.clients=&local;one.integer=1;
 svs.time=17050;local.state=CS_ACTIVE;local.netchan.remoteAddress.type=NA_LOOPBACK;
 local.netchan.outgoingSequence=8;
 for(phase=0;phase<3;phase++){
    svFrameSlice.running=qtrue;
    int code=SV_CallDObjFrameWork(phase<2?GAME_RUN_FRAME_SLICE:GAME_RUN_FRAME,17050,3);
    svFrameSlice.running=qfalse;
    assert(code==(phase==0?COD1_FRAME_MORE:phase==1?COD1_FRAME_TAIL:COD1_FRAME_DONE));
    assert(transfers==(phase==2)&&!SV_Cod1DObjFrameWorkCurrent().generation);
    assert(!TryDrain(0));check_old(enabled);
 }
 assert(freed==1&&callbacks==3&&reads==4);
 local.nextSnapshotTime=svs.time+(fault==1);
 SV_PublishFrame(qtrue);
 if(fault==1){
    assert(!modeCode&&svXAnimNeedsPublish&&!TryDrain(0));check_old(1);
    assert(local.netchan.outgoingSequence==8);
    local.nextSnapshotTime=svs.time;SV_PublishFrame(qfalse);
 }
 assert(modeCode==1&&!svXAnimNeedsPublish);
 if(fault==2){
    assert(fails==1&&!svC1Clock.ready&&!TryDrain(0));check_old(0);
    assert(!C1SP_ClientCurrent(145,&q,&result));
    kind=0;SV_PublishFrame(qfalse);
    assert(modeCode==12&&C1SP_ClientCurrent(145,&q,&result)&&!svC1Clock.ready&&!TryDrain(0));
 }else if(fault==3){
    assert(!fails&&svC1Clock.ready&&!C1SP_ClientCurrent(145,&q,&result)&&!TryDrain(0));
 }else if(fault==4){
    assert(!ends&&!svC1Clock.ready&&!TryDrain(0));
 }else{
    assert(svC1Clock.ready&&C1SP_ClientCurrent(145,&q,&result));
    if(fault==5){SV_PublishFrame(qfalse);assert(modeCode==12);}
    assert(TryDrain(1));
    assert(Witness(old.key.tree,fresh.key.tree,fresh.key.topology,fresh.treeRevision));
 }
 check_old(0);
 printf("publish %d %d %d %d %d %d %d %d %d %d %d\n",wide,fault,callbacks,transfers,modeCode,ends,fails,
    svC1Clock.ready,C1SP_ClientCurrent(145,&q,&result),fault==0||fault==1||fault==5,reads);
 EndMap();assert(freed==2&&!cod1DObjEpoch);
 check_old(0);
 if(enabled){
    clientSnapshot_t empty={0};
    SV_C1SP_Begin(7+PACKET_BACKUP,17100,&empty);
    assert(!C1SP_ClientRead(&history,&result,NULL,0));
    c1spModels_t models;
    assert(!C1SP_ClientModel(&history,&models));
 }
 SV_C1SP_Reset();
 for(unsigned j=0;j<CD_RESOURCE_MAX;j++)assert(!cod1DObjResources[j].references&&!cod1DObjResources[j].resource);
}
