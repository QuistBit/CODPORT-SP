/* Receipt only. No raw resources, coordinates or DObj snapshots leave the process. */
#include <stdio.h>
#include <stdlib.h>
#include <io.h>
#include <fcntl.h>
#include "server.h"
#include "sv_cod1_shared_api.h"
#include "cod1_spatial.h"
#include "cod1_actor_dobj_pose14.h"
#include "cod1_actor_sparse_tree14.h"
server_t sv;
#include "vm_local.h"
#include "bg_cod1_script_entity.h"
vm_t *gvm,*currentVM;
#include "query.inc"
#define CHECK(c) do{if(!(c)){fprintf(stderr,"failed at line %d\n",__LINE__);exit(1);}}while(0)
static void *blob(size_t *n){
 unsigned size;
 CHECK(fread(&size,4,1,stdin)==1&&size&&size<=C1AR14_CLIP_LIMIT);
 void *p=malloc(size);
 CHECK(p&&fread(p,1,size,stdin)==size);*n=size;return p;
}

static unsigned allocated,loads;
static unsigned modelReads,partsReads,forced;
static const char *path[]={"xmodel/parachute_animrig","xmodelparts/parachute_animrig1",
  "xanim/player_landing_roll","xmodel/parachute_animrig_churchguy","xmodelparts/parachute_animrig_churchguy1"};
static void *files[5];
static size_t sizes[5];
void *Z_Malloc(int n){CHECK(n>0);void *p=calloc(1,n);CHECK(p);allocated++;return p;}
void Z_Free(void *p){CHECK(p&&allocated);allocated--;free(p);}
int FS_ReadFile(const char *s,void **out){
 for(unsigned k=0;k<5;k++)if(!strcmp(path[k],s)){
  if(k==2)loads++;else if(k==0||k==3)modelReads++;else partsReads++;
  *out=malloc(sizes[k]);CHECK(*out);memcpy(*out,files[k],sizes[k]);
  return (int)sizes[k];
 }
 abort();
}
void FS_FreeFile(void *p){
 CHECK(p);free(p);
 if(forced&&!--forced)svDObjFrameWork.receipt.generation++;
}
static double maxAxis,maxPos;
static float initial[16];
static unsigned hits,comparisons;
static cod1PlayRequest_t p;
static cod1ScriptModelRequest_t req;
static int changed(const float *a,const float *b){
 for(int i=0;i<15;i++)if(i%4!=3&&fabs((double)a[i]-b[i])>1.e-5)return 1;
 return 0;
}
/* Private baseline from E0435. Both this and the paired query call
 * the updated resolver so an extra read would change the revision. */
static const float *CDS_CurrentRow(const cod1PlayRequest_t *q,const cod1ScriptModelRequest_t *r,
 uint64_t frame,const char *name){
 const float *row=NULL;
 return q&&CDS_ResolveTag(r,frame,name,0,0,q,2,&row)==2?row:NULL;
}
static const float *CDS_BindRow(const cod1ScriptModelRequest_t *r,uint64_t frame,const char *name,
 uint64_t def,unsigned count){
 const float *row=NULL;
 return CDS_ResolveTag(r,frame,name,def,count,NULL,2,&row)==2?row:NULL;
}
extern int bridge(const cod1ScriptModelRequest_t *,int,int,cod1ScriptTagResult_t *);
extern void selected(const cod1ScriptModelRequest_t *,unsigned,uint64_t);
extern void modelChange(const cod1ScriptModelRequest_t *);
extern void bridgeCursor(unsigned,uint64_t);
static int QDECL neverEntry(int command,...){abort();}
static unsigned resolved,matrices,lateFailures;
#undef VMA
#define VMA(x) ((void *)args[x])
int route(int command,const cod1ScriptTagRequest_t *q,cod1ScriptTagResult_t *out){
 intptr_t args[3]={command,(intptr_t)q,(intptr_t)out};
 switch(command){
#include "dispatch.inc"
 default:abort();
 }
}
static void paired(const cod1ScriptModelRequest_t *r,int late){
 cdTreeSlot_t *slot=cdTrees+r->key.slot;
 cdScriptPose_t *before=slot->pose;
 uint64_t revision=before?before->bones.revision:0;
 cod1ScriptTagResult_t found,copy,prior;
 memset(&found,0x55,sizeof(found));prior=found;
 CHECK(!bridge(r,1,0,&found)&&!memcmp(&prior,&found,sizeof(prior)));
 CHECK(bridge(r,-1,0,&found)&&found.index==2&&!found.hasMatrix);
 CHECK(!memcmp(found.matrix,(float[12]){0},48));
 CHECK(slot->pose==before&&(!before||before->bones.revision==revision));
 ++resolved;
 CHECK(bridge(r,found.index,0,&copy)&&copy.frame==svDObjFrameWork.receipt.generation&&copy.hasMatrix==1);
 CHECK(copy.index==2&&slot->pose&&slot->pose->bones.ready[0]==5);
 for(unsigned k=0;k<4;k++)CHECK(!memcmp(copy.matrix[k],slot->pose->bones.pose.matrix[2]+4*k,12));
 ++matrices;
 if(late){
  for(int fail=1;fail<=9;fail++){
   cod1ScriptTagResult_t out=prior;
   CHECK(!bridge(r,2,fail,&out)&&!memcmp(&prior,&out,sizeof(out)));
   ++lateFailures;
  }
  CHECK(bridge(r,2,0,&found)&&!memcmp(&found,&copy,sizeof(copy)));
 }
}

