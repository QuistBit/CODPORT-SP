/* Native311D0 -> AF90 -> existing native item registrar1C490. This shares
 * GscTestItem state/configstring/model dependencies; no second precache bitset.
 * Only the actual loaded CW definitions are searchable, as for weapon queries.
 * Expanding the initial CW resource table remains a separate dependency. */
static int gscTurretPrecacheBusy,gscTurretPrecacheCancelled;
typedef struct {
 GscTurretPrecacheRequest q;
 const GscTurretPrecacheRequest *borrowed;
 GscTestItemScene owner;
 int time,definition;
 unsigned registry;
 int(*current)(void*);
 void *context;
 C1V14Definition expected;
} GscTurretPrecacheLease;
static int GscVehiclePrecacheCurrent(const GscTurretPrecacheLease*l){
 if(l->definition<0)return 1;
 return !gscVehicleBusy&&gscVehicleBankEpoch==l->owner.map_epoch&&gscSoundEpoch==gscVehicleBankEpoch&&
     C1VR14_Definition(&gscVehicleBank,gscSoundIndices,l->q.name)==l->definition&&
     !memcmp(&l->expected,&gscVehicleBank.definitions[l->definition],sizeof(l->expected));
}
static int GscTurretPrecachePrivate(const void*p,size_t n){int i,count=CW_Count();
 if(GscVehiclePrivate(p,n)||C1V14_Overlap(p,n,&gscTestItem,sizeof(gscTestItem))||C1V14_Overlap(p,n,&gscTestSession,sizeof(gscTestSession))||C1V14_Overlap(p,n,&gscTestId,sizeof(gscTestId))||C1V14_Overlap(p,n,&gscTurretPrecacheBusy,sizeof(gscTurretPrecacheBusy))||C1V14_Overlap(p,n,&gscTurretPrecacheCancelled,sizeof(gscTurretPrecacheCancelled)))return 1;
 if(count<0||count>CW_MAX_DEFS)return n!=0;for(i=0;i<count;i++)if(C1V14_Overlap(p,n,CW_Get(i),sizeof(cwDef_t)))return 1;return 0;
}
static int GscTurretPrecacheDirect(const GscTurretPrecacheLease*l){
 return gscTurretPrecacheBusy&&!gscTurretPrecacheCancelled&&GscVehiclePrecacheCurrent(l)&&!gscTestStopRequested&&!gscTestCompleted&&gscTestItemInitialization&&!gscTestItem.failed&&
  gscTestSession==l->owner.session&&gscTestId==l->owner.id&&gscTestItem.id==l->owner.id&&gscTestItem.incarnation==l->owner.incarnation&&gscTestItem.epoch==l->owner.epoch&&
  G_Cod1EntityMapEpoch()==l->owner.map_epoch&&level.time==l->time&&!level.restarted&&!level.spawning&&l->registry&&l->registry==CW_RegistryRevision()&&!memcmp(l->borrowed,&l->q,sizeof(l->q));
}
static int GscTurretPrecacheCurrent(GscTurretPrecacheLease*l){
 return GscTurretPrecacheDirect(l)&&GscTestItemTime(&l->owner,l->q.now_ms)&&GscTurretPrecacheDirect(l)&&l->current(l->context)==1&&GscTurretPrecacheDirect(l)&&GscTestItemTime(&l->owner,l->q.now_ms)&&GscTurretPrecacheDirect(l);
}
static void GscTurretPrecacheReset(void){if(gscTurretPrecacheBusy)gscTurretPrecacheCancelled=1;else gscTurretPrecacheCancelled=0;}
/* The map already owns the definitions and sound rows (3E290/3E4E0).
 * A vehicle's built-in weapon is distinct from any additional turret
 * registered by script. Publish through the same item owner in both cases. */
