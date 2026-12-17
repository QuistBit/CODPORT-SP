/* Private synchronous observation. Never grants Think or modifies a visit. */
typedef struct {
 cod1ActorLease_t lease;
 uint64_t identity;
 int now,frame,armed;
 unsigned seen;
} M33Probe;
static M33Probe m33;
typedef struct {
 int error,activation,sentActivation,init,controller,aiOff,health;
 int32_t due;
 unsigned handler,flags,kind,cell10,route,phase;
 uint32_t parent;
} M33State;
static int M33Current(const M33Probe*q){
 const cod1ActorLease_t*l=&q->lease;
 const C1FaceFrame*f;
 if(!q->armed||q->frame!=level.framenum||q->now!=level.time||!cod1EntityReady||
    level.spawning||level.restarted||cod1EntityEpoch!=l->entity.epoch)return 1;
 if(l->entity.slot>=MAX_GENTITIES||l->kind!=COD1_ACTOR_LEASE_ACTOR||
    l->actorIndex>=COD1_ACTOR_CAPACITY||l->sentientIndex>=COD1_SENTIENT_CAPACITY||
    !G_Cod1EntitySameAllocation(&l->entity))return 2;
 if(cod1Actors[l->actorIndex].serial==l->serial&&cod1Sentients[l->sentientIndex].serial==l->serial&&
    (cod1Actors[l->actorIndex].activation<0||cod1Sentients[l->sentientIndex].activation<0))return 5;
 if(!ActorLeaseValid(l))return 3;
 f=cod1FaceFrames+l->actorIndex;
 if(!q->identity||f->identity!=q->identity||f->frame!=1||f->gameFrame!=q->frame||
    f->tick!=q->now||!f->selected||!f->scripted||!f->done||f->open||f->count||
    f->nextNote||f->poisoned||memcmp(&f->lease,l,sizeof(*l)))return 4;
 return 0;
}
static void M33Arm(const C1MCPrepared*r){
 M33Probe q={0};
 if(!r||!G_Cod1MapFirstHeld(r,&cod1GenericMapOwner,0))return;
 memcpy(&q.lease,&r->lease,sizeof(q.lease));q.identity=r->identity;
 q.frame=level.framenum;q.now=level.time;q.armed=1;
 if(M33Current(&q))return;
 if(m33.armed&&m33.lease.entity.epoch==q.lease.entity.epoch)return;
 memcpy(&m33,&q,sizeof(q));
}
static int M33Special(int k){
 return k==ET_MISSILE||k==ET_FLAMEBARREL||k==ET_FP_PARTS||k==ET_FIRE_COLUMN||
    k==ET_FIRE_COLUMN_SMOKE||k==ET_EXPLO_PART||k==ET_RAMJET||k==ET_ZOMBIESPIT||
    k==ET_ITEM||k==ET_ALARMBOX||k==ET_MOVER||k==ET_PROP;
}
static void M33Read(const M33Probe*q,M33State*x){
 const cod1ActorLease_t*l=&q->lease;
 const unsigned slot=l->entity.slot;
 const cod1ActorRecord_t*a;
 const cod1ActorScriptedController_t*m;
 const gentity_t*e;
 const C1EntityLink*link;
 memset(x,0,sizeof(*x));x->error=M33Current(q);if(x->error)return;
 a=cod1Actors+l->actorIndex;m=&a->scriptedController;
 e=g_entities+slot;link=cod1EntityLinks+slot;
 x->activation=a->activation;x->sentActivation=cod1Sentients[l->sentientIndex].activation;
 x->init=a->initialized;x->controller=m->initialized;x->aiOff=e->aiInactive;x->health=e->health;
 memcpy(&x->due,&a->nativeData.entity.cell01a4,4);
 x->handler=a->nativeData.entity.cell01a8;x->flags=a->nativeData.entity.nativeEntityFlags;
 x->kind=a->nativeData.entity.nativeKind;x->cell10=a->nativeData.entity.cell0010;
 x->parent=link->parent.epoch?link->parent.slot:UINT32_MAX;
 if(link->parent.epoch){
  x->route|=1;
  if(!ActorRefEqual(&link->owner,&l->entity)||link->parent.slot==slot||
     !G_Cod1EntitySameAllocation(&link->parent))x->route|=2;
 }
 if(e->tagParent)x->route|=4;
 if(e->eventTime)x->route|=8;
 if(e->freeAfterEvent||e->unlinkAfterEvent)x->route|=16;
 if(!e->r.linked&&e->neverFree)x->route|=32;
 if(e->client||slot<MAX_CLIENTS)x->route|=64;
 if(e->physicsObject||M33Special(e->s.eType))x->route|=128;
 if(recordVisiting||scriptModelThreads[slot].playback.recordLive)x->route|=256;
 if(scriptMotion[slot][0].owner.epoch||scriptMotion[slot][1].owner.epoch)x->route|=512;
 if(level.scriptEntity||e->scriptEvents)x->route|=1024;
 if(e->think||e->nextthink)x->route|=2048;
 if(!a->alive||!a->dataInitialized||!a->nativeDataInitialized||!a->placedInitAttempted||
    !a->placedTargetApplied||!a->positionPostinit||a->initialized)x->phase|=1;
 if(!m->initialized||m->actorSerial!=l->serial||m->invalid||!m->entered||!m->initTask||
    m->resumed4||m->currentSource||m->selectionSerial||m->lastSelectionFrame)x->phase|=2;
 if(a->critical.command_count||a->critical.top||a->critical.stack[0]!=4||
    a->turretMount.currentTop||a->turretMount.currentStack[0]!=4)x->phase|=4;
 if(x->aiOff||x->health<=0||!e->inuse||e->s.number!=(int)slot)x->phase|=8;
 if(x->due<=0||x->due>q->now||x->handler!=2||x->kind!=11)x->phase|=16;
 if(x->flags&0x10000u)x->phase|=32;
}
static void M33Visit(int cursor,int slot,void(*visit)(int,gentity_t*)){
 M33Probe q;
 M33State before,after;
 EntityVisit mark,end;
 unsigned subject=m33.lease.entity.slot,role,duplicate,valid;
 uint32_t generation;
 if(!m33.armed||m33.lease.entity.epoch!=cod1EntityEpoch||m33.frame!=level.framenum||m33.now!=level.time||
    (subject!=(unsigned)slot&&subject!=(unsigned)cursor)){
  EntityVisitOne(slot,visit);return;
 }
 role=cursor==slot?1:subject==(unsigned)slot?2:4;
 if(m33.seen&role){EntityVisitOne(slot,visit);return;}
 m33.seen|=role;memcpy(&q,&m33,sizeof(q));
 mark=entityVisits[slot];generation=cod1EntityGeneration[slot];
 duplicate=g_entities[slot].inuse&&generation&&mark.frame==q.frame&&
   mark.generation==generation&&!mark.vacant;
 M33Read(&q,&before);
 EntityVisitOne(slot,visit);
 M33Read(&q,&after);
 end=entityVisits[slot];
 valid=!before.error&&!after.error&&q.lease.entity.epoch==cod1EntityEpoch&&
   generation&&generation==cod1EntityGeneration[slot]&&end.frame==q.frame&&
   end.generation==generation&&!end.vacant&&g_entities[slot].inuse;
 G_Printf("[M33 visit] t=%d frame=%d epoch=%llu slot=%u birth=%u serial=%llu outer=%d visit=%d role=%u generation=%u prior=%d,%u,%d duplicate=%u pre=%d post=%d stable=%u aiKnown=0 grant=0\n",
   q.now,q.frame,(unsigned long long)q.lease.entity.epoch,subject,q.lease.entity.generation,
   (unsigned long long)q.lease.serial,cursor,slot,role,generation,mark.frame,mark.generation,
   mark.vacant,duplicate,before.error,after.error,valid);
 if(!before.error)G_Printf("[M33 entry] slot=%u role=%u active=%d,%d init=%d,%d aiOff=%d health=%d parent=%u kind=%u flags=%x cell10=%x due=%d handler=%u route=%x phase=%x same=%u\n",
   subject,role,before.activation,before.sentActivation,before.init,before.controller,
   before.aiOff,before.health,before.parent,before.kind,before.flags,before.cell10,
   before.due,before.handler,before.route,before.phase,valid&&!memcmp(&before,&after,sizeof(before))?1u:0u);
}
