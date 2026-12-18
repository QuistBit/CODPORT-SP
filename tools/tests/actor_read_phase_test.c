/* Actual GAME receipt validator; Session timing/view are authored pure leaves. */
#include "../../src/game/g_local.h"
#include "../../src/game/cod1_gsc/gsc_session.h"
#include "../../src/game/g_cod1_actor_read_phase.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"phase failure line %d\n",__LINE__);exit(1);}}while(0)
level_locals_t level;
static GscSession *gscTestSession;
static uint64_t gscTestId,epoch;
static int gscTestStopRequested,gscTestCompleted,selected,snapshotReady,viewReady;
static GscSessionSnapshot snapshot;
static GscR237FrameView view;
static unsigned char instance[2];
uint64_t G_Cod1EntityMapEpoch(void){return epoch;}
int gsc_session_r237_frame_buckets_selected(const GscSession*s){return s&&selected;}
int gsc_session_timing(const GscSession*s,GscSessionTiming*out){
 if(!s||!out||!snapshotReady)return 0;
 memset(out,0,sizeof(*out));out->session_id=snapshot.session_id;
 out->origin_host_ms=snapshot.origin_host_ms;out->last_host_ms=snapshot.last_host_ms;
 out->state=snapshot.state;out->busy=snapshot.busy;out->logical_ms=snapshot.logical_ms;
 out->has_error=snapshot.error[0]!=0;return 1;
}
int gsc_session_r237_frame_view(const GscSession*s,uint64_t id,GscR237FrameView*out){if(!s||!id||!viewReady)return 0;*out=view;return 1;}
#include "read_phase_actual.inc"
static void reset(void){
 memset(&snapshot,0,sizeof(snapshot));memset(&view,0,sizeof(view));memset(&level,0,sizeof(level));memset(&gscFrameCursor,0,sizeof(gscFrameCursor));
 gscTestSession=(GscSession*)instance;gscTestId=9;epoch=77;gscTestStopRequested=gscTestCompleted=0;selected=snapshotReady=viewReady=1;
 level.time=1000;level.previousTime=950;level.framenum=20;
 snapshot.session_id=9;snapshot.state=GSC_SESSION_RUNNING;snapshot.busy=1;snapshot.origin_host_ms=950;snapshot.last_host_ms=1000;snapshot.logical_ms=50;
 view.frame_open=1;view.frame_generation=1;view.host_now_ms=50;
 gscFrameCursor.stage=GSC_FRAME_NATIVE;gscFrameCursor.nativeStage=NATIVE_TRIGGERS;gscFrameCursor.sessionId=9;gscFrameCursor.generation=1;
}
int main(void){unsigned i;cod1ActorReadPhase_t out,before,first;reset();CHECK(G_Cod1GscActorReadPhase(&first)&&first.now==1000&&first.previousTime==950&&first.logical==50&&first.instance==gscTestSession);
 CHECK(first.nativeStage==NATIVE_TRIGGERS&&first.epoch==epoch&&first.session==gscTestId);
 CHECK(!G_Cod1GscActorReadPhase(NULL));
 for(i=NATIVE_GOALS;i<=NATIVE_EXCLUSIVE;i++){
  reset();gscFrameCursor.nativeStage=(int)i;
  CHECK(G_Cod1GscActorReadPhase(&out));
  CHECK(out.nativeStage==(int)i&&out.generation==first.generation&&out.gameFrame==level.framenum);
  CHECK(out.instance==first.instance&&out.session==first.session&&out.epoch==first.epoch);
  CHECK(out.origin==first.origin&&out.now==first.now&&out.logical==first.logical&&out.previousTime==first.previousTime);
 }
 for(i=0;i<26;i++){
  reset();memset(&out,0x6d,sizeof(out));before=out;
  switch(i){case 0:gscTestSession=NULL;break;case 1:gscTestId=0;break;case 2:gscTestStopRequested=1;break;case 3:gscTestCompleted=1;break;case 4:level.spawning=1;break;case 5:level.restarted=1;break;case 6:gscFrameCursor.stage=GSC_FRAME_POST;break;case 7:gscFrameCursor.nativeStage=NATIVE_BEGIN;break;case 8:gscFrameCursor.sessionId++;break;case 9:gscFrameCursor.generation=0;break;case 10:epoch=0;break;case 11:selected=0;break;case 12:snapshotReady=0;break;case 13:snapshot.session_id++;break;case 14:snapshot.state=GSC_SESSION_COMPLETED;break;case 15:snapshot.busy=0;break;case 16:snapshot.error[0]='x';break;case 17:snapshot.origin_host_ms=-1;break;case 18:snapshot.last_host_ms--;break;case 19:snapshot.logical_ms--;break;case 20:viewReady=0;break;case 21:view.frame_open=0;break;case 22:view.frame_generation++;break;case 23:view.host_now_ms--;break;case 24:gscFrameCursor.generation++;break;
   case 25:gscFrameCursor.nativeStage=NATIVE_EXCLUSIVE+1;break;
  }
  CHECK(!G_Cod1GscActorReadPhase(&out)&&!memcmp(&out,&before,sizeof(out)));
 }
 reset();gscTestSession=(GscSession*)(instance+1);CHECK(G_Cod1GscActorReadPhase(&out)&&memcmp(&out,&first,sizeof(out)));
 printf("ACTOR_READ_PHASE_RESULT cases=%d stages=%d rejected_output_unchanged=1 instance_identity=1\n",
  28+(NATIVE_EXCLUSIVE-NATIVE_TRIGGERS+1),NATIVE_EXCLUSIVE-NATIVE_TRIGGERS+1);return 0;
}
