/* Actual-source GAME candidate composition. The generated body reverses to
 * the frozen E0024/E0025 or E0015 fixture; no production overlay is applied. */
#include <stdio.h>
#include "look_candidate_build.inc"
#include "look_candidate_body.inc"
#if LC_SETANIM
#define memcpy SACopy
#include "../../src/game/bg_cod1_actor_look14.h"
#include "look_functions.inc"
#undef memcpy
#endif
int main(int argc,char**argv){int result=LCCaseMain(argc,argv);if(!result)
 printf("LOOK_CANDIDATE_SOURCE {\"schema\":1,\"candidate\":%s,\"configuration\":\"%s\",\"mode\":\"%s\",\"build_id\":\"%s\",\"source_mode\":\"actual-production\",\"overlay_applied\":false}\n",LC_CANDIDATE?"true":"false",LC_CONFIGURATION,LC_MODE,LC_BUILD_ID);
 return result;
}
