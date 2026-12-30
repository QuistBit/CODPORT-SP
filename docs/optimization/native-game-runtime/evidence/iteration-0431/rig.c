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
static unsigned char *data;
static size_t bytes;
void *Z_Malloc(int size){
 CHECK(size>0);
 void *p=calloc(1,(size_t)size);CHECK(p);allocated++;return p;
}
void Z_Free(void *p){CHECK(p&&allocated);allocated--;free(p);}
int FS_ReadFile(const char *path,void **buffer){
 CHECK(!strcmp(path,"xanim/player_landing_roll")&&buffer);
 *buffer=malloc(bytes);CHECK(*buffer);memcpy(*buffer,data,bytes);loads++;return (int)bytes;
}
void FS_FreeFile(void *p){CHECK(p);free(p);}
static c1ad14Resource_t *model;
static c1ab14Clip_t *body;
static c1ast14Bank_t bank;
static c1aw14Pose_t bind;
static double maxAxis,maxPos;
static int changed(const float *a,const float *b){
 for(int i=0;i<15;i++)if(i%4!=3&&fabs((double)a[i]-b[i])>1.e-5)return 1;
 return 0;
}
static void sample(cdTree_t *tree,float *row){
 const cdPlayback_t *play=tree->playback;
 CHECK(play);
 cdPlayback_t before=*play;
 c1ab14Accumulator_t out[2],staged[128]={0};
 c1aw14Pose_t pose;
 unsigned char lane[128]={1,0,2};
 c1ast14Node_t nodes[2]={{0,-1,-1,0,0},{1,0,0,0,0}};
 CHECK(tree->nodes==2&&tree->assets->def[0].children==1&&!tree->assets->def[1].children);
 for(int j=0;j<2;j++){
    nodes[j].phase=play->state.nodes[j].phase;
    nodes[j].currentWeight=play->state.nodes[j].currentWeight;
 }
 CHECK(C1AST14_SampleBones(&bank,nodes,2,lane,2,out,2));
 staged[0]=out[0];staged[2]=out[1];
 CHECK(C1AD14_Build(model,staged,48,&pose));
 memcpy(row,pose.matrix[2],64);
 CHECK(!memcmp(play,&before,sizeof(before)));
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
 sample(tree,row);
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
   p->cursor=out.cursor;
 }
 return out;
}
static void treecheck(cod1DObjInstance_t *m,int stop){
 const unsigned slot=m->key.slot;
 static vm_t vm;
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
 p.space.runtime=21;p.space.program=22;
 p.space.catalog=23;p.space.index=20;
 req.modelIndex=s->scriptIndex=ent->s.modelindex=3;
 ent->s.eType=ET_GENERAL;ent->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
 strcpy(req.path,path);sv.configstrings[CS_MODELS+3]=req.path;
 sv.state=SS_GAME;sv.serverId=svDObjFrameWork.receipt.serverId=15;
 svFrameSlice.running=qtrue;gvm=currentVM=svDObjFrameWork.vm=&vm;
 req.gameTime=p.gameTime=svDObjFrameWork.receipt.gameTime=500;
 svDObjFrameWork.receipt.generation=55;
 CHECK(CD_ScriptEligible(&req,&out)==COD1_DOBJ_OK&&out==ent);
 CHECK(CDPA_Find(&p,&space)==tree&&!tree->playback);
 p.version=COD1_PLAYBACK_VERSION;p.bytes=sizeof(p);
 layout.row[0].children=1;strcpy(layout.row[1].name,"player_landing_roll");
 p.clip=(20u<<16)+1;p.root=(20u<<16);strcpy(p.notify,"observe");
 p.origin[0]=1;p.origin[1]=2;p.origin[2]=3;
 p.current[0]=21;p.current[1]=4;p.current[2]=-7;p.facing[1]=45;
 run(tree,&p,COD1_PLAY_LOAD);
 CHECK(tree->assets&&!tree->playback&&tree->assets->clips[1]->bones==body->bones);
 CHECK(tree->assets->clips[1]->intervals==body->intervals&&tree->assets->meta[1]->count==2);
 cod1PlayResult_t init=run(tree,&p,COD1_PLAY_START);
 unsigned char ref[104];
 CHECK(fread(ref,1,104,stdin)==104&&!memcmp(init.record,ref,88));
 /* The E0414 original allocator prefilled the inactive plant lane. */
 for(unsigned j=88;j<104;j++)CHECK(ref[j]==0x5a&&init.record[j]==0);
 float row[16],last[16];maxAxis=maxPos=0;
 compare(tree,row);
 CHECK(changed(row,bind.matrix[2])&&tree->playback->activeClip==p.clip);
 unsigned phaseChanges=0,snapshots=1,events=0,pending=0,after=0,distinct=0,moved=0,postMoves=0,prepared=0;
 int stopped=0;
 for(unsigned tick=1;tick<=134;tick++){
   svDObjFrameWork.receipt.gameTime=p.gameTime=500+50*tick;
   svDObjFrameWork.receipt.generation++;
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
    memcpy(last,row,64);
    compare(tree,row);snapshots++;
    moved+=changed(row,last);
    if(stopped){
      CHECK(!tree->playback->activeClip&&tree->playback->state.nodes[1].currentWeight>0);
      CHECK(!tree->playback->state.flags[1].token);
      phaseChanges+=tree->playback->state.nodes[1].phase>prior;
      after++;distinct+=changed(row,bind.matrix[2]);postMoves+=changed(row,last);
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
 CDP_Destroy(tree->playback);CDPA_Release(tree->assets);
 CHECK(!cdAssetList&&!allocated);
 sv.configstrings[CS_MODELS+3]=NULL;memset(s,0,sizeof(*s));free(tree);
}
int main(void){
 _setmode(_fileno(stdin),_O_BINARY);
 c1at14Input_t in={"parachute_animrig","parachute_animrig1",NULL};
 in.model=blob(&in.modelBytes);in.parts=blob(&in.partsBytes);
 CHECK(C1AD14_Create(&in,1,&model));
 free((void*)in.model);free((void*)in.parts);
 data=blob(&bytes);
 c1ar14Root_t *root=NULL;
 CHECK(C1AB14_DecodePair(data,bytes,&root,&body));
 bank.bones=48;bank.count=1;bank.clip[0]=body;
 CHECK(C1AD14_Map(model,body,bank.map[0]));
 CHECK(C1AT14_Find(model->assembly,"TAG_player")==2&&bank.map[0][1]==2);
 CHECK(model->assembly->topology.bones[2].parentBone==0&&model->assembly->topology.bones[0].parentBone==-1);
 c1ab14Accumulator_t empty[128]={0};
 CHECK(C1AD14_Build(model,empty,48,&bind));
 static sharedEntity_t entities[MAX_CLIENTS+2];
 static cod1DObjInstance_t m;
 const int slot=MAX_CLIENTS;
 cod1DObjResourceEntry_t *e=cod1DObjResources+1;


 sv.gentities=entities;sv.gentitySize=sizeof(entities[0]);sv.num_entities=slot+2;
 entities[slot].s.number=slot;m.entity=entities+slot;
 m.key.slot=slot;m.key.generation=3;m.key.lease=5;m.key.epoch=cod1DObjEpoch=4;
 m.topology=model->assembly->topology;m.serial=11;m.resources[0].identity=e->identity=8;m.resources[0].slot=1;
 e->references=1;e->resource=model->assembly->part;strcpy(e->path,"xmodel/parachute_animrig");
 cod1DObjInstances[slot]=&m;
 treecheck(&m,0);treecheck(&m,1);treecheck(&m,2);
 CHECK(loads==3&&fgetc(stdin)==EOF);
 cod1DObjInstances[slot]=NULL;e->resource=NULL;
 C1AB14_Free(body);C1AR14_Free(root);free(data);C1AD14_Free(model);
 return 0;
}
