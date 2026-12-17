    *out=plan;
    ok=1;
done:
    if(ActorLeaseValid(&call.lease))
        actor->pathPlanning=0;
    return ok;
}
static void E0647ShowPlan(const cod1ActorRouteGraphPlan_t*p,const float origin[3]){
 const C1PNActorRouteResult*r=&p->result;
 const unsigned char*w=p->path.words;
 int count=C1PFShort(w,0x380),total=C1PFShort(w,0x382);
 G_Printf("[E0647 PLAN] receipt=%llu topology=%llu action=%d startQueries=%u goalQueries=%u start=%d geometric=%d candidates=%u sights=%u cache=%d valid=%d fallback=%d goal=%d closest=%d targets=%u rays=%u found=%d expanded=%u relaxed=%u reopened=%u\n",
  (unsigned long long)p->graphReceipt,(unsigned long long)p->topologyRevision,(int)r->action,
  r->startQueries,r->goalQueries,r->start.node,r->start.firstGeometric,r->start.candidates,r->start.traces,
  p->path.nearestNode,p->path.nearestValid,p->path.nearestFallback,r->goal.node,r->goal.firstGeometric,
  r->goal.candidates,r->goal.traces,r->search.found,r->search.expanded,r->search.relaxed,r->search.reopened);
 G_Printf("[E0647 PATH] count=%d total=%d lower=%d deadline=%u flags=%u when=%u team=%u valid=%d\n",
  count,total,C1PFShort(w,0x386),C1PFWord(w,0x3d4),C1PFWord(w,0x3b8),C1PFWord(w,0x3bc),C1PFWord(w,0x3c0),
  C1PFData(w,origin));
 if(total>0&&total<=32)for(int j=0;j<total;++j)
   G_Printf("[E0647 POINT] n=%d node=%d pos=%.9g,%.9g,%.9g dir=%.9g,%.9g length=%.9g\n",
    j,(int)C1PFWord(w,j*28+24),C1PFFloat(w,j*28),C1PFFloat(w,j*28+4),C1PFFloat(w,j*28+8),
    C1PFFloat(w,j*28+12),C1PFFloat(w,j*28+16),C1PFFloat(w,j*28+20));
 /* Generated path words, port side, for a later calculation on the same state. */
 for(unsigned j=0;j<246;j++){
  if(C1PFWord(w,4*j))
   G_Printf("[E0647 WORD] n=%u value=%08x\n",j,C1PFWord(w,4*j));
 }
}
void E0647Preview(GscSession*s,uint64_t id,const C1MCPrepared*row,uint64_t frame,
 const GscActorControllerPrefixRun*run,int(*current)(void*),void*ctx){
 const cod1ActorLease_t*l=&row->lease;
 const unsigned i=l->actorIndex;
 if(!current(ctx)||!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||
    !ActorRefEqual(&l->entity,&run->entity)||run->record_present||run->actor_serial!=l->serial||
    !run->task_serial||!run->main_receipt||!run->selection_serial)return;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1SentientRecord_t*t=cod1Sentients+l->sentientIndex;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const cod1ActorGoalSnapshot_t*g=&a->goal;
 C1PostinitPosition v={0};
 int raw=ActorGoalPosition(l,&v),matching=raw&&g->assigned&&ActorMapRawGoalCurrent(l,g->position);
 int pathnode=g->assigned&&G_Cod1NodePathGoalCurrent(&g->node,g->position);
 int settled=G_Cod1ActorReserveSettled(),hit=settled?(int)a->defaults.lifeWords[(0x35c-0x26c)/4]:-1;
 int contact=settled&&ActorContactCurrent((unsigned)hit,&a->contacts.hit);
 int other=contact&&hit>=0&&hit<ENTITYNUM_WORLD?!!cod1SentientByEntity[hit]:contact?0:-1;
 int owner=m->entered&&!m->invalid&&m->actorSerial==l->serial&&m->resumed4&&m->currentSource==4&&
    !m->force250&&m->selectionSerial==run->selection_serial&&
    !a->turretMount.currentTop&&a->turretMount.currentStack[0]==4&&!a->critical.top&&a->critical.stack[0]==4&&
    !a->critical.command_count&&!a->motion.busy&&!a->motion.model&&!a->stationaryGoal&&
    !cod1NormalRecords[i]&&!cod1MapTrees.projection[i].queued.selection&&
    cod1FaceFrames[i].identity==row->identity&&cod1FaceFrames[i].frame==frame;
 int empty=ActorControllerUnrouted(a),sensor=raw&&isfinite(v.radius)&&v.radius>=0&&
    isfinite(a->nativeData.actor.cell074c)&&a->nativeData.actor.cell074c>=0;
 int small=sensor?C1TargetRange(v.position,v.goal,a->nativeData.actor.cell074c):-1;
 int large=sensor?C1TargetRange(v.position,v.goal,v.radius):-1;
 G_Printf("[E0647 STATE] t=%d frame=%llu slot=%u birth=%u serial=%llu selection=%llu task=%llu receipt=%llu current=%d valid=%d assigned=%llu node=%u raw=%d match=%d pathnode=%d empty=%d settled=%d contact=%d hit=%d sentient=%d timerKnown=0 modeKnown=0 small=%.9g radius=%.9g near0=%d near1=%d inRange=%u walkdist=%.9g\n",
  level.time,(unsigned long long)frame,(unsigned)l->entity.slot,(unsigned)l->entity.generation,(unsigned long long)l->serial,
  (unsigned long long)m->selectionSerial,(unsigned long long)run->task_serial,(unsigned long long)run->main_receipt,
  current(ctx),owner,(unsigned long long)g->assignment,(unsigned)g->node.index,raw,matching,pathnode,empty,settled,contact,hit,other,
  a->nativeData.actor.cell074c,v.radius,small,large,(unsigned)a->rawGoalCell078f,a->defaults.allocation.walkdist);
 if(!owner||!matching||!pathnode||!empty||!settled||!contact||other||small||large||a->pathPlanning)return;
 E0647Proof*proof=calloc(1,sizeof(*proof));
 if(!proof)return;
 proof->row=row;proof->current=current;proof->ctx=ctx;
 memcpy(&proof->actor,a,sizeof(*a));memcpy(&proof->sentient,t,sizeof(*t));
 if(!E0647OwnerCurrent(proof)){free(proof);return;}
 cod1ActorRouteRequest_t request={0};cod1ActorRouteGraphPlan_t plan={0};
 request.actor=l->entity;request.time=level.time;request.moveAllowanceSquared=25.0f;request.allowTraverse=1;
 memcpy(request.goal,t->rawGoal.position,12);
 proof->actor.pathPlanning=1;
 int ok=E0647Stage(s,id,&request,E0647Planning,proof,&plan);
 proof->actor.pathPlanning=0;
 int same=E0647OwnerCurrent(proof);
 G_Printf("[E0647 RESULT] t=%d slot=%u ok=%d checks=%u refused=%u sights=%u traces=%u unchanged=%d published=0\n",
   level.time,(unsigned)l->entity.slot,ok,proof->checks,proof->refused,proof->sights,proof->traces,same);
 if(ok&&same)E0647ShowPlan(&plan,v.position);
 free(proof);
}
