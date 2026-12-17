/* Synthetic inputs only. Project codec slices are generated in build/worker. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include "game/q_shared.h"
#include "game/bg_public.h"
#include "game/source_pose_wire.h"
#include "qcommon/cod1_actor_prone_pose_apply14.h"
typedef struct {struct {struct {
 uint32_t zeroCells[9],proneNodes16c[3];int proneGround188;
}actor;}nativeData;} cod1ActorRecord_t;
#include "game/gsc_host/g_cod1_actor_prone_pose.inc"
#define CHECK(v) do {if(!(v)){printf("FAIL line %d\n",__LINE__);exit(1);}}while(0)
typedef struct {int n,at,value[3],width[3];} Tape;
static void MSG_WriteBits(Tape*m,int v,int n){
 CHECK(m->n<3);m->value[m->n]=v;m->width[m->n++]=n;
}
static int MSG_ReadBits(Tape*m,int n){
 CHECK(m->at<m->n&&m->width[m->at]==n);return m->value[m->at++];
}
#define Com_Printf(...) ((void)0)
#include "sliced.inc"
#undef Com_Printf
static c1at14Resource_t model;
static c1aw14Skeleton_t raw;
static c1ad14Resource_t dobj;
static void skeleton(void){
 c1mrResource_t*r=model.part;
 model.count=1;
 strcpy(r->modelName,"fixture");strcpy(r->partsName,"pair");
 r->skeleton.rootCount=1;r->skeleton.boneCount=2;
 strcpy(r->skeleton.boneName[0],"tag_origin");strcpy(r->skeleton.boneName[1],"child");
 r->skeleton.parent[0]=-1;r->skeleton.parent[1]=0;
 r->skeleton.local[1].p[0]=4;r->skeleton.local[1].p[2]=8;
 raw.magic=C1AW14_MAGIC;raw.source=r->skeleton;raw.bindQ[0][3]=raw.bindQ[1][3]=1;
 dobj.assembly=&model;dobj.raw[0]=&raw;
 c1dtModelInput_t in={0};in.resource=r;in.tagName=model.tag[0];
 CHECK(C1DT_Build(&in,1,&model.topology)==C1DT_OK);
}
static entityState_t state(float z,float qy,float qw){
 entityState_t s={0};c1asp14Packet_t p={0};
 s.number=9;s.eType=ET_GENERAL;s.pos.trType=s.apos.trType=TR_STATIONARY;
 s.cod1TurretActorVersion=29;s.cod1TurretActorFlags=1;s.cod1TurretActorGeneration=9;
 s.cod1TurretEpochLo=1;s.cod1TurretActorGun=-1;s.cod1TurretActorTick=10;
 s.cod1TurretActorConfig=CS_COD1_TURRET_ACTORS;
 p.count=1;p.weight[0]=1;p.controller[0]=1;p.controller[2]=qy;p.controller[4]=qw;p.controller[5]=z;
 CHECK(C1SourcePoseWireWrite(&s,&p)&&C1SourcePoseWireValid(&s,10));
 return s;
}
static cod1TurretActorRenderState_t render(const entityState_t*s,c1asp14Decoded_t*d){
 c1asp14Packet_t p={0};c1ab14Accumulator_t a[2]={0};c1aw14Pose_t out;
 CHECK(C1SourcePoseWireRead(s,&p)&&C1ASP14_Decode(&p,d));
 CHECK(C1APP14_Apply(&dobj,p.controller,a,2));
 CHECK(C1ASP14_Bits(a[0].t[2])==C1ASP14_Bits(s->cod1TurretActorCurrent[1][21]));
 CHECK(C1AD14_Build(&dobj,a,2,&out));
 cod1TurretActorRenderState_t x={0};x.boneCount=2;
 for(unsigned i=0;i<2;i++){
  memcpy(x.q[i],out.q[i],16);memcpy(x.p[i],out.matrix[i]+12,12);
 }
 return x;
}
static void same(const cod1TurretActorRenderState_t*a,const cod1TurretActorRenderState_t*b){
 float p=0,q=0;
 CHECK(!memcmp(a->q,b->q,sizeof a->q));
 CHECK(!memcmp(a->baseAngles,b->baseAngles,12)&&!memcmp(a->origin,b->origin,12));
 CHECK(CGSP_CompareBones(a,b,&p,&q)&&p==0&&q==0);
}
static unsigned blends;
static void compare(float z,float qy,float qw){
 entityState_t neg=state(z,qy,qw),pos=neg;
 float*cell=&pos.cod1TurretActorCurrent[1][21];
 CHECK(C1ASP14_Bits(*cell)==0x80000000u);
 *cell=delta(*cell);
 CHECK(!C1ASP14_Bits(*cell)&&C1SourcePoseWireValid(&pos,10)&&memcmp(&neg,&pos,sizeof pos));
 c1asp14Decoded_t d0,d1;
 cod1TurretActorRenderState_t a=render(&neg,&d0),b=render(&pos,&d1);
 CHECK(!memcmp(&d0,&d1,sizeof d0));
 CHECK(C1ASP14_Bits(a.p[0][2])==0x80000000u&&!C1ASP14_Bits(b.p[0][2]));
 same(&a,&b);
 entityState_t high=state(4,.6f,.8f);
 cod1TurretActorRenderState_t other=render(&high,&d1);
 other.origin[1]=12;other.baseAngles[1]=359;
 CHECK(other.p[0][2]==4&&other.p[0][2]!=a.p[0][2]);
 for(int i=0;i<=100;i++){
  float f=i/100.f;
  cod1TurretActorRenderState_t l=a,r=b;
  CG_BlendActorPose(&l,&other,f);CG_BlendActorPose(&r,&other,f);same(&l,&r);
  l=r=other;
  CG_BlendActorPose(&l,&a,f);CG_BlendActorPose(&r,&b,f);same(&l,&r);
  l=a;r=b;CG_BlendActorPose(&l,&a,f);CG_BlendActorPose(&r,&b,f);same(&l,&r);
  blends+=3;
 }
}
int main(void){
 CHECK(sizeof(void*)==4&&sizeof(float)==4);
 skeleton();
 float zero;uint32_t sign=0x80000000u;memcpy(&zero,&sign,4);
 CHECK(!C1ASP14_Bits(delta(zero))&&!C1ASP14_Bits(delta(0))&&delta(-1.25f)==-1.25f&&delta(-12)==-12);
 float ctl[6]={0};ctl[5]=zero;CHECK(!C1ASP14_ControllerValid(ctl));
 cod1ActorRecord_t actor={0};c1apr14State_t s={0};
 s.start=100;s.duration=100;s.bodyPitch=30;s.height=-8;
 memcpy(actor.nativeData.actor.zeroCells+3,&s.disabled,24);
 CHECK(ActorPronePosePacket(&actor,100,ctl)&&ctl[0]==1&&C1ASP14_Bits(ctl[5])==sign);
 CHECK(ActorPronePosePacket(&actor,150,ctl)&&ctl[5]==-4);
 s.duration=-100;memcpy(actor.nativeData.actor.zeroCells+3,&s.disabled,24);
 CHECK(ActorPronePosePacket(&actor,200,ctl)&&ctl[0]==1&&C1ASP14_Bits(ctl[5])==sign);
 CHECK(ActorPronePosePacket(&actor,201,ctl)&&!C1ASP14_Bits(ctl[0])&&!C1ASP14_Bits(ctl[5]));
 compare(zero,0,1);compare(zero,.6f,.8f);compare(zero,-.8f,.6f);
 CHECK(blends==909);
 printf("PASS v29 word=186 current=1,21 controller=5 raw=7 root=t[2] blends=%u\n",blends);
 return 0;
}
