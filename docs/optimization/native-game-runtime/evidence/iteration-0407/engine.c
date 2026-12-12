#include "server.h"
#include "vm_local.h"
#include "sv_cod1_shared_api.h"
#include <float.h>
#include <assert.h>
#include "basic.inc"
#include "spatial.inc"
#include "sv_cod1_dobj.inc"
static int interruptLoad;
extern void retireDuringLoad(void);
#include "model_fixture.inc"
static void linkProbe(sharedEntity_t *);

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
static unsigned links,areas[4],count;
static cdTree_t *original;
static uint64_t before;
static void linkProbe(sharedEntity_t *ent) {
    cdTreeSlot_t *s=cdTrees+slot;
    assert(ent==SV_GentityNum(slot) && s->owner==original && s->script==ent);
    assert(ent->s.modelindex==s->scriptIndex);
    if(ent->s.modelindex) {
        assert(s->server.model && s->server.tree==original && count<4);
        assert(!strcmp(s->server.model->authored[0].model,sv.configstrings[CS_MODELS+ent->s.modelindex]));
        areas[count++]=s->server.bank;
    } else assert(!s->server.tree&&!s->server.model);
    ent->r.linked=qtrue; ++links;
}
void prepareEngine(void *base,int stride){
    cod1ScriptModelRequest_t q={0};cod1ScriptModelResult_t out={0};
    assert(sizeof(q)==120 && sizeof(out)==32 && COD1_STATE_ABI==80);
    primaryVM.dllHandle=&primaryVM;primaryVM.entryPoint=entry;primaryVM.systemCall=pairedDispatch;
    otherVM=primaryVM;gvm=&primaryVM;currentVM=&otherVM;dllEntry(VM_DllSyscall);
    sv.gentities=base;sv.gentitySize=stride;sv.num_entities=256;
    sv.serverId=10;sv.state=SS_GAME;gt.integer=GT_SINGLE_PLAYER;
    sv.configstrings[CS_MODELS+1]="xmodel/c47";
    sv.configstrings[CS_MODELS+2]="xmodel/crate_misc1";
    assert(SV_Cod1DObjScriptModel(&q,&out)==COD1_DOBJ_INVALID);
    q.version=1;q.bytes=sizeof(q);
    assert(SV_Cod1DObjScriptModel(&q,&out)==COD1_DOBJ_UNAVAILABLE);
    links=count=0;
}
static int execute(int command,int time,int budget){
    int r;
    svFrameSlice.running=qtrue;
    r=SV_CallDObjFrameWork(command,time,budget);
    svFrameSlice.running=qfalse;
    assert(!SV_Cod1DObjFrameWorkCurrent().generation && currentVM==&otherVM);
    return r;
}
void runEngine(int mode) {
    cdTreeSlot_t *s=cdTrees+slot;
    unsigned n;
    cod1DObjFree_t old={0};
    before=svDObjWorkGeneration;
    assert(VM_Call(gvm,GAME_OPEN_FRAME,17000)==1);
    assert(execute(GAME_RUN_FRAME_SLICE,17000,1)==COD1_FRAME_MORE);
    original=s->owner;
    if(mode==2) {
        cod1DObjInstance_t *m=cod1DObjInstances[slot];
        assert(m && s->script && original && s->server.tree==original && s->server.model==m && !s->client.tree);
        assert(execute(GAME_RUN_FRAME,17000,0)==COD1_FRAME_DONE);
        assert(s->client.tree==original && s->client.model==m);
        assert(execute(GAME_RUN_FRAME,17050,0)==COD1_FRAME_DONE);
        assert(!s->owner && !s->server.tree && !s->client.tree && s->script && cod1DObjInstances[slot]==m);
        assert(execute(GAME_RUN_FRAME,17100,0)==COD1_FRAME_DONE);
        assert(!s->script && !cod1DObjInstances[slot] && !cdScriptCount && !cdRetired && made==gone);
        printf("model-first stop-keeps-topology entries=%llu alloc=%d free=%d\n",svDObjWorkGeneration-before,made,gone);
        return;
    }
    assert(original && original->nodes==16 && !s->server.tree && !s->client.tree && cdChangedCount==1);
    old.version=1;old.bytes=sizeof(old);old.key=original->key;
    ++old.key.generation;assert(SV_Cod1DObjFree(&old)==COD1_DOBJ_STALE);
    assert(execute(GAME_RUN_FRAME_SLICE,17000,1)==COD1_FRAME_TAIL);
    assert(execute(GAME_RUN_FRAME,17000,0)==COD1_FRAME_DONE);
    assert(s->owner==original&&!s->server.tree&&!s->client.tree&&!cdChangedCount);
    interruptLoad=mode;
    for(n=1;n<=(mode?1u:5u);++n) {
        unsigned now=17000+n*50;
        assert(VM_Call(gvm,GAME_OPEN_FRAME,now)==1);
        assert(execute(GAME_RUN_FRAME_SLICE,now,1)==COD1_FRAME_TAIL);
        if(!mode){
            assert(cdChangedCount==1);
            if(n!=5)assert(s->owner==original&&!cdRetired);
            if(n==1)assert(!s->client.tree&&s->server.model);
            if(n==2)assert(s->client.bank==0 && s->server.bank==1 && count==3);
            if(n==3)assert(s->client.tree && !s->server.tree);
            if(n==4)assert(!s->client.tree&&s->server.bank==1);
            if(n==5)assert(s->client.tree&&!s->server.tree&&!s->owner&&cdRetired==original);
        }
        assert(execute(GAME_RUN_FRAME,now,0)==COD1_FRAME_DONE);
        assert(!cdChangedCount&&!cdRetired);
        if(!mode && n==3)assert(!s->client.tree&&s->owner==original);
    }
    assert(!s->script && !s->owner && !s->server.tree && !s->client.tree && !cdScriptCount &&
           !cod1DObjInstances[slot] && !cod1DObjEpoch && !cdScriptEpoch && made==gone);
    if(!mode){
        assert(count==4&&links==7&&!areas[0]&&areas[1]==1&&areas[2]==1&&areas[3]==1);
        printf("areas=0,1,1,1 links=%u entries=%llu alloc=%d free=%d\n",links,svDObjWorkGeneration-before,made,gone);
    }else{
        assert(!links&&!count&&!interruptLoad);
        printf("retired in FS entries=%llu alloc=%d free=%d\n",svDObjWorkGeneration-before,made,gone);
    }
}
