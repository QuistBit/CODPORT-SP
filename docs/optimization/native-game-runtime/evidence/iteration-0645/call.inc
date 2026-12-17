   if(run.frontier==GSC_ACTOR_CONTROLLER_RESUMED4_THINK_HELD&&
      c->q.generation>=470&&c->q.generation<=475){
    E0647Owner local={row,cursor,c->q.generation,gscTestId,now,level.framenum};
    E0647SessionView(gscTestSession,gscTestId,&row.lease.entity,c->q.generation,0);
    E0647Preview(gscTestSession,gscTestId,&row,c->q.generation,&run,E0647Current,&local);
    E0647SessionView(gscTestSession,gscTestId,&row.lease.entity,c->q.generation,1);
    G_Printf("[E0647 CURSOR] t=%d frame=%llu slot=%u cursor=%u current=%d\n",
       now,(unsigned long long)c->q.generation,(unsigned)row.lease.entity.slot,cursor,E0647Current(&local));
   }
