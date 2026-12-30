static void E0656Read(const M37Stamp*q,const gentity_t*e,int ai){
 const cod1ActorLease_t*l=&q->lease;
 unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 const C1GARecord*r=cod1GenericActors+i;
 const C1ActorLookClock*k=cod1ActorLookClocks+i;
 const uint32_t*b=a->defaults.lifeWords;
 c1al14State_t look={0};
 int row=r->used&&!r->detachedMG&&!memcmp(&r->lease,l,sizeof(*l));
 if(row)memcpy(&look,r->lookCells,sizeof(look));
 E0656Session(l->entity.slot,3);
 M38Observe(q,e,ai);
 G_Printf("[E0656 tail] t=%d slot=%u idx=%u,%u counters=%d,%d placed=%d,%d,%d,%d entered=%d initialized=%d actor=%d invalid=%d selection=%llu stack=%u,%u touch=%x deadline=%x pending=%x,%x obs=%u\n",
  level.time,l->entity.slot,i,l->sentientIndex,cod1ActorCounter,cod1SentientCounter,
  !!a->nativeDataInitialized,!!a->placedInitAttempted,!!a->placedTargetApplied,!!a->positionPostinit,
  !!a->scriptedController.entered,!!a->scriptedController.initialized,!!a->initialized,!!a->scriptedController.invalid,
  (unsigned long long)a->scriptedController.selectionSerial,(unsigned)a->critical.stack[0],(unsigned)a->turretMount.currentStack[0],
  a->nativeData.entity.cell01b4,a->defaults.pathWords[245],(unsigned)a->deathPendingD0,(unsigned)a->allowDeathCC,(unsigned)s->observation58);
 G_Printf("[E0656 physics] slot=%u life=%08x,%08x,%08x,%08x,%08x turns=%08x,%08x,%08x ground=%u,%d,%d hit=%u,%d velocity=%08x,%08x,%08x request=%08x,%08x,%08x flags=%x b=%08x,%08x,%08x,%08x,%08x\n",
  l->entity.slot,b[7],b[14],b[15],b[18],b[26],a->nativeData.actor.zeroCells[3],a->nativeData.actor.zeroCells[4],
  a->nativeData.actor.zeroCells[5],b[6]&65535u,ActorContactCurrent(b[6]&65535u,&a->contacts.ground),e->s.groundEntityNum,
  b[60],ActorContactCurrent(b[60],&a->contacts.hit),b[3],b[4],b[5],b[11],b[12],b[13],
  (unsigned)a->nativeData.entity.nativeEntityFlags,b[16],b[17],b[27],b[65],b[25]);
#define E656V(x) C1ASP14_Bits((x)[0]),C1ASP14_Bits((x)[1]),C1ASP14_Bits((x)[2])
 G_Printf("[E0656 angles] slot=%u link=%d,%d type=%d world=%08x,%08x,%08x tr=%08x,%08x,%08x native=%08x,%08x,%08x traj=%08x,%08x,%08x copy=%08x desired=%d,%08x body=%08x,%08x,%08x base=%08x,%08x,%08x\n",
  l->entity.slot,e->r.linked,e->r.linkcount,e->s.apos.trType,E656V(e->r.currentAngles),E656V(e->s.apos.trBase),
  E656V(a->nativeData.entity.angles),E656V(a->nativeData.entity.angleTrajectory),
  C1ASP14_Bits(a->nativeData.orientation.yawCopy),!a->desiredAngleUnavailable,(unsigned)a->desiredAngle148,
  E656V(e->r.currentOrigin),E656V(e->s.pos.trBase));
 G_Printf("[E0656 goal] slot=%u xyz=%08x,%08x,%08x entity=%llu,%u,%u nodes=%u,%u yaw=%08x tolerance=%08x radius=%08x near=%u enemy=%d,%llu,%u,%u\n",
  l->entity.slot,E656V(s->rawGoal.position),(unsigned long long)s->rawGoal.entityGoal.epoch,s->rawGoal.entityGoal.slot,
  s->rawGoal.entityGoal.generation,(unsigned)s->rawGoal.node0040,(unsigned)s->rawGoal.node004c,
  C1ASP14_Bits(s->defaults.cell0020),C1ASP14_Bits(s->defaults.goalangletolerance),
  C1ASP14_Bits(s->defaults.goalradius),(unsigned)a->rawGoalCell078f,!!s->enemyKnown,
  (unsigned long long)s->enemy.epoch,s->enemy.slot,s->enemy.generation);
#undef E656V
 G_Printf("[E0656 look] slot=%u row=%d ready=%u active=%u yaw=%08x stamp=%d limits=%08x,%08x clock=%llu,%llu,%d\n",
  l->entity.slot,row,look.ready,look.active,C1ASP14_Bits(look.yaw),look.stamp,
  C1ASP14_Bits(look.limits[0]),C1ASP14_Bits(look.limits[1]),(unsigned long long)k->epoch,(unsigned long long)k->lease,k->tick);
 E0656Probe(l,e);
}
