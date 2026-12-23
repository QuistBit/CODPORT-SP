/* GAME 32040 writes a freestanding tracer with no victim and no
 * shooter. The paired port uses the otherwise unused EV_BULLET slot.
 * Both endpoints stay in existing full vector fields. */
int G_Cod1ScriptTracer(const GscSceneRequest *q,int (*current)(void*),void *lease){
 GscEntityRef ref={0};
 gentity_t *e;
 GscSceneRequest copy;
 if(!q||q->kind!=GSC_SCENE_TRACER||!current||!current(lease))return 0;
 copy=*q;
 for(int k=0;k<3;k++)if(!isfinite(copy.start[k])||!isfinite(copy.end[k]))return 0;
 e=TurretShotAllocate(copy.start,&ref);
 if(!e||!current(lease)||ref.slot>=ENTITYNUM_WORLD||!G_Cod1EntitySameAllocation(&ref)||
    e!=g_entities+ref.slot||memcmp(q,&copy,sizeof(copy)))goto failed;
 e->s.eType=ET_EVENTS+EV_BULLET;
 e->s.otherEntityNum=ENTITYNUM_WORLD;
 memcpy(e->s.origin2,copy.end,12);
 e->r.svFlags&=~SVF_NOCLIENT;
 trap_LinkEntity(e);
 if(current(lease)&&G_Cod1EntitySameAllocation(&ref)&&!memcmp(q,&copy,sizeof(copy)))return 1;
failed:
 TurretShotDrop(&ref);
 return 0;
}
