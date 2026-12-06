/* Actual proposed VM/pool/query/cache; authored map, module, resource data and
 * allocator/error leaves. No GAME allocation registry or firstthink claim. */
#include "server.h"
#include "../qcommon/vm_local.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <setjmp.h>
#include <limits.h>
#define CHECK(x) do { if(!(x)){fprintf(stderr,"pose-query:%d %s\n",__LINE__,#x);exit(1);} } while(0)
server_t sv; serverStatic_t svs;
vm_t *gvm,*currentVM,*lastVM;
qboolean com_errorEntered; int vm_debugLevel;
cvar_t *sv_gametype;
static vm_t module; static cvar_t single;
static sharedEntity_t entities[256];
static unsigned allocated,freed,groups,queries,entries;
static int mode,inAllocation,depth,freeReentry;
static jmp_buf escaped;
static cod1DObjPoseRequest_t sampleRequest;
static cod1DObjPoseResult_t answer,priorAnswer;
qboolean CM_HasV59(void){return qtrue;}
void QDECL Com_Printf(const char *f,...){(void)f;}
void QDECL Com_Error(int code,const char *f,...);
int VM_CallCompiled(vm_t *vm,int *args){(void)vm;(void)args;CHECK(0);return 0;}
int VM_CallInterpreted(vm_t *vm,int *args){(void)vm;(void)args;CHECK(0);return 0;}
#include "vm_invocation.inc"
#include "vm_call_production.inc"
#include "vm_before_free_production.inc"
#include "sv_cod1_dobj_evaluation.inc"
#include "spatial_production.inc"
#include "dobj_helpers_production.inc"
#include "query_production.inc"
#include "old_query_production.inc"
static int QDECL entry(int command,...);
sharedEntity_t *SV_GentityNum(int slot){CHECK(slot>=0&&slot<256);return entities+slot;}
int Q_stricmpn(const char *a,const char *b,int n){return _strnicmp(a,b,(size_t)n);}
static void discard(void){cod1DObjInstance_t *p=cod1DObjInstances[198];cod1DObjInstances[198]=NULL;CD_Mutated();if(p)CD_DisposeInstance(p);}
static cod1DObjInstance_t *create(unsigned ri){
    cod1DObjInstance_t *p=CD_NewInstance();
    cod1DObjResourceEntry_t *r=cod1DObjResources+ri;
    c1dtModelInput_t input;unsigned i;
    CHECK(p&&!r->references);
    r->resource=Z_Malloc(sizeof(*r->resource));CHECK(r->resource);
    r->references=1;r->identity=200+ri;strcpy(r->path,"xmodel/authored");
    strcpy(r->resource->modelName,"authored");strcpy(r->resource->partsName,"authored_parts");
    r->resource->skeleton.boneCount=4;r->resource->skeleton.rootCount=1;
    strcpy(r->resource->skeleton.boneName[0],"root");
    strcpy(r->resource->skeleton.boneName[1],"tag_aim");
    strcpy(r->resource->skeleton.boneName[2],"tag_butt");
    strcpy(r->resource->skeleton.boneName[3],"tag_flash");
    for(i=0;i<4;i++){r->resource->skeleton.parent[i]=i?(i==2?1:0):-1;r->resource->skeleton.sourceQ[i][3]=32767;}
    r->resource->skeleton.local[1].p[0]=1;r->resource->skeleton.local[1].p[1]=2;r->resource->skeleton.local[1].p[2]=3;
    r->resource->skeleton.local[2].p[1]=4;
    input.resource=r->resource;input.tagName="";CHECK(C1DT_Build(&input,1,&p->topology)==C1DT_OK);
    p->key.epoch=44;p->key.lease=70+ri;p->key.generation=3+ri;p->key.slot=198;
    p->serial=900+ri;p->entity=entities+198;p->resources[0].slot=(int)ri;p->resources[0].identity=r->identity;
    p->authoredCount=1;strcpy(p->authored[0].model,r->path);
    entities[198].s.number=198;cod1DObjInstances[198]=p;cod1DObjEpoch=44;CD_Mutated();return p;
}
void *Z_Malloc(int bytes){
    void *p;
    if(inAllocation&&bytes==sizeof(c1DObjPoseCache_t)){
        cod1DObjInstance_t *old=cod1DObjInstances[198];
        inAllocation=0;CHECK(old&&old->references==2);
        switch(mode){
        case 4:return NULL;
        case 5:discard();break;
        case 6:discard();create(2);break;
        case 7:CHECK(VM_Call(gvm,GAME_CLIENT_THINK,29)==17);break;
        case 8:sampleRequest.controls[0]=12;break;
        case 9:VM_BeforeFree(gvm);break;
        case 10:discard();VM_Cod1InvocationAbort();CHECK(!cod1DObjPosePending.object);break;
        case 11:discard();Com_Error(ERR_DROP,"authored allocation error");CHECK(0);break;
        case 12:{cod1DObjPoseRequest_t nested=sampleRequest;cod1DObjPoseResult_t out,before;memset(&out,0xa5,sizeof(out));before=out;CHECK(CD_PoseQuery(&nested,&out)==COD1_DOBJ_UNAVAILABLE&&!memcmp(&out,&before,sizeof(out)));break;}
        case 13:discard();freeReentry=1;Com_Error(ERR_DROP,"authored cleanup error");CHECK(0);break;
        case 17:sv.serverId++;break;
        case 18:entities[198].s.number=99;break;
        case 19:cod1DObjResources[1].identity++;break;
        case 20:old->serial++;break;
        case 21:CD_Mutated();break;
        }
    }
    p=calloc(1,(size_t)bytes);CHECK(p);allocated++;return p;
}
void Z_Free(void *p){CHECK(p);if(freeReentry){freeReentry=0;CHECK(!cod1DObjPosePending.object);VM_Cod1InvocationAbort();}freed++;free(p);}
void QDECL Com_Error(int code,const char *f,...){(void)code;(void)f;VM_Cod1InvocationAbort();longjmp(escaped,1);}
static int query(void){queries++;return SV_Cod1DObjQuery(&sampleRequest.query,(cod1DObjQueryResult_t*)&answer);}
static void refused(int status){cod1DObjPoseResult_t before;memset(&answer,0xa5,sizeof(answer));before=answer;{int got=query();if(got!=status)fprintf(stderr,"mode=%d expected=%d got=%d query=%u\n",mode,status,got,queries);CHECK(got==status&&!memcmp(&answer,&before,sizeof(answer)));}groups++;}
static void prepare(void){
    cod1DObjInstance_t *p;
    discard();memset(&sv,0,sizeof(sv));memset(entities,0,sizeof(entities));
    sv.gentities=entities;sv.gentitySize=sizeof(entities[0]);sv.num_entities=256;
    sv.serverId=97;sv.state=SS_GAME;single.integer=GT_SINGLE_PLAYER;sv_gametype=&single;
    memset(&module,0,sizeof(module));gvm=&module;module.dllHandle=(void*)198;module.entryPoint=entry;VM_Cod1InvocationAssign(&module);
    p=create(1);memset(&sampleRequest,0,sizeof(sampleRequest));
    sampleRequest.query.version=COD1_DOBJ_POSE_QUERY_VERSION;sampleRequest.query.bytes=sizeof(sampleRequest);
    sampleRequest.query.key=p->key;sampleRequest.query.topologySerial=p->serial;sampleRequest.query.phase=COD1_DOBJ_QUERY_POSE;
    strcpy(sampleRequest.query.tag,"tag_butt");sampleRequest.target=1000;depth=0;
}
static int QDECL entry(int command,...){
    cod1DObjInstance_t *p;cod1DObjPoseRequest_t original;unsigned before;uint32_t nan=0x7fc00000;
    entries++;if(command!=GAME_RUN_FRAME)return 17;
    CHECK(!depth++);p=cod1DObjInstances[198];CHECK(p&&p->references==1);original=sampleRequest;
    if(mode==0){
        CHECK(query()==COD1_DOBJ_OK&&answer.hasMatrix&&answer.boneIndex==2&&answer.target==1000);
        CHECK(answer.matrix[12]==1&&answer.matrix[13]==6&&answer.matrix[14]==3);priorAnswer=answer;
        CHECK(p->pose&&p->references==1&&C1DPC_Bit(p->pose->ready,0)&&C1DPC_Bit(p->pose->ready,2)&&!C1DPC_Bit(p->pose->ready,3));
        memcpy(sampleRequest.controls,&nan,4);CHECK(query()==COD1_DOBJ_OK&&!memcmp(&answer,&priorAnswer,sizeof(answer)));groups++;
    }else if(mode==1){
        before=allocated;sampleRequest.controls[0]=30;CHECK(query()==COD1_DOBJ_OK&&answer.serial!=priorAnswer.serial&&allocated==before);
        CHECK(memcmp(answer.matrix,priorAnswer.matrix,64));groups++;
    }else if(mode==2){
        before=allocated;strcpy(sampleRequest.query.tag,"absent");CHECK(query()==COD1_DOBJ_OK&&answer.boneIndex==-1&&!answer.hasMatrix&&!p->pose&&allocated==before);groups++;
    }else if(mode==3){
        sampleRequest.reserved=1;refused(COD1_DOBJ_INVALID);sampleRequest=original;
        sampleRequest.query.phase=9;refused(COD1_DOBJ_INVALID);sampleRequest=original;
        memset(sampleRequest.query.tag,'x',sizeof(sampleRequest.query.tag));refused(COD1_DOBJ_INVALID);sampleRequest=original;
        sampleRequest.query.bytes--;refused(COD1_DOBJ_INVALID);sampleRequest=original;
        sampleRequest.query.key.lease++;refused(COD1_DOBJ_STALE);sampleRequest=original;
        sampleRequest.query.topologySerial++;refused(COD1_DOBJ_STALE);sampleRequest=original;
        sampleRequest.target++;refused(COD1_DOBJ_UNAVAILABLE);sampleRequest=original;
        cod1DObjEpoch++;refused(COD1_DOBJ_STALE);cod1DObjEpoch--;
        cod1DObjResources[1].identity++;refused(COD1_DOBJ_STALE);cod1DObjResources[1].identity--;
        p->creationTree=7;refused(COD1_DOBJ_UNAVAILABLE);p->creationTree=0;
        p->references=~0u;refused(COD1_DOBJ_OVERFLOW);p->references=1;
        sv.gentitySize=0;refused(COD1_DOBJ_STALE);sv.gentitySize=sizeof(entities[0]);
    }else if(mode==14){
        CHECK(query()==COD1_DOBJ_OK&&p->pose);
        CHECK(CD_PoseQuery(&sampleRequest,(cod1DObjPoseResult_t*)p->pose)==COD1_DOBJ_INVALID);
        CHECK(CD_PoseQuery(&sampleRequest,(cod1DObjPoseResult_t*)p)==COD1_DOBJ_INVALID);
        CHECK(CD_PoseQuery(&sampleRequest,(cod1DObjPoseResult_t*)cod1DObjResources[1].resource)==COD1_DOBJ_INVALID);
        CHECK(CD_PoseQuery(&sampleRequest,(cod1DObjPoseResult_t*)&sampleRequest)==COD1_DOBJ_INVALID);
        CHECK(CD_PoseQuery(&sampleRequest,(cod1DObjPoseResult_t*)&cod1DObjPosePending)==COD1_DOBJ_INVALID);groups++;
    }else if(mode==15){
        cod1DObjQuery_t q=sampleRequest.query;cod1DObjQueryResult_t out;cod1DObjPoseResult_t prior;
        q.version=COD1_DOBJ_QUERY_VERSION;q.bytes=sizeof(q);q.phase=COD1_DOBJ_QUERY_BONE;
        CHECK(SV_Cod1DObjQuery(&q,&out)==COD1_DOBJ_OK&&out.boneIndex==2);
        strcpy(q.tag,"absent");CHECK(SV_Cod1DObjQuery(&q,&out)==COD1_DOBJ_OK&&out.boneIndex==-1);
        q.phase=COD1_DOBJ_QUERY_MODEL;q.tag[0]=0;CHECK(SV_Cod1DObjQuery(&q,&out)==COD1_DOBJ_OK&&!strcmp(out.model,"xmodel/authored"));
        memset(&answer,0xa5,sizeof(answer));prior=answer;CHECK(OldQuery(&sampleRequest.query,(cod1DObjQueryResult_t*)&answer)==COD1_DOBJ_INVALID&&!memcmp(&answer,&prior,sizeof(prior)));groups++;
    }else if(mode==16){
        strcpy(sampleRequest.query.tag,"root");memcpy(sampleRequest.controls,&nan,4);memcpy(sampleRequest.controls+1,&nan,4);memcpy(sampleRequest.controls+2,&nan,4);
        CHECK(query()==COD1_DOBJ_OK&&answer.boneIndex==0);
        sampleRequest.controls[0]=sampleRequest.controls[1]=0;strcpy(sampleRequest.query.tag,"tag_butt");CHECK(query()==COD1_DOBJ_OK);priorAnswer=answer;
        strcpy(sampleRequest.query.tag,"tag_flash");refused(COD1_DOBJ_UNAVAILABLE);CHECK(!p->pose->failed&&!C1DPC_Bit(p->pose->ready,3));
        sampleRequest.controls[2]=0;CHECK(query()==COD1_DOBJ_OK&&answer.boneIndex==3);CHECK(!memcmp(p->pose->pose.matrix[2],priorAnswer.matrix,64));groups++;
    }else{
        inAllocation=1;
        if(mode==4)refused(COD1_DOBJ_UNAVAILABLE);
        else if(mode==12){CHECK(query()==COD1_DOBJ_OK&&answer.hasMatrix);groups++;}
        else refused(COD1_DOBJ_STALE);
        if(mode==6)CHECK(cod1DObjInstances[198]&&cod1DObjInstances[198]->key.generation==5&&!cod1DObjInstances[198]->pose);
        if(mode==8)CHECK(!cod1DObjInstances[198]->pose);
        if(mode==19)cod1DObjResources[1].identity--;
        if(mode==18)entities[198].s.number=198;
        if(mode==20)p->serial--;
    }
    CHECK(!cod1DObjPosePending.object&&!vmInvocationAbort.cookie);depth--;return 31;
}
int main(void){
    int i;prepare();mode=0;refused(COD1_DOBJ_UNAVAILABLE);
    CHECK(VM_Call(gvm,GAME_RUN_FRAME,1000)==31);mode=1;CHECK(VM_Call(gvm,GAME_RUN_FRAME,1000)==31);
    for(i=2;i<=21;i++){
        prepare();mode=i;
        if(i==11||i==13){if(!setjmp(escaped)){VM_Call(gvm,GAME_RUN_FRAME,1000);CHECK(0);}depth=0;groups++;CHECK(!cod1DObjInstances[198]&&!cod1DObjPosePending.object&&!vmInvocationAbort.cookie);}
        else CHECK(VM_Call(gvm,GAME_RUN_FRAME,1000)==31);
        discard();CHECK(allocated==freed&&!inAllocation);
    }
    printf("DOBJ_POSE_QUERY_RESULT groups=%u queries=%u entries=%u allocations=%u frees=%u passed actual_vm_pool_query_cache=1 authored_map_resources_allocator=1\n",groups,queries,entries,allocated,freed);return 0;
}
