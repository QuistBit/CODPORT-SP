/* Controlled mixed collection during the fixture. No commit or frame
 * permission is allowed by this scratch table. */
#include "controller.h"
#include "pair.inc"
static C1PoseRead submitted;
static unsigned attempts,deliveries;
static void check_collection(void){
 C1PoseTable scratch={0};
 C1PoseOwner*o=&cod1MapTrees.publication;
 const C1BodyPoseKey*k=&previousPose;
 const GscEntityRef*ref=&k->entity;
 assert(!o->issued&&ref->slot==144&&G_Cod1ActorLeaseCurrent(&second));
 assert(PoseCollect(&scratch,1,level.time)&&scratch.count==2);
 assert(scratch.index[144]==32&&scratch.index[145]==1);
 assert(!memcmp(scratch.rows[32].cells,trial->final,24));
 assert(!memcmp(scratch.rows[1].cells,cod1Actors[1].nativeData.actor.zeroCells+3,24));
 assert(!PoseReserve(&scratch,33,ref)&&!PoseReserve(&scratch,33,&second.entity));
 assert(!PoseReserve(&scratch,32,&playerRef));
 if(!fault){
    c1apr14State_t local={0};
    float out[8]={0};
    memcpy(&local.disabled,scratch.rows[32].cells,24);
    assert(EvaluateClientPose(&local,17050,1,out)==2&&!memcmp(out,first,32));
    assert(EvaluateClientPose(&local,17075,1,out)==2&&!memcmp(out,later,32));
    assert(!memcmp(&local.disabled,trial->final,24));
 }
 ++cod1EntityGeneration[145];assert(!PoseCollect(&scratch,2,level.time));--cod1EntityGeneration[145];
 cod1ActorByEntity[144]=1;assert(!PoseCollect(&scratch,3,level.time));cod1ActorByEntity[144]=0;
 ++cod1EntityGeneration[144];assert(!PoseCollect(&scratch,4,level.time));--cod1EntityGeneration[144];
 cod1MapTrees.pose->phase=C1BODY_POSE_CAPTURED;
 assert(!PoseCollect(&scratch,5,level.time)&&scratch.count==1);cod1MapTrees.pose->phase=C1BODY_POSE_READY;
 assert(PoseCollect(&scratch,6,level.time)&&scratch.count==2);
 assert(!o->issued&&!o->front);
}
static void check_removed(void){
 C1PoseTable scratch={0};
 assert(PoseCollect(&scratch,1,level.time)&&scratch.count==1&&scratch.index[145]==1);
 assert(!cod1MapTrees.publication.issued);
}
void CheckPose(int action){
 C1PoseOwner*o=&cod1MapTrees.publication;
 const C1PoseTable*t=o->side+o->front;
 uint32_t cells[6],guard[6];
 if(action==0){attempts=deliveries=0;assert(!o->issued&&!o->front);return;}
 if(action<0){
    assert(!o->issued&&!o->front&&!PoseReadFields(&submitted,cells));return;
 }
 if(action==1){
    assert(++attempts==1&&o->front==1&&o->issued==1&&t->stamp==1&&t->now==17050);
    assert(t->count==1&&t->index[145]==32&&t->rows[32].stamp==1);
    submitted=(C1PoseRead){second.entity,t->generation,t->stamp,t->now};
 }
 assert(attempts==1&&t->stamp==1&&t->now==17050&&t->count==1);
 assert(PoseReadFields(&submitted,cells)&&!memcmp(cells,trial->final,24));
 if(action==2){++deliveries;return;}
 if(action==1){
    C1PoseRead bad;
    memset(guard,0xcc,sizeof(guard));memcpy(cells,guard,sizeof(cells));
#define OLD(field) bad=submitted;++bad.field;assert(!PoseReadFields(&bad,cells)&&!memcmp(cells,guard,sizeof(cells)))
    OLD(stamp);OLD(now);OLD(generation);OLD(entity.generation);OLD(entity.slot);OLD(entity.epoch);
#undef OLD
    bad=submitted;bad.entity=lease.entity;assert(!PoseReadFields(&bad,cells));
    assert(!PoseReadFields(&submitted,cod1MapTrees.pose->cells)&&!PoseReadFields(&submitted,(uint32_t*)t));
    assert(!G_Cod1PublishPoseFields(17050)&&!G_Cod1PublishPoseFields(17100));
    assert(o->issued==1);
    return;
 }
 if(action==3){
    c1apr14State_t local={0};float out[8]={0};
    memcpy(&local.disabled,cells,24);
    assert(EvaluateClientPose(&local,17050,1,out)==2);
    assert(EvaluateClientPose(&local,17551,1,out)==2&&!local.duration);
    assert(PoseReadFields(&submitted,cells)&&!memcmp(cells,trial->final,24));
    assert(!memcmp(cod1MapTrees.pose->cells,trial->final,24));
    assert(deliveries==(1+(fault==2||fault==5)));
    printf("fields %d %d %u %u %u %u %u %u\n",wide,fault,attempts,deliveries,
        t->count,t->index[145],cells[2]!=0,local.duration);
    return;
 }
 /* Isolated transaction checks after all consumers. Clock changes here
  * are controlled inputs, never a request to the server or simulation. */
 assert(action==4);
 level.time+=50;
 ++cod1EntityGeneration[145];
 assert(!G_Cod1PublishPoseFields(level.time)&&o->issued==2);
 --cod1EntityGeneration[145];
 assert(o->front==1&&PoseReadFields(&submitted,cells));
 ++cod1MapTrees.pose->cells[3];
 assert(PoseReadFields(&submitted,cells)&&!memcmp(cells,trial->final,24));
 assert(G_Cod1PublishPoseFields(level.time)&&o->issued==3&&!o->front);
 assert(!PoseReadFields(&submitted,cells));
 submitted.stamp=3;submitted.now=level.time;
 assert(PoseReadFields(&submitted,cells)&&cells[3]==trial->final[3]+1);
 --cod1MapTrees.pose->cells[3];
 level.time+=50;
 assert(G_Cod1PublishPoseFields(level.time)&&o->front==1&&o->issued==4);
 assert(!PoseReadFields(&submitted,cells));submitted.stamp=4;submitted.now=level.time;
 assert(PoseReadFields(&submitted,cells)&&!memcmp(cells,trial->final,24));
 level.time-=100;
}
