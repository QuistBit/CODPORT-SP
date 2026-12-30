/* An in-VM SHOOT borrows the exact factory row. Its model, link pose,
 * definition, map and time must survive every trace and event callback. */
int G_Cod1ScriptedTurretShoot(const cod1TurretFire_t*,const GscTurretRequest*,GscTurretReply*,
 char*,size_t,int(*)(void*),void*,uint32_t*);
static int GscMapEventFactory(const GscEntityRef*ref,int frame,int previous){
 const GameNativeTurretScope*op=gameNativeTurret;
 return op&&op->factorySerial&&frame==level.framenum&&previous==level.previousTime&&
  GscTurretFactoryThreadCurrent(ref,op->factorySerial)&&!G_Cod1TurretPlacedOwner(ref)&&
  G_Cod1EntityHost()->validate(NULL,ref)==1;
}
int G_Cod1TurretFactoryFiring(const GscEntityRef*ref,unsigned team){
 const GameNativeTurretScope*op=gameNativeTurret;
 const GscTurretFactoryRow*r=GscTurretFactoryFind(ref);
 return r&&op&&op->placed==GscMapEventFactory&&op->original.kind==GSC_TURRET_SHOOT&&
  GscVehicleRef(ref,&op->original.entity)&&team>=1&&team<=3&&team==(unsigned)r->record.team&&
  GscNativeTurretScopeCurrent(gameNativeTurret)&&gscFactoryTurretBusy&&!gscFactoryTurretCancelled;
}
typedef struct {
 GscTurretFactoryRow*row,before;
 gentity_t body;
 int(*current)(void*);
 void*ctx;
} C1FactoryFireCall;
static int GscFactoryFireCurrent(void*ctx){
 const C1FactoryFireCall*c=ctx;
 return c->current(c->ctx)==1&&gscFactoryTurretBusy&&!gscFactoryTurretCancelled&&
  !memcmp(c->row,&c->before,sizeof(c->before))&&
  !memcmp(g_entities+c->before.owner.slot,&c->body,sizeof(c->body));
}
static int GscFactoryShoot(GscTurretFactoryRow*r,const GscTurretRequest*q,GscTurretReply*out,
 char*error,size_t size,int(*current)(void*),void*ctx){
 cod1TurretFire_t fire={0};
 C1FactoryFireCall c;
 const cwDef_t*d=r->resource;
 uint32_t flags=0;
 int ok=0;
 double ms;
 if(gscFactoryTurretBusy||!current(ctx)||!r->modelIndex||!r->serial||!d||
    !r->record.inuse||r->shotSerial>=INT_MAX||strcmp(CW_String(d,"weaponType"),"bullet")||
    strcmp(CW_String(d,"weaponClass"),"turret")||CW_Number(d,"rifleBullet")!=1||
    r->spawn.damage<=0||r->spawn.damage>10000||CW_Number(d,"damage")!=r->spawn.damage)return 0;
 ms=CW_Number(d,"fireTime");
 if(!(ms>=1&&ms<=10000)||ms!=(int)ms)return 0;
 c.row=r;c.before=*r;c.body=g_entities[r->owner.slot];c.current=current;c.ctx=ctx;
 fire.step.owner=r->owner;fire.step.target=r->target;fire.step.resource=r->modelResource;
 fire.step.pool=(int)(r-gscFactoryTurrets);fire.step.modelIndex=r->modelIndex;
 fire.step.record=r->record;fire.step.tracking=r->tracking;
 fire.damage=r->spawn.damage;fire.accuracy=r->record.accuracy;fire.serial=r->shotSerial;
 fire.fireMs=(int)ms;fire.rifle=1;
 gscFactoryTurretBusy=1;gscFactoryTurretCancelled=0;
 if(GscFactoryFireCurrent(&c)&&G_Cod1ScriptedTurretShoot(&fire,q,out,error,size,
    GscFactoryFireCurrent,&c,&flags)&&GscFactoryFireCurrent(&c)){
  ++r->shotSerial;
  r->tracking.flags=flags;r->record.flags=(int32_t)flags;
  r->record.soundMsec=3*fire.fireMs;
  fire.step.record=r->record;fire.step.tracking=r->tracking;
  G_Cod1ScriptedTurretSample(&fire.step);
  ok=1;
 }
 gscFactoryTurretBusy=0;
 return ok;
}
