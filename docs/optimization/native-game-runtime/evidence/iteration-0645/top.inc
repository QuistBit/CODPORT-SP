/* This slot is solely an observation filter from the previous run. */
void E0647History(const C1MCPrepared*rows,unsigned count,uint64_t frame){
 const unsigned slot=178;
 if(frame>475||count>COD1_ACTOR_CAPACITY||slot>=MAX_GENTITIES)return;
 unsigned j,i=cod1ActorByEntity[slot];
 if(!i||i>COD1_ACTOR_CAPACITY){
  G_Printf("[E0647 HISTORY] t=%d frame=%llu slot=%u missing=1\n",level.time,(unsigned long long)frame,slot);
  return;
 }
 --i;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const C1FaceFrame*f=cod1FaceFrames+i;
 int sampled=-1,matched=0;
 for(j=0;j<count;++j)if(rows[j].lease.entity.slot==slot){
   sampled=(int)j;
   if(rows[j].lease.actorIndex==i&&rows[j].lease.serial==a->serial&&
     ActorRefEqual(&rows[j].lease.entity,&a->owner)&&rows[j].identity==f->identity)++matched;
 }
 G_Printf("[E0647 HISTORY] t=%d frame=%llu slot=%u missing=0 epoch=%llu birth=%u serial=%llu actor=%u alive=%d init=%d entered=%d invalid=%d selection=%llu selected=%llu clock=%llu done=%d row=%d match=%d queued=%d source=%d resumed=%d depth=%d top=%d current=%d commands=%u record=%d goal=%llu path=%u\n",
   level.time,(unsigned long long)frame,slot,(unsigned long long)a->owner.epoch,(unsigned)a->owner.generation,
   (unsigned long long)a->serial,i,(int)a->alive,(int)m->initialized,(int)m->entered,(int)m->invalid,
   (unsigned long long)m->selectionSerial,(unsigned long long)m->lastSelectionFrame,
   (unsigned long long)f->frame,(int)f->done,sampled,matched,
   (int)(a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED),(int)m->currentSource,(int)m->resumed4,
   (int)a->turretMount.currentTop,(int)a->turretMount.currentStack[a->turretMount.currentTop==1?1:0],
   (int)a->critical.stack[a->critical.top==1?1:0],(unsigned)a->critical.command_count,(int)(cod1NormalRecords[i]!=NULL),
   (unsigned long long)a->goal.assignment,(unsigned)a->defaults.pathWords[(0x6f4-0x374)/4]);
}
/* Diagnostic only. Stage the same graph request on a copy and discard it.
 * The current frame, actor and sentient stay pinned across the world calls.
 * No assumption about 51F90 admission, timer or the next MAIN. */
typedef struct {
 const C1MCPrepared*row;
 cod1ActorRecord_t actor;
 cod1SentientRecord_t sentient;
 int (*current)(void*);
 void*ctx;
 unsigned checks,refused,sights,traces;
} E0647Proof;
static int E0647OwnerCurrent(E0647Proof*e){
 const cod1ActorLease_t*l=&e->row->lease;
 if(!e->current(e->ctx)||!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||
    !G_Cod1ActorReserveSettled()||cod1NormalRecords[l->actorIndex]||
    cod1FaceFrames[l->actorIndex].identity!=e->row->identity)return 0;
 return !memcmp(cod1Actors+l->actorIndex,&e->actor,sizeof(e->actor))&&
        !memcmp(cod1Sentients+l->sentientIndex,&e->sentient,sizeof(e->sentient));
}
static int E0647Planning(void*opaque){
 E0647Proof*e=opaque;
 int ok=E0647OwnerCurrent(e);
 ++e->checks;if(!ok)++e->refused;
 return ok;
}
static int E0647Sight(void*opaque,const float*a,const float*mins,const float*maxs,const float*b,
 unsigned pass,unsigned pass2,unsigned mask,int*blocked){
 Cod1ActorRoute*c=opaque;E0647Proof*e=c->context;
 int ok=ActorRouteSight(opaque,a,mins,maxs,b,pass,pass2,mask,blocked);
 ++e->sights;
 if(e->sights<=128)
  G_Printf("[E0647 SIGHT] n=%u ok=%d blocked=%d from=%.9g,%.9g,%.9g to=%.9g,%.9g,%.9g\n",
   e->sights,ok,ok?*blocked:-1,a[0],a[1],a[2],b[0],b[1],b[2]);
 return ok;
}
static int E0647Trace(void*opaque,int capsule,const float*a,const float*b,
 const float*mins,const float*maxs,int pass,uint32_t mask,c1mmp14Trace_t*out){
 Cod1ActorRoute*c=opaque;E0647Proof*e=c->context;
 int ok=ActorRouteTrace(opaque,capsule,a,b,mins,maxs,pass,mask,out);
 ++e->traces;
 if(e->traces<=64)
  G_Printf("[E0647 TRACE] n=%u ok=%d all=%d solid=%d fraction=%.9g from=%.9g,%.9g,%.9g to=%.9g,%.9g,%.9g\n",
   e->traces,ok,ok?out->allsolid:-1,ok?out->startsolid:-1,ok?out->fraction:-1.0,
   a[0],a[1],a[2],b[0],b[1],b[2]);
 return ok;
}
