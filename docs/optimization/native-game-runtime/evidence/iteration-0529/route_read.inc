/* This token cannot pin or publish the graph. The address, active call,
 * Actor allocation and route stamp must all refer to this query. The full
 * record and entity comparison follows the final resource/Session callback. */
int G_Cod1ActorFloatPathCurrent(const R243ActorFloatRequest*q,uint64_t receipt,int close){
 R243ActorFloatGameFrame*f=r243ActorFloatGameActive;
 const cod1ActorRecord_t*a;
 if(!q||!f||q!=f->source||f->nonce!=r243ActorFloatGameNonce||
    f->lease.kind!=COD1_ACTOR_LEASE_ACTOR||
    (q->method!=R243_ACTOR_FLOAT_PATH&&q->method!=COD1_ACTOR_MOTION_ANGLE)||
    !receipt||f->actor.pathGraphReceipt!=receipt||f->actor.pathPlanning||
    f->epoch!=cod1EntityEpoch||f->hostNow!=level.time||!ActorLeaseValid(&f->lease))return 0;
 a=cod1Actors+f->lease.actorIndex;
 if(a->pathPlanning||a->pathGraphReceipt!=receipt||
    C1PFShort((const unsigned char*)a->defaults.pathWords,0x380)<=0)return 0;
 return !close||ActorFloatReadCurrent(f);
}
static int ActorFloatRoute(R243ActorFloatGameFrame*f,float*out){
 const cod1ActorRecord_t*a=&f->actor;
 const cod1ActorMotion_t*m=&a->motion;
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 int count=C1PFShort(p,0x380);
 float aim[2],v[3];
 if(!a->dataInitialized||a->pathPlanning||m->busy)return 0;
 if(count>0){
  if(m->active||!a->pathGraphReceipt||!C1PFData(p,f->body.r.currentOrigin)||
     !G_Cod1NodeGraphPathRead(f->source,a->pathGraphReceipt))return 0;
 }else if(!ActorFloatReadCurrent(f))return 0;
 if(!r243_actor_float_game_scope(f))return 0;
 if(f->seal.method==R243_ACTOR_FLOAT_PATH){
  if(m->active)return 0;
  return ActorFloatRouteLength(p,out);
 }
 if(f->seal.method!=COD1_ACTOR_MOTION_ANGLE)return 0;
 /* Retain the live local mover until its graph successor is qualified.
  * Never fall through from an unqualified local owner to a second clock. */
 if(m->active)return ActorCourseMotionAngle(f,out);
 if(m->model||m->moving||m->assignment||m->route.headingValid)return 0;
 memcpy(aim,p+0x398,sizeof(aim));
 memcpy(v,a->defaults.lifeWords+(0x278-0x26c)/4,sizeof(v));
 if(memcmp(&a->nativeData.entity.angles[YAW],&f->body.r.currentAngles[YAW],sizeof(float)))return 0;
 return ActorFloatRouteAngle(count,aim,v,f->body.r.currentAngles[YAW],out);
}
