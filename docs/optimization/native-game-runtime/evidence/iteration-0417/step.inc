static unsigned signals,wakes,postSteps,pauses;
static int notifyChecked(GscSession *s,uint64_t serial,const GscEntityRef *q,const char *name,
        const GscEventValue *ev,size_t count,int *woke,char *err,size_t cap){
    int tick=(level.time-17000)/50;
    int ok=gsc_session_notify_entity_with_payload(s,serial,q,name,ev,count,woke,err,cap);
    CHECK(ok&&count==1&&ev->kind==GSC_EVENT_STRING&&!strcmp(name,"scriptedanimdone"));
    CHECK((tick==99&&!strcmp(ev->string,"detach player"))||(tick==134&&!strcmp(ev->string,"end")));
    ++signals;wakes+=*woke;
    printf("notify tick=%d slot=%u payload=%s woken=%d\n",tick,q->slot,ev->string,*woke);
    return ok;
}
static int currentChecked(GscSession *s,uint64_t serial,uint64_t generation,char *err,size_t cap){
    ++postSteps;
    printf("current tick=%d signals=%u wakes=%u\n",(level.time-17000)/50,signals,wakes);
    return gsc_session_r237_run_current_bucket(s,serial,generation,err,cap);
}
#define gsc_session_notify_entity_with_payload notifyChecked
#define gsc_session_r237_run_current_bucket currentChecked
#include "gsc_host/g_cod1_entity_playback.inc"
#undef gsc_session_notify_entity_with_payload
#undef gsc_session_r237_run_current_bucket
#include "g_cod1_native_thread_frame_policy.h"
#include "gsc_host/g_cod1_vm_profile53.h"
static int gscVehicleFramesSelected=1,gscTestCompleted;
static uint64_t gscVehicleBankEpoch;
static int GscTestNativeFrameError(char *err,size_t cap,const char *why){
    fprintf(stderr,"frame failure: %s\n",why);return 0;
}
#define GscVehicleFrames(a,b,c,d,e) b(c)
#define GscTurretFactoryFrames(a,b,c) b(c)
#include "driver.inc"
#undef GscVehicleFrames
#undef GscTurretFactoryFrames
