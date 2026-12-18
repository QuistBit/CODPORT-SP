 if(ready<0){
  const cod1ActorRecord_t*a=cod1Actors+i;
  const cod1ActorScriptedController_t*m=&a->scriptedController;
  G_Printf("[E0659 refused] t=%d frame=%llu game=%d slot=%u serial=%llu done=%d ready=%d queued=%d entered=%d invalid=%d resumed=%d src=%d top=%d state=%d selection=%llu due=%d\n",
   now,(unsigned long long)generation,level.framenum,(unsigned)actual.entity.slot,(unsigned long long)actual.serial,
   !!f->done,ready,a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED,!!m->entered,!!m->invalid,!!m->resumed4,
   (int)m->currentSource,(int)a->turretMount.currentTop,(int)a->turretMount.currentStack[0],
   (unsigned long long)m->selectionSerial,(int)a->nativeData.entity.cell01a4);
 }
