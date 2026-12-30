/* Map-authored guns with no gunner script use the same weapon registry,
 * model bank, controller and transforms as a scripted misc_turret. Keep
 * the BSP allocation (and its targetname) while waiting for item setup. */
typedef struct {
 GscEntityRef owner;
 uint64_t session,program;
 const char*weapon;
 const char*model;
 int rifle;
 C1TS14EntityInput initial;
 float arc[4];
 unsigned overrides;
} GscBspTurret;
static GscBspTurret gscBspTurrets[C1TS14_CAPACITY];
static unsigned gscBspTurretCount;

int G_Cod1TurretStageMap(gentity_t*e){
 static const char*const arcNames[4]={"leftarc","rightarc","toparc","bottomarc"};
 GscBspTurret v={0};
 char*name=NULL;
 if(!e||!gscOrdinaryBspSelected||!gscVehicleFramesSelected||!e->classname||
    strcmp(e->classname,"misc_turret")||!G_SpawnString("weaponinfo","",&name)||!name)return -1;
 if(!Q_stricmp(name,"PTRS41_Antitank_Rifle")){
  v.weapon="PTRS41_Antitank_Rifle";v.model="xmodel/weapon_antitankrifle";v.rifle=1;
 }else if(!Q_stricmp(name,"mg42_panzerIV_tank")){
  v.weapon="mg42_panzerIV_tank";v.model="xmodel/vehicle_tank_panzeriv_machinegun";
 }else return -1;
 if(!level.spawning||level.restarted||!gscTestSession||!gscTestId||
    gscBspTurretCount>=C1TS14_CAPACITY||!e->model||Q_stricmp(e->model,v.model)||
    e->r.linked||e->r.bmodel||!G_Cod1EntityCapture(e,&v.owner))return 0;
 v.session=gscTestId;
 v.program=gsc_session_prepared_program_identity(gscTestSession,v.session);
 if(!v.program)return 0;
 for(unsigned i=0;i<gscBspTurretCount;i++)
  if(gscBspTurrets[i].owner.slot==v.owner.slot)return 0;
 for(unsigned i=0;i<4;i++)if(G_SpawnString(arcNames[i],"",&name)){
  char*end=NULL;
  double angle=strtod(name,&end);
  if(name==end||*end||!(angle>=0&&angle<=180))return 0;
  v.arc[i]=(float)angle;v.overrides|=1u<<i;
 }
 v.initial.health=e->health;
 memcpy(v.initial.origin,e->s.origin,12);memcpy(v.initial.angles,e->s.angles,12);
 /* The pre-player navigation pass precedes item registration. Publish
  * the actual stationary transform now. The controller will load its
  * model and collision bounds once the common item bank is ready. */
 e->s.eType=ET_GENERAL;e->s.groundEntityNum=ENTITYNUM_NONE;
 G_SetOrigin(e,v.initial.origin);G_SetAngle(e,v.initial.angles);
 e->r.contents=0;e->r.svFlags|=SVF_USE_CURRENT_ORIGIN|SVF_NOCLIENT;
 trap_LinkEntity(e);
 if(!G_Cod1EntitySameAllocation(&v.owner)||!e->r.linked)return 0;
 gscBspTurrets[gscBspTurretCount++]=v;
 return 1;
}
int G_Cod1BspTurretMaskCurrent(const GscEntityRef*ref){
 const gentity_t*e;
 if(!ref||!gscOrdinaryBspSelected||!gscVehicleFramesSelected||level.spawning||level.restarted||
    !gscTestSession||!gscTestId||gscTestStopRequested||gscTestCompleted||
    !G_Cod1EntitySameAllocation(ref)||G_Cod1TurretPlacedOwner(ref))return 0;
 if(G_Cod1TurretFactoryOwns(ref))return G_Cod1TurretFactoryNavigation(ref)!=0;
 e=g_entities+ref->slot;
 for(unsigned i=0;i<gscBspTurretCount;i++){
  const GscBspTurret*v=gscBspTurrets+i;
  if(!GscVehicleRef(&v->owner,ref))continue;
  return v->session==gscTestId&&v->program&&v->program==gsc_session_prepared_program_identity(gscTestSession,gscTestId)&&
   e->classname&&!strcmp(e->classname,"misc_turret")&&e->model&&!Q_stricmp(e->model,v->model)&&
   !e->r.bmodel&&e->r.linked&&!e->r.contents&&(e->r.svFlags&SVF_NOCLIENT)&&
   !e->client&&!e->aiCharacter&&!e->think&&!e->use&&!e->touch&&!e->die&&!e->nextthink&&
   e->s.eType==ET_GENERAL&&!e->s.modelindex&&!e->takedamage&&e->health==v->initial.health&&
   !memcmp(e->r.currentOrigin,v->initial.origin,12)&&!memcmp(e->r.currentAngles,v->initial.angles,12);
 }
 return 0;
}
static int GscBspTurretCurrent(void*ctx){
 const GscBspTurret*v=ctx;
 return gscOrdinaryBspSelected&&gscVehicleFramesSelected&&gscTestSession&&
  gscTestId==v->session&&gscTestItemInitialization&&!level.spawning&&!level.restarted&&
  !gscTestStopRequested&&!gscTestCompleted&&v->owner.epoch==gscTestItem.map_epoch&&
  gsc_session_prepared_program_identity(gscTestSession,gscTestId)==v->program&&
  G_Cod1EntitySameAllocation(&v->owner)&&!G_Cod1TurretPlacedOwner(&v->owner);
}
static int GscBspTurretStart(GscBspTurret*v,char*error,size_t cap){
 GscTurretFactoryLease l={0};
 GscTurretSpawnRequest q={0};
 GscPrecacheItemEvent registration={0};
 Cod1ScriptSoundOps sounds={0};
 C1TS14Weapon weapon;
 GscTurretFactoryRow*r=NULL;
 GscEntityRef owner=v->owner;
 gentity_t*e,original;
 const cwDef_t*d;
 unsigned loop=0,stop=0;
 int def,pool,stage=1;
 if(!GscBspTurretCurrent(v)||gscFactoryTurretBusy||gscFactoryTurretSerial==UINT64_MAX||
    GscTurretFactoryFind(&owner)||!GscTestItemCurrent(&gscTestItem))return 0;
 e=g_entities+owner.slot;original=*e;
 if(!e->model||Q_stricmp(e->model,v->model)||!e->classname||strcmp(e->classname,"misc_turret")||
    !G_Cod1BspTurretMaskCurrent(&owner)||memcmp(e->s.origin,v->initial.origin,12)||
    memcmp(e->s.angles,v->initial.angles,12)||e->health!=v->initial.health)return 0;
 def=CW_Find(v->weapon);d=CW_Get(def);
 if(!d||def<0||def+1>=COD1_ITEM_COUNT||*CW_String(d,"script")||
    strcmp(CW_String(d,"weaponClass"),"turret")||strlen(d->name)>=sizeof(registration.name))return 0;
 gscFactoryTurretBusy=1;gscFactoryTurretCancelled=0;
 registration.operation_id=gsc_session_vehicle_item(gscTestSession,v->session,v->program);
 strcpy(registration.name,d->name);
 if(!registration.operation_id||!GscTestItemPublishPhase(1,v->session,0,&registration,error,cap)||
    gscTestItem.operation_id!=registration.operation_id||!GscBspTurretCurrent(v)||
    !gscTestItem.registered[def+1]||!gscTestItem.complete[def+1]||
    memcmp(&original,e,sizeof(original))||CW_Get(def)!=d)goto fail;
 stage=2;
 l.q=q;l.borrowed=&q;l.time=level.time;l.initialization=gscTestItemInitialization;
 l.items=gscTestItem;l.revision=CW_RegistryRevision();l.definition=d;l.expectedDefinition=*d;
 l.current=GscBspTurretCurrent;l.context=v;
 memcpy(l.sounds,gscSoundIndices,sizeof(l.sounds));
 sounds.user=&l;sounds.get_index=GscTurretFactorySoundGet;sounds.set_index=GscTurretFactorySoundSet;
 if(!GscTurretFactoryCurrent(&l)||
    (*CW_String(d,"loopFireSound")&&Cod1ScriptSoundIndex(&sounds,CW_String(d,"loopFireSound"),&loop)!=COD1_SS_OK)||
    (*CW_String(d,"stopFireSound")&&Cod1ScriptSoundIndex(&sounds,CW_String(d,"stopFireSound"),&stop)!=COD1_SS_OK)||
    !GscTurretFactoryCurrent(&l)||!C1TSR14_Read(d,def+1,loop,stop,v->rifle,&weapon))goto fail;
 if(v->overrides&1)weapon.leftArc=v->arc[0];
 if(v->overrides&2)weapon.rightArc=v->arc[1];
 if(v->overrides&4)weapon.topArc=v->arc[2];
 if(v->overrides&8)weapon.bottomArc=v->arc[3];
 stage=3;
 pool=GscTurretFactoryFirstFree();
 if(pool<0||memcmp(&original,e,sizeof(original)))goto fail;
 r=gscFactoryTurrets+pool;memset(r,0,sizeof(*r));
 v->initial.time=level.time;
 if(!C1TS14_Construct(&weapon,&v->initial,&r->record,&r->spawn))goto fail;
 r->owner=owner;r->serial=++gscFactoryTurretSerial;r->program=v->program;
 r->session=gscTestSession;r->sessionId=v->session;r->present=1;
 l.row=r;l.owner=owner;l.serial=r->serial;
 e->model=NULL;e->s.modelindex=0;
 stage=4;
 if(!GscTurretFactoryLink(&l,def,d))goto fail;
 r->committed=1;gscFactoryTurretBusy=0;stage=5;
 if(G_Cod1TurretFactorySetModel(&owner,v->model,error,cap)!=1||!GscBspTurretCurrent(v)||
    !GscTurretFactoryCurrentRow(r,l.serial))goto fail;
 if(g_debugMove.integer)G_Printf("[BSP turret] owner=%u weapon=%s model=%d yaw=%.1f/%.1f pitch=%.1f/%.1f\n",
    owner.slot,d->name,r->modelIndex,r->record.yawMin,r->record.yawMax,r->record.pitchMin,r->record.pitchMax);
 return 1;
fail:
 if(r&&r->serial==l.serial&&G_Cod1EntitySameAllocation(&owner)){
  if(e->r.linked)trap_UnlinkEntity(e);
  if(G_Cod1EntitySameAllocation(&owner)){
   *e=original;
   e->r.linked=qfalse;trap_LinkEntity(e);
  }
  memset(r,0,sizeof(*r));
 }
 gscFactoryTurretBusy=0;
 G_Printf("[BSP turret] failed owner=%u weapon=%s stage=%d\n",owner.slot,v->weapon,stage);
 return 0;
}
static int GscBspTurretsStart(char*error,size_t cap){
 if(!gscOrdinaryBspSelected)return 1;
 for(unsigned i=0;i<gscBspTurretCount;i++){
  GscBspTurret v=gscBspTurrets[i];
  if(!GscBspTurretStart(&v,error,cap)){
   if(error&&cap&&!*error)snprintf(error,cap,"stationary weapon %s at entity %u refused",v.weapon,v.owner.slot);
   return 0;
  }
 }
 gscBspTurretCount=0;
 return 1;
}
