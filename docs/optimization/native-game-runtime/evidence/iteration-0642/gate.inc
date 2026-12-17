  if(ready<0)G_Printf("[E0644 REFUSE] t=%d clock=%llu cursor=%u slot=%u lease=%llu result=%d\n",
                       now,(unsigned long long)c->q.generation,cursor,(unsigned)row.lease.entity.slot,
                       (unsigned long long)row.lease.serial,ready);
  E0644ControllerEvidence(&row.lease,c->q.generation,ready,NULL);
