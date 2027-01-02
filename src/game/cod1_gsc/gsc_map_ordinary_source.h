#ifndef GSC_MAP_ORDINARY_SOURCE_H
#define GSC_MAP_ORDINARY_SOURCE_H
#include <stddef.h>
/* Stable VM/GAME dispatch keys, independent of ATR indices and state IDs.
 * Source 4 belongs exclusively to the scripted record controller. */
enum { GSC_MAP_COMBAT = 5, GSC_MAP_REACQUIRE = 6, GSC_MAP_COVER_FIRST = 7, GSC_MAP_COVER_LAST = 16,
       GSC_MAP_DEATH = 17, GSC_MAP_PAIN = 18, GSC_MAP_CUSTOM = 19 };
/* Positive results of a closed campaign MAIN visit. Only the death
 * source can hand its finished animation back to GAME for conversion. */
enum { GSC_MAP_MAIN_RUNNING=1, GSC_MAP_MAIN_BODY=2, GSC_MAP_OVERLAY_ENDED=3, GSC_MAP_PAIN_ENDED=GSC_MAP_OVERLAY_ENDED };
/* The ten cover roots are consecutive in the Actor script table at 2FE20.
 * Their order differs from physical pathnode types. */
static int GscMapCoverSource(int root){
 return root>=2&&root<=11?GSC_MAP_COVER_FIRST+(root-2):0;
}
/* A note can wake a side thread on its own controller's frame. The
 * VM and GAME must agree on which kind of work owns that frame. */
enum {GSC_MAP_WAKE_GAZE=0,GSC_MAP_WAKE_SHOT=1,GSC_MAP_WAKE_FACE=2,GSC_MAP_WAKE_SCRIPT_EYE=3,
      GSC_MAP_WAKE_SCRIPT_TARGET=4,GSC_MAP_WAKE_EYE_POSE=5};
#define GSC_MAP_FACE_NOTIFY "animscript faceanim"
static int GscMapWakeSource(int source,int kind){
 if(kind==GSC_MAP_WAKE_SHOT||kind==GSC_MAP_WAKE_SCRIPT_EYE||kind==GSC_MAP_WAKE_SCRIPT_TARGET)return source==0;
 if(kind==GSC_MAP_WAKE_GAZE)return source==GSC_MAP_COMBAT;
 /* A static eye blend owns only its clip. It grants no tag read. */
 return (kind==GSC_MAP_WAKE_FACE||kind==GSC_MAP_WAKE_EYE_POSE)&&(source==0||source==GSC_MAP_COMBAT);
}
static int GscMapOrdinarySource(int source){
 return (source>=1&&source<=3)||source==GSC_MAP_COMBAT||source==GSC_MAP_REACQUIRE||source==GSC_MAP_DEATH||source==GSC_MAP_PAIN||
   (source>=GSC_MAP_COVER_FIRST&&source<=GSC_MAP_COVER_LAST);
}
/* GAME 6D0C7 selects the WeaponDef entry at +240. These are indices
 * into this map's distinct, ordered BSP script roots. They are never
 * weapon indices, physical slots, function handles or ordinary labels. */
enum { GSC_MAP_TURRET_FIRST=32, GSC_MAP_TURRET_LIMIT=64 };
static int GscMapTurretSource(int source){
 return source>=GSC_MAP_TURRET_FIRST&&source<GSC_MAP_TURRET_LIMIT;
}
/* The node-script cache is published once for the current linked map.
 * A key identifies the ordered entry, never a GSC function number.
 * Session and VM must still hold the exact cache and execution owner. */
enum { GSC_MAP_TRAVERSE_FIRST=64, GSC_MAP_TRAVERSE_LIMIT=96 };
static int GscMapTraverseSource(int source){
 return source>=GSC_MAP_TRAVERSE_FIRST&&source<GSC_MAP_TRAVERSE_LIMIT;
}
static int GscMapTraverseKey(unsigned long long entry){
 return entry&&entry<=GSC_MAP_TRAVERSE_LIMIT-GSC_MAP_TRAVERSE_FIRST?
        GSC_MAP_TRAVERSE_FIRST+(int)entry-1:0;
}
static int GscMapLinkedSource(int source){
 return source==GSC_MAP_CUSTOM||GscMapTurretSource(source)||GscMapTraverseSource(source);
}
static int GscMapControllerSource(int source){
 return GscMapOrdinarySource(source)||GscMapLinkedSource(source);
}
static const char*GscMapOrdinaryModule(int source){
 static const char*const cover[]={
  "animscripts/concealment_crouch","animscripts/concealment_prone","animscripts/concealment_stand",
  "animscripts/cover_crouch","animscripts/cover_left","animscripts/cover_prone","animscripts/cover_right",
  "animscripts/cover_stand","animscripts/cover_wide_left","animscripts/cover_wide_right"
 };
 if(source>=GSC_MAP_COVER_FIRST&&source<=GSC_MAP_COVER_LAST)return cover[source-GSC_MAP_COVER_FIRST];
 switch(source){
 case 1:return "animscripts/stop";
 case 2:return "animscripts/run";
 case 3:return "animscripts/walk";
 case GSC_MAP_COMBAT:return "animscripts/combat";
 case GSC_MAP_DEATH:return "animscripts/death";
 case GSC_MAP_PAIN:return "animscripts/pain";
 case GSC_MAP_REACQUIRE:return "animscripts/reacquire";
 default:return NULL;
 }
}
#endif
