  if(a->scriptedController.resumed4)
   G_Printf("[E0644 RETURN] t=%d clock=%llu slot=%u serial=%llu entered=%d invalid=%d resumed=%d source=%d stack=%d base=%d assigned=%d path=%u moving=%d\n",
             now,(unsigned long long)frame,(unsigned)ref->slot,(unsigned long long)lease.serial,
             (int)a->scriptedController.entered,(int)a->scriptedController.invalid,(int)a->scriptedController.resumed4,
             (int)a->scriptedController.currentSource,(int)a->turretMount.currentTop,(int)a->turretMount.currentStack[0],
             (int)a->goal.assigned,(unsigned)a->defaults.pathWords[(0x6f4-0x374)/4],(int)a->motion.active);
