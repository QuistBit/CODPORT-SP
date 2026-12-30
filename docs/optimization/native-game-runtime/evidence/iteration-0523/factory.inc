int G_Cod1TurretFactoryOwns(const GscEntityRef*ref){
 return gscFactoryTurretSerial&&GscTurretFactoryFind(ref)!=NULL;
}
/* Only a committed native spawn may own this word. A stale record must
 * never fall through to a second controller for the same allocation. */
static int GscTurretWordOwner(const GscTurretFactoryRow*r,const GscEntityRef*ref,
 GscSession*session,uint64_t serial,uint64_t program,int now,int frame,int previous){
 return gscFactoryTurretBusy&&!gscFactoryTurretCancelled&&r->committed&&r->serial==serial&&
  r->program==program&&r->record.inuse==1&&r->session==session&&session==gscTestSession&&
  r->sessionId==gscTestId&&!gscTestStopRequested&&!gscTestCompleted&&
  r->resource&&r->definition>=0&&r->definition<CW_Count()&&gscTestItem.map_epoch==ref->epoch&&
  G_Cod1EntityHost()->validate(NULL,ref)==1&&!level.spawning&&!level.restarted&&
  level.time==now&&level.framenum==frame&&level.previousTime==previous&&
  GscVehicleRef(&r->owner,ref)&&!G_Cod1TurretPlacedOwner(ref)&&GscTurretFactoryBody(r);
}
int G_Cod1TurretFactoryScript(void*u,const GscTurretRequest*input,GscTurretReply*out,
 char*error,size_t size,int(*current)(void*),void*ctx){
 GscTurretFactoryRow*r;GscTurretRequest q;GscTurretReply reply;uint64_t program,serial;
 int now=level.time,frame=level.framenum,previous=level.previousTime,ok=0,state;
 uint32_t before,flags;
 if(!gscFactoryTurretSerial)return -1;
 program=gsc_session_map_turret_pending(u,input,out,error,size,current,ctx);
 if(!program)return 0;
 q=*input;r=GscTurretFactoryFind(&q.entity);if(!r)return -1;
 if(gscFactoryTurretBusy||!gsc_session_map_turret_take(u,input,out,error,size,current,ctx)||
    !(serial=r->serial)||q.now_ms!=now)return 0;
 gscFactoryTurretBusy=1;gscFactoryTurretCancelled=0;
 if(!GscTurretWordOwner(r,&q.entity,u,serial,program,now,frame,previous))goto done;
 state=r->record.state;before=(uint32_t)r->record.flags;
 if(!G_Cod1TurretScriptWord(&q,before,state,&flags,&reply)||current(ctx)!=1||
    memcmp(input,&q,sizeof(q))||!GscTurretWordOwner(r,&q.entity,u,serial,program,now,frame,previous)||
    r->record.state!=state||(uint32_t)r->record.flags!=before)goto done;
 if(q.kind!=GSC_TURRET_IS_FIRING)r->record.flags=(int32_t)flags;
 *out=reply;ok=1;
done:gscFactoryTurretBusy=0;return ok;
}
