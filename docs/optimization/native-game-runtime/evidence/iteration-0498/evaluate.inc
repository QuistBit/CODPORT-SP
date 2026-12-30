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
const char*CG_ConfigString(int index){
 if(index==CS_COD1_TURRET_ACTORS)return "c1ta1|character_airborne@|basehead_a_02@|gear_US_helmet_net@";
 assert(index==CS_COD1_TURRET_ACTORS+1);return "c1ta1|character_airborne_101@|basehead_a_02@|gear_US_helmet_net@";
}
int trap_FS_FOpenFile(const char*path,fileHandle_t*f,fsMode_t mode){
 assert(mode==FS_READ&&!data&&!pending&&opened==closed);
 *f=92;++opened;
 return pending=FS_ReadFile(path,&data);
}
void trap_FS_Read(void*out,int n,fileHandle_t f){
 assert(f==92&&data&&n==pending);
 memcpy(out,data,n);
 if(invalidate){invalidate=0;++cg.activeSnapshots[0].entities[0].cod1TurretActorGeneration;}
}
void trap_FS_FCloseFile(fileHandle_t f){
 assert(f==92&&data&&opened==closed+1);
 free(data);data=NULL;pending=0;++closed;
}
int trap_R_RegisterCod1TurretActor(const cod1TurretActorResourceState_t*r){
 assert(r->partCount==3&&(!strcmp(r->model[0],"character_airborne")||!strcmp(r->model[0],"character_airborne_101")));
 ++registered;return 40+!!strcmp(r->model[0],"character_airborne");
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
static void body_only(const cgfa4Lease_t*l,const cgfa4Resource_t*r,unsigned id,const cod1TurretActorRenderState_t*direct){
 c1at14Input_t in={0};c1ad14Resource_t*base=NULL;
 char name[128];int n=0;c1mrModelHeader_t model;
 in.modelName=r->definition.model[0];in.tag="";
 snprintf(name,sizeof(name),"xmodel/%s",in.modelName);
 void*m=CGFA4_Read(l,name,&n);
 assert(m&&C1MR_DecodeModel(m,n,&model));
 in.model=m;in.modelBytes=n;in.partsName=model.lodName[0];
 snprintf(name,sizeof(name),"xmodelparts/%s",in.partsName);
 void*p=CGFA4_Read(l,name,&n);
 in.parts=p;in.partsBytes=n;
 assert(p&&C1AD14_Create(&in,1,&base));
 c1ast14Bank_t bank;
 int a=C1ASB14_Bank(base,&cgfa4Clips,&scriptedClips,&bank);
 unsigned char mapping[128]={0};
 int b=C1AD14_Map(base,cgSourcePoseClips[id],mapping);
 unsigned misses=0;uint64_t mask=0;assert(r->bank.count<64);
 for(unsigned i=0;i<r->bank.count;i++){
    if(!C1AD14_Map(base,r->bank.clip[i],mapping)){++misses;mask|=(uint64_t)1<<i;}
 }
 printf("base %u %d %d %u %u\n",base->assembly->topology.boneCount,a,b,misses,r->bank.count);
 /* Compare raw assembly for the active branch alone. This is not a
  * renderer binding and supplies no authorization for another profile. */
 c1asp14Packet_t wire;
 c1asp14Decoded_t decoded;
 c1ast14Bank_t one={0};c1ab14Accumulator_t accum[128];c1aw14Pose_t out;
 assert(!a&&b&&C1SourcePoseWireRead(&l->actor,&wire)&&C1ASP14_Decode(&wire,&decoded));
 assert(decoded.leaves==1&&decoded.resource[0]==id);
 one.bones=base->assembly->topology.boneCount;one.count=1;one.clip[0]=cgSourcePoseClips[id];
 assert(C1AD14_Map(base,one.clip[0],one.map[0]));
 assert(C1AST14_Sample(&one,decoded.node,decoded.count,accum,128));
 assert(C1APP14_Apply(base,wire.controller,accum,one.bones)&&C1AD14_Build(base,accum,one.bones,&out));
 unsigned same=0;
 for(unsigned j=0;j<one.bones;j++){
    float q[4];double norm=0;
    for(int k=0;k<4;k++)norm+=(double)out.q[j][k]*out.q[j][k];
    assert(norm>1e-15&&norm<1e15);
    norm=sqrt(norm);for(int k=0;k<4;k++)q[k]=(float)(out.q[j][k]/norm);
    same+=!memcmp(q,direct->q[j],16)&&!memcmp(out.matrix[j]+12,direct->p[j],12);
 }
 printf("active %u %u %u %u\n",one.bones,same,(unsigned)(mask>>32),(unsigned)mask);
 C1AD14_Free(base);free(m);free(p);
}
static void sample_side(int side){
 cgfa4Lease_t l={0};
 snapshot_t*s=cg.activeSnapshots+side;
 cod1TurretActorRenderState_t direct,history,trial;
 c1asp14Packet_t packet;
 c1asp14Decoded_t decoded;
 l.revision=cgfa4Revision;l.snapshot=s;l.actor=s->entities[0];
 strcpy(l.config,CG_ConfigString(l.actor.cod1TurretActorConfig));
 assert(CGFA4_Current(&l)&&C1SourcePoseWireRead(&l.actor,&packet)&&C1ASP14_Decode(&packet,&decoded));
 unsigned id=c1asp14Definition[273].leaf;
 assert(packet.count==6&&decoded.leaves==1&&decoded.resource[0]==id);
 if(!side){
    invalidate=1;
    assert(!CGFA4_Resource(&l)&&!invalidate&&opened==closed&&!registered&&!cgfa4Ready);
    --s->entities[0].cod1TurretActorGeneration;
 }
 cgfa4Resource_t*r=CGFA4_Resource(&l);
 assert(r&&r->handle==40+side&&r->bank.bones>0&&r->version==COD1_SCRIPTED_ACTOR_WIRE_VERSION);
 assert(CGFA4_SamplePose(&l,r,NULL,NULL,NULL,&direct));
 assert(direct.ownerNum==144+side&&direct.boneCount==r->bank.bones&&direct.generation==3&&direct.sampleTick==17050);
 assert(r->sourceMapped[id]&&cgSourcePoseClips[id]);
 body_only(&l,r,id,&direct);
 int before=opened;
 ++s->entities[0].cod1TurretActorGeneration;
 assert(!CGFA4_Current(&l)&&!CGFA4_SamplePose(&l,r,NULL,NULL,NULL,&trial));
 --s->entities[0].cod1TurretActorGeneration;
 assert(CGFA4_Current(&l)&&CGFA4_Resource(&l)==r&&opened==before);
 assert(CGFA4_SamplePose(&l,r,NULL,NULL,NULL,&trial)&&!memcmp(&trial,&direct,sizeof(direct)));
 int bankDelta=-1,phaseDelta=-1,lower=-1,higher=-1,lowerLeaves=-1,higherLeaves=-1;
 if(active){
    cgspEndpoint_t*ep=endpoint(side,40+side);
    assert(ep&&ep->object.version==COD1_SOURCE_POSE_WIRE_VERSION&&bones[side]==direct.boneCount);
    assert(CGSP_Sample(&l,r,&ep->object,ep->rows,0,&history)&&!memcmp(&direct,&history,sizeof(history)));
    cgspClockOwner_t*clock=&cgspActors[144+side]->clock;
    assert(clock->valid==1&&CGSP_SameModel(ep,clock));
    assert(CGSP_Sample(&l,r,&clock->object,clock->rows,1,&trial));
    bankDelta=(int)changed(&direct,&trial);
    c1spRow_t rows[10];
    memcpy(rows,ep->rows,ep->object.count*sizeof(*rows));
    for(unsigned i=0;i<ep->object.count;i++)if(rows[i].ordinal==273)rows[i].server.phase=.5f;
    assert(CGSP_Sample(&l,r,&ep->object,rows,0,&trial));
    phaseDelta=(int)changed(&direct,&trial);assert(phaseDelta>0);
    if(!side){
        const unsigned parents[2]={281,283};
        for(int p=0;p<2;p++){
            memcpy(rows,ep->rows,10*sizeof(*rows));
            for(unsigned i=0;i<10;i++)if(rows[i].ordinal==parents[p]){
                assert(rows[i].server.currentWeight==0);
                rows[i].server.currentWeight=1;
            }
            assert(CGSP_SourceNodes(rows,10,0,&decoded)&&decoded.count==8&&decoded.leaves==2);
            assert(decoded.resource[1]==c1asp14Definition[parents[p]+1].leaf);
            assert(CGSP_Sample(&l,r,&ep->object,rows,0,&trial));
            int delta=(int)changed(&direct,&trial);
            if(p){higher=delta;higherLeaves=decoded.leaves;}
            else{lower=delta;lowerLeaves=decoded.leaves;}
        }
        assert(CGSP_Sample(&l,r,&ep->object,ep->rows,0,&trial)&&!memcmp(&history,&trial,sizeof(trial)));
    }
 }
 printf("pose %d %d %d %u %u %d %d %d %d %d %d\n",wide,fault,side,id,(unsigned)direct.boneCount,
        bankDelta,phaseDelta,lowerLeaves,lower,higherLeaves,higher);
}
void CheckPoses(void){
 assert(!opened&&!closed&&!data);
 trees=skeletons=registered=0;cgs.cod1MapEntities=1;
 cg.snap=cg.activeSnapshots;cg.nextSnap=cg.activeSnapshots+1;
 if(active)sample_side(0);
 if(fault!=7)sample_side(1);
 assert(opened==closed&&!data&&trees==skeletons);
 printf("sample %d %d %d %d %d %d\n",wide,fault,trees,skeletons,registered,opened);
 opened=closed=0;
}
