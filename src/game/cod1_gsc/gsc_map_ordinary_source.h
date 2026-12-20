#ifndef GSC_MAP_ORDINARY_SOURCE_H
#define GSC_MAP_ORDINARY_SOURCE_H
#include <stddef.h>
/* Stable VM/GAME dispatch keys, independent of ATR indices and state IDs.
 * Source 4 belongs exclusively to the scripted record controller. */
enum { GSC_MAP_COMBAT = 5, GSC_MAP_REACQUIRE = 6 };
static int GscMapOrdinarySource(int source){
 return (source>=1&&source<=3)||source==GSC_MAP_COMBAT||source==GSC_MAP_REACQUIRE;
}
static const char*GscMapOrdinaryModule(int source){
 switch(source){
 case 1:return "animscripts/stop";
 case 2:return "animscripts/run";
 case 3:return "animscripts/walk";
 case GSC_MAP_COMBAT:return "animscripts/combat";
 case GSC_MAP_REACQUIRE:return "animscripts/reacquire";
 default:return NULL;
 }
}
#endif
