/* The index filters observations only. Compare complete scalar samples, never padding. */
static void E0649Early(const cod1ActorLease_t*l,uint64_t frame){
 if(l->entity.slot!=178||!frame||frame>475||!ActorLeaseValid(l))return;
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 const gentity_t*e=g_entities+l->entity.slot;
 C1PostinitPosition p={0};
 float velocity[3];memcpy(velocity,a->defaults.lifeWords+(0x278-0x26c)/4,12);
 int matched=ActorGoalPosition(l,&p),settled=G_Cod1ActorReserveSettled();
 int hit=settled?(int)a->defaults.lifeWords[(0x35c-0x26c)/4]:-1;
 int current=settled&&ActorContactCurrent((unsigned)hit,&a->contacts.hit);
 int other=current&&hit>=0&&hit<ENTITYNUM_WORLD?!!cod1SentientByEntity[hit]:current?0:-1;
 unsigned long long v[80];
 static unsigned long long prior[80];
 v[0]=(unsigned long long)(l->entity.epoch);
 v[1]=(unsigned long long)(l->entity.generation);
 v[2]=(unsigned long long)(l->serial);
 v[3]=(unsigned long long)(l->entity.slot);
 v[4]=(unsigned long long)(l->actorIndex);
 v[5]=(unsigned long long)(l->sentientIndex);
 v[6]=(unsigned long long)(ActorLeaseValid(l));
 v[7]=(unsigned long long)(a->activation);
 v[8]=(unsigned long long)(a->alive);
 v[9]=(unsigned long long)(a->initialized);
 v[10]=(unsigned long long)(a->dataInitialized);
 v[11]=(unsigned long long)(a->nativeDataInitialized);
 v[12]=(unsigned long long)(a->positionPostinit);
 v[13]=(unsigned long long)(a->placedTargetApplied);
 v[14]=(unsigned long long)(a->placedInitAttempted);
 v[15]=(unsigned long long)(e->inuse);
 v[16]=(unsigned long long)(e->aiInactive);
 v[17]=(unsigned long long)(e->health);
 v[18]=(unsigned long long)(a->nativeData.entity.cell01a4);
 v[19]=(unsigned long long)(a->nativeData.entity.cell01a8);
 v[20]=(unsigned long long)(s->defaults.team);
 v[21]=(unsigned long long)(M07Bits(&e->r.currentOrigin[0]));
 v[22]=(unsigned long long)(M07Bits(&e->r.currentOrigin[1]));
 v[23]=(unsigned long long)(M07Bits(&e->r.currentOrigin[2]));
 v[24]=(unsigned long long)(M07Bits(&a->nativeData.entity.origin[0]));
 v[25]=(unsigned long long)(M07Bits(&a->nativeData.entity.origin[1]));
 v[26]=(unsigned long long)(M07Bits(&a->nativeData.entity.origin[2]));
 v[27]=(unsigned long long)(M07Bits(&s->rawGoal.position[0]));
 v[28]=(unsigned long long)(M07Bits(&s->rawGoal.position[1]));
 v[29]=(unsigned long long)(M07Bits(&s->rawGoal.position[2]));
 v[30]=(unsigned long long)(M07Bits(&velocity[0]));
 v[31]=(unsigned long long)(M07Bits(&velocity[1]));
 v[32]=(unsigned long long)(M07Bits(&velocity[2]));
 v[33]=(unsigned long long)(M07Bits(&a->nativeData.entity.angles[1]));
 v[34]=(unsigned long long)(M07Bits(&s->defaults.cell0020));
 v[35]=(unsigned long long)(M07Bits(&a->nativeData.actor.cell074c));
 v[36]=(unsigned long long)(M07Bits(&s->defaults.goalradius));
 v[37]=(unsigned long long)(M07Bits(&s->defaults.goalradiusSquared));
 v[38]=(unsigned long long)(matched);
 v[39]=(unsigned long long)(s->rawGoal.entityGoal.epoch);
 v[40]=(unsigned long long)(s->rawGoal.entityGoal.slot);
 v[41]=(unsigned long long)(s->rawGoal.entityGoal.generation);
 v[42]=(unsigned long long)(s->rawGoal.node0040);
 v[43]=(unsigned long long)(s->rawGoal.node004c);
 v[44]=(unsigned long long)(s->enemyKnown);
 v[45]=(unsigned long long)(s->enemy.epoch);
 v[46]=(unsigned long long)(s->enemy.slot);
 v[47]=(unsigned long long)(s->enemy.generation);
 v[48]=(unsigned long long)(a->goal.assigned);
 v[49]=(unsigned long long)(a->goal.assignment);
 v[50]=(unsigned long long)(a->goalGraphReceipt);
 v[51]=(unsigned long long)(a->rawGoalCell078f);
 v[52]=(unsigned long long)(C1TargetRange(e->r.currentOrigin,s->rawGoal.position,a->nativeData.actor.cell074c));
 v[53]=(unsigned long long)(C1TargetRange(e->r.currentOrigin,s->rawGoal.position,s->defaults.goalradius));
 v[54]=(unsigned long long)(a->defaults.pathWords[(0x6f4-0x374)/4]);
 v[55]=(unsigned long long)(a->defaults.pathWords[(0x6f8-0x374)/4]>>16);
 v[56]=(unsigned long long)(a->defaults.cell0774);
 v[57]=(unsigned long long)(a->rawGoalCell07e4);
 v[58]=(unsigned long long)(ActorControllerUnrouted(a));
 v[59]=(unsigned long long)(a->motion.active);
 v[60]=(unsigned long long)(a->motion.moving);
 v[61]=(unsigned long long)(a->turretMount.blocker1164Known);
 v[62]=(unsigned long long)(a->turretMount.blocker1164);
 v[63]=(unsigned long long)(a->turretMount.claimedNode40Known);
 v[64]=(unsigned long long)(a->turretMount.claimedNode40);
 v[65]=(unsigned long long)(a->turretMount.mounted);
 v[66]=(unsigned long long)(a->turretMount.requestedGun.epoch);
 v[67]=(unsigned long long)(a->turretMount.occupiedGun.epoch);
 v[68]=(unsigned long long)(a->grenade1164.epoch);
 v[69]=(unsigned long long)(a->favoriteEnemy10f8.epoch);
 v[70]=(unsigned long long)(a->nativeThreatCount7c8);
 v[71]=(unsigned long long)(a->nativeVisibilityQueriesF0);
 v[72]=(unsigned long long)(a->nativeMode264);
 v[73]=(unsigned long long)(a->nativeInteraction1170);
 v[74]=(unsigned long long)(a->defaults.allocation.cell0120);
 v[75]=(unsigned long long)(a->defaults.allocation.cell025c);
 v[76]=(unsigned long long)(settled);
 v[77]=(unsigned long long)(hit);
 v[78]=(unsigned long long)(current);
 v[79]=(unsigned long long)(other);
 if(frame>2&&frame!=140&&frame!=141&&frame!=142&&frame<470&&!memcmp(prior,v,sizeof(v)))return;
 memcpy(prior,v,sizeof(v));
 G_Printf("[E0649 birth] t=%d frame=%llu epoch=%llu birth=%llu serial=%llu slot=%llu actor=%llu sent=%llu valid=%llu activation=%llu alive=%llu init=%llu data=%llu native=%llu post=%llu placed=%llu tried=%llu inuse=%llu aiOff=%llu health=%llu think=%llu handler=%llu team=%llu\n",
  level.time,(unsigned long long)frame,v[0],v[1],v[2],v[3],v[4],v[5],v[6],v[7],v[8],v[9],v[10],v[11],v[12],v[13],v[14],v[15],v[16],v[17],v[18],v[19],v[20]);
 G_Printf("[E0649 vectors] t=%d frame=%llu worldX=%08x worldY=%08x worldZ=%08x nativeX=%08x nativeY=%08x nativeZ=%08x rawX=%08x rawY=%08x rawZ=%08x vx=%08x vy=%08x vz=%08x body=%08x yaw=%08x small=%08x radius=%08x square=%08x\n",
  level.time,(unsigned long long)frame,(unsigned)v[21],(unsigned)v[22],(unsigned)v[23],(unsigned)v[24],(unsigned)v[25],(unsigned)v[26],(unsigned)v[27],(unsigned)v[28],(unsigned)v[29],(unsigned)v[30],(unsigned)v[31],(unsigned)v[32],(unsigned)v[33],(unsigned)v[34],(unsigned)v[35],(unsigned)v[36],(unsigned)v[37]);
 G_Printf("[E0649 goal] t=%d frame=%llu valid=%llu egoal=%llu es=%llu eg=%llu node=%llu dest=%llu known=%llu enemy=%llu slot=%llu gen=%llu assigned=%llu assignment=%llu graph=%llu range=%llu near0=%llu near1=%llu path=%llu cursor=%llu cell774=%llu cell7e4=%llu\n",
  level.time,(unsigned long long)frame,v[38],v[39],v[40],v[41],v[42],v[43],v[44],v[45],v[46],v[47],v[48],v[49],v[50],v[51],v[52],v[53],v[54],v[55],v[56],v[57]);
 G_Printf("[E0649 contact] t=%d frame=%llu unrouted=%llu active=%llu moving=%llu blockedKnown=%llu blocked=%llu claimKnown=%llu claim=%llu mount=%llu request=%llu occupied=%llu grenade=%llu fav=%llu threats=%llu visibility=%llu mode=%llu interaction=%llu state=%llu category=%llu settled=%llu hit=%llu current=%llu other=%llu\n",
  level.time,(unsigned long long)frame,v[58],v[59],v[60],v[61],v[62],v[63],v[64],v[65],v[66],v[67],v[68],v[69],v[70],v[71],v[72],v[73],v[74],v[75],v[76],v[77],v[78],v[79]);
 if(frame==1||frame==140||frame==472){
   for(unsigned k=0;k<COD1_ACTOR_CAPACITY;k++){
    const cod1ActorRecord_t*o=cod1Actors+k;
    if(o->activation<0||o->owner.slot>=MAX_GENTITIES)continue;
    const gentity_t*b=g_entities+o->owner.slot;
    G_Printf("[E0649 peer] t=%d frame=%llu actor=%u epoch=%llu slot=%u birth=%u serial=%llu active=%d inuse=%d aiOff=%d alive=%d init=%d xyz=%.9g,%.9g,%.9g\n",
       level.time,(unsigned long long)frame,k,(unsigned long long)o->owner.epoch,(unsigned)o->owner.slot,
       (unsigned)o->owner.generation,(unsigned long long)o->serial,(int)o->activation,(int)b->inuse,(int)b->aiInactive,
       (int)o->alive,(int)o->initialized,b->r.currentOrigin[0],b->r.currentOrigin[1],b->r.currentOrigin[2]);
   }
 }
}
