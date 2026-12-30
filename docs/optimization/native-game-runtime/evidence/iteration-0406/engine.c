#include "server.h"
#include "vm_local.h"
#include "sv_cod1_shared_api.h"
#include <float.h>
#include <assert.h>
#include "basic.inc"
#include "spatial.inc"
#include "sv_cod1_dobj.inc"
#include "model_fixture.inc"

vm_t *gvm,*currentVM;
static vm_t primaryVM,otherVM;
static cvar_t gt;
cvar_t *sv_gametype=&gt;
qboolean CM_HasV59(void){return qtrue;}
void QDECL Com_Error(int code,const char *fmt,...){fprintf(stderr,"error %d %s\n",code,fmt);abort();}
#include "dispatch.inc"
extern int gameCommand(int,int,int);
void dllEntry(int (QDECL *)(int,...));
int trap_Cod1DObjTree(const cod1TreeSelect_t *,cod1TreeResult_t *);
static int QDECL entry(int command,...){
    va_list ap;int now,budget;
    va_start(ap,command);
    now=va_arg(ap,int);budget=va_arg(ap,int);va_end(ap);
    return gameCommand(command,now,budget);
}
/* Controlled native entry. The reverse route uses the actual VM_DllSyscall. */
int QDECL VM_Call(vm_t *vm,int command,...) {
    va_list ap;int now,budget,r;vm_t *prior=currentVM;
    currentVM=vm;va_start(ap,command);
    now=va_arg(ap,int);budget=command==GAME_RUN_FRAME_SLICE?va_arg(ap,int):0;
    va_end(ap);
    r=vm->entryPoint(command,now,budget);currentVM=prior;
    return r;
}
static unsigned slot=144;
static int checks;
uint64_t prepareEngine(void){
    cod1TreeSelect_t q={0};cod1TreeResult_t out={0};
    assert(sizeof(q)==64 && sizeof(out)==24 && COD1_STATE_ABI==79);
    primaryVM.dllHandle=&primaryVM;primaryVM.entryPoint=entry;primaryVM.systemCall=pairedDispatch;
    otherVM=primaryVM;gvm=&primaryVM;currentVM=&otherVM;dllEntry(VM_DllSyscall);
    sv.gentities=entities;sv.gentitySize=sizeof(entities[0]);sv.num_entities=256;
    sv.serverId=10;sv.state=SS_GAME;gt.integer=GT_SINGLE_PLAYER;
    init(slot,3);b.key.epoch=77;drop.key=b.key;
    loadmodel("xmodel/c47");
    entities[slot].r.linked=qtrue;entities[slot].r.svFlags=0;entities[slot].r.contents=0x2080;
    q.version=COD1_TREE_API;q.bytes=sizeof(q);q.key=b.key;q.topology=result.topologySerial;
    q.gameTime=17000;q.definition=111;q.nodes=16;
    assert(trap_Cod1DObjTree(&q,&out)==COD1_DOBJ_UNAVAILABLE);
    currentVM=gvm;
    assert(trap_Cod1DObjTree(&q,&out)==COD1_DOBJ_UNAVAILABLE);
    q.bytes--;assert(trap_Cod1DObjTree(&q,&out)==COD1_DOBJ_INVALID);q.bytes++;
    assert(trap_Cod1DObjTree(&q,(cod1TreeResult_t*)&q)==COD1_DOBJ_INVALID);
    assert(!out.revision&&!out.frame&&!cdChangedCount);
    currentVM=&otherVM;
    return result.topologySerial;
}
void refuseTime(void){
    cod1TreeSelect_t q={0};cod1TreeResult_t out={0};
    q.version=1;q.bytes=sizeof(q);q.key=b.key;q.topology=result.topologySerial;
    q.gameTime=16999;q.definition=111;q.nodes=16;
    assert(trap_Cod1DObjTree(&q,&out)==COD1_DOBJ_UNAVAILABLE);
    ++q.gameTime;++q.key.lease;
    assert(trap_Cod1DObjTree(&q,&out)==COD1_DOBJ_STALE);
    --q.key.lease;
    ++sv.serverId;
    assert(trap_Cod1DObjTree(&q,&out)==COD1_DOBJ_UNAVAILABLE);
    --sv.serverId;
    sv.restarting=qtrue;
    assert(trap_Cod1DObjTree(&q,&out)==COD1_DOBJ_UNAVAILABLE);
    sv.restarting=qfalse;
    assert(!out.revision&&!out.frame&&!cdChangedCount);
    ++checks;
}
static int execute(int command,int time,int budget){
    int r;
    svFrameSlice.running=qtrue;
    r=SV_CallDObjFrameWork(command,time,budget);
    svFrameSlice.running=qfalse;
    assert(!SV_Cod1DObjFrameWorkCurrent().generation && currentVM==&otherVM);
    return r;
}
void runEngine(int mode){
    cdTreeSlot_t *m=cdTrees+slot;
    uint64_t before=svDObjWorkGeneration;
    assert(VM_Call(gvm,GAME_OPEN_FRAME,17000)==1);
    assert(execute(GAME_RUN_FRAME_SLICE,17000,1)==COD1_FRAME_MORE);
    assert(m->server.tree && m->server.tree->nodes==16 && !m->client.tree && cdChangedCount==1);
    assert(execute(GAME_RUN_FRAME_SLICE,17000,1)==COD1_FRAME_TAIL);
    assert(!m->client.tree && cdChangedCount==1);
    assert(!SV_Cod1DObjFrameWorkCurrent().generation);
    assert(execute(GAME_RUN_FRAME,17000,0)==COD1_FRAME_DONE);
    assert(m->client.tree==m->server.tree && m->client.tree && !cdChangedCount && !cdRetired);
    if(mode){
        assert(VM_Call(gvm,GAME_OPEN_FRAME,17050)==1);
        assert(execute(GAME_RUN_FRAME_SLICE,17050,1)==COD1_FRAME_TAIL);
        assert(!m->server.tree && m->client.tree && cdChangedCount==1 && cdRetired && cdRetired->next);
    }
    assert(execute(GAME_RUN_FRAME,17050,0)==COD1_FRAME_DONE);
    assert(!m->client.tree&&!m->server.tree&&!cdChangedCount&&!cdRetired);
    assert(SV_Cod1DObjFree(&drop)==COD1_DOBJ_OK && made==gone);
    printf("physical=%llu checks=%d reads=%d alloc=%d free=%d\n",svDObjWorkGeneration-before,checks,reads,made,gone);
}
