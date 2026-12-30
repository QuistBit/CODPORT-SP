/* Actual native record lifecycle/CNO/Fresh/cache code; physical backend hooks
 * are authored observers here. Real physical namespace is tested separately. */
#include "snd_al_lab.h"
#include "finite_prior.inc"
static int nativeClears,nativeReleases,nativeReleaseReentry;
static uint64_t releasedCookies[77];
void ALab_NativeClear(void){int i;assert(snvBusy);for(i=0;i<77;i++)assert(!snvRows[i].active);++nativeClears;}
int ALab_NativeRelease(int slot,unsigned long long cookie){assert(snvBusy&&slot>=0&&slot<77&&!snvRows[slot].active&&cookie);releasedCookies[slot]=cookie;++nativeReleases;
 if(nativeReleaseReentry){uint64_t serial=snvSerial;nativeReleaseReentry=0;assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&!voice_count()&&snvSerial==serial);}
 return 1;
}
int main(void){int groups=0,n;uint64_t first,second,revision,choiceSerial;c1neReceipt_t owner,wrong;
 assert(!RetainedFiniteMain());
 voice_world(1);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);n=nativeClears;revision=snvRevision;
 S_Cod1NativeVoiceClear();assert(nativeClears==n+1&&!voice_count()&&snvRevision>revision&&!snvBusy);++groups;
 voice_world(1);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);first=snvRows[0].serial;second=snvRows[1].serial;owner=snvRows[0].owner;
 wrong=owner;++wrong.generation;n=nativeReleases;S_Cod1NativeVoiceRetire(&wrong);assert(nativeReleases==n&&voice_count()==2);++groups;
 ++owner.time;S_Cod1NativeVoiceRetire(&owner);assert(nativeReleases==n+2&&!voice_count()&&releasedCookies[0]==first&&releasedCookies[1]==second&&!snvBusy);++groups;
 voice_world(1);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);owner=snvRows[0].owner;choiceSerial=snaRows[2]->choice_serial;nativeReleaseReentry=1;
 S_Cod1NativeVoiceRetire(&owner);assert(!nativeReleaseReentry&&!voice_count()&&!snvBusy&&snaRows[2]->choice_serial==choiceSerial+1);++groups;
 S_Cod1NativeAliasClear();assert(!bindingAllocations&&groups==4);
 printf("NATIVE_RETIREMENT groups=%d passed; physical hooks authored, real backend tested separately\n",groups);return 0;
}
