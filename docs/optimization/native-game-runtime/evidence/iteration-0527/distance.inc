/* 200745F0. One final, synchronous read after the last callback.
 * Historical data belongs to the observer's physical row. The positions
 * and exclusion flags belong to the current owners, not that history. */
static int ActorFloatReceiver(const GscEntityRef*ref,int enemy,cod1ActorLease_t*out){
 if(ActorFloatLease(ref,out))return 1;
 return enemy && SentientLeaseForEntity(ref,out) && out->kind==COD1_ACTOR_LEASE_PLAYER &&
        G_Cod1PlayerLifetimeOwnsSentient(ref,out->serial);
}
static int ActorFloatNearer(const float from[3],const float to[3],float*best){
 double y,z,sum;
 float x;
 if(!isfinite(from[0])||!isfinite(from[1])||!isfinite(from[2])||
    !isfinite(to[0])||!isfinite(to[1])||!isfinite(to[2]))return 0;
 /* 746E7 stores X as float. Y and Z are still on the x87 stack. */
 x=(float)((double)to[0]-from[0]);
 y=(double)to[1]-from[1];
 z=(double)to[2]-from[2];
 sum=(z*z+y*y)+(double)x*x;
 if(sum<*best)*best=(float)sum;
 return 1;
}
static int ActorFloatDistance(const R243ActorFloatGameFrame*f,R243ActorFloatReply*out){
 const cod1ActorRecord_t*a=&f->actor;
 unsigned own=f->sentients[f->lease.sentientIndex].defaults.team;
 unsigned i;
 float best=100000000.0f;
 if(own==3){
  out->bits=0;out->kind=COD1_FLOAT_UNDEFINED;
  return 1;
 }
 if(own!=1&&own!=2)return 0;
 for(i=0;i<COD1_SENTIENT_CAPACITY;i++){
  const cod1SentientRecord_t*s=f->sentients+i;
  const Cod1ObservationTarget*binding;
  const gentity_t*e;
  int32_t when;
  if(s->activation<0||s->defaults.team!=3u-own)continue;
  /* The original first reads +108 when First returns a member. No
   * observer matrix can be inferred for a player in that domain. */
  if(f->lease.kind!=COD1_ACTOR_LEASE_ACTOR)return 0;
  binding=a->observationTargets+i;
  if(binding->serial){
   if(binding->serial!=s->serial||!ActorRefEqual(&binding->owner,&s->owner))return 0;
  }else if(binding->owner.epoch||binding->owner.generation||binding->owner.slot)return 0;
  /* 4D9D0 clears word zero on retirement, not the timestamp. A cleared
   * binding never dereferences the old target. This read uses physical i. */
  memcpy(&when,a->observations.row[i].word+0x18/4,sizeof(when));
  if(when<=0)continue;
  e=g_entities+s->owner.slot;
  if(s->kind==COD1_ACTOR_LEASE_PLAYER){
   /* Same notarget bit as 175B0. The host command toggles FL_NOTARGET,
    * whose numeric mask in the port is distinct from GAME bit 2. */
   if(e->flags&FL_NOTARGET)continue;
  }else{
   const cod1ActorRecord_t*target=cod1Actors+s->actorIndex;
   if(!target->nativeDataInitialized)return 0;
   if(target->nativeData.entity.nativeEntityFlags&UINT32_C(2))continue;
  }
  if(s->ignoreMe30)continue;
  if(!ActorFloatNearer(f->body.r.currentOrigin,e->r.currentOrigin,&best))return 0;
 }
 memcpy(&out->bits,&best,sizeof(best));out->kind=COD1_FLOAT_VALUE;
 return 1;
}
