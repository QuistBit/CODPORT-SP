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
static void CD_ReleaseResource(void *ref){(void)ref;}
static void CD_ScriptRelease(void *s){abort();}
static int CD_QueryResourcesValid(const void*p){return p!=NULL;}
void SV_C1SP_ResetDraw(void){}
qboolean CM_HasV59(void){return qtrue;}
#include "server.inc"
#include "sv_cod1_dobj_frame_work.h"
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
static cod1SpatialActorKey_t original;
static int enabled;
static void check_old(int current){
    c1spRead_t q=history;
    c1spObject_t result;
    c1spModels_t model;
    c1spRow_t rows[10];
    assert(C1SP_ClientCurrent(original.slot,&q,&result)==current);
    if(current)assert(result.key.topology==101);
    q=history;
    if(!enabled){assert(!C1SP_ClientRead(&q,&result,NULL,0));return;}
    assert(C1SP_ClientRead(&q,&result,rows,10)&&!memcmp(&result,&old,sizeof(old)));
    assert(!memcmp(rows,expected,old.count*sizeof(*rows))&&C1SP_ClientModel(&q,&model));
    assert(model.topology==101&&model.count==1&&!strcmp(model.models[0].model,"xmodel/probe"));
    ++q.generation;assert(!C1SP_ClientRead(&q,&result,NULL,0)&&!C1SP_ClientModel(&q,&model));
}
static void install(cod1SpatialActorKey_t key,uint64_t serial){
    unsigned slot=key.slot;
    sharedEntity_t*e=SV_GentityNum(slot);
    cod1DObjInstance_t*m=CD_NewInstance();
    assert(m&&!cod1DObjInstances[slot]&&!cod1SpatialActive&&e->s.number==slot);
    m->key=key;m->entity=e;m->serial=serial;
    m->topology.modelCount=m->authoredCount=1;
    strcpy(m->authored[0].model,"xmodel/probe");
    cod1DObjInstances[slot]=m;cod1DObjEpoch=cod1SpatialEpoch=key.epoch;cod1SpatialActive=1;
    cod1SpatialActors[slot].active=1;cod1SpatialActors[slot].key=key;cod1SpatialActors[slot].entity=e;
    e->r.linked=qtrue;
    assert(CD_Associated(m)&&CS_StateAssociated(slot,e));
    assert(!CDT_Active(slot)&&CDT_Select(&key,serial,0,17,4)==COD1_DOBJ_INVALID&&!cdChangedCount);
}
int ServerEvent(int op,const void*p,int reject){
    int answer;
    assert(SV_Cod1DObjFrameWorkCurrent().generation&&phase==0);
    if(op==G_COD1_DOBJ_FREE){
        cod1DObjFree_t v=*(const cod1DObjFree_t*)p;
        assert(CS_KeyEqual(&v.key,&original)&&cod1SpatialActive&&cod1DObjInstances[v.key.slot]);
        if(reject)++v.key.generation;
        answer=SV_Cod1DObjFree(&v);
        assert(answer==(reject?COD1_DOBJ_STALE:COD1_DOBJ_OK));
        assert(!!cod1DObjInstances[v.key.slot]==reject&&cod1SpatialActive);
        assert(disposed==(!reject&&!enabled));
    }else{
        cod1SpatialActorUnlink_t v=*(const cod1SpatialActorUnlink_t*)p;
        assert(op==G_COD1_SPATIAL_ACTOR_UNLINK&&CS_KeyEqual(&v.key,&original)&&!cod1DObjInstances[v.key.slot]);
        if(reject)++v.key.lease;
        answer=SV_Cod1SpatialActorUnlink(&v);
        assert(answer==(reject?COD1_SPATIAL_STALE:COD1_SPATIAL_OK));
        assert(cod1SpatialActive==reject&&!!SV_GentityNum(v.key.slot)->r.linked==reject);
    }
    check_old(enabled);
    return answer;
}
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
    assert(!cod1SpatialActive&&!cod1DObjInstances[original.slot]&&!cdChangedCount&&!cdRetired);
    check_old(enabled);
    int result=phase==0?COD1_FRAME_MORE:phase==1?COD1_FRAME_TAIL:EndBoundary()?COD1_FRAME_DONE:COD1_FRAME_MORE;
    currentVM=NULL;
    return result;
}
static int QDECL entry(int command,...){abort();return 0;}
void ReaderCase(void*base,int stride,cod1SpatialActorKey_t key,c1spObject_t input,const c1spRow_t*rows){
    clientSnapshot_t f={0};
    cod1DObjFree_t release={0};
    cod1SpatialActorUnlink_t unlink={0};
    cod1SpatialActorKey_t next=key;
    unsigned slot=key.slot;
    assert(!spPending.session&&!cod1DObjEpoch&&!cod1SpatialActive);
    callbacks=disposed=transfers=0;original=key;enabled=fault!=0;
    sv.state=SS_GAME;sv.serverId=51;game.integer=GT_SINGLE_PLAYER;
    vm.dllHandle=&vm;vm.entryPoint=entry;
    sv.num_entities=145;sv.gentities=base;sv.gentitySize=stride;
    svs.snapshotEntities=&packet;svs.numSnapshotEntities=1;
    shared.integer=enabled;
    install(key,101);
    packet=(entityState_t){0};
    packet.number=slot;packet.cod1TurretActorGeneration=key.generation;packet.cod1TurretEpochLo=(int)key.epoch;
    packet.cod1TurretActorVersion=input.version;packet.cod1TurretActorConfig=input.config;
    packet.cod1TurretActorTick=input.actorTick;packet.cod1TurretActorFlags=input.flags;
    sv.configstrings[input.config]="c1ta1|probe@";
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
        assert(code==(phase==0?COD1_FRAME_MORE:phase==1?COD1_FRAME_TAIL:fault==4?COD1_FRAME_MORE:COD1_FRAME_DONE));
        assert(transfers==(phase==2&&fault!=4)&&!SV_Cod1DObjFrameWorkCurrent().generation);
        assert(disposed==!enabled);
        check_old(enabled);
    }
    assert(callbacks==3);
    if(fault==4){
        /* The error boundary did not complete the frame. Retire the scene,
         * never offer a new snapshot after this simulated GAME error. */
        SV_C1SP_Reset();
        assert(disposed==1&&!C1SP_Stamp(7,17050)&&!C1SP_ClientRead(&history,&input,NULL,0));
        printf("reader %d %d %d %u %d %d 0 %d\n",wide,fault,enabled,old.count,callbacks,transfers,disposed);
        return;
    }
    ++next.generation;++next.lease;
    install(next,102);
    release.version=COD1_DOBJ_VERSION;release.bytes=sizeof(release);release.key=key;
    unlink.version=COD1_SPATIAL_VERSION;unlink.bytes=sizeof(unlink);unlink.key=key;
    assert(SV_Cod1DObjFree(&release)==COD1_DOBJ_STALE&&SV_Cod1SpatialActorUnlink(&unlink)==COD1_SPATIAL_STALE);
    assert(cod1DObjInstances[slot]->serial==102&&cod1SpatialActive);
    check_old(enabled);
    f.num_entities=0;
    if(enabled){
        SV_C1SP_Begin(8,17100,&f);assert(SV_C1SP_End()==1);
        check_old(0);
        SV_C1SP_Begin(7+PACKET_BACKUP-1,17150,&f);assert(SV_C1SP_End()==1);
        check_old(0);assert(!disposed);
        SV_C1SP_Begin(7+PACKET_BACKUP,17200,&f);
        assert(disposed==1&&!C1SP_Stamp(7,17050)&&!C1SP_ClientRead(&history,&input,NULL,0));
        assert(SV_C1SP_End()==1);
    }
    release.key=unlink.key=next;
    assert(SV_Cod1DObjFree(&release)==COD1_DOBJ_OK&&SV_Cod1SpatialActorUnlink(&unlink)==COD1_SPATIAL_OK);
    assert(disposed==2&&!cod1SpatialActive&&!cod1DObjInstances[slot]);
    SV_C1SP_Reset();
    printf("reader %d %d %d %u %d %d %d %d\n",wide,fault,enabled,old.count,callbacks,transfers,enabled?PACKET_BACKUP:0,disposed);
}
