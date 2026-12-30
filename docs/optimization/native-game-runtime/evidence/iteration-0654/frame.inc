void E0656Frame(unsigned slot,const gentity_t*e,int point){
 unsigned bits;
 memcpy(&bits,&g_gravity.value,4);
 G_Printf("[E0656 frame] t=%d slot=%u at=%d entities=%d outer=%d entity=%d time=%d script=%d use=%d type=%d client=%d parent=%d health=%d inactive=%d think=%d,%d ai=%d,%d,%d gravity=%d,%d,%08x,%d\n",
  level.time,slot,point,g_frameSliceStage==G_FRAME_ENTITIES,g_frameSliceCursor,g_frameSliceEntity,
  g_frameSliceTime,g_scriptSliceEntered,e->inuse,e->s.eType,!!e->client,!!e->tagParent,e->health,
  e->aiInactive,e->nextthink,!!e->think,g_cod1AI.handle,g_cod1AI.modificationCount,g_cod1AI.integer,
  g_gravity.handle,g_gravity.modificationCount,bits,g_gravity.integer);
 if(point==3){
  int i;
  for(i=0;i<5;i++){
   const vmCvar_t*c=e0656Foliage+i;
   G_Printf("[E0656 foliage] t=%d slot=%u at=%d handle=%d mod=%d value=%d\n",
    level.time,slot,i,c->handle,c->modificationCount,c->integer);
  }
 }
}