static int GscPrecacheResource(const GscTurretPrecacheRequest*input,char*error,size_t cap,
                               int(*current)(void*),void*context,int vehicle){
 GscTurretPrecacheLease l;
 GscPrecacheItemEvent event;
 cod1ItemDescriptor_t descriptor;
 const char *name;
 int index,ok=0;
 if(gscTurretPrecacheBusy){gscTurretPrecacheCancelled=1;return 0;}
 if(!input||!current||(cap&&!error)||GscTurretPrecachePrivate(input,sizeof(*input))||
    GscTurretPrecachePrivate(error,cap)||C1V14_Overlap(input,sizeof(*input),error,cap)||
    !input->program||!input->operation||input->operation==UINT64_MAX||!memchr(input->name,0,128))return 0;
 memset(&l,0,sizeof(l));
 l.q=*input;l.borrowed=input;l.owner=gscTestItem;l.time=level.time;
 l.registry=CW_RegistryRevision();l.current=current;l.context=context;l.definition=-1;
 gscTurretPrecacheBusy=1;gscTurretPrecacheCancelled=0;
 name=l.q.name;
 if(vehicle){
  if(gscVehicleBusy||!gscVehicleBankEpoch||gscVehicleBankEpoch!=l.owner.map_epoch||
     gscSoundEpoch!=gscVehicleBankEpoch)goto done;
  l.definition=C1VR14_Definition(&gscVehicleBank,gscSoundIndices,name);
  if(l.definition<0){
   if(cap)snprintf(error,cap,"missing or stale vehicle definition %.63s",name);
   goto done;
  }
  l.expected=gscVehicleBank.definitions[l.definition];
  name=l.expected.turretWeapon;
 }
 if(!GscTurretPrecacheCurrent(&l))goto done;
 if(vehicle&&!*name){ok=1;goto done;}
 index=!Q_stricmp(name,"none")?-2:CW_Find(name);
 if(!GscTurretPrecacheCurrent(&l))goto done;
 if(index<0){
  /* 3ED80 rejects a missing vehicle. AF90 returns slot zero on
   * a weapon lookup miss, so 1C490 is skipped for this command. */
  if(index==-1)G_DPrintf("Couldn't find weapon \"%s\"\n",name);
  ok=GscTurretPrecacheCurrent(&l);goto done;
 }
 if(!CI_Resolve(name,&descriptor)||!descriptor.dynamic||descriptor.weapon_index!=index||
    descriptor.index!=index+1||!GscTurretPrecacheCurrent(&l))goto done;
 memset(&event,0,sizeof(event));strcpy(event.name,name);event.operation_id=l.q.operation;
 if(!GscTestItemPublish(NULL,l.owner.id,l.q.now_ms,&event,error,cap)||!GscTurretPrecacheCurrent(&l)||
    gscTestItem.operation_id!=l.q.operation||!gscTestItem.registered[index+1]||
    !gscTestItem.complete[index+1])goto done;
 ok=1;
done:
 gscTurretPrecacheBusy=0;
 if(!ok&&error&&cap&&!GscTurretPrecachePrivate(error,cap)&&!error[0])
   GscTestError(error,cap,vehicle?"precacheVehicle definition or shared registration refused":
       "precacheTurret shared registration/map/initialization boundary refused");
 return ok;
}
static int GscTurretPrecacheInvoke(void*u,const GscTurretPrecacheRequest*q,char*error,size_t cap,int(*f)(void*),void*c){
 (void)u;return GscPrecacheResource(q,error,cap,f,c,0);
}
static int GscVehiclePrecacheInvoke(void*u,const GscVehiclePrecacheRequest*q,char*error,size_t cap,int(*f)(void*),void*c){
 (void)u;return GscPrecacheResource(q,error,cap,f,c,1);
}
static const GscVehiclePrecacheHost*GscVehiclePrecacheProvider(void){
 static const GscVehiclePrecacheHost h={NULL,GscVehiclePrecacheInvoke};return &h;
}
static const GscTurretPrecacheHost*GscTurretPrecacheProvider(void){static const GscTurretPrecacheHost h={NULL,GscTurretPrecacheInvoke};return &h;}
