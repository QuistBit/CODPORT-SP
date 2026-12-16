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
 cod1DObjFree_t f={0};f.version=COD1_DOBJ_VERSION;f.bytes=sizeof(f);f.key=r->key;
 CHECK(SV_Cod1DObjFree(&f)==COD1_DOBJ_OK&&SV_Cod1TransferEntityTrees());
 CHECK(!sl->owner&&!sl->pose&&!model()&&!sl->client.model&&!sl->client.tree);
 CHECK(!allocated&&!cdAssetList&&!cdRetired&&!cdScriptCount);
 for(unsigned k=0;k<CD_RESOURCE_MAX;k++)CHECK(!cod1DObjResources[k].references&&!cod1DObjResources[k].scriptBind);
 printf("PASS refresh=%u denied=%u reads=%u released=%u\n",transfers,denied,reads,released);
 return 0;
}
