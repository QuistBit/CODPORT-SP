#define trap_FS_FOpenFile SnapshotOpen
#define trap_FS_Read SnapshotRead
#define trap_FS_FCloseFile SnapshotClose
/* No display device or playback. The resource bytes are read synchronously,
 * the front-end returns only a deterministic local model handle. */
#include "../qcommon/cod1_client_frame_scopes.h"
#include <math.h>
cgs_t cgs;
static int trees,skeletons,opened,closed,registered,pending;
static void*data;
static int invalidate;
frameTraceToken_t CG_FrameTraceEnter(unsigned phase){
 frameTraceToken_t t={0};
 if(phase==FRAME_PHASE_ANIM_TREE)++trees;
 else {assert(phase==FRAME_PHASE_SKELETON);++skeletons;}
 return t;
}
void CG_FrameTraceLeave(frameTraceToken_t token,unsigned phase){}
void QDECL CG_Printf(const char*fmt,...){fprintf(stderr,"CG %s\n",fmt);abort();}
static char config[1024];
static int clips;
const char*CG_ConfigString(int index){return config;}
#include <io.h>
#include <fcntl.h>
static int FS_ReadFile(const char*path,void**out){
 int n=0;
 if(!strncmp(path,"xanim/",6))++clips;
 printf("?%s\n",path);
 assert(fread(&n,4,1,stdin)==1&&n>0&&n<16*1024*1024);
 *out=malloc(n);assert(*out&&fread(*out,1,n,stdin)==n);return n;
}
static void CGFA4_Reset(void);
int trap_FS_FOpenFile(const char*path,fileHandle_t*f,fsMode_t mode){
 assert(mode==FS_READ&&!data&&!pending&&opened==closed);
 *f=92;++opened;
 return pending=FS_ReadFile(path,&data);
}
void trap_FS_Read(void*out,int n,fileHandle_t f){
 assert(f==92&&data&&n==pending);
 memcpy(out,data,n);
 if(invalidate==3){invalidate=0;memset(out,0,n);}
 else if(invalidate==2){invalidate=0;CGFA4_Reset();}
 else if(invalidate){invalidate=0;++cg.activeSnapshots[0].entities[0].cod1TurretActorGeneration;}
}
void trap_FS_FCloseFile(fileHandle_t f){
 assert(f==92&&data&&opened==closed+1);
 free(data);data=NULL;pending=0;++closed;
}
int trap_R_RegisterCod1TurretActor(const cod1TurretActorResourceState_t*r){
 assert(r->partCount==1||r->partCount==3);
 return 40+(++registered);
}
#include "pose.inc"

