/* Map Actor drops borrow VM state only for the duration of a command.
 * The queue belongs to the map/session after the script call returns. */
typedef struct {GscSession*session;uint64_t id,epoch;} GscMapDropOwner;
static GscMapDropOwner gscMapDrops;
static int GscMapDropCurrent(void*ctx){
    const GscMapDropOwner*o=ctx;
    return o==&gscMapDrops&&o->session&&o->session==gscTestSession&&o->id&&o->id==gscTestId&&
        o->epoch==gscTestMapEpoch&&!gscTestStopRequested&&!gscTestCompleted&&
        !gscTestTurret.dropSelected&&GscVehicleMapCurrent(o->epoch);
}
static int GscMapDropStop(void){
    if(!gscMapDrops.session)return 1;
    if(gscMapDrops.session!=gscTestSession||!gscMapDrops.id||gscMapDrops.id!=gscTestId||
       gscMapDrops.epoch!=gscTestMapEpoch||gscMapDrops.epoch!=G_Cod1EntityMapEpoch()||
       gscTestTurret.dropSelected||!G_Cod1DroppedItemsStop(gscMapDrops.id))return 0;
    memset(&gscMapDrops,0,sizeof(gscMapDrops));return 1;
}
static int GscMapDropInvoke(void*user,const GscActorDropRequest*input,char*error,size_t cap,
                            int(*current)(void*),void*ctx){
    GscEntityRef result={0};
    float speed;
    if(!gscTestSession||user!=gscTestSession||!gscTestId||!input||
       !gsc_session_map_drop_take(gscTestSession,gscTestId,input,current,ctx)||
       input->now_ms!=level.time||input->entity.epoch!=gscTestMapEpoch||
       gscTestTurret.dropSelected||!GscVehicleMapCurrent(gscTestMapEpoch)||current(ctx)!=1)return 0;
    if(!gscMapDrops.session){
        gscMapDrops.session=gscTestSession;gscMapDrops.id=gscTestId;gscMapDrops.epoch=gscTestMapEpoch;
        if(!G_Cod1DroppedItemsSelect(gscTestId,GscMapDropCurrent,&gscMapDrops)){
            memset(&gscMapDrops,0,sizeof(gscMapDrops));return 0;
        }
    }
    if(!GscMapDropCurrent(&gscMapDrops)||current(ctx)!=1||input->now_ms!=level.time)return 0;
    memcpy(&speed,&input->speed_bits,4);
    return G_Cod1ActorDropWeaponChecked(&input->entity,input->name,input->hand,speed,
               &result,error,cap,current,ctx)==1&&current(ctx)==1&&
           input->now_ms==level.time&&GscMapDropCurrent(&gscMapDrops);
}
static int GscMapSelectActorDrop(GscSession*s,char*error,size_t cap){
    const GscActorDropHost host={s,GscMapDropInvoke};
    if(!s||gscMapDrops.session||gscTestTurret.dropSelected)return 0;
    return gsc_session_select_map_actor_drop(s,&host,error,cap);
}