static const float *rowOf(cod1PlayRequest_t *play,cod1ScriptModelRequest_t *r){
 return CDS_CurrentRow(play,r,svDObjFrameWork.receipt.generation,"TAG_player");
}
static c1ad14Resource_t *full;
static unsigned assemblyChecks;
static void checkSource(cdScriptPose_t *pose,const cdPlayback_t *play,const float *row){
 c1DObjBones_t normal={0};
 c1DObjBonePlan_t plan;
 c1ab14Accumulator_t compact[128];
 c1ast14Node_t nodes[2]={{0,-1,-1,1,0},{1,0,0,1,0}};
 CHECK(C1DObjBonesReset(&normal,full,pose->bones.generation));
 CHECK(!normal.single&&normal.resource==full);
 CHECK(C1DObjPlanBone(&normal,2,&plan)&&plan.count==2);
 nodes[1].currentWeight=play->state.nodes[1].currentWeight;
 nodes[1].phase=play->state.nodes[1].phase;
 CHECK(C1AST14_SampleBones(&pose->bank,nodes,2,plan.lane,2,compact,128));
 CHECK(C1DObjBuildBones(&normal,&plan,compact));
 CHECK(!memcmp(row,normal.pose.matrix[2],64));
 CHECK(!C1DObjBuildBones(&normal,&plan,compact));
 CHECK(C1DObjBonesReset(&normal,NULL,0)&&!C1DObjBoneReady(&normal,2));
 assemblyChecks++;
}
static void compareBinds(const c1DObjSingle_t *single){
 c1DObjBones_t a={0},b={0};
 c1DObjBonePlan_t plan;
 c1ab14Accumulator_t zero[128]={0};
 CHECK(C1DObjBonesReset(&a,full,1)&&C1DObjPlanAll(&a,&plan)&&plan.count==48);
 CHECK(C1DObjBuildBones(&a,&plan,zero));
 CHECK(C1DObjBonesResetSingle(&b,single,1)&&!b.resource&&b.single==single);
 CHECK(C1DObjPlanBone(&b,2,&plan));
 CHECK(C1DObjBonesResetSingle(&b,single,2)&&!C1DObjBuildBones(&b,&plan,zero));
 for(int k=47;k>=0;k--){
   CHECK(C1DObjPlanBone(&b,k,&plan)&&C1DObjBuildBones(&b,&plan,zero));
   CHECK(!memcmp(b.pose.matrix[k],a.pose.matrix[k],64));
 }
 CHECK(C1DObjAllReady(&b)&&C1DObjBonesReset(&b,full,3)&&!b.single);
 c1DObjSingle_t bad=*single;--bad.count;
 CHECK(!C1DObjBonesResetSingle(&b,&bad,4)&&!b.resource&&!b.single&&!C1DObjBoneReady(&b,2));
}
static void sample(cdTree_t *tree,float *row){
 const cdPlayback_t *play=tree->playback;
 CHECK(play);
 cdPlayback_t before=*play;
 const float *a=rowOf(&p,&req);
 CHECK(a);
 cdScriptPose_t *pose=cdTrees[p.key.slot].pose;
 CHECK(pose&&pose->bones.ready[0]==5&&!pose->bones.ready[1]&&!pose->bones.ready[2]&&!pose->bones.ready[3]);
 CHECK(pose->bank.count==1&&pose->bank.clip[0]==tree->assets->body[1]&&pose->bank.map[0][1]==2);
 uint64_t revision=pose->bones.revision;
 memcpy(row,a,64);
 checkSource(pose,play,row);
 CHECK(rowOf(&p,&req)==a&&revision==pose->bones.revision&&!memcmp(row,a,64));
 CHECK(!memcmp(play,&before,sizeof(before)));hits++;
}
static void compare(cdTree_t *tree,float *row){
 unsigned char record[64];
 float expected[16];
 CHECK(fread(record,1,64,stdin)==64&&fread(expected,4,16,stdin)==16);
 const cdPlayback_t *play=tree->playback;
 for(unsigned i=0;i<2;++i){
  const c1atl14Node_t *n=play->state.nodes+i;
  const c1afl14State_t *f=play->state.flags+i;
  unsigned short t[2]={f->token?42:0,(unsigned short)f->cursor};
  unsigned short cycles[2]={(unsigned short)n->cycle,(unsigned short)n->oldCycle};
  unsigned char *r=record+i*32;
  CHECK(!memcmp(r,t,4)&&!memcmp(r+4,&n->phase,8)&&!memcmp(r+12,cycles,4)&&!memcmp(r+16,&n->remaining,16));
 }
 paired(&req,0);
 sample(tree,row);comparisons++;
 for(int j=0;j<15;j++)if(j%4!=3){
    double err=fabs((double)row[j]-expected[j]);
    double *peak=j>=12?&maxPos:&maxAxis;
    if(err>*peak)*peak=err;
    CHECK(err<1e-4);
 }
}
static cod1PlayLayout_t layout;
static cod1PlayBatch_t batch;
static cod1PlayResult_t run(cdTree_t *tree,cod1PlayRequest_t *p,unsigned op){
 cod1PlayResult_t out={0};
 p->operation=op;
 cod1PlayRequest_t before=*p;
 int rc=SV_Cod1DObjPlayback(p,op==COD1_PLAY_LOAD?&layout:NULL,&out,op>=COD1_PLAY_STEP?&batch:NULL);
 CHECK(rc==COD1_DOBJ_OK&&!memcmp(&before,p,sizeof(*p)));
 CHECK(out.frame==svDObjFrameWork.receipt.generation&&out.version==p->version&&out.bytes==sizeof(out));
 if(op!=COD1_PLAY_LOAD){
   CHECK(out.cursor>p->cursor&&out.cursor==tree->playback->cursor);
   p->cursor=out.cursor;bridgeCursor(p->key.slot,p->cursor);
 }
 return out;
}
static sharedEntity_t entities[MAX_CLIENTS+2];
static void setModel(cod1ScriptModelRequest_t *r,cod1PlayRequest_t *play,unsigned which,int fail){
 sharedEntity_t *ent=entities+r->key.slot;
 cod1ScriptModelResult_t out={0};
 ent->s.modelindex=r->modelIndex=which?4:3;
 strcpy(r->path,path[which?3:0]);
 int status=SV_Cod1DObjScriptModel(r,&out);
 if(fail){CHECK(status==COD1_DOBJ_STALE&&!forced);return;}
 CHECK(status==COD1_DOBJ_OK&&out.frame==svDObjFrameWork.receipt.generation&&out.topology);
 r->topology=play->topology=out.topology;
 r->expected=play->revision=out.revision;
 modelChange(r);
}
static cdTree_t *create(cod1ScriptModelRequest_t *r,cod1PlayRequest_t *play,unsigned slot,unsigned generation,int cancel){
 sharedEntity_t *ent=entities+slot;
 memset(play,0,sizeof(*play));memset(r,0,sizeof(*r));
 ent->s.number=slot;ent->s.eType=ET_GENERAL;ent->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
 r->bytes=sizeof(*r);r->version=COD1_TREE_API;
 r->key.slot=slot;r->key.generation=generation;r->key.lease=generation+2;r->key.epoch=4;
 play->version=COD1_PLAYBACK_VERSION;play->bytes=sizeof(*play);
 play->key=r->key;
 play->gameTime=r->gameTime=svDObjFrameWork.receipt.gameTime;
 play->space.nodes=2;play->space.definition=17;play->space.runtime=21;
 play->space.program=22;play->space.catalog=23;play->space.index=20;
 play->clip=(20u<<16)+1;play->root=(20u<<16);strcpy(play->notify,"observe");
 play->origin[0]=1;play->origin[1]=2;play->origin[2]=3;
 play->current[0]=21;play->current[1]=4;play->current[2]=-7;play->facing[1]=45;
 if(cancel){
  forced=1;setModel(r,play,0,1);
  CHECK(!allocated&&!cod1DObjInstances[slot]&&!cdTrees[slot].owner);
 }
 setModel(r,play,0,0);
 cod1TreeSelect_t select={0};cod1TreeResult_t result={0};
 select.version=COD1_TREE_API;select.bytes=sizeof(select);
 select.gameTime=play->gameTime;select.key=r->key;select.topology=r->topology;
 select.expected=r->expected;select.definition=play->space.definition;select.nodes=2;
 CHECK(SV_Cod1DObjTree(&select,&result)==COD1_DOBJ_OK&&result.frame==svDObjFrameWork.receipt.generation);
 selected(r,2,result.revision);
 play->revision=r->expected=result.revision;
 cdTree_t *tree=cdTrees[slot].owner;
 CHECK(tree&&!tree->playback&&!tree->assets&&!rowOf(play,r));
 paired(r,0);
 const float *prior=CDS_BindRow(r,result.frame,"tag_player",17,2);
 CHECK(prior&&cdTrees[slot].pose&&!cdTrees[slot].pose->bank.count);
 uint64_t rev=cdTrees[slot].pose->bones.revision;
 if(cancel){
  cod1PlayResult_t out={0};
  forced=1;play->operation=COD1_PLAY_LOAD;
  CHECK(SV_Cod1DObjPlayback(play,&layout,&out,NULL)==COD1_DOBJ_UNAVAILABLE);
  CHECK(!forced&&!tree->assets&&!cdAssetList);
 }
 run(tree,play,COD1_PLAY_LOAD);
 if(cancel){
   cod1PlayRequest_t wrong=*play;
   cod1PlayResult_t ignored={0};
   wrong.operation=COD1_PLAY_START;wrong.clip=0;
   CHECK(SV_Cod1DObjPlayback(&wrong,NULL,&ignored,NULL)==COD1_DOBJ_INVALID);
   CHECK(tree->assets&&!tree->playback&&!play->cursor);
   cod1ScriptTagRequest_t wire={0};
   cod1ScriptTagResult_t out,old;
   memset(&out,0x55,sizeof(out));old=out;
   wire.version=COD1_SCRIPT_TAG_API;wire.bytes=sizeof(wire);
   wire.model=*r;wire.space=play->space;wire.expectedIndex=-1;
   strcpy(wire.name,"tag_player");
   wire.space.catalog++;
   CHECK(route(G_COD1_DOBJ_SCRIPT_TAG,&wire,&out)==COD1_DOBJ_STALE);
   wire.space.catalog--;wire.cursor++;
   CHECK(route(G_COD1_DOBJ_SCRIPT_TAG,&wire,&out)==COD1_DOBJ_STALE);
   wire.cursor--;wire.model.expected++;
   CHECK(route(G_COD1_DOBJ_SCRIPT_TAG,&wire,&out)==COD1_DOBJ_STALE);
   wire.model.expected--;wire.model.key.slot=MAX_GENTITIES;
   CHECK(route(G_COD1_DOBJ_SCRIPT_TAG,&wire,&out)==COD1_DOBJ_INVALID);
   wire.model=*r;currentVM=NULL;
   CHECK(route(G_COD1_DOBJ_SCRIPT_TAG,&wire,&out)==COD1_DOBJ_UNAVAILABLE);
   currentVM=gvm;
   memset(wire.name,65,sizeof(wire.name));
   CHECK(route(G_COD1_DOBJ_SCRIPT_TAG,&wire,&out)==COD1_DOBJ_INVALID);
   CHECK(!memcmp(&out,&old,sizeof(out)));
 }
 paired(r,cancel);
 CHECK(!CDS_BindRow(r,svDObjFrameWork.receipt.generation,"tag_player",17,2));
 const float *post=rowOf(play,r);
 CHECK(post==prior&&(cancel?cdTrees[slot].pose->bones.generation!=result.frame:cdTrees[slot].pose->bones.revision==rev));
 CHECK(tree->assets&&!tree->playback&&tree->assets->body[1]&&tree->assets->clips[1]->bones==30);
 return tree;
}
static void retire(const cod1PlayRequest_t *play){
 cod1DObjFree_t f={0};f.version=COD1_DOBJ_VERSION;f.bytes=sizeof(f);f.key=play->key;
 CHECK(SV_Cod1DObjFree(&f)==COD1_DOBJ_OK&&!cdTrees[f.key.slot].pose&&!cdTrees[f.key.slot].owner);
}
static void controls(cdTree_t *tree,const float *last){
 unsigned reads=loads,models=modelReads;
 cod1ScriptModelRequest_t other;
 cod1PlayRequest_t second;
 cdTree_t *sibling=create(&other,&second,MAX_CLIENTS+1,19,0);
 CHECK(tree!=sibling&&tree->assets==sibling->assets&&tree->assets->refs==2);
 CHECK(loads==reads&&models==modelReads);
 const float *b=rowOf(&second,&other);
 CHECK(b&&!changed(initial,b)&&changed(b,last)&&cdTrees[p.key.slot].pose!=cdTrees[second.key.slot].pose);
 CHECK(SV_Cod1TransferEntityTrees());
 cod1PlayRequest_t stale=p;
 cod1ScriptModelRequest_t old=req;
 setModel(&req,&p,1,0);
 CHECK(tree==cdTrees[p.key.slot].owner&&!cdTrees[p.key.slot].pose);
 CHECK(!rowOf(&stale,&old)&&!rowOf(&p,&req)&&!cdTrees[p.key.slot].pose);
 CHECK(!changed(rowOf(&second,&other),initial));
 setModel(&req,&p,0,0);
 CHECK(!rowOf(&stale,&old)&&!cdTrees[p.key.slot].pose);
 const float *r=rowOf(&p,&req);CHECK(r&&!changed(last,r));
 CHECK(loads==reads&&modelReads==models+1);
 CHECK(!CDS_CurrentRow(&p,&req,svDObjFrameWork.receipt.generation-1,"tag_player"));
 cod1PlayRequest_t invalid=p;
 invalid.cursor--;CHECK(!rowOf(&invalid,&req));
 invalid=p;invalid.space.catalog++;CHECK(!rowOf(&invalid,&req));
 invalid=p;invalid.revision++;CHECK(!rowOf(&invalid,&req));
 invalid=p;invalid.key.generation++;CHECK(!rowOf(&invalid,&req));
 sv.configstrings[CS_MODELS+3]=(char*)path[3];CHECK(!rowOf(&p,&req));
 sv.configstrings[CS_MODELS+3]=(char*)path[0];
 currentVM=NULL;CHECK(!rowOf(&p,&req));currentVM=gvm;
 CHECK(rowOf(&p,&req)==r);
 retire(&p);CHECK(!rowOf(&p,&req)&&sibling->assets->refs==2);
 CHECK(SV_Cod1TransferEntityTrees()&&sibling->assets->refs==1);
 CHECK(!changed(rowOf(&second,&other),initial));
 run(sibling,&second,COD1_PLAY_START);svDObjFrameWork.receipt.generation++;
 CHECK(changed(rowOf(&second,&other),initial));
 retire(&second);CHECK(cdAssetList&&cdAssetList->refs==1);
 CHECK(SV_Cod1TransferEntityTrees()&&!cdAssetList&&!allocated);
}
static void treecheck(int stop){
 svDObjFrameWork.receipt.gameTime=500;
 svDObjFrameWork.receipt.generation++;
 cdTree_t *tree=create(&req,&p,MAX_CLIENTS,3+stop,stop==0);
 const float *first=rowOf(&p,&req);CHECK(first);
 memcpy(initial,first,64);
 if(!stop)compareBinds(&cdTrees[p.key.slot].pose->single);
 uint64_t revision=cdTrees[p.key.slot].pose->bones.revision;
 cod1PlayResult_t init=run(tree,&p,COD1_PLAY_START);
 CHECK(rowOf(&p,&req)==first&&!memcmp(first,initial,64)&&revision==cdTrees[p.key.slot].pose->bones.revision);
 svDObjFrameWork.receipt.generation++;
 unsigned char ref[104];
 CHECK(fread(ref,1,104,stdin)==104&&!memcmp(init.record,ref,88));
 /* The E0414 original allocator prefilled the inactive plant lane. */
 for(unsigned j=88;j<104;j++)CHECK(ref[j]==0x5a&&init.record[j]==0);
 float row[16],last[16];maxAxis=maxPos=0;
 compare(tree,row);
 CHECK(changed(row,initial)&&tree->playback->activeClip==p.clip);
 unsigned phaseChanges=0,snapshots=1,events=0,pending=0,after=0,distinct=0,moved=0,postMoves=0,prepared=0;
 int stopped=0;
 for(unsigned tick=1;tick<=134;tick++){
   svDObjFrameWork.receipt.gameTime=req.gameTime=p.gameTime=500+50*tick;
   if(tick>1)svDObjFrameWork.receipt.generation++;
   run(tree,&p,COD1_PLAY_PREPARE);prepared++;
   CHECK(!tree->playback->pending);
   for(unsigned attempt=0;attempt<2;attempt++){
    unsigned hdr[3];
    CHECK(fread(hdr,4,3,stdin)==3&&hdr[0]==tick&&hdr[1]==attempt);
    float prior=tree->playback->state.nodes[1].phase;
    cod1PlayResult_t step=run(tree,&p,attempt?COD1_PLAY_RESUME:COD1_PLAY_STEP);
    CHECK(step.resume==hdr[2]&&step.resume==tree->playback->pending);
    CHECK(step.count<=1);
    if(step.count){
     CHECK(!strcmp(batch.events[0].name,"observe"));
     CHECK((tick==99&&!attempt&&!strcmp(batch.events[0].payload,"detach player"))||
           (!stop&&tick==134&&!strcmp(batch.events[0].payload,"end")));
    }
    events+=step.count;pending+=step.resume;
    if(tick==1){
      CHECK(!memcmp(rowOf(&p,&req),row,64));
      svDObjFrameWork.receipt.generation++;
    }
    memcpy(last,row,64);
    compare(tree,row);snapshots++;
    moved+=changed(row,last);
    if(stopped){
      CHECK(!tree->playback->activeClip&&tree->playback->state.nodes[1].currentWeight>0);
      CHECK(!tree->playback->state.flags[1].token);
      phaseChanges+=tree->playback->state.nodes[1].phase>prior;
      after++;distinct+=changed(row,initial);postMoves+=changed(row,last);
    }
    if((stop==1&&tick==99&&!attempt)||(stop==2&&tick==10)){
     CHECK(!stopped&&step.count==(stop==1)&&step.resume==(stop==1)&&tree->playback->activeClip==p.clip);
     run(tree,&p,COD1_PLAY_STOP);
     CHECK(!tree->playback->activeClip&&tree->playback->pending==(stop==1)&&!tree->playback->state.flags[1].token);
     float immediate[16];sample(tree,immediate);
     CHECK(!memcmp(immediate,row,sizeof(row)));
     stopped=stop;
    }
    if(!step.resume)break;
    CHECK(!attempt);
    svDObjFrameWork.receipt.generation++;
   }
 }
 CHECK(stopped==stop&&events==(stop==2?0:stop?1:3)&&pending==2-stop&&snapshots==137-stop);
 printf("%d %u %u %u %u %u %u %u %u %u %.9g %.9g\n",stop,prepared,snapshots,events,pending,moved,after,distinct,postMoves,phaseChanges,maxAxis,maxPos);
 if(!stop)controls(tree,row);
 else{
   retire(&p);
   CHECK(SV_Cod1TransferEntityTrees()&&!cdAssetList&&!allocated);
 }
}
static unsigned binds,cold;
static const float *bindRead(const cod1ScriptModelRequest_t *r,unsigned nodes){
 return CDS_BindRow(r,svDObjFrameWork.receipt.generation,"TAG_player",nodes?17:0,nodes);
}
static void observeBind(const cod1ScriptModelRequest_t *r,unsigned nodes,int fresh){
 cdTreeSlot_t *s=cdTrees+r->key.slot;
 uint64_t frame=svDObjFrameWork.receipt.generation,mutation=cod1DObjMutation,serial=cdPlaySerial;
 unsigned reads=loads+modelReads+partsReads;
 CHECK(!!s->pose==!fresh);
 uint64_t rev=s->pose?s->pose->bones.revision:0;
 CHECK(!bindRead(r,nodes?0:3));
 CHECK(!CDS_BindRow(r,frame,"absent_tag",nodes?17:0,nodes));
 CHECK(!CDS_BindRow(r,frame+1,"tag_player",nodes?17:0,nodes));
 CHECK(!CDS_BindRow(r,frame,"tag_player",18,nodes));
 CHECK(!CDS_BindRow(r,frame,"tag_player",nodes?17:0,nodes+1));
 CHECK(!CDS_CurrentRow(NULL,r,frame,"tag_player"));
 cod1ScriptModelRequest_t bad=*r;
 bad.expected++;CHECK(!bindRead(&bad,nodes));
 bad=*r;bad.topology++;CHECK(!bindRead(&bad,nodes));
 bad=*r;bad.key.lease++;CHECK(!bindRead(&bad,nodes));
 bad=*r;bad.gameTime++;CHECK(!bindRead(&bad,nodes));
 bad=*r;bad.path[8]='x';CHECK(!bindRead(&bad,nodes));
 currentVM=NULL;CHECK(!bindRead(r,nodes));currentVM=gvm;
 cdPlayBusy=1;CHECK(!bindRead(r,nodes));cdPlayBusy=0;
 cod1DObjBuildBusy=1;CHECK(!bindRead(r,nodes));cod1DObjBuildBusy=0;
 cod1DObjResourceEntry_t *res=cod1DObjResources+s->server.model->resources[0].slot;
 res->identity++;CHECK(!bindRead(r,nodes));res->identity--;
 CHECK(!!s->pose==!fresh);
 paired(r,0);
 const float *a=bindRead(r,nodes);
 CHECK(a&&s->pose&&!s->pose->bank.count&&s->pose->bones.ready[0]==5);
 CHECK(s->pose->bones.generation==frame&&(!fresh?s->pose->bones.revision==rev:!!s->pose->bones.revision));
 CHECK(!s->owner||(!s->owner->assets&&!s->owner->playback));
 CHECK(reads==loads+modelReads+partsReads&&serial==cdPlaySerial&&mutation==cod1DObjMutation);
 float reference[12];
 CHECK(fread(reference,4,12,stdin)==12);
 unsigned j=0;
 for(unsigned i=0;i<16;++i)if(i%4!=3){CHECK(a[i]==reference[j]);j++;}
 cold+=fresh;binds++;
}
static void prebind(int separate){
 unsigned slot=MAX_CLIENTS;
 sharedEntity_t *ent=entities+slot;
 cdTreeSlot_t *s=cdTrees+slot;
 cod1PlayRequest_t dummy={0};
 cod1ScriptModelRequest_t r={0};
 ent->s.number=slot;ent->s.eType=ET_GENERAL;ent->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
 r.bytes=sizeof(r);r.version=COD1_TREE_API;r.gameTime=svDObjFrameWork.receipt.gameTime=500;
 r.key.slot=slot;r.key.generation=7+separate;r.key.lease=9+separate;r.key.epoch=4;
 ++svDObjFrameWork.receipt.generation;
 setModel(&r,&dummy,0,0);
 observeBind(&r,0,1);
 observeBind(&r,0,0);
 if(separate){CHECK(SV_Cod1TransferEntityTrees());observeBind(&r,0,0);}
 cod1TreeSelect_t q={0};cod1TreeResult_t out={0};
 q.version=COD1_TREE_API;q.bytes=sizeof(q);
 q.gameTime=r.gameTime;q.key=r.key;q.topology=r.topology;
 q.expected=r.expected;q.definition=17;q.nodes=3;
 CHECK(SV_Cod1DObjTree(&q,&out)==COD1_DOBJ_OK&&out.revision>q.expected);
 CHECK(!bindRead(&r,0)&&!bindRead(&r,3));
 selected(&r,3,out.revision);
 q.expected=r.expected=out.revision;
 observeBind(&r,3,1);
 CHECK(SV_Cod1DObjTree(&q,&out)==COD1_DOBJ_OK&&out.revision==q.expected);
 selected(&r,3,out.revision);
 observeBind(&r,3,0);
 CHECK(SV_Cod1TransferEntityTrees());
 observeBind(&r,3,0);
 cod1ScriptModelRequest_t prev=r;
 setModel(&r,&dummy,0,0);
 CHECK(r.topology!=prev.topology&&!bindRead(&prev,3));
 observeBind(&r,3,1);
 q.expected=r.expected;q.topology=r.topology;q.definition=q.nodes=0;
 CHECK(SV_Cod1DObjTree(&q,&out)==COD1_DOBJ_OK&&out.revision>q.expected);
 CHECK(!bindRead(&r,0)&&!bindRead(&r,3));
 selected(&r,0,out.revision);
 r.expected=out.revision;
 observeBind(&r,0,1);
 CHECK(SV_Cod1TransferEntityTrees());
 observeBind(&r,0,0);
 prev=r;
 ent->s.modelindex=r.modelIndex=0;
 r.path[0]=0;
 cod1ScriptModelResult_t cleared;
 CHECK(SV_Cod1DObjScriptModel(&r,&cleared)==COD1_DOBJ_OK&&!cleared.topology);
 r.expected=cleared.revision;r.topology=0;
 CHECK(!bindRead(&r,0)&&!bindRead(&prev,0)&&!s->pose);
 CHECK(SV_Cod1TransferEntityTrees()&&!s->client.model);
 dummy.key=r.key;
 retire(&dummy);
 CHECK(SV_Cod1TransferEntityTrees()&&!allocated&&!loads);
}
int main(void){
 static vm_t vm;vm.dllHandle=&vm;vm.entryPoint=neverEntry;
 _setmode(_fileno(stdin),_O_BINARY);
 for(int j=0;j<5;j++)files[j]=blob(sizes+j);
 sv.gentities=entities;sv.gentitySize=sizeof(entities[0]);sv.num_entities=MAX_CLIENTS+2;
 sv.configstrings[CS_MODELS+3]=(char*)path[0];sv.configstrings[CS_MODELS+4]=(char*)path[3];
 sv.state=SS_GAME;sv.serverId=svDObjFrameWork.receipt.serverId=15;
 svFrameSlice.running=qtrue;gvm=currentVM=svDObjFrameWork.vm=&vm;
 layout.row[0].children=1;strcpy(layout.row[1].name,"player_landing_roll");
 c1at14Input_t in={path[0],"parachute_animrig1",NULL,files[0],files[1],sizes[0],sizes[1]};
 CHECK(C1AD14_Create(&in,1,&full));
 prebind(0);prebind(1);
 CHECK(binds==17&&cold==8&&modelReads==2&&partsReads==2&&!loads);
 for(int stop=0;stop<3;stop++)treecheck(stop);
 CHECK(assemblyChecks==410);
 C1AD14_Free(full);
 CHECK(loads==4&&modelReads==7&&partsReads==7&&comparisons==408&&hits==410);
 CHECK(fgetc(stdin)==EOF&&!allocated&&!cdAssetList&&!cdRetired&&!cdScriptCount);
 for(unsigned k=0;k<CD_RESOURCE_MAX;k++)CHECK(!cod1DObjResources[k].references&&!cod1DObjResources[k].scriptBind);
 printf("cost %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u\n",loads,modelReads,partsReads,comparisons,hits,
  (unsigned)sizeof(cdScriptPose_t),(unsigned)sizeof(c1mrResource_t)+48u*4u*(unsigned)sizeof(float),
  (unsigned)sizeof(c1mrResource_t),(unsigned)sizeof(c1ab14Clip_t),(unsigned)sizeof(c1ast14Bank_t),binds,cold,resolved,matrices,lateFailures);
 for(int j=0;j<5;j++)free(files[j]);
 return 0;
}