static unsigned changed(const cod1TurretActorRenderState_t*a,const cod1TurretActorRenderState_t*b){
 unsigned n=0;
 assert(a->boneCount>0&&a->boneCount<=128&&b->boneCount==a->boneCount);
 for(int j=0;j<a->boneCount;j++){
    if(memcmp(a->q[j],b->q[j],16)||memcmp(a->p[j],b->p[j],12))++n;
    for(int k=0;k<4;k++)assert(isfinite(b->q[j][k]));
    for(int k=0;k<3;k++)assert(isfinite(b->p[j][k]));
 }
 return n;
}
static cgfa4Lease_t lease;
static void attach(int version,int bare,int recyclable){
 entityState_t *s=&lease.actor;
 memset(&lease,0,sizeof(lease));lease.revision=cgfa4Revision;
 cg.snap=lease.snapshot=cg.activeSnapshots;cg.snap->serverTime=17050;cg.snap->numEntities=1;cgs.cod1MapEntities=1;
 s->number=144;s->eType=ET_GENERAL;s->pos.trType=s->apos.trType=TR_STATIONARY;
 s->cod1TurretActorGeneration=3;s->cod1TurretEpochLo=77;s->cod1TurretActorVersion=version;
 s->cod1TurretActorConfig=recyclable?CS_COD1_JUMPER:CS_COD1_TURRET_ACTORS;
 s->cod1TurretActorTick=17050;s->cod1TurretActorFlags=1;s->cod1TurretActorGun=-1;
 if(version==29){
  c1asp14Packet_t p={0};unsigned path[60],n=0,id=recyclable?892:273;
  while(id){assert(n<59);path[n++]=id;id=c1asp14Definition[id].parent;}
  p.count=n+1;p.weight[0]=1;
  for(unsigned j=1;j<=n;j++){p.weight[j]=1;p.source[j]=path[n-j];}
  p.phase[n]=.5f;assert(C1SourcePoseWireWrite(s,&p));
 }else{
  s->cod1TurretActorGenericCurrent[0]=1;
  if(recyclable)s->effect1Time=0x4a5202;
 }
 snprintf(config,sizeof(config),"%sc1ta1|character_airborne@%s",recyclable?"j:77:0:144:3|":"",
   bare?"":"|basehead_a_02@|gear_US_helmet_net@");
 strcpy(lease.config,config);cg.snap->entities[0]=*s;
 assert(CGFA4_Current(&lease));
}
static int mixed(cgfa4Resource_t*r,cod1TurretActorRenderState_t*out){
 c1spObject_t o={0};c1spRow_t row={0};
 o.key.slot=144;o.key.epoch=77;o.key.generation=3;o.actorTick=17050;o.version=25;o.flags=1;o.count=1;
 row.parent=row.firstChild=row.nextSibling=C1SP_NONE;
 row.client.currentWeight=row.server.currentWeight=1;
 return CGSP_Sample(&lease,r,&o,&row,1,out);
}
static void sample(cgfa4Resource_t*r,cod1TurretActorRenderState_t*out){
 assert(CGFA4_SamplePose(&lease,r,NULL,NULL,NULL,out));
 assert(out->boneCount==r->bank.bones&&out->hModel==r->handle&&out->ownerNum==144&&out->sampleTick==17050);
}
static void run(int k){
 int bare=k==0||k==4, recycle=k==5, first=k==2?25:k==6?4:29;
 cgfa4Resource_t*r;cod1TurretActorRenderState_t a,b,c;
 CGFA4_Reset();assert(!cgfa4Ready&&!C1ASB14_Ready(&scriptedClips));
 trees=skeletons=opened=closed=registered=clips=0;
 attach(first,bare,recycle);r=CGFA4_Resource(&lease);
 assert(r&&registered==1&&r->handle==41&&r->bank.bones==(bare?73:98));
 assert(r->bank.count==(first==29?0:first==4?47:49)&&clips==r->bank.count);
 if(first!=29){
  sample(r,&b);
  assert(CGFA4_Resource(&lease)==r);
  attach(29,0,0);cgfa4Resource_t*t=CGFA4_Resource(&lease);
  if(first==4){assert(t&&t!=r&&t->bank.count==0&&registered==2);r=t;}
  else assert(t==r&&r->bank.count==49);
 }
 if(k==9){
  invalidate=3;
  assert(!CGFA4_SamplePose(&lease,r,NULL,NULL,NULL,&c)&&!invalidate&&clips==1);
  assert(!trees&&!skeletons&&!cgSourcePoseClips[219]&&!r->sourceMapped[219]&&!r->bank.count);
  assert(CGFA4_Resource(&lease)==r);
 }
 sample(r,&a);assert(clips==(k==9)+(first==29?1:first==4?48:50));
 assert(CGFA4_Resource(&lease)==r);sample(r,&b);assert(!changed(&a,&b));
 if(k==9){
  assert(cgSourcePoseClips[219]&&r->sourceMapped[219]&&clips==2);
 }else if(k==10){
  attach(29,1,0);cgfa4Resource_t*t=CGFA4_Resource(&lease);
  assert(t&&t!=r&&t->handle!=r->handle&&t->bank.bones==73&&registered==2);
  assert(!t->sourceMapped[219]&&!t->bank.count);sample(t,&c);
  assert(t->sourceMapped[219]&&clips==1);
  for(unsigned j=0;j<73;j++)assert(!memcmp(c.q[j],a.q[j],16)&&!memcmp(c.p[j],a.p[j],12));
 }else if(k==3||k==4){
  int before=trees;assert(mixed(r,&c)==!bare);assert(trees==before+!bare);
  assert(r->bank.count==(bare?0:49)&&clips==50);
 }else if(k==7||k==8){
  int before=trees;invalidate=k==7?1:2;
  assert(!mixed(r,&c)&&trees==before&&!invalidate&&!cgfa4Ready&&clips==2);
  assert(!CGFA4_Current(&lease)&&!CGFA4_Resource(&lease));
  attach(29,0,0);r=CGFA4_Resource(&lease);
  assert(r&&!r->bank.count&&registered==(k==7?1:2));sample(r,&b);assert(!changed(&a,&b));
  assert(mixed(r,&c)&&r->bank.count==49&&clips==(k==7?51:52));
 }else if(first!=4){
  attach(25,bare,recycle);
  if(bare){assert(!CGFA4_Resource(&lease)&&!r->bank.count&&clips==50);}
  else{
   assert(CGFA4_Resource(&lease)==r&&r->bank.count==49&&clips==50);
   sample(r,&c);
  }
 }
 int n=opened;
 attach(29,bare,recycle);assert(CGFA4_Resource(&lease)==r);
 sample(r,&b);assert(!changed(&a,&b)&&opened==n&&closed==opened&&registered==1+(k==6||k==8||k==10));
 assert(trees==skeletons&&!pending&&!data);
 printf("case %d bones=%d reads=%d clips=%d handles=%d fixed=%u poses=%d\n",k,b.boneCount,opened,clips,registered,r->bank.count,trees);
}
int main(void){
 _setmode(_fileno(stdin),_O_BINARY);setvbuf(stdout,NULL,_IONBF,0);
 for(int k=0;k<11;k++)run(k);
 CGFA4_Reset();return 0;
}
int trap_C1SP_Current(unsigned slot,c1spRead_t*q,c1spObject_t*o){abort();}
int trap_C1SP_Read(const c1spRead_t*q,c1spObject_t*o,c1spRow_t*rows,unsigned cap){abort();}
int trap_C1SP_Model(const c1spRead_t*q,c1spModels_t*m){abort();}
