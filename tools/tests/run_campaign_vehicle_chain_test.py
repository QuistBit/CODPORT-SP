"""Follow the driver's trigger, turret_fire, fireTurret and damage across modules.

Use both Session VMs and the production GAME seat, linked player, weapon clock,
notify, dispatch, aim correction and volley code. Supply the physical trace hits
and the server shot sinks. The actual damage paths are covered by world_shot.
"""
from run_campaign_vehicle_seat_test import GAME, ROOT, run, source as seat_source, span

HOST = r"""
#include "bg_cod1_weapondef.h"
#include "g_cod1_damage_source.h"
#include "g_cod1_world_shot.h"
#include "cod1_native_start_origin.h"
#include "g_cod1_actor_read_phase.h"

static GscSession *gscTestSession;
static uint64_t gscTestId;
static int gscVehicleFramesSelected=1,gscTestBusy,gscTestStopRequested,gscTestCompleted;
static int launches,flashes,shortRays,longRays;
static void checkAimTrace(int active);
static int GscTestModuleReadCurrent(void){return gscTestBusy;}
static int GscMapTriggerSelected(void){return 1;}
static int G_Cod1DamageTableCurrent(uint64_t e){return e==51;}
int G_Cod1DamageSourceCapture(const struct gentity_s*e,cod1DamageSource_t*out){
 if(e!=g_entities+CAR||!G_Cod1EntitySameAllocation(&car))return 0;
 *out=(cod1DamageSource_t){COD1_DAMAGE_SOURCE_ENTITY,0,car};
 return 1;
}
int G_Cod1DamageSourceCurrent(const cod1DamageSource_t*s){
 return s->kind==COD1_DAMAGE_SOURCE_ENTITY&&GscVehicleRef(&s->entity,&car)&&G_Cod1EntitySameAllocation(&s->entity);
}
int trap_Cod1SpatialPointTrace(const cod1SpatialTraceQuery_t*q,trace_t*r){
 checkAimTrace(0);
 assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
 assert(q->passEntity[0]==CAR&&q->passEntity[1]==ENTITYNUM_NONE&&q->contentsMask==0x810211);
 assert(fabs(q->start[1]-16)<.001f&&fabs(q->end[1]-140)<.001f&&q->start[2]==40&&q->end[2]==40);
 ++shortRays;r->fraction=1;r->entityNum=ENTITYNUM_NONE;memcpy(r->endpos,q->end,12);
 return COD1_SPATIAL_OK;
}
int trap_Cod1LocationTrace(const cod1LocationTraceRequest_t*q,cod1LocationTraceResult_t*r){
 checkAimTrace(1);
 assert(q->version==COD1_LOCATION_TRACE_VERSION&&q->bytes==sizeof(*q));
 assert(q->mask==0x280e091&&!q->owner&&q->suppressedEntity==ENTITYNUM_NONE);
 assert(shortRays==longRays+1&&q->end[0]<-7000&&q->end[1]>7000);
 ++longRays;r->version=q->version;r->bytes=sizeof(*r);
 r->trace.fraction=1;r->trace.entityNum=ENTITYNUM_NONE;memcpy(r->trace.endpos,q->end,12);
 return COD1_SPATIAL_OK;
}
int trap_Cod1SpatialPointSight(const cod1SpatialTraceQuery_t*q,int previous,int*result){abort();return 0;}
@TAG_POINT@
@GUN@
@NOTIFY@
static uint64_t gscTestMapEpoch=51;
static void *gscMapTriggerBucket,*gscMapClockBucket;
enum {GSC_FRAME_NATIVE=1,GSC_FRAME_ACTORS=3,NATIVE_BEGIN=0,NATIVE_EXCLUSIVE=10};
static struct {
 int stage,nativeStage;
 uint64_t sessionId,generation;
 struct {struct {int stage;}q;} mapClock;
} gscFrameCursor;
@AIM_PHASE@
static void checkAimTrace(int active){
 cod1ActorReadPhase_t out={0},original;
 GscVehicleDriveLease*d=gscVehicleAimTrace;
 assert(!!d==active);
 if(!active){assert(!GscVehicleAimReadPhase(&out));return;}
 GscVehicleSessionFrame*c=d->frame->context;
 assert(!GscVehicleAimReadPhase(NULL)&&GscVehicleAimReadPhase(&out));
 assert(out.instance==gscTestSession&&out.session==gscTestId&&out.epoch==51&&
        out.now==level.time&&out.previousTime==level.time-50&&out.gameFrame==level.framenum&&
        out.generation==c->generation&&out.origin==level.time-out.logical&&
        out.nativeStage>NATIVE_EXCLUSIVE+GSC_FRAME_ACTORS);
 original=out;
 #define REFUSE(expr,restore) do{expr;assert(!GscVehicleAimReadPhase(&out));restore;assert(!memcmp(&out,&original,sizeof(out)));}while(0)
 REFUSE(++c->generation,--c->generation);
 REFUSE(++c->id,--c->id);
 REFUSE(++c->epoch,--c->epoch);
 REFUSE(++gscFrameCursor.sessionId,--gscFrameCursor.sessionId);
 REFUSE(++gscFrameCursor.stage,--gscFrameCursor.stage);
 REFUSE(++gscFrameCursor.nativeStage,--gscFrameCursor.nativeStage);
 REFUSE(++gscFrameCursor.generation,--gscFrameCursor.generation);
 REFUSE(++gscFrameCursor.mapClock.q.stage,--gscFrameCursor.mapClock.q.stage);
 REFUSE(gscMapClockBucket=c,gscMapClockBucket=NULL);
 REFUSE(gscMapTriggerBucket=c,gscMapTriggerBucket=NULL);
 REFUSE(++gscTestStopRequested,--gscTestStopRequested);
 REFUSE(++gscTestCompleted,--gscTestCompleted);
 REFUSE(++gscVehicleCancelled,--gscVehicleCancelled);
 REFUSE(++gscVehicles->driverBinding,--gscVehicles->driverBinding);
 REFUSE(++cod1PlayerBinding[0],--cod1PlayerBinding[0]);
 REFUSE(++cod1PlayerLife->receipt.completion,--cod1PlayerLife->receipt.completion);
 REFUSE(++g_clients[0].pers.cmd.serverTime,--g_clients[0].pers.cmd.serverTime);
 REFUSE(seatScript=0,seatScript=1);
 #undef REFUSE
 assert(GscVehicleAimReadPhase(&out)&&!memcmp(&out,&original,sizeof(out)));
}
#include "gsc_host/g_cod1_vehicle_fire.inc"

int G_Cod1WorldShotFire(const cod1WorldShot_t*s,char*b,size_t n){abort();return 0;}
int G_Cod1VehicleBarrel(const cod1WorldShot_t*s,int item,const float axis[3][3],const float start[3]){
 assert(item==1&&s->request->now_ms==level.time&&s->request->program==gscVehicles->program);
 assert(gscTestBusy&&!gscVehicleBusy&&gscVehicles->driver.epoch&&gscVehicles->record.fireTime<=0);
 assert(fabs(start[1]-140)<.001f&&axis[0][0]<-.17f&&axis[0][1]>.98f);
 assert(launches==flashes&&level.time==850+launches*200);
 ++launches;return C1WSPost(s,SH_DAMAGE,&dummy,9);
}
int G_Cod1VehicleFireEvent(const cod1WorldShot_t*s,int item,int event,const C1VFire14Muzzle*m,int count){
 assert(count==1&&item==1&&event==0x9f&&launches==flashes+1);
 assert(fabs(m->origin[1]-140)<.001f&&fabs(m->axis[0][0])<.001f&&m->axis[0][1]>.9999f);
 ++flashes;return C1WSPost(s,SH_CHECK,NULL,0);
}
@DISPATCH@
static int damage(void*u,const GscDamageRequest*q,GscDamageGate g,uintptr_t token){abort();return 0;}
static int shoot(uint64_t generation){
 GscVehicleMethodRequest request={0};
 GscVehicleMethodLease l={0};
 GscVehicleDriveLease drive={0};
 GscVehicleSessionFrame clock={0};
 int ok;
 clock.session=gscTestSession;clock.id=gscTestId;clock.epoch=51;clock.now=level.time;clock.generation=generation;
 l.row=gscVehicles;l.expected=*gscVehicles;l.time=level.time;l.health=400;l.current=GscVehicleSessionCurrent;
 l.input=&request;l.q=request;l.context=&clock;l.epoch=51;drive.frame=&l;
 gscFrameCursor.stage=GSC_FRAME_NATIVE;gscFrameCursor.sessionId=gscTestId;
 gscVehicleBusy=1;
 ok=GscVehicleDriverWeapon(&drive,GscVehicleSessionNote,&clock)&&GscVehicleAimFrame(&drive,GscVehicleSessionNote,&clock);
 checkAimTrace(0);
 gscVehicleBusy=0;
 return ok;
}
static int checkSeat(void*u,const GscEntityRef*q,int t,char*e,size_t n,int(*f)(void*),void*c){
 assert(f(c)&&G_Cod1EntitySameAllocation(q)&&events<4);
 if(!events)assert(level.time==800&&q->slot==CAR&&gscVehicles->driver.epoch&&!flashes);
 else if(events<3)assert(q->slot==DUMMY&&gscVehicles->driver.epoch&&flashes==events&&
                         gscVehicles->record.fireTime==150&&level.time==850+(events-1)*200);
 else assert(level.time==1150&&q->slot==DUMMY&&!gscVehicles->driver.epoch&&flashes==2);
 ++events;return 1;
}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/trip.gsc"))
  text="main(){p=getent(\"p\",\"targetname\");m=getent(\"m\",\"targetname\");d=getent(\"d\",\"targetname\");"
       "m thread maps\\gun::listen(p);d thread maps\\target::watch(m,p);wait .05;m useBy(p);wait .35;d useBy(p);wait .1;}";
 if(!strcmp(path,"maps/gun.gsc"))
  text="listen(p){self waittill(\"trigger\",actor);who=self getVehicleOwner();"
       "if(actor==p&&who==p&&self isTurretReady())self locklightvis();"
       "for(i=0;i<2;i++){self waittill(\"turret_fire\");if(self isTurretReady())self maps\\shot::fire();}}";
 if(!strcmp(path,"maps/shot.gsc"))text="fire(){self fireTurret();}";
 if(!strcmp(path,"maps/target.gsc"))
  text="watch(m,p){for(i=0;i<2;i++){self waittill(\"damage\",amount,who);"
       "if(amount==9&&who==m&&!m isTurretReady())self locklightvis();}"
       "self waittill(\"trigger\",again);if(again==p&&!isdefined(m getVehicleOwner()))self locklightvis();}";
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
"""
END = r"""
 GscDamageHost dh={s,damage};
 GscShotHost sh={s,GscTestShotDispatch};
 C1V14Definition *d=gscVehicleBank.definitions;
 d->turretVertSpanUp=d->turretVertSpanDown=70;d->turretHorizSpanLeft=d->turretHorizSpanRight=180;
 d->turretRotRate=120;d->maxBodyPitch=3;
 gscTestSession=s;gscVehicles->weaponHash=cwDefs->hash;launches=flashes=shortRays=longRays=0;
 MUST(gsc_session_select_damage(s,&dh)&&gsc_session_select_magicbullet(s,&sh));
 MUST(gsc_session_load(s,"maps/trip.gsc",1,&id,error,sizeof(error)));
 gscTestId=id;
 program=gsc_session_prepared_program_identity(s,id);MUST(program);
 gscVehicles[0].program=gscVehicles[1].program=program;
 if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
 MUST(gsc_session_start(s,id,level.time,error,sizeof(error)));
 for(int i=1;i<=10;i++){
  level.previousTime=level.time;level.time+=50;level.framenum++;
  MUST(gsc_session_r237_frame_begin(s,id,level.time,&generation,error,sizeof(error)));
  if(i>=3&&i<=7){
   g_clients[0].pers.cmd.buttons=BUTTON_ATTACK;
   MUST(shoot(generation));
   MUST(gscVehicles->record.fireTime==(i==3||i==7?0:(6-i)*50));
   MUST(launches==(i>3)&&flashes==launches&&events==1+launches);
  }
  gscTestBusy=1;
  MUST(gsc_session_r237_run_current_bucket(s,id,generation,error,sizeof(error)));
  MUST(gsc_session_r237_advance_exclusive(s,id,generation,error,sizeof(error)));
  gscTestBusy=0;
  MUST(G_Cod1PlayerLinkEndFrame(g_entities));
  if(i==2)MUST(events==1&&g_clients[0].ps.cod1LinkMode==1);
  if(i==3||i==7)MUST(gscVehicles->record.fireTime==150&&events==(i==3?2:3));
 }
 MUST(activities==2&&events==4&&!g_clients[0].ps.cod1LinkMode);
 MUST(launches==2&&flashes==2&&shortRays==5&&longRays==5&&!gscVehicles->record.barrelPair);
 MUST(gsc_session_destroy(s,error,sizeof(error)));
 printf("PASS mode=%d linked trigger -> 2 turret_fire -> fireTurret -> damage, 3 cooldown frames, exit\n",stack);
}
static int replace(void*u,int item,const C1VFire14Muzzle*m,int(*current)(void*),void*c){
 assert(current(c)&&item==1&&u==&man);
 if(launches)cod1PlayerBinding[0]++;
 else cod1PlayerLife->receipt.completion++;
 ++launches;return 1;
}
static int noFlash(void*u,int item,int event,const C1VFire14Muzzle*m,int count,int(*current)(void*),void*c){
 abort();return 0;
}
static void interruption(void){
 GscVehicleShotHost h={&man,alive,replace,noFlash};
 launches=0;
 for(int i=0;i<2;++i){
  char error[128]={0};
  setup(17);gscVehicles->weaponHash=cwDefs->hash;assert(toggle(car,man));
  assert(!GscVehicleDischarge(&car,17,&h,error,sizeof(error))&&!gscVehicleShot);
  assert(launches==i+1&&!gscVehicles->record.fireTime&&!gscVehicles->record.barrelPair);
 }
 puts("PASS replacement after launch keeps the launch and refuses flash and cooldown");
}
int main(void){
 const char text[]="WEAPONFILE\\weaponType\\bullet\\fireTime\\0.15\\damage\\9";
 cwCount=1;
 assert(CW_Parse(cwDefs,"testgun",text,(int)strlen(text))>=0);
 trial(0);trial(1);interruption();return 0;
}
"""


