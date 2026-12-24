/* GAME 219C0, 21B20, 21C50. Automatic selection does not consume the
 * explicit target request, and the scan cursor belongs to the gun. */
extern int G_Cod1VehicleDriverCovered(const GscEntityRef*);

/* Returns -1 on lost inputs, zero on a valid negative decision. Native
 * sight always ends at the eye, even when the feet won the pitch test. */
static int TurretTurnEligible(C1TMapTurn*t,const c1ttState_t*s,const GscEntityRef*e,float*dist){
 const C1TRecord*r=&t->gun;
 C1TTargetRead read;
 float aim[2],point[3],d;
 cod1SpatialTraceQuery_t q={0},sent;
 int blocked=INT_MIN,body=!!cod1SentientByEntity[e->slot],driver=0;
 read.turn=t;
 if(body){
  if(!SentientLeaseForEntity(e,&read.lease))return -1;
  driver=read.lease.kind==COD1_ACTOR_LEASE_PLAYER;
  if(driver){
   int covered=G_Cod1VehicleDriverCovered(e);
   if(covered)return covered>0?0:-1;
  }
 }
 memcpy(read.origin,g_entities[e->slot].r.currentOrigin,12);
 /* Unlike 224DC, +54 is compared AFTER the 32-bit store. */
 d=(float)TurretTurnDistance(read.origin,t->body.r.currentOrigin);
 if(d<0||!(r->placed.rangeSquared>=0&&r->placed.rangeSquared<=FLT_MAX))return -1;
 if(d>=r->placed.rangeSquared)return 0;
 q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
 q.contentsMask=UINT32_C(0x801003);
 q.passEntity[0]=(int)r->owner.slot;q.passEntity[1]=(int)e->slot;
 memcpy(q.start,r->flash.position,12);
 if(body){
  int hit;
  if(!TurretTurnTargetCurrent(&read)||
     !TurretTargetEye(&read.lease,t->now,TurretTurnTargetCurrent,&read,q.end)||
     !TurretTurnTargetCurrent(&read)||!TurretTargetEyeCurrent(&read.lease,t->now,q.end))return -1;
  hit=C1TT_SentientAim(&r->config,s->trackingState,q.start,read.origin,q.end,
                       t->body.r.currentAngles,point,aim);
  if(hit<=0)return hit;
 }else{
  memcpy(q.end,read.origin,12);
  if(!C1TT_Aim(&r->config,q.start,q.end,t->body.r.currentAngles,aim))return 0;
 }
 sent=q;
 if(trap_Cod1SpatialPointSight(&sent,0,&blocked)!=COD1_SPATIAL_OK||blocked< -1||
    memcmp(&q,&sent,sizeof(q))||!TurretTurnCurrent(t)||!G_Cod1EntitySameAllocation(e)||
    memcmp(read.origin,g_entities[e->slot].r.currentOrigin,12)||
    body!=!!cod1SentientByEntity[e->slot]||
    (body&&(!TurretTurnTargetCurrent(&read)||!TurretTargetEyeCurrent(&read.lease,t->now,q.end)))||
    (driver&&G_Cod1VehicleDriverCovered(e)))return -1;
 if(blocked)return 0;
 if(dist)*dist=d;
 return 1;
}
static int TurretTurnActive(const C1TMapTurn*t,const c1ttState_t*s,GscEntityRef*e,int requireTracking){
 uint64_t id=s->targetIdentity;
 if(requireTracking?!(s->flags&0x40u):!s->hasTarget)return 0;
 if(!s->hasTarget||!(uint32_t)id)return -1;
 e->epoch=t->epoch;e->slot=(uint32_t)id-1;e->generation=(uint32_t)(id>>32);
 if(!e->generation||e->slot>=ENTITYNUM_WORLD)return -1;
 return G_Cod1EntitySameAllocation(e);
}
static int TurretTurnPick(C1TMapTurn*t,const c1ttState_t*s,GscEntityRef*out){
 static const unsigned opponentTeam[5]={0,2,1,0,0};
 c1per14ScanCell_t cells[C1PER14_SLOTS];
 cod1ActorLease_t keep,next;
 GscEntityRef active;
 int found=TurretTurnActive(t,s,&active,1),i,ok;
 float d;
 if(found<0||t->scan< -1||t->scan>=C1PER14_SLOTS||(unsigned)t->gun.team>=5)return 0;
 if(found&&cod1SentientByEntity[active.slot]){
  if(!SentientLeaseForEntity(&active,&keep)||s->targetChangedMs>t->now)return 0;
  if(t->now-s->targetChangedMs<=4000){*out=active;return 1;}
  if(!cod1Sentients[keep.sentientIndex].ignoreMe30){
   ok=TurretTurnEligible(t,s,&active,NULL);
   if(ok<0)return 0;
   if(ok)*out=active;
  }
 }
 if(!ActorPerceptionPoolRead(cells))return 0;
 /* One First/Next per turn, even for an ignored or obstructed member.
  * A released cell still defines the numeric start of Next. */
 i=C1PER14_Scan(cells,(unsigned)(t->scan+1),UINT32_C(1)<<opponentTeam[t->gun.team]);
 if(i==C1PER14_NONE){t->scan=-1;return 1;}
 if(i<0||!ActorPerceptionMemberLease(cod1Sentients+i,&next))return 0;
 t->scan=i;
 if(cod1Sentients[i].ignoreMe30)return 1;
 ok=TurretTurnEligible(t,s,&next.entity,&d);
 if(ok<0||(out->epoch&&!ActorLeaseValid(&keep)))return 0;
 if(ok){
  if(out->epoch){
   double prior=TurretTurnDistance(g_entities[active.slot].r.currentOrigin,t->body.r.currentOrigin);
   if(prior<0)return 0;
   if(prior<=d)return 1;
  }
  *out=next.entity;
 }
 return 1;
}
static int TurretTurnAutomatic(C1TMapTurn*t,c1ttState_t*s){
 const C1TRecord*r=&t->gun;
 const GscEntityRef*request=&r->target;
 GscEntityRef pick={0};
 int ok;
 if(!TurretTurnPick(t,s,&pick))return 0;
 if(pick.epoch){
  ok=TurretTurnSentient(t,s,&pick,1,r->placed.convergenceMs);
  if(ok)return ok>0;
 }
 if(request->epoch&&!ActorRefEqual(&pick,request)){
  if(request->epoch!=t->epoch||!request->generation||request->slot>=ENTITYNUM_WORLD)return 0;
  if(G_Cod1EntitySameAllocation(request)){
   ok=TurretTurnEligible(t,s,request,NULL);
   if(ok<0)return 0;
   if(ok){
    if(cod1SentientByEntity[request->slot]){
     ok=TurretTurnSentient(t,s,request,1,r->placed.convergenceMs);
     if(ok)return ok>0;
    }else{
     if(!TurretTurnPoint(t,s,request,g_entities[request->slot].r.currentOrigin,1))return 0;
     if(s->flags&0x40u)return 1;
    }
   }
  }
 }
 TurretTurnClear(s);
 return TurretTurnSteer(r,s,0,0,1);
}
