#include <assert.h>
#include <stdio.h>
#include "../../../../iteration-0588/candidate-src/src/game/bg_cod1_script_sound.h"
int old_status(const char *table,size_t len,const char *alias,unsigned line){
 Cod1SSPlan plan;Cod1SSDiagnostic diag;
 int rc=Cod1ScriptSoundParseTableMode(table,len,alias,"pathfinder",&plan,&diag,0,1);
 return (rc==COD1_SS_RESOURCE_HELD&&diag.reason==COD1_SS_REASON_UNSUPPORTED&&diag.line==line);
}