def source():
    def read(name):
        return (GAME / f"gsc_host/g_cod1_{name}.inc").read_text(encoding="utf-8")

    original = seat_source()
    common = "#define COD1_WEAPONDEF_IMPLEMENTATION\n" + original[:original.index("static int checkSeat(")]
    frames = read("vehicle_frame")
    gun = span(frames, '#include "../bg_cod1_vehicle_aim14.h"', 'static int GscVehicleFrameOne(')
    gun = gun.replace('../bg_cod1_vehicle_aim14.h', 'bg_cod1_vehicle_aim14.h')
    gun = gun.replace('"g_cod1_vehicle_driver_weapon.inc"', '"gsc_host/g_cod1_vehicle_driver_weapon.inc"')
    notes = span(read("native_thread_frame"), "typedef struct {GscSession*session;uint64_t id,epoch,generation;int now;}",
                 '#include "g_cod1_map_clock_driver.inc"')
    aim = span(read("native_thread_frame"), "static int GscVehicleAimReadPhase(",
               "int G_Cod1GscActorReadPhase(")
    dispatch = (ROOT / "src/game/gsc_host/g_cod1_damage_command.inc").read_text(encoding="utf-8")
    a = dispatch.rindex("typedef struct {", 0, dispatch.index("} C1ShotCommand;"))
    return "\n".join((
        common,
        HOST.replace("@TAG_POINT@", span(frames, "static int GscVehicleTagPoint(", "/* 3F590"))
            .replace("@GUN@", gun).replace("@NOTIFY@", notes).replace("@AIM_PHASE@", aim)
            .replace("@DISPATCH@", dispatch[a:dispatch.index("static int GscTestSelectScriptDamage(", a)]),
        span(original, "static void trial(int stack){", ' MUST(gsc_session_load(s,"maps/trip.gsc"'),
        END,
    ))


if __name__ == "__main__":
    run(source)
