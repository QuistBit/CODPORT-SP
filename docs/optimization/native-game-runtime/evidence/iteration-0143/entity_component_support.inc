/* Unrelated donor movement/type branches are outside this ordinary turret
 * fixture and fail if reached. Main routing/readback/RunThink are actual. */
#include "entity_phase_enum.inc"
static int g_frameSliceStage,g_frameSliceTime,g_frameSliceEntity;
#include "sound_read_phase.inc"
void trap_UnlinkEntity(gentity_t*e){(void)e;check(0,"unexpected retired-event unlink leaf");}
void QDECL G_Error(const char*f,...){(void)f;fixtureFatal++;}
void BG_EvaluateTrajectory(const trajectory_t*t,int now,vec3_t out){(void)t;(void)now;(void)out;check(0,"unexpected parent trajectory leaf");}
void G_RunMissile(gentity_t*e){(void)e;check(0,"unexpected missile leaf");}
void G_RunSpit(gentity_t*e){(void)e;check(0,"unexpected spit leaf");}
void G_RunItem(gentity_t*e){(void)e;check(0,"unexpected item leaf");}
void G_RunMover(gentity_t*e){(void)e;check(0,"unexpected mover leaf");}
void G_RunClient(gentity_t*e){(void)e;check(0,"unexpected player leaf");}
int G_Cod1ScriptMotionFrame(gentity_t*e){(void)e;return 0;}
int G_Cod1EntityLinkRunEntity(gentity_t*e){(void)e;return 1;}
#include "entity_phase_production.inc"
qboolean G_Script_ScriptRun(gentity_t*e){(void)e;return qfalse;}
void G_Cod1SpawnPointThink(gentity_t*e){(void)e;check(0,"unexpected spawnpoint leaf");}
#include "donor_think_production.inc"
#include "entity_router_production.inc"
static void fixture_donor(gentity_t*e){(void)e;fixtureDonor++;}
static void fixture_entity_phase(int now,int frame){
 g_frameSliceStage=G_FRAME_ENTITIES;g_frameSliceTime=now;g_frameSliceEntity=MAX_CLIENTS;
 level.framenum=frame;level.previousTime=now-50;level.time=now;
 view.last_host_ms=now;view.logical_ms=now-view.origin_host_ms;view.busy=0;
 fixtureFatal=fixtureDonor=fixtureDrops=0;gscTestBusy=gscVehicleFramesSelected=0;
}
