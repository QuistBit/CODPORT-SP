extern int M22Life(const GscEntityRef*,uint64_t,cod1PlayerLifetime_t*);
extern int M22SessionHeld(const C1MCPrepared*,const cod1ActorBankOwner_t*);
typedef struct {
 const C1MCPrepared*borrowed;
 C1MCPrepared row;
 C1ActorSight mirror;
 C1MCResources resources;
 cod1ActorRecord_t actors[COD1_ACTOR_CAPACITY];
 cod1SentientRecord_t sentients[COD1_SENTIENT_CAPACITY];
 gentity_t entities[COD1_SENTIENT_CAPACITY];
 cod1PlayerLifetime_t life;
 vmCvar_t vars[5];
 uint64_t revision;
 C1ActorEyeCache eye;
 const char*failure;
 int cancelled,phase,detail,player,eyeSource;
} M22Scope;
static M22Scope*m22;
static int M22Fail(const char*reason){
 if(m22&&!m22->failure)m22->failure=reason;
 return 0;
}
static int M22Fence(void){
 M22Scope*p=m22;
 const C1ActorSight*o;
 const cod1ActorLease_t*l;
 const cod1ActorRecord_t*a;
 const C1FaceFrame*f;
 const C1GARecord*r;
 const cod1ActorScriptedController_t*m;
 unsigned i,j;
 C1MCResources q;
 c1per14ScanCell_t cells[C1PER14_SLOTS];
 if(!p||p->failure||p->cancelled)return M22Fail("reentry");
 o=&p->mirror;l=&p->row.lease;i=l->actorIndex;
 if(!M22SessionHeld(p->borrowed,&o->bank)||memcmp(&p->row,p->borrowed,sizeof(p->row)))
  return M22Fail("session-row");
 if(!ActorLeaseValid(l)||i>=COD1_ACTOR_CAPACITY||o->now!=level.time||o->frame!=level.framenum||
    l->entity.epoch!=cod1EntityEpoch||!cod1EntityReady)return M22Fail("clock-lease");
 q=G_Cod1ActorMapClockResources();
 if(memcmp(&q,&p->resources,sizeof(q))||!q.bankGeneration||
    !G_Cod1ActorPlacedMapDataCurrent(&o->bank,C1GA_COUNT-1)||
    !C1AGO14_Matches(&cod1GenericSourceOrder,C1GA_COUNT,o->bank.epoch,o->bank.program))
  return M22Fail("resources");
 if(cod1Sight||cod1FaceFrameOperation||cod1FaceTagBusy||cod1FaceTagOperation||cod1FaceTagExhausted||
    cod1ControllerOperation.busy||cod1ActorLookOperation.busy||cod1MapReview||cod1DisplacedReview||
    cod1NativeAnimEnabled||cod1NativeDObjEnabled||cod1MapTrees.poseBusy||cod1MapTrees.closing||
    cod1MapTrees.moving||cod1MapTrees.deferred[i].used||!G_Cod1ActorReserveSettled()||
    cod1ActorCriticalBusy||cod1NormalOperation.busy||cod1NormalUpdate.busy||!ActorMapOutsideClock())
  return M22Fail("owner-busy");
 if(memcmp(p->actors,cod1Actors,sizeof(p->actors))||memcmp(p->sentients,cod1Sentients,sizeof(p->sentients))||
    !ActorPerceptionPoolRead(cells))return M22Fail("pool");
 for(j=0;j<COD1_SENTIENT_CAPACITY;j++)if(cells[j].activation>=0){
  const cod1SentientRecord_t*t=cod1Sentients+j;
  if(memcmp(p->entities+j,g_entities+t->owner.slot,sizeof(gentity_t)))return M22Fail("entity");
 }
 if(p->player>=0){
  cod1PlayerLifetime_t life;
  const cod1SentientRecord_t*t=cod1Sentients+p->player;
  if(!level.clients||level.maxclients<1||g_entities[0].client!=level.clients||
     level.clients->pers.connected!=CON_CONNECTED||!M22Life(&t->owner,t->serial,&life)||
     memcmp(&life,&p->life,sizeof(life))||
     memcmp(&o->ps,&level.clients->ps,sizeof(o->ps)))return M22Fail("player");
 }
 a=cod1Actors+i;r=cod1GenericActors+i;f=cod1FaceFrames+i;m=&a->scriptedController;
 if(!a->alive||!a->nativeDataInitialized||!a->placedTargetApplied||!m->initialized||!m->entered||
    m->invalid||!m->initTask||m->actorSerial!=l->serial||m->selectionSerial||
    a->critical.top||a->critical.stack[0]!=4||a->critical.command_count)return M22Fail("state");
 if(!ActorScriptedClockSelected(i)||!f->selected||!f->scripted||!f->done||f->open||f->count||
    f->nextNote||f->poisoned||f->tick!=o->now||f->gameFrame!=o->frame||f->frame!=1||
    f->identity!=p->row.identity||memcmp(&f->lease,l,sizeof(*l))||memcmp(f,&o->clock,sizeof(*f)))
  return M22Fail("face-clock");
 if(!ActorGenericReadOwnerCurrent(r,&o->graph,p->row.identity)||!r->used||r->detachedMG||
    r->tick!=o->now||r->runtime!=m->runtime||r->catalog!=m->catalog||!r->revision||
    r->revision!=cod1MapTrees.projection[i].record||memcmp(&r->lease,l,sizeof(*l))||
    !ActorReserveProjection(r)||cod1ActorXAnim[i].identity!=p->row.identity||
    ActorMapTreeForLease(l)!=&cod1ActorXAnim[i].tree||
    !o->tree.revision||o->tree.revision!=cod1MapTrees.projection[i].tree||
    memcmp(&o->tree,&cod1ActorXAnim[i].tree,sizeof(o->tree))||
    !ActorPoseReadAllowed(r,o->now,NULL)||!ActorSightProjection(o))return M22Fail("tree");
 if(a->turretMount.mounted||!a->dobj.present||a->dobj.busy||a->dobj.summary.skippedCount||
    a->dobj.summary.modelCount!=a->modelComposition.descriptorCount||
    a->modelBusy||a->modelMethodBusy||a->spatial.busy||!ActorMapLookModel(l,a)||
    memcmp(&p->eye,cod1ActorEyes+i,sizeof(p->eye)))return M22Fail("model-eye");
 if(CW_RegistryRevision()!=p->revision||
    memcmp(p->vars,&g_cod1AIDebugThreat,sizeof(vmCvar_t))||
    memcmp(p->vars+1,&g_cod1PlayerNearAccuracy,sizeof(vmCvar_t))||
    memcmp(p->vars+2,&g_cod1PlayerFarAccuracy,sizeof(vmCvar_t))||
    memcmp(p->vars+3,&g_cod1PlayerNearRange,sizeof(vmCvar_t))||
    memcmp(p->vars+4,&g_cod1PlayerFarRange,sizeof(vmCvar_t)))return M22Fail("ranking-input");
 return 1;
}
