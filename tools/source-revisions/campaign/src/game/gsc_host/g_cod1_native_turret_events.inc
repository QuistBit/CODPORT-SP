/* Only an existing selected SHOOT may bind its physical contacts.
 * No Session entry, public scheduler entry or generic busy exemption. */
typedef struct {
 GscSession*session;uint64_t id,epoch;int now,failed,phase,checking;
 GscNativeTurretEvents services,expected;GscEntityRef victim,attacker;
 const GscTurretRequest*request;GscTurretRequest original;
 uint64_t factorySerial;
 int frame,previous;int(*placed)(const GscEntityRef*,int,int);
 const GscCombatEventTicket*ticket;
} GameNativeTurretScope;
static GameNativeTurretScope*gameNativeTurret;
static int GscNativeTurretScopeCurrent(GameNativeTurretScope*l){
 return l&&gameNativeTurret==l&&!l->failed&&l->session==gscTestSession&&l->id==gscTestId&&
  l->epoch==G_Cod1EntityMapEpoch()&&l->now==level.time&&gscTestBusy&&gscTestEntityMode==43&&
  !gscTestStopRequested&&!gscTestCompleted&&!level.spawning&&!level.restarted&&
  (!l->placed||l->placed(&l->original.entity,l->frame,l->previous)==1)&&
  !memcmp(&l->services,&l->expected,sizeof(l->services))&&l->request&&
  !memcmp(l->request,&l->original,sizeof(l->original));
}
static void GscNativeTurretFailed(GameNativeTurretScope*l){
 if(!l)return;l->failed=1;
 if(l->session==gscTestSession&&l->id==gscTestId&&l->epoch==G_Cod1EntityMapEpoch())gscTestStopRequested=1;
}
int G_Cod1NativeTurretBrush(const GscEntityRef*source,const GscEntityRef*target,int action,int amount){
 GameNativeTurretScope*l=gameNativeTurret;
 int ok;
 if(!GscNativeTurretScopeCurrent(l)||!l->placed||l->phase||l->ticket||l->checking||
    !l->services.brush||!source||!target||!G_Cod1EntitySameAllocation(source)||
    !G_Cod1EntitySameAllocation(target))goto fail;
 l->checking=1;
 ok=l->services.brush(l->services.context,l->services.token,source,target,action,amount);
 l->checking=0;
 if(ok==1&&GscNativeTurretScopeCurrent(l)&&G_Cod1EntitySameAllocation(source)&&
    G_Cod1EntitySameAllocation(target))return 1;
fail:GscNativeTurretFailed(l);return 0;
}
int G_Cod1NativeTurretRay(const GscEntityRef*source,const GscTurretRayHit*hits,unsigned count){
 GameNativeTurretScope*l=gameNativeTurret;
 int ok;
 if(!GscNativeTurretScopeCurrent(l)||!l->placed||l->phase||l->ticket||l->checking||
    !l->services.ray||!source||!G_Cod1EntitySameAllocation(source)||
    !hits||!count||count>GSC_TURRET_RAY_LIMIT)goto fail;
 for(unsigned i=0;i<count;++i)
  if(!G_Cod1EntitySameAllocation(&hits[i].victim)||
     (hits[i].release.epoch&&!G_Cod1EntitySameAllocation(&hits[i].release)))goto fail;
 l->checking=1;
 ok=l->services.ray(l->services.context,l->services.token,source,hits,count);
 l->checking=0;
 if(ok==1&&GscNativeTurretScopeCurrent(l))return 1;
fail:GscNativeTurretFailed(l);return 0;
}
int G_Cod1NativeTurretHitBegin(const GscEntityRef*v,const GscEntityRef*a){
 GameNativeTurretScope*l=gameNativeTurret;int ok;if(!l)return 0;
 if(!GscNativeTurretScopeCurrent(l)||l->phase||l->checking||!v||!a||
    !G_Cod1EntitySameAllocation(v)||!G_Cod1EntitySameAllocation(a))goto fail;
 l->victim=*v;l->attacker=*a;l->phase=1;l->checking=1;
 ok=l->services.begin(l->services.context,l->services.token,&l->victim,&l->attacker);l->checking=0;
 if(ok!=1||!GscNativeTurretScopeCurrent(l))goto fail;l->phase=2;return 1;
fail:GscNativeTurretFailed(l);return -1;
}
int G_Cod1NativeTurretHitArm(void){
 GameNativeTurretScope*l=gameNativeTurret;
 /* Pure: final R234 preflight has already rechecked all foreign callbacks. */
 if(!GscNativeTurretScopeCurrent(l)||l->checking||l->phase!=2||
    !G_Cod1EntitySameAllocation(&l->victim)||!G_Cod1EntitySameAllocation(&l->attacker)){
  GscNativeTurretFailed(l);return 0;
 }l->phase=3;return 1;
}
/* A typed Actor strike never goes through donor G_Damage. It has
 * already committed the same physical receiver reserved by Begin.
 * Use that one active SHOOT for damage, death and the optional release. */
