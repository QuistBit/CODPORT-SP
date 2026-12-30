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
static void treecheck(cod1DObjInstance_t *m){
 const unsigned slot=m->key.slot;
 static vm_t vm;
 static cdPlayback_t play;
 cdTree_t *tree=calloc(1,sizeof(cdTree_t)+64);
 CHECK(tree);
 cdTreeSlot_t *s=cdTrees+slot;
 cod1PlayRequest_t p={0};
 cod1ScriptModelRequest_t req={0};
 cdScriptSpace_t space;
 sharedEntity_t *ent=m->entity,*out=NULL;
 const char *path=cod1DObjResources[1].path;
 req.topology=p.topology=m->serial;
 req.key=p.key=s->scriptKey=tree->key=m->key;
 s->owner=s->server.tree=tree;s->server.model=m;s->script=ent;
 req.expected=p.revision=s->revision=cod1DObjMutation=73;
 p.space.nodes=tree->nodes=2;p.space.definition=tree->definition=17;
 p.space.runtime=play.space.runtime=21;p.space.program=play.space.program=22;
 p.space.catalog=play.space.catalog=23;p.space.index=play.space.index=1;
 req.modelIndex=s->scriptIndex=ent->s.modelindex=3;
 ent->s.eType=ET_GENERAL;ent->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
 strcpy(req.path,path);sv.configstrings[CS_MODELS+3]=req.path;
 sv.state=SS_GAME;sv.serverId=svDObjFrameWork.receipt.serverId=15;
 svFrameSlice.running=qtrue;gvm=currentVM=svDObjFrameWork.vm=&vm;
 req.gameTime=p.gameTime=svDObjFrameWork.receipt.gameTime=500;
 svDObjFrameWork.receipt.generation=55;
 CHECK(CD_ScriptEligible(&req,&out)==COD1_DOBJ_OK&&out==ent);
 CHECK(CDPA_Find(&p,&space)==tree&&!tree->playback);
 p.space.catalog++;
 CHECK(CDPA_Find(&p,&space)==tree);
 p.space.catalog--;
 tree->playback=&play;p.cursor=play.cursor=27;
 CHECK(CDPA_Find(&p,&space)==tree&&CDPA_Still(&p,73,55));
 unsigned fenced=0;
#define DENY(field,bad,good) do{field=bad;CHECK(!CDPA_Find(&p,&space));field=good;CHECK(CDPA_Find(&p,&space)==tree);fenced++;}while(0)
 DENY(p.space.catalog,24,23);
 DENY(p.space.definition,18,17);
 DENY(p.space.nodes,3,2);
 DENY(p.revision,74,73);
 DENY(p.cursor,28,27);
 DENY(p.topology,14,13);
 DENY(p.gameTime,550,500);
 DENY(p.key.generation,4,3);
 DENY(ent->s.modelindex,4,3);
 DENY(s->server.tree,NULL,tree);
 DENY(cod1SpatialActors[slot].active,1,0);
 DENY(currentVM,NULL,&vm);
 DENY(sv.restarting,qtrue,qfalse);
 DENY(svFrameSlice.running,qfalse,qtrue);
 DENY(svDObjFrameWork.receipt.generation,0,55);
 sv.configstrings[CS_MODELS+3]="xmodel/changed";
 CHECK(CD_ScriptEligible(&req,&out)==COD1_DOBJ_STALE&&CDPA_Find(&p,&space)==tree);
 sv.configstrings[CS_MODELS+3]=req.path;
 svDObjFrameWork.receipt.generation++;
 CHECK(CDPA_Find(&p,&space)==tree&&!CDPA_Still(&p,73,55)&&CDPA_Still(&p,73,56));
 cod1DObjMutation++;
 CHECK(CDPA_Find(&p,&space)==tree&&!CDPA_Still(&p,73,56));
 printf("tree %u 1 1 2\n",fenced);
 sv.configstrings[CS_MODELS+3]=NULL;memset(s,0,sizeof(*s));free(tree);
}
static void table(c1at14Resource_t *a,c1at14Resource_t *alt,int tag){
 static sharedEntity_t entities[MAX_CLIENTS+2];
 static cod1DObjInstance_t m;
 const int slot=MAX_CLIENTS;
 cod1DObjResourceEntry_t *e=cod1DObjResources+1;
 cod1DObjQuery_t request={0};
 cod1DObjQueryResult_t result,old;
 sv.gentities=entities;sv.gentitySize=sizeof(entities[0]);sv.num_entities=slot+2;
 entities[slot].s.number=slot;m.entity=entities+slot;
 m.key.slot=slot;m.key.generation=3;m.key.lease=5;m.key.epoch=cod1DObjEpoch=4;
 m.topology=a->topology;m.serial=11;m.resources[0].identity=e->identity=8;m.resources[0].slot=1;
 e->references=1;e->resource=a->part;strcpy(e->path,"xmodel/parachute_animrig");
 cod1DObjInstances[slot]=&m;
 request.key=m.key;request.version=COD1_DOBJ_QUERY_VERSION;request.bytes=sizeof(request);
 request.phase=COD1_DOBJ_QUERY_BONE;request.topologySerial=m.serial;
 const char *names[]={"TAG_player","tag_player","no_such_tag"};
 printf("query");
 for(int k=0;k<3;k++){
  strcpy(request.tag,names[k]);
  CHECK(SV_Cod1DObjQuery(&request,&result)==COD1_DOBJ_OK);
  CHECK(result.boneIndex==(k==1?tag:-1));
  CHECK(C1AT14_Find(a,names[k])==(k==2?-1:tag));
  printf(" %d",result.boneIndex);
 }
 strcpy(request.tag,names[1]);memset(&old,0x33,sizeof(old));result=old;
 int denied=0;
#define REFUSE(field,replacement,rc) do{field=replacement;CHECK(SV_Cod1DObjQuery(&request,&result)==rc&&!memcmp(&result,&old,sizeof(old)));denied++;}while(0)
 REFUSE(request.key.generation,4,COD1_DOBJ_STALE);request.key=m.key;
 REFUSE(request.key.lease,6,COD1_DOBJ_STALE);request.key=m.key;
 REFUSE(cod1DObjEpoch,9,COD1_DOBJ_STALE);cod1DObjEpoch=m.key.epoch;
 REFUSE(m.serial,12,COD1_DOBJ_STALE);m.serial=11;
 REFUSE(m.entity,entities+slot+1,COD1_DOBJ_STALE);m.entity=entities+slot;
 REFUSE(m.entity->s.number,slot+1,COD1_DOBJ_STALE);m.entity->s.number=slot;
 REFUSE(e->identity,9,COD1_DOBJ_STALE);e->identity=8;
 REFUSE(e->references,0,COD1_DOBJ_STALE);e->references=1;
 REFUSE(cod1DObjBuildBusy,1,COD1_DOBJ_UNAVAILABLE);cod1DObjBuildBusy=0;
 REFUSE(cod1DObjInstances[slot],NULL,COD1_DOBJ_UNAVAILABLE);
 cod1DObjInstances[slot]=&m;
 m.serial=12;m.resources[0].identity=e->identity=9;
 e->resource=alt->part;m.topology=alt->topology;
 strcpy(e->path,"xmodel/parachute_animrig_churchguy");
 REFUSE(request.topologySerial,11,COD1_DOBJ_STALE);
 request.topologySerial=12;
 CHECK(SV_Cod1DObjQuery(&request,&result)==COD1_DOBJ_OK);
 CHECK(result.boneCount==24&&result.boneIndex==-1&&C1AT14_Find(alt,"TAG_player")==-1);
 int absent=result.boneIndex;
 m.serial=13;m.resources[0].identity=e->identity=10;
 e->resource=a->part;m.topology=a->topology;
 strcpy(e->path,"xmodel/parachute_animrig");
 result=old;
 REFUSE(request.topologySerial,12,COD1_DOBJ_STALE);
 request.topologySerial=13;
 CHECK(SV_Cod1DObjQuery(&request,&result)==COD1_DOBJ_OK);
 CHECK(result.boneCount==48&&result.boneIndex==tag);
 printf(" %d %d %d\n",denied,absent,result.boneIndex);
 treecheck(&m);
 cod1DObjInstances[slot]=NULL;e->resource=NULL;
}
int main(void){
 _setmode(_fileno(stdin),_O_BINARY);
 c1at14Input_t in={"parachute_animrig","parachute_animrig1",NULL};
 c1ad14Resource_t *r=NULL;
 in.model=blob(&in.modelBytes);in.parts=blob(&in.partsBytes);
 CHECK(C1AD14_Create(&in,1,&r));
 free((void*)in.model);free((void*)in.parts);
 const c1dtTopology_t *top=&r->assembly->topology;
 int tag=C1AT14_Find(r->assembly,"TAG_player");
 unsigned char lane[128]={0};
 unsigned count=0,n=top->boneCount;
 CHECK(tag==2&&n==48);
 for(int j=tag;j>=0;j=top->bones[j].parentBone){CHECK(j<(int)n&&!lane[j]);lane[j]=++count;}
 CHECK(count==2&&lane[0]==2);
 c1at14Input_t alt={"parachute_animrig_churchguy","parachute_animrig_churchguy1",NULL};
 c1ad14Resource_t *other=NULL;
 alt.model=blob(&alt.modelBytes);alt.parts=blob(&alt.partsBytes);
 CHECK(C1AD14_Create(&alt,1,&other));
 free((void*)alt.model);free((void*)alt.parts);
 table(r->assembly,other->assembly,tag);
 C1AD14_Free(other);
 c1ab14Accumulator_t empty[128]={0};
 c1aw14Pose_t bind;
 CHECK(C1AD14_Build(r,empty,n,&bind));
 float ref[16];double error=0;
 CHECK(fread(ref,4,16,stdin)==16);
 for(int j=0;j<15;j++)if(j%4!=3){
  double d=fabs((double)ref[j]-bind.matrix[tag][j]);
  CHECK(d<1e-4);
  if(d>error)error=d;
 }
 printf("bind %u %d %u %.10g\n",n,tag,count,error);
 for(int k=0;k<3;k++){
  size_t len;
  void *data=blob(&len);
  c1ar14Root_t *root=NULL;
  c1ab14Clip_t *body=NULL;
  CHECK(C1AB14_DecodePair(data,len,&root,&body));free(data);
  c1ast14Bank_t bank={0};
  bank.bones=n;bank.count=1;bank.clip[0]=body;
  int mapped=C1AD14_Map(r,body,bank.map[0]);
  unsigned hits=0,tracks=0,miss=0,ok=0,moved=0,vsBind=0;
  for(unsigned j=0;j<body->bones;j++){
   int idx=C1AT14_Find(r->assembly,body->bone[j].name);
   if(idx<0)miss++;
   else{hits+=!!lane[idx];tracks+=idx==tag;}
  }
  c1ast14Node_t nodes[]={{0,-1,-1,1,0},{1,0,0,1,0}};
  float prev[16]={0};
  if(mapped)for(unsigned f=0;f<=body->intervals;f++){
   c1ab14Accumulator_t full[128],small[128],staged[128]={0};
   c1aw14Pose_t all,selected;
   nodes[1].phase=(float)f/body->intervals;
   CHECK(C1AST14_Sample(&bank,nodes,2,full,n));
   CHECK(C1AST14_SampleBones(&bank,nodes,2,lane,count,small,count));
   for(unsigned j=0;j<n;j++)if(lane[j]){
    staged[j]=small[lane[j]-1];
    CHECK(!memcmp(full+j,staged+j,sizeof(full[j])));
   }
   CHECK(C1AD14_Build(r,full,n,&all)&&C1AD14_Build(r,staged,n,&selected));
   CHECK(!memcmp(all.matrix[tag],selected.matrix[tag],64));ok++;
   if(f&&memcmp(all.matrix[tag],prev,64))moved++;
   if(memcmp(all.matrix[tag],bind.matrix[tag],64))vsBind++;
   memcpy(prev,all.matrix[tag],64);
  }
  printf("clip%d %u %d %u %u %u %u %u %u\n",k,body->bones,mapped,miss,hits,tracks,ok,moved,vsBind);
  C1AB14_Free(body);C1AR14_Free(root);
 }
 CHECK(fgetc(stdin)==EOF);
 C1AD14_Free(r);
 return 0;
}
