/* E0477 six-cell saved values and E0503 original GAME support responses. */
typedef struct {
 unsigned slot,mode,count,xyz[3],yaw;
 unsigned input[6],saved[6],before[6],final[6],traces[10][17];
} Case;
#include "cases.inc"
static C1BodyPoseKey previousPose;
static const Case*trial;
static C1BodyPoseKey expectedKey;
static int control,traceCount,calls;
static Ground6Provider provider;
static void setup_pose(const cod1ActorLease_t*l){
 assert(G_Cod1ActorLeaseCurrent(l)&&fault>=0&&fault<6);
 trial=cases+2*fault+l->entity.slot-144;
 assert(trial->slot==l->entity.slot);
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 memcpy(a->nativeData.actor.zeroCells+3,trial->input,24);
 a->defaults.allocation.cell025c=trial->mode;
 gentity_t*e=g_entities+l->entity.slot;
 memcpy(e->r.currentOrigin,trial->xyz,12);memcpy(e->r.currentAngles+YAW,&trial->yaw,4);
}
static void check_capture(const cod1ActorLease_t*l){
 const C1BodyPose*p=cod1MapTrees.pose;
 assert(!G_Cod1ActorLeaseCurrent(l)&&G_Cod1EntitySameAllocation(&l->entity));
 assert(p->phase==C1BODY_POSE_CAPTURED&&p->tick==level.time&&!p->model&&!p->topology);
 assert(!memcmp(p->cells,trial->saved,24)&&!!p->support==!!trial->count);
}
static int trace_pose(void*ctx,const Ground6Capsule*q,c1ap14Trace_t*t){
 assert(ctx==&expectedKey&&q->slot==(int)trial->slot&&q->mask==0x820011);
 assert(traceCount<(int)trial->count);
 const unsigned *v=trial->traces[traceCount++];
 assert(!memcmp(q,v,48));
 memcpy(t,v+12,16);t->startsolid=(unsigned char)v[16];
 if(traceCount==(int)trial->count){
  if(control==4)++cod1MapTrees.other[1].revision;
  if(control==5)++cod1MapTrees.models[0].model.topologySerial;
  if(control==6)++cod1EntityGeneration[trial->slot];
  if(control==7)g_entities[trial->slot].r.currentAngles[YAW]+=1.f;
  if(control==8)return 0;
  if(control==9)memset(&t->fraction,0xff,4);
 }
 return 1;
}
static int fence_pose(void*ctx,const Ground6Request*q){
 assert(ctx==&expectedKey&&q->now==level.time&&q->slot==(int)trial->slot);
 assert(!memcmp(&q->pose.disabled,trial->before,24));
 assert(cod1MapTrees.poseBusy&&cod1MapTrees.pose->phase==C1BODY_POSE_CAPTURED);
 if(!calls++){
  if(control==1)assert(!BodyPoseFinalize(&expectedKey,&provider));
  if(control==2)assert(!BodyMapClose());
  if(control==3)++expectedKey.record;
 }
 return current_model(ctx);
}
static void pose_test(const C1BodyBind*q){
 unsigned out[6]={0},guard[6];
 C1BodyModel*m=cod1MapTrees.models;
 C1BodyPoseKey k={0};
 k.bank=q->bank;k.entity=q->source.entity;k.slot=q->slot;k.generation=q->generation;
 k.identity=q->identity;k.record=q->record;k.tree=q->tree;k.now=q->now;
 k.model=m->key.lease;k.topology=m->model.topologySerial;
 assert(BodyPoseOwner(&k,C1BODY_POSE_CAPTURED));
 assert(!BodyPoseRead(&k,out));
 provider=(Ground6Provider){&expectedKey,fence_pose,trace_pose};
 C1BodyPose before=*cod1MapTrees.pose;
 int limit=fault==0&&trial->slot==144?9:0;
 for(control=1;control<=limit;control++){
    expectedKey=k;traceCount=calls=0;
    assert(!BodyPoseFinalize(&expectedKey,&provider));
    if(control>=4)assert(traceCount==trial->count);
    if(control==4)--cod1MapTrees.other[1].revision;
    if(control==5)--m->model.topologySerial;
    if(control==6)--cod1EntityGeneration[trial->slot];
    if(control==7)memcpy(g_entities[trial->slot].r.currentAngles+YAW,&trial->yaw,4);
    assert(!cod1MapTrees.poseBusy&&!cod1MapTrees.poseCancelled);
    assert(!memcmp(&before,cod1MapTrees.pose,sizeof(before))&&!BodyPoseRead(&k,out));
 }
 control=traceCount=calls=0;expectedKey=k;
 assert(BodyPoseFinalize(&expectedKey,&provider));
 assert(traceCount==trial->count&&calls==2*traceCount+2);
 assert(BodyPoseRead(&k,out)&&!memcmp(out,trial->final,24));
 assert(!BodyPoseFinalize(&k,&provider)&&!BodyPoseRead(&k,cod1MapTrees.pose->cells));
 assert(!BodyPoseRead(&k,(uint32_t*)&g_entities[k.entity.slot]));
 memset(guard,0xcc,sizeof(guard));memcpy(out,guard,sizeof(out));
 C1BodyPoseKey bad;
#define STALE(field) bad=k;++bad.field;assert(!BodyPoseRead(&bad,out)&&!memcmp(out,guard,sizeof(out)))
 STALE(entity.slot);STALE(entity.generation);STALE(entity.epoch);STALE(slot);STALE(generation);
 STALE(identity);STALE(record);STALE(tree);STALE(model);STALE(topology);STALE(now);
#undef STALE
 assert(BodyPoseRead(&k,out)&&!memcmp(out,trial->final,24));
 if(trial->slot==145)assert(!BodyPoseRead(&previousPose,out));
 previousPose=k;
 printf("pose %d %d %d %d %d %d\n",wide,fault,trial->slot,traceCount,calls,limit);
}
static void check_detached(void){
 unsigned result[6];
 assert(!BodyPoseRead(&previousPose,result)&&!cod1MapTrees.pose->phase);
}
static void check_persist(void){
 unsigned result[6];
 assert(BodyPoseRead(&previousPose,result)&&!memcmp(result,trial->final,24));
}