int G_Cod1NativeTurretHitActor(const GscEntityRef*v,const GscEntityRef*a,
 int take,int killed,const GscEntityRef*gun){
 GameNativeTurretScope*l=gameNativeTurret;
 GscEntityRef release={0};
 int ok;
 if(!GscNativeTurretScopeCurrent(l)||!l->placed||l->checking||l->phase!=3||l->ticket||
    !v||!a||memcmp(v,&l->victim,sizeof(*v))||memcmp(a,&l->attacker,sizeof(*a))||
    !G_Cod1EntitySameAllocation(v)||!G_Cod1EntitySameAllocation(a)||take<=0||(unsigned)killed>1)
  goto fail;
 if(gun){
  release=*gun;
  if(!l->services.release||!release.slot||release.slot==l->original.entity.slot||
     release.slot==v->slot||release.slot==a->slot||!G_Cod1EntitySameAllocation(&release))goto fail;
 }
 l->phase=5;l->checking=1;
 ok=l->services.emit(l->services.context,l->services.token,GSC_NATIVE_TURRET_DAMAGE,take);
 if(ok==1&&killed&&GscNativeTurretScopeCurrent(l))
  ok=l->services.emit(l->services.context,l->services.token,GSC_NATIVE_TURRET_DEATH,0);
 if(ok==1&&gun&&GscNativeTurretScopeCurrent(l)&&G_Cod1EntitySameAllocation(&release))
  ok=l->services.release(l->services.context,l->services.token,&release);
 else if(gun)ok=0;
 l->checking=0;
 if(ok==1&&GscNativeTurretScopeCurrent(l))return 1;
fail:GscNativeTurretFailed(l);return 0;
}
int G_Cod1NativeTurretHitEnd(void){
 GameNativeTurretScope*l=gameNativeTurret;int ok;
 if(!l)return 0;
 if(!GscNativeTurretScopeCurrent(l)||l->checking||l->phase<2)goto fail;
 l->phase=0;l->ticket=NULL;l->checking=1;
 ok=l->services.end(l->services.context,l->services.token);l->checking=0;
 if(ok!=1||!GscNativeTurretScopeCurrent(l))goto fail;return 1;
fail:GscNativeTurretFailed(l);return 0;
}
static void GscNativeTurretCapture(struct gentity_s*v,struct gentity_s*a,GscCombatEventTicket*ticket){
 GameNativeTurretScope*l=gameNativeTurret;
 /* First instructions of G_Damage, before callbacks. The address, not just
  * equal entity IDs, disambiguates nested combat operations. */
 if(!GscNativeTurretScopeCurrent(l)||l->phase!=3||l->checking||l->ticket||
    v!=&g_entities[l->victim.slot]||a!=&g_entities[l->attacker.slot]||
    !G_Cod1EntitySameAllocation(&l->victim)||!G_Cod1EntitySameAllocation(&l->attacker))return;
 l->ticket=ticket;l->phase=4;
}
static int GscNativeTurretCombat(const GscCombatEventTicket*ticket,const GscCombatEventTicket*s,int take,int damage){
 GameNativeTurretScope*l=gameNativeTurret;int ok;
 if(!l||l->ticket!=ticket)return 0;
 if(!GscNativeTurretScopeCurrent(l)||l->phase!=4||l->checking||!s->tracked||
    memcmp(&s->owner,&l->victim,sizeof(l->victim))||s->attacker.kind!=GSC_EVENT_ENTITY||
    memcmp(&s->attacker.entity,&l->attacker,sizeof(l->attacker))||
    s->ownerAddress!=&g_entities[l->victim.slot]||s->attackerAddress!=&g_entities[l->attacker.slot])goto fail;
 l->checking=1;ok=l->services.emit(l->services.context,l->services.token,
   damage?GSC_NATIVE_TURRET_DAMAGE:GSC_NATIVE_TURRET_DEATH,take);l->checking=0;
 if(ok!=1||!GscNativeTurretScopeCurrent(l))goto fail;return 1;
fail:GscNativeTurretFailed(l);return -1;
}
