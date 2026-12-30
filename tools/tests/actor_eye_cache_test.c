/* Actual typed GAME caller/cache; controlled production two-bone matrix ABI.
 * The complete GAME/Session pose phase is outside this fixture. */
#include "eye_cache_fixture.inc"
static unsigned cacheCases;
static void cacheFunctional(void){
 const float expected[3]={104,-34,71};float changed[3];unsigned route,kind,at;uint64_t before;
 for(route=0;route<3;route++){
  EyeSetup((int)route);eyeRaw=1;before=eyeCounts.matrixCalls[route];EyeExpect(1,expected);cacheCases++;
  CHECK(eyeCounts.matrixCalls[route]==before+1&&cod1ActorEyes[0].valid);
  eyeRawMatrix[12]+=23;memcpy(changed,eyeRawMatrix+12,12);eyeProviderFailure=eyePrepareFailure=1;
  EyeExpect(1,expected);CHECK(eyeCounts.matrixCalls[route]==before+1);cacheCases++;
  level.time+=50;eyeRequest.now_ms=level.time;cod1GenericActors[0].tick=level.time;
  EyeExpect(0,expected);CHECK(cod1ActorEyes[0].tick==level.time-50);cacheCases++;
  eyeProviderFailure=eyePrepareFailure=0;EyeExpect(1,changed);
  CHECK(cod1ActorEyes[0].tick==level.time&&eyeCounts.matrixCalls[route]==before+3);cacheCases++;
 }
 /* Warm reads still fence the actual caller/Actor/entity/lease twice. */
 for(kind=EYE_ACTOR;kind<=EYE_REENTER;kind++)for(at=1;at<=2;at++){
  EyeSetup(0);EyeExpect(1,expected);before=eyeCounts.matrixCalls[0];
  eyeCallbacks=0;eyeInjection='C';eyeAt=at;eyeMutation=(int)kind;
  EyeExpect(0,expected);CHECK(eyeInjected&&eyeCounts.matrixCalls[0]==before);cacheCases++;
 }
 EyeSetup(0);EyeExpect(1,expected);CHECK(ActorLookPrivate(cod1ActorEyes,sizeof(cod1ActorEyes)));
 CHECK(!ActorEyeInvoke(NULL,&eyeRequest,(GscSpatialNativeResult*)cod1ActorEyes,errorText,sizeof(errorText),EyeCurrent,&eyeRequest));cacheCases++;
 ActorLookReset();CHECK(!cod1ActorEyes[0].valid);EyeExpect(1,expected);cacheCases++;
 EyeSetup(0);EyeExpect(1,expected);before=eyeCounts.matrixCalls[0];
 /* A cached allocation lease is not a result for another allocation. */
 cod1ActorEyes[0].lease.serial++;EyeExpect(1,expected);CHECK(eyeCounts.matrixCalls[0]==before+1);cacheCases++;
}
int main(int argc,char **argv){
 CHECK(argc==1);CHECK(!EyeCacheInheritedMain(argc,argv));cacheFunctional();
 printf("EYE_CACHE_RESULT cases=%u inherited_cases=834 retained_allocations=%" PRIu64 "\n",cacheCases,counts.live);return 0;
}
