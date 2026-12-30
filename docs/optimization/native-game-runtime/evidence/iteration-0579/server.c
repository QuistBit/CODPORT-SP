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

static unsigned allocated,reads,released,forced,which,denied,transfers;
static const char *path[]={"xmodel/character_airborne","xmodel/basehead_01","xmodel/gear_US_helmet"};
void *Z_Malloc(int n){CHECK(n>0);void *p=calloc(1,n);CHECK(p);allocated++;return p;}
void Z_Free(void *p){CHECK(p&&allocated);allocated--;free(p);}

static void change(void){
 if(!forced || --forced)return;
 if(which==1)sv.configstrings[CS_MODELS+5]=(char*)path[1];
 else if(which==2)svDObjFrameWork.receipt.generation++;
 else if(which==3)SV_GentityNum(MAX_CLIENTS)->s.density=0;
 else abort();
}
int FS_ReadFile(const char *s,void **out){
 size_t n;printf("?%s\n",s);
 *out=blob(&n);reads++;change();return (int)n;
}
void FS_FreeFile(void*p){CHECK(p);free(p);released++;change();}
static sharedEntity_t entities[MAX_CLIENTS+2];
static int QDECL neverEntry(int command,...){abort();}
static cdTreeSlot_t *sl=cdTrees+MAX_CLIENTS;
static cdTree_t *tree;
static cod1ScriptComposition_t wire;
static cod1ScriptModelRequest_t *r=&wire.base;
static cod1DObjInstance_t *model(void){return cod1DObjInstances[MAX_CLIENTS];}
static void attempt(int expected){
 cod1ScriptModelResult_t out={0},before=out;
 cod1DObjInstance_t *m=model();
 uint64_t revision=sl->revision,serial=cod1DObjTopologySerial;
 int rc=SV_Cod1DObjScriptModel(r,&out);
 if(rc!=expected)fprintf(stderr,"status=%d expected=%d which=%u forced=%u\n",rc,expected,which,forced);
 CHECK(rc==expected && sl->owner==tree && reads==released);
 if(expected==COD1_DOBJ_OK){
  CHECK(out.revision>revision && out.revision==sl->revision && out.version==COD1_TREE_API &&
    out.bytes==sizeof(out) && out.frame==svDObjFrameWork.receipt.generation);
  r->expected=out.revision;r->topology=out.topology;
  if(!r->modelIndex)CHECK(!model()&&!r->topology);
  else{
   CHECK(model()&&model()->serial==out.topology&&model()->serial==serial+1);
   CHECK(model()->authoredCount==1+wire.parts.count);
   for(unsigned k=0;k<wire.parts.count;k++){
    CHECK(!strcmp(model()->authored[k+1].model,wire.parts.part[k].path));
    CHECK(!strcmp(model()->authored[k+1].tag,wire.parts.part[k].tag));
   }
  }
  CHECK(SV_Cod1TransferEntityTrees());transfers++;
  CHECK(sl->client.model==model() && sl->client.tree==(model()?tree:NULL));
 }else{
  CHECK(!memcmp(&out,&before,sizeof(out))&&m==model()&&sl->client.model==m);
  CHECK(sl->revision==revision&&cod1DObjTopologySerial==serial&&!cod1DObjBuildBusy&&!cdScriptBuild);denied++;
 }
}
static void setBase(unsigned n){
 r->modelIndex=entities[MAX_CLIENTS].s.modelindex=n;
 memset(r->path,0,sizeof(r->path));
 if(n)strcpy(r->path,path[n-3]);
}
static void attach(unsigned n,const char *tag){
 r->version=COD1_SCRIPT_COMPOSITION_API;r->bytes=sizeof(wire);
 cod1ScriptPart_t *p=wire.parts.part+wire.parts.count++;
 p->index=n;strcpy(p->path,path[n-3]);strcpy(p->tag,tag);
}
static void clear(void){
 r->version=COD1_TREE_API;r->bytes=sizeof(*r);
 memset(&wire.parts,0,sizeof(wire.parts));
}
static void selectTree(void){
 cod1TreeSelect_t select={0};cod1TreeResult_t result={0};
 select.version=COD1_TREE_API;select.bytes=sizeof(select);
 select.gameTime=r->gameTime;select.key=r->key;select.topology=r->topology;
 select.expected=r->expected;select.definition=17;select.nodes=2;
 CHECK(SV_Cod1DObjTree(&select,&result)==COD1_DOBJ_OK&&result.frame==svDObjFrameWork.receipt.generation);
 tree=sl->owner;r->expected=result.revision;
 CHECK(tree && !tree->playback&&!tree->assets && SV_Cod1TransferEntityTrees());
}
static void reject(void){
 cod1ScriptComposition_t pristine=wire;
 for(unsigned i=0;i<13;i++){
  int code=COD1_DOBJ_INVALID;
  switch(i){
  case 0:r->bytes--;break;
  case 1:r->version=COD1_TREE_API;break;
  case 2:r->version++;break;
  case 3:wire.parts.count=0;break;
  case 4:wire.parts.count=8;break;
  case 5:wire.parts.part[1].index=0;break;
  case 6:wire.parts.part[0].index=MAX_MODELS;break;
  case 7:wire.parts.part[1].index=4;code=COD1_DOBJ_STALE;break;
  case 8:memset(wire.parts.part[1].path,'a',64);break;
  case 9:memset(wire.parts.part[1].tag,'a',128);break;
  case 10:wire.parts.part[1].tag[0]='A';break;
  case 11:r->key.generation++;code=COD1_DOBJ_STALE;break;
  case 12:r->expected--;code=COD1_DOBJ_STALE;break;
  }
  attempt(code);wire=pristine;
 }
 CHECK(SV_Cod1DObjScriptModel(r,(cod1ScriptModelResult_t*)&wire.parts)==COD1_DOBJ_INVALID);
 CHECK(!memcmp(&wire,&pristine,sizeof(wire)));denied++;
}
static const char *physical(const c1dtTopology_t*top,unsigned i){
 const c1dtBone_t*b=top->bones+i;
 return top->models[b->modelIndex].resource->skeleton.boneName[b->localBone];
}
static unsigned rows,tags,duplicates,samples,cached,bound,stale,checks;
static unsigned mismatch,offRows;
static double maxAxis,maxPos;
static void checkRows(unsigned k,const unsigned char*data){
 const c1dtTopology_t*top=&model()->topology;
 cod1ScriptTagRequest_t q={0};
 cod1ScriptTagResult_t out={0};
 unsigned char lanes[128];
 c1ab14Clip_t clip={0};
 CHECK(!sl->pose&&top->modelCount==3&&top->boneCount==98&&top->duplicateCount==4);
 q.version=COD1_SCRIPT_TAG_API;q.bytes=sizeof(q);
 q.model=*r;q.model.version=COD1_TREE_API;q.model.bytes=sizeof(q.model);
 q.space.nodes=2;q.space.definition=17;q.space.runtime=21;q.space.program=22;q.space.catalog=23;q.space.index=20;
 q.expectedIndex=-1;
 strcpy(q.name,"no_joint");
 CHECK(SV_Cod1DObjScriptTag(&q,&out)==COD1_DOBJ_TAG_ABSENT&&out.index==-1&&!out.hasMatrix);
 for(int j=0;j<98;j++){
  const char*name=physical(top,j);
  CHECK(strlen(name)<sizeof(q.name));strcpy(q.name,name);
  if(j%2==0)_strupr(q.name);
  CHECK(SV_Cod1DObjScriptTag(&q,&out)==COD1_DOBJ_OK&&!out.hasMatrix&&out.index==data[j]);tags++;
  strcpy(clip.bone[97-j].name,name);
 }
 CHECK(!sl->pose&&data[0]==0&&!strcmp(physical(top,0),"tag_origin"));
 clip.magic=C1AB14_MAGIC;clip.bones=102;
 strcpy(clip.bone[98].name,"missing_channel");
 strcpy(clip.bone[99].name,physical(top,0));
 strcpy(clip.bone[100].name,physical(top,88));
 strcpy(clip.bone[101].name,physical(top,4));
 _strupr(clip.bone[100].name);
 CHECK(CDS_Map(top,&clip,lanes)&&!memcmp(lanes,data+98,102));
 for(unsigned j=0;j<102;++j)if(lanes[j]!=127)bound++;
 for(int j=0;j<98;j++){
  const unsigned char*truth=data+200+64*j;
  unsigned index=j?98-j:0;
  strcpy(q.name,physical(top,index));
  q.expectedIndex=(int)index;
  if(data[index]!=index){
   CHECK(SV_Cod1DObjScriptTag(&q,&out)==COD1_DOBJ_STALE);
   c1DObjBonePlan_t plan; c1ab14Accumulator_t compact[128]={0};
   CHECK(sl->pose&&C1DObjPlanBone(&sl->pose->bones,index,&plan));
   if(plan.count)CHECK(C1DObjBuildBones(&sl->pose->bones,&plan,compact));
   duplicates++;
  }else{
   CHECK(SV_Cod1DObjScriptTag(&q,&out)==COD1_DOBJ_OK&&out.hasMatrix&&out.index==(int)index);
   samples++;
  }
  c1DObjBones_t*bones=&sl->pose->bones;
  CHECK(C1DObjBoneReady(bones,index)&&!memcmp(truth,bones->ready,16));
  float *row=bones->pose.matrix[index];
  int changed=0;
  for(unsigned a=0;a<4;a++)for(unsigned c=0;c<3;c++){
   float x;memcpy(&x,truth+16+4*(3*a+c),4);
   float y=row[a*4+c];
   if(data[index]==index)CHECK(!memcmp(&out.matrix[a][c],&y,4));
   if(memcmp(&x,&y,4)){
    double diff=fabs((double)x-y);
    CHECK(isfinite(diff));
    if(a==3){if(diff>maxPos)maxPos=diff;}
    else if(diff>maxAxis)maxAxis=diff;
    mismatch++;changed++;
   }
  }
  offRows+=!!changed;rows++;
  if(data[index]==index&&index%7==0){
   uint64_t before=bones->revision;
   cod1ScriptTagResult_t again={0};
   CHECK(SV_Cod1DObjScriptTag(&q,&again)==COD1_DOBJ_OK&&!memcmp(&again,&out,sizeof(again))&&before==bones->revision);
   cached++;
  }
 }
 CHECK(sl->pose->count==3 && !sl->pose->bank.count);
 strcpy(q.name,"tag_origin");q.expectedIndex=0;
 cod1ScriptTagResult_t unchanged={0};
 for(int mode=0;mode<7;mode++){
  cod1ScriptTagRequest_t bad=q;
  cod1DObjResourceEntry_t*h=cod1DObjResources+model()->resources[2].slot;
  float (*old)[4]=h->scriptBind;
  switch(mode){
   case 0:bad.model.expected++;break;
   case 1:bad.model.key.generation++;break;
   case 2:bad.model.topology++;break;
   case 3:bad.space.definition++;break;
   case 4:bad.expectedIndex=1;break;
   case 5:h->scriptBind=NULL;break;
   case 6:sl->pose->resource[1]++;break;
  }
  cod1ScriptTagResult_t answer=unchanged;
  CHECK(SV_Cod1DObjScriptTag(&bad,&answer)==COD1_DOBJ_STALE&&!memcmp(&answer,&unchanged,sizeof(answer)));
  stale++;
  if(mode==5)h->scriptBind=old;
  if(mode==6)sl->pose->resource[1]--;
 }
 ++svDObjFrameWork.receipt.generation;
 CHECK(SV_Cod1DObjScriptTag(&q,&out)==COD1_DOBJ_OK && out.hasMatrix);
 CHECK(!memcmp(sl->pose->bones.ready,data+200,16));checks++;
}
static void combinations(void){
 FILE*f=fopen("poses.bin","rb");CHECK(f);
 unsigned head[3];
 static char set[32][64];static unsigned char trial[300][4],records[10][6472];
 CHECK(fread(head,sizeof(head),1,f)==1&&head[0]==32&&head[1]==300&&head[2]==10);
 CHECK(fread(set,sizeof(set),1,f)==1&&fread(trial,sizeof(trial),1,f)==1&&fread(records,sizeof(records),1,f)==1&&fgetc(f)==EOF);
 CHECK(!fclose(f));
 for(unsigned i=0;i<300;i++){
  const unsigned char*t=trial[i];
  for(unsigned j=0;j<3;j++){
   CHECK(t[j]<32 && memchr(set[t[j]],0,64));
   sv.configstrings[CS_MODELS+3+j]=(char*)(path[j]=set[t[j]]);
  }
  CHECK(t[3]<10);
  clear();setBase(3);attach(4,"");attach(5,"");
  attempt(COD1_DOBJ_OK);
  checkRows(i,records[t[3]]);
 }
 printf("variants=%u rows=%u names=%u samples=%u duplicate=%u hits=%u mapped=%u stale=%u\n",
     checks,rows,tags,samples,duplicates,cached,bound,stale);
 printf("different=%u rows=%u maxAxis=%.12g maxPosition=%.12g\n",mismatch,offRows,maxAxis,maxPos);
 CHECK(rows==29400&&samples==28200&&duplicates==1200&&stale==2100&&bound==28200&&checks==300);
 CHECK(maxAxis<=1.e-5&&maxPos<=1.e-5);
}
int main(void){
 static vm_t vm;vm.dllHandle=&vm;vm.entryPoint=neverEntry;
 _setmode(_fileno(stdin),_O_BINARY);setbuf(stdout,NULL);
 sv.gentities=entities;sv.gentitySize=sizeof(entities[0]);sv.num_entities=MAX_CLIENTS+2;
 for(int k=0;k<3;k++)sv.configstrings[CS_MODELS+3+k]=(char*)path[k];
 sv.state=SS_GAME;sv.serverId=svDObjFrameWork.receipt.serverId=15;
 svFrameSlice.running=qtrue;gvm=currentVM=svDObjFrameWork.vm=&vm;
 svDObjFrameWork.receipt.generation=3;
 r->gameTime=svDObjFrameWork.receipt.gameTime=500;
 entities[MAX_CLIENTS].s.number=MAX_CLIENTS;entities[MAX_CLIENTS].s.eType=ET_GENERAL;
 entities[MAX_CLIENTS].s.density=COD1_SCRIPT_MODEL_NET_MARKER;
 r->key.slot=MAX_CLIENTS;r->key.generation=12;r->key.lease=18;r->key.epoch=4;
 clear();attempt(COD1_DOBJ_OK);selectTree();attempt(COD1_DOBJ_OK);
 setBase(3);attempt(COD1_DOBJ_OK);CHECK(model()->topology.modelCount==1);
 attach(4,"");attach(5,"");reject();
 for(which=1;which<=3;which++)for(unsigned i=1;i<=8;i++){
  unsigned count=allocated;
  forced=i;attempt(COD1_DOBJ_STALE);CHECK(!forced && allocated==count);
  sv.configstrings[CS_MODELS+5]=(char*)path[2];
  entities[MAX_CLIENTS].s.density=COD1_SCRIPT_MODEL_NET_MARKER;
 }
 which=0;attempt(COD1_DOBJ_OK);
 CHECK(model()->topology.modelCount==3);
 printf("assembled models=%u bones=%u duplicate=%u\n",model()->topology.modelCount,model()->topology.boneCount,model()->topology.duplicateCount);
 attach(4,"missing_joint");attempt(COD1_DOBJ_OK);
 CHECK(model()->topology.modelCount==3 && model()->topology.missingTagInputMask==8);
 setBase(0);attempt(COD1_DOBJ_OK);setBase(3);attempt(COD1_DOBJ_OK);
 CHECK(model()->topology.modelCount==3 && model()->topology.missingTagInputMask==8);
 clear();attempt(COD1_DOBJ_OK);CHECK(model()->topology.modelCount==1);
 combinations();
 cod1DObjFree_t f={0};f.version=COD1_DOBJ_VERSION;f.bytes=sizeof(f);f.key=r->key;
 CHECK(SV_Cod1DObjFree(&f)==COD1_DOBJ_OK&&SV_Cod1TransferEntityTrees());
 CHECK(!sl->owner&&!sl->pose&&!model()&&!sl->client.model&&!sl->client.tree);
 CHECK(!allocated&&!cdAssetList&&!cdRetired&&!cdScriptCount);
 for(unsigned k=0;k<CD_RESOURCE_MAX;k++)CHECK(!cod1DObjResources[k].references&&!cod1DObjResources[k].scriptBind);
 printf("PASS refresh=%u denied=%u reads=%u released=%u\n",transfers,denied,reads,released);
 return 0;
}
