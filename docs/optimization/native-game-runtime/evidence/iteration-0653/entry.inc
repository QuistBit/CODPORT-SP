/* The frame owner supplies its own cursor and cached g_ai. Presence here
 * is not a native handler call and does not change the due time. */
void E0655Entry(gentity_t*e,int point,int stage,int cursor,int entity,int time,const vmCvar_t*ai){
 M33State state;
 if(!m33.armed||m33.frame!=level.framenum||m33.now!=level.time||m33.lease.entity.epoch!=cod1EntityEpoch||
    m33.lease.entity.slot>=MAX_GENTITIES||e!=g_entities+m33.lease.entity.slot)return;
 M33Read(&m33,&state);
 G_Printf("[E0655 entity] t=%d slot=%u at=%d entities=%d outer=%d entity=%d time=%d stale=%d handle=%d mod=%d ai=%d due=%d handler=%u next=%d fn=%d route=%x phase=%x\n",
  level.time,(unsigned)m33.lease.entity.slot,point,stage,cursor,entity,time,state.error,ai->handle,
  ai->modificationCount,ai->integer,state.due,state.handler,e->nextthink,!!e->think,state.route,state.phase);
 if(!state.error&&(point==1||point==4)){
  const cod1ActorRecord_t*a=cod1Actors+m33.lease.actorIndex;
  const cod1SentientRecord_t*s=cod1Sentients+m33.lease.sentientIndex;
  const uint32_t*b=a->defaults.lifeWords;
  G_Printf("[E0655 motion] t=%d slot=%u at=%d init=%d,%d cell120=%u cell134=%u velocity=%08x,%08x,%08x ground=%u,%d,%d request=%08x,%08x,%08x b16=%x b17=%x b27=%x hit=%u b65=%x path=%u flags=%x\n",
   level.time,(unsigned)m33.lease.entity.slot,point,!!a->dataInitialized,!!a->nativeDataInitialized,
   (unsigned)a->defaults.allocation.cell0120,(unsigned)a->defaults.allocation.cell0134,b[3],b[4],b[5],
   b[6]&65535u,ActorContactCurrent(b[6]&65535u,&a->contacts.ground),e->s.groundEntityNum,
   b[11],b[12],b[13],b[16],b[17],b[27],b[60],b[65],
   a->defaults.pathWords[(0x6f4-0x374)/4]&65535u,(unsigned)a->nativeData.entity.nativeEntityFlags);
  G_Printf("[E0655 angles] slot=%u at=%d yaw=%08x,%08x native=%08x,%08x copy=%08x desired=%d,%08x goal=%08x origin=%.9g,%.9g,%.9g trBase=%.9g,%.9g,%.9g\n",
   (unsigned)m33.lease.entity.slot,point,C1ASP14_Bits(e->r.currentAngles[1]),C1ASP14_Bits(e->s.apos.trBase[1]),
   C1ASP14_Bits(a->nativeData.entity.angles[1]),C1ASP14_Bits(a->nativeData.entity.angleTrajectory[1]),
   C1ASP14_Bits(a->nativeData.orientation.yawCopy),!a->desiredAngleUnavailable,(unsigned)a->desiredAngle148,C1ASP14_Bits(s->defaults.cell0020),
   e->r.currentOrigin[0],e->r.currentOrigin[1],e->r.currentOrigin[2],e->s.pos.trBase[0],e->s.pos.trBase[1],e->s.pos.trBase[2]);
 }
}
