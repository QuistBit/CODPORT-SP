 if(m15Attempt&&!m15Printed){
  m15Printed=1;
  G_Printf("[M15 area] tick=%d receipt=%llu topology=%llu xyz=%.9g,%.9g,%.9g valid=%u n=%u source=%u both=%u left=%u added=%u area=%u zChanged=%u\n",
   value.request.now,(unsigned long long)plan.graphReceipt,(unsigned long long)plan.topologyRevision,
   value.request.goal[0],value.request.goal[1],value.request.goal[2],m15.valid,m15.n,
   m15.source,m15.addressed,m15.left,m15.arrived,m15.area,m15.changedZ);
  G_Printf("[M15 filters] zero=%u flag=%u height=%u eligible=%u center=%u centerOK=%u pruned=%u capped=%u kept=%u linked=%u box=%u\n",
   m15.zero,m15.flag,m15.high,m15.eligible,m15.atCenter,m15.sameCenter,
   m15.pruned,m15.capped,m15.kept,m15.linked,m15.box);
  G_Printf("[M15 result] tick=%d receipt=%llu topology=%llu planes=%u targets=%u closest=%d rays=%u goal=%d\n",
   value.request.now,(unsigned long long)plan.graphReceipt,(unsigned long long)plan.topologyRevision,
   (unsigned)value.request.planeCount,plan.result.goal.candidates,plan.result.goal.firstGeometric,
   plan.result.goal.traces,plan.result.goal.node);
 }
