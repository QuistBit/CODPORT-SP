/* Map commands do not borrow the Training profile or its separate clock.
 * The request has already been translated by the selected Session. */
static int GscMapEventPlaced(const GscEntityRef*ref,int frame,int previous){
 return frame==level.framenum&&previous==level.previousTime&&
  G_Cod1TurretPlacedOwner(ref)&&!G_Cod1TurretFactoryOwns(ref)&&G_Cod1EntityHost()->validate(NULL,ref)==1;
}
static int GscMapEventCurrent(void*ctx){
 GameNativeTurretScope*l=ctx;
 if(!GscNativeTurretScopeCurrent(l)||l->placed!=GscMapEventPlaced||l->checking)return 0;
 return l->services.current(l->services.context,l->services.token)==1&&GscNativeTurretScopeCurrent(l);
}
static int GscMapTurretDispatch(void*u,const GscTurretRequest*q,GscTurretReply*out,
 char*error,size_t cap,int(*current)(void*),void*ctx){
 GameNativeTurretScope op={0};const GscTurretHost*h;int ok;
 if(!gsc_session_map_turret_pending(u,q,out,error,cap,current,ctx))return 0;
 if(q->kind!=GSC_TURRET_SHOOT)return G_Cod1MapTurretCommand(u,q,out,error,cap,current,ctx);
 if(gameNativeTurret||u!=gscTestSession||!gscTestId||q->now_ms!=level.time||
    !gsc_session_map_turret_take(u,q,out,error,cap,current,ctx)||
    gsc_session_native_turret_events(u,gscTestId,current,ctx,&op.services)!=1)return 0;
 op.session=u;op.id=gscTestId;op.epoch=q->entity.epoch;op.now=q->now_ms;op.request=q;
 op.original=*q;op.expected=op.services;op.frame=level.framenum;op.previous=level.previousTime;op.placed=GscMapEventPlaced;
 h=G_Cod1TurretControlHost();gameNativeTurret=&op;
 ok=h&&h->invoke&&GscMapEventCurrent(&op)&&
    h->invoke(h->user,q,out,error,cap,GscMapEventCurrent,&op)==1&&
    !op.phase&&GscMapEventCurrent(&op);
 gameNativeTurret=NULL;
 return ok;
}
static int GscMapSelectTurretCommands(GscSession*s,char*error,size_t cap){
 GscTurretHost h={s,GscMapTurretDispatch};
 return gsc_session_select_map_turret_commands(s,&h,error,cap)&&
        gsc_session_select_native_turret_events(s,error,cap);
}
