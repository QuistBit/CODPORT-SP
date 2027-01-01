"""Check keyboard seat entry and exit with the real link host and both script VMs."""
from run_campaign_vehicle_seat_test import run, source as seat_source, span


HOST = r"""
static GscSession *gscTestSession;
static uint64_t gscTestId,gscTestMapEpoch=51;
static int gscVehicleFramesSelected=1,gscOrdinaryBspSelected=1;
static int gscTestBusy,gscTestStopRequested,gscTestCompleted,mapClosed;
static int GscVehicleMapCurrent(uint64_t e){return e==51&&!mapClosed;}
static int GscVehicleDeleteInProgress(void){return 0;}
int G_Cod1GscNativeCampaignActive(void){return 1;}
#define G_Printf(...) ((void)0)
#include "gsc_host/g_cod1_vehicle_activate.inc"

static void enabled(int state){
 g_entities[CAR].spawnflags=gscVehicles->spawnFlags=state;
 g_entities[CAR].r.contents=GscVehicleContents(state);
}
static void stale(void){
 char error[128]={0};
 for(int i=0;i<19;i++){
  setup(17);GscVehicleKeyReset();mapClosed=gscTestBusy=0;seatScript=0;
  gscTestSession=(GscSession*)&man;gscTestId=47;gscTestMapEpoch=51;
  assert(!G_Cod1VehicleUseKey(&man,&car,1)&&!G_Cod1VehicleUseKey(&man,NULL,1));
  enabled(1);
  assert(G_Cod1VehicleUseKey(&man,&car,0)&&!gscVehiclePendingKey.id);
  assert(G_Cod1VehicleUseKey(&man,&car,1)&&!G_Cod1VehicleUseKey(&man,&car,1));
  gscTestBusy=seatScript=1;
  level.previousTime=level.time;level.time+=50;level.framenum++;
  switch(i){
  case 0: level.previousTime++;break;
  case 1: level.framenum++;break;
  case 2: gscTestId++;break;
  case 3: gscTestMapEpoch++;break;
  case 4: cod1PlayerLife->receipt.completion++;break;
  case 5: gscVehicles->serial++;break;
  case 6: gscVehicles->program++;break;
  case 7: gscVehicles->broken=1;break;
  case 8: gscVehicles->deleteAttempted=1;break;
  case 9: enabled(0);break;
  case 10: g_clients[0].ps.origin[0]++;break;
  case 11: g_entities[CAR].health=0;break;
  case 12: g_entities[0].health=0;break;
  case 13: gscVehicles->driverBlocked=1;break;
  case 14: g_clients[0].ps.pm_flags|=PMF_COD1_PRONE;break;
  case 15: mapClosed=1;break;
  case 16: GscVehicleKeyReset();break;
  case 17: g_clients[0].ps.grenadeTimeLeft=100;break;
  case 18: g_clients[0].ps.weaponDelay=25;break;
  }
  assert(!G_Cod1VehicleUseKey(&man,&car,1));
  assert(GscVehicleKeyFlush(error,sizeof(error))&&!gscVehiclePendingKey.id&&!gscVehicleManualSeat.binding);
  assert(!activities&&!events&&!gscVehicles->driver.epoch&&!readsAt);
 }
 mapClosed=gscTestBusy=0;
 setup(17);enabled(1);assert(toggle(car,man));
 seatScript=0;assert(!G_Cod1VehicleUseKey(&man,NULL,1));seatScript=1;
 assert(toggle(car,man));
 puts("PASS 19 stale or cancelled keys including live grenades and forced ride protection");
}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=
  "main(){p=getent(\"p\",\"targetname\");m=getent(\"m\",\"targetname\");d=getent(\"d\",\"targetname\");"
  "m waittill(\"trigger\",actor);who=m getVehicleOwner();"
  "if(actor==p&&who==p&&m isTurretReady())m locklightvis();"
  "m waittill(\"trigger\",again);if(again==p&&!isdefined(m getVehicleOwner()))d locklightvis();}";
 if(strcmp(path,"maps/trip.gsc"))return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
"""

KEYS = r"""
 gscTestSession=s;gscTestId=id;GscVehicleKeyReset();enabled(1);
 gscVehicleBank.definitions[0].type=4;
 for(int i=1;i<=5;i++){
  seatScript=0;
  if(i==2){
   MUST(G_Cod1VehicleUseKey(&man,&car,1));
   MUST(!gscVehicles->driver.epoch&&!events);
  }
  if(i==3){
   MUST(!G_Cod1VehicleUseKey(&man,&dummy,1));
   gscVehicles->driverBlocked=1;MUST(!G_Cod1VehicleUseKey(&man,NULL,1));
   gscVehicles->driverBlocked=0;
   MUST(G_Cod1VehicleUseKey(&man,NULL,1));
  }
  level.previousTime=level.time;level.time+=50;level.framenum++;
  gscTestBusy=seatScript=1;
  MUST(GscVehicleKeyFlush(error,sizeof(error))&&!gscVehiclePendingKey.id);
  MUST(GscVehicleKeyFlush(error,sizeof(error)));
  MUST(gsc_session_r237_frame_begin(s,id,level.time,&generation,error,sizeof(error)));
  MUST(gsc_session_r237_run_current_bucket(s,id,generation,error,sizeof(error)));
  MUST(gsc_session_r237_advance_exclusive(s,id,generation,error,sizeof(error)));
  gscTestBusy=0;
  MUST(G_Cod1PlayerLinkEndFrame(g_entities));
  if(i==2)MUST(events==1&&g_clients[0].ps.cod1LinkMode==1&&gscVehicleManualSeat.binding);
 }
 MUST(activities==2&&events==2&&!g_clients[0].ps.cod1LinkMode&&!gscVehicleManualSeat.binding);
 MUST(gsc_session_destroy(s,error,sizeof(error)));
 printf("PASS mode=%d two USE edges, trigger waiters, live gunner and exit\n",stack);
}
int main(void){stale();trial(0);trial(1);return 0;}
"""


def source():
    seat = seat_source()
    start = seat.index("static int checkSeat(")
    return "\n".join((
        seat[:start],
        span(seat[start:], "static int checkSeat(", "static int script("),
        HOST,
        span(seat, "static void trial(int stack){", " for(int i=1;i<=5;i++){"),
        KEYS,
    ))


if __name__ == "__main__":
    run(source)
