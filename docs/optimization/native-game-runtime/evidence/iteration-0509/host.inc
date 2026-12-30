/* Isolated host for the extracted GAME prediction transport.
   No VM lease or server world is created in this process. */
typedef struct {
 struct {unsigned char image[0x180];} fields;
 struct {GscEntityRef entity;} lease;
 uint64_t world;
} C1PredictionRead;
static C1PredictionRead testContext;
static Stream *active;
static unsigned expectedMask;
static int worldCalls,traceCalls,invalid,controls,movement,worlds;
static int ActorPredictionReadCurrent(C1PredictionRead *c){
 return c==&testContext&&c->lease.entity.slot==144&&invalid!=3&&
        C1APU(c->fields.image+0x10,0x64)==expectedMask;
}
int G_Cod1NavigationWorldBegin(unsigned mask,uint64_t *out){
 CHECK(!worldCalls++&&mask==expectedMask&&out==&testContext.world);
 if(invalid==1)return 0;
 *out=707;return 1;
}
int G_Cod1NavigationWorldCurrent(uint64_t version){
 return version==707&&invalid!=2;
}
int trap_Cod1SpatialCapsuleTrace(const cod1SpatialTraceQuery_t *q,trace_t *tr){
 C1APTrace p={0};
 traceCalls++;
 CHECK(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
 CHECK(q->passEntity[0]==144&&q->passEntity[1]==ENTITYNUM_NONE&&worldCalls==1);
 CHECK(q->contentsMask==expectedMask||q->contentsMask==0x820011);
 if(!invalid){
  CHECK(physics(active,q->start,q->end,q->mins,q->maxs,q->passEntity[0],q->contentsMask,&p));
  tr->fraction=p.fraction;memcpy(tr->endpos,p.end,12);memcpy(tr->plane.normal,p.normal,12);
  tr->contents=p.contents;tr->surfaceFlags=p.surface;
  tr->entityNum=p.entity==2046?ENTITYNUM_WORLD:p.entity==2047?ENTITYNUM_NONE:p.entity;
  tr->allsolid=p.allsolid;tr->startsolid=p.startsolid;
 }else if(invalid==4)((cod1SpatialTraceQuery_t*)q)->contentsMask^=1;
 else if(invalid==5)tr->entityNum=ENTITYNUM_NONE+1;
 else if(invalid==6)tr->startsolid=2;
 else if(invalid==7)C1APSetU(testContext.fields.image,0x74,0);
 else if(invalid==8)return -4;
 return COD1_SPATIAL_OK;
}
#include "trace.inc"
static void begin(Stream *s,const unsigned char *life){
 memset(&testContext,0,sizeof(testContext));active=s;traceCalls=worldCalls=invalid=0;
 testContext.lease.entity.slot=144;
 memcpy(testContext.fields.image+0x10,life,264);
 expectedMask=C1APU(life,0x64);
}
static void denied(void){
 unsigned char life[264]={0};
 float v[3]={0};C1APTrace hit,copy;
 memset(&hit,0x2a,sizeof(hit));copy=hit;
 for(int k=1;k<=12;k++){
  C1APSetU(life,0x64,k==10?0x820010:0x820011);
  begin(NULL,life);invalid=k;
  CHECK(!ActorPredictionTrace(&testContext,v,v,v,v,k==9?143:144,
                              k==11?0x2820011:k==12?1:0x820011,&hit));
  CHECK(worldCalls==(k<9)&&traceCalls==(k<9&&k!=1&&k!=3));
  CHECK(!memcmp(&hit,&copy,sizeof(copy)));controls++;
 }
}
