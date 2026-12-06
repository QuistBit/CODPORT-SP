/* Actual VM/pool/pose/point wrappers; authored module, model data and terminal
 * world query. Not real DLL loading, resource FS or full collision acceptance. */
#include "server.h"
#include "../qcommon/vm_local.h"
#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>
#include <string.h>
#include <limits.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"pair-engine:%d %s\n",__LINE__,#x);exit(1);}}while(0)
server_t sv;serverStatic_t svs;vm_t *gvm,*currentVM,*lastVM;
qboolean com_errorEntered;int vm_debugLevel;cvar_t *sv_gametype;
static vm_t module;static cvar_t single;
static int mode,poseCalls,pointCalls,hook,allocated,freed,vmCalls;
extern int QDECL Pair_GameEntry(int,...);
extern void Pair_GameDelete(int);
extern void Pair_GameTraceCheck(const float*,const float*,int);
qboolean CM_HasV59(void){return qtrue;}
void QDECL Com_Printf(const char*f,...){(void)f;}
void QDECL Com_Error(int code,const char*f,...){(void)code;(void)f;CHECK(0);}
int VM_CallCompiled(vm_t*v,int*a){(void)v;(void)a;CHECK(0);return 0;}
int VM_CallInterpreted(vm_t*v,int*a){(void)v;(void)a;CHECK(0);return 0;}
#include "vm_invocation.inc"
#include "vm_call_production.inc"
#include "vm_before_free_production.inc"
#include "vm_argptr_production.inc"
#include "sv_cod1_dobj_evaluation.inc"
#include "spatial_production.inc"
#include "sv_gentity_production.inc"
#include "dobj_helpers_production.inc"
#include "query_production.inc"
#include "free_production.inc"
#include "spatial_finite_production.inc"
/* Authored terminal: all geometry/target enumeration below this closure is
 * outside this pair test. Actual public query shape/output validation runs. */
static int CS_QueryTrace(trace_t*out,const float*start,const float*end,
 const float*mins,const float*maxs,const int32_t*passes,uint32_t mask,
 int capsule,int sight,int locational){
 (void)mins;(void)maxs;
 CHECK(mask==0x11&&!capsule&&!sight&&locational&&passes[0]==MAX_CLIENTS&&passes[1]==ENTITYNUM_NONE);
 Pair_GameTraceCheck(start,end,pointCalls);
 pointCalls++;if(mode==3)return COD1_SPATIAL_UNAVAILABLE;
 memset(out,0,sizeof(*out));out->fraction=mode==2?1:.5f;memcpy(out->endpos,end,12);return COD1_SPATIAL_OK;
}
#include "point_production.inc"
#define VMA(x) VM_ArgPtr(args[x])
static int Pair_Dispatch(int *args){switch(args[0]){
#include "dispatch_production.inc"
default:CHECK(0);return 0;
}}
#undef VMA
int QDECL Pair_EngineSyscall(int command,...){va_list a;int args[3];
 args[0]=command;va_start(a,command);args[1]=(int)(intptr_t)va_arg(a,void*);
 args[2]=command==G_COD1_DOBJ_FREE?0:(int)(intptr_t)va_arg(a,void*);va_end(a);
 if(command==G_COD1_DOBJ_QUERY)poseCalls++;
 return Pair_Dispatch(args);
}
void *Z_Malloc(int bytes){void*p;
 if(hook&&bytes==sizeof(c1DObjPoseCache_t)){
  hook=0;
  if(mode==8){vmCalls++;CHECK(VM_Call(gvm,GAME_CLIENT_THINK,29)==17);}
  if(mode==9||mode==15)Pair_GameDelete(mode==15);
  if(mode==10)VM_BeforeFree(gvm);
  if(mode==11)cod1DObjResources[1].identity++;
 }
 p=calloc(1,(size_t)bytes);CHECK(p);allocated++;return p;
}
void Z_Free(void*p){CHECK(p);freed++;free(p);}
void Pair_EngineBind(const cod1SpatialActorKey_t*key,uint64_t serial,
 void*entities,int stride,int count,int selected){
 cod1DObjInstance_t*object;cod1DObjResourceEntry_t*r;unsigned i;c1dtModelInput_t input;
 mode=selected;poseCalls=pointCalls=hook=allocated=freed=0;
 memset(&sv,0,sizeof(sv));sv.state=SS_GAME;sv.serverId=97;sv.gentities=entities;
 sv.gentitySize=stride;sv.num_entities=count;single.integer=GT_SINGLE_PLAYER;sv_gametype=&single;
 memset(&module,0,sizeof(module));gvm=&module;module.dllHandle=(void*)100;module.entryPoint=Pair_GameEntry;VM_Cod1InvocationAssign(&module);
 object=CD_NewInstance();r=cod1DObjResources+1;CHECK(!r->references);
 r->resource=Z_Malloc(sizeof(*r->resource));r->references=1;r->identity=201;strcpy(r->path,"xmodel/authored_weapon");
 strcpy(r->resource->modelName,"authored_weapon");strcpy(r->resource->partsName,"authored_parts");
 r->resource->skeleton.boneCount=4;r->resource->skeleton.rootCount=1;
 strcpy(r->resource->skeleton.boneName[0],"root");strcpy(r->resource->skeleton.boneName[1],mode==4?"absent_aim":"tag_aim");
 strcpy(r->resource->skeleton.boneName[2],mode==5?"absent_butt":"tag_butt");strcpy(r->resource->skeleton.boneName[3],"tag_flash");
 for(i=0;i<4;i++){r->resource->skeleton.parent[i]=i?(i==2?1:0):-1;r->resource->skeleton.sourceQ[i][3]=32767;}
 r->resource->skeleton.local[1].p[0]=1;r->resource->skeleton.local[1].p[1]=2;r->resource->skeleton.local[1].p[2]=3;r->resource->skeleton.local[2].p[1]=4;
 input.resource=r->resource;input.tagName="";CHECK(C1DT_Build(&input,1,&object->topology)==C1DT_OK);
 object->key=*key;if(mode==7)object->key.lease++;
 object->serial=serial;object->entity=SV_GentityNum(key->slot);object->resources[0].slot=1;object->resources[0].identity=r->identity;
 object->authoredCount=1;strcpy(object->authored[0].model,r->path);
 cod1DObjInstances[key->slot]=object;cod1DObjEpoch=key->epoch;CD_Mutated();hook=1;
}
int Pair_EngineInvoke(int target){vmCalls++;return VM_Call(gvm,GAME_RUN_FRAME,target);}
int Pair_EngineStat(int which){cod1DObjInstance_t*p=cod1DObjInstances[MAX_CLIENTS];cod1DObjEvaluation_t value;
 switch(which){case 0:return poseCalls;case 1:return pointCalls;case 2:return p&&p->pose;case 3:return p?(int)p->references:0;
 case 4:return !cod1DObjPosePending.object&&!vmInvocationAbort.cookie&&!SV_Cod1DObjEvaluationRead(&value);
 case 5:return allocated==freed;case 6:return vmCalls;}CHECK(0);return 0;
}
void Pair_EngineDispose(void){cod1DObjInstance_t*p=cod1DObjInstances[MAX_CLIENTS];
 if(p){cod1DObjResources[1].identity=p->resources[0].identity;cod1DObjInstances[MAX_CLIENTS]=NULL;CD_DisposeInstance(p);}
 cod1DObjEpoch=0;VM_BeforeFree(gvm);CHECK(allocated==freed);
}
