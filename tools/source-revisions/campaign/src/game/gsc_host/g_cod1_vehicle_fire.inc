/* GAME 40750. The statement owns the shooter. The trace and projectile
 * services receive a synchronous check on that same allocation. Do not
 * hold the vehicle constructor lock while tracing other vehicles. */
#include "../bg_cod1_vehicle_fire14.h"
typedef struct {
 void *user;
 int (*current)(void*);
 int (*shoot)(void*,int,const C1VFire14Muzzle*,int(*)(void*),void*);
 int (*emit)(void*,int,int,const C1VFire14Muzzle*,int,int(*)(void*),void*);
} GscVehicleShotHost;
typedef struct {
 GscVehicleRow *row,before;
 const GscEntityRef *owner;
 const GscVehicleShotHost *input;
 GscVehicleShotHost host;
 C1V14Definition definition;
 const cwDef_t *weapon;
 int now,frame,health,index,checking,failed;
 uint64_t pose;
} GscVehicleShot;
static GscVehicleShot *gscVehicleShot;
static int GscVehicleShotLive(const GscVehicleShot*s){
 const GscVehicleRow *r=&s->before;
 return s==gscVehicleShot&&!s->failed&&!gscVehicleBusy&&!gscVehicleCancelled&&
        level.time==s->now&&level.framenum==s->frame&&!level.spawning&&!level.restarted&&
        !memcmp(s->input,&s->host,sizeof(s->host))&&GscVehicleRef(s->owner,&r->owner)&&
        !memcmp(s->row,r,sizeof(*r))&&r->owner.epoch==gscVehicleBankEpoch&&
        r->owner.epoch==G_Cod1EntityMapEpoch()&&(unsigned)s->index<gscVehicleBank.count&&
        !memcmp(gscVehicleBank.definitions+s->index,&s->definition,sizeof(s->definition))&&
        GscVehiclePreparedAtHealth(s->row,s->health)&&GscVehicleSeatProof(r,NULL,NULL)&&GscVehicleWeaponReady(r)&&
        CW_Get(r->weaponItem-1)==s->weapon&&s->weapon->hash==r->weaponHash;
}
static int GscVehicleShotCurrent(void*ctx){
 GscVehicleShot*s=ctx;int ok;
 if(!s||s!=gscVehicleShot)return 0;
 if(s->checking||!GscVehicleShotLive(s)){s->failed=1;return 0;}
 s->checking=1;
 ok=s->host.current(s->host.user)==1&&GscVehicleShotLive(s);
 s->checking=0;
 if(!ok)s->failed=1;
 return ok;
}
static int GscVehicleShotTag(GscVehicleShot*s,int tag,cod1ScriptTagResult_t*out){
 const GscVehicleRow *r=&s->before;
 if((unsigned)tag>=C1VT14_COUNT||r->record.tags[tag]<0||!GscVehicleShotCurrent(s)||
    GscVehicleDObjTag(r,gscVehicleTagName[tag],r->record.tags[tag],out)!=1||
    !GscVehicleShotCurrent(s)||!out->frame||(s->pose&&out->frame!=s->pose))return 0;
 s->pose=out->frame;
 return 1;
}
static int GscVehicleDischarge(const GscEntityRef*owner,uint64_t program,
                                const GscVehicleShotHost*h,char*error,size_t cap){
 GscVehicleShot s={0};
 C1VFire14Plan plan;
 cod1ScriptTagResult_t matrix={0};
 C1VFire14Muzzle muzzle[2],sent[2],flash[2];
 C1V14Jolt recoil;
 GscVehicleRow *r;
 int i,ok=0,fireTime;
 const char*why="vehicle or weapon is unavailable";
 if(gscVehicleShot){gscVehicleShot->failed=1;return 0;}
 if(!owner||!program||!h||!h->shoot||!h->emit||!h->current||(cap&&!error)||
    gscVehicleBusy||gscVehicleCancelled||!(r=GscVehicleFind(owner))||
    !GscVehicleCommitted(r,owner,r->serial)||r->deleteAttempted||r->program!=program||
    (unsigned)r->record.definition>=gscVehicleBank.count||gscVehicleBank.count>C1V14_DEFINITIONS||
    !GscVehiclePrepared(r))return 0;
 s.row=r;s.before=*r;s.owner=owner;s.input=h;s.host=*h;s.health=GscVehicleHealth(r);
 s.now=level.time;s.frame=level.framenum;s.index=r->record.definition;
 s.definition=gscVehicleBank.definitions[s.index];
 if(s.health<=0){why="vehicle is dead";goto done;}
 if(r->weaponItem<=0||!GscVehicleWeaponReady(r)||!(s.weapon=CW_Get(r->weaponItem-1)))goto done;
 if(strcmp(CW_String(s.weapon,"weaponType"),"bullet")&&
    strcmp(CW_String(s.weapon,"weaponType"),"projectile")){
  why="turret needs a bullet or projectile weapon";goto done;
 }
 fireTime=(int)CW_Number(s.weapon,"fireTime");
 gscVehicleShot=&s;
 why="barrel pose is unavailable";
 if(!C1VFire14_Plan(&s.definition,&s.before.record,&plan)||
    !GscVehicleShotTag(&s,C1VT14_BARREL,&matrix)||
    !C1VFire14_Recoil(&s.definition,&s.before.record,matrix.matrix,&recoil))goto done;
 for(i=0;i<plan.count;i++){
  why="flash pose is unavailable";
  if(!GscVehicleShotTag(&s,plan.first+i,&matrix)||
     !C1VFire14_Resolve(&s.before.record,matrix.matrix,s.before.driver.epoch!=0,plan.count,muzzle+i,flash+i))goto done;
  sent[i]=muzzle[i];
  why="shot delivery failed";
  if(s.host.shoot(s.host.user,s.before.weaponItem,sent+i,GscVehicleShotCurrent,&s)!=1||
     memcmp(sent+i,muzzle+i,sizeof(*sent))||!GscVehicleShotCurrent(&s))goto done;
 }
 /* Aim correction changes the ballistic launch. The visible event stays
  * on the physical flash pose captured before that shot. */
 memcpy(sent,flash,plan.count*sizeof(*sent));
 why="fire event delivery failed";
 if(s.host.emit(s.host.user,s.before.weaponItem,plan.event,sent,plan.count,GscVehicleShotCurrent,&s)!=1||
    memcmp(sent,flash,plan.count*sizeof(*sent))||!GscVehicleShotCurrent(&s))goto done;
 /* A failed second flash or event retains previously delivered shots.
  * Only a full volley writes recoil, the timer and the alternate pair. */
 r->record.jolt=recoil;r->record.fireTime=fireTime;
 r->record.barrelPair=!s.before.record.barrelPair;
 ok=1;
done:
 gscVehicleShot=NULL;
 if(!ok&&cap&&!error[0])GscTestError(error,cap,why);
 return ok;
}
