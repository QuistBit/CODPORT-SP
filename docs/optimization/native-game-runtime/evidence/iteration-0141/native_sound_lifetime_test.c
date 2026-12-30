/* Real server publisher/VM metadata/VM_BeforeFree. Authored configstring
 * storage/broadcast, outer GAME owner and fault callbacks remain explicit. */
#define main retained_bank_main
#include "retained_bank_test.inc"
#undef main
#include <setjmp.h>
static jmp_buf errorReturn;
static int lifeFault,observed,nestedOK,recording,order[512],orderCount,nextCalls;
static void record_write(int index){if(recording){assert(orderCount<512);order[orderCount++]=index;}}
static void next_free(vm_t*owner){assert(owner==&module&&!c1nsModule.vm&&!c1nsOwned.active&&!c1nsHookVM&&!c1nsNextFree);++nextCalls;}
static void request(c1nsRequest_t*q){memset(q,0,sizeof(*q));q->version=1;q->bytes=sizeof(*q);q->operation=C1NS_PUBLISH;q->index=1;q->epoch=77;q->target_time=100;memcpy(q->aliases,gscSoundIndices,sizeof(q->aliases));}
static void lifecycle_callback(int index){int f=lifeFault;c1nsRequest_t q;
 if(!f)return;
 if(f>=1&&f<=9&&index!=CS_SOUNDS+1)return;
 lifeFault=0;observed++;
 if(f==1)store(CS_SOUNDS+2,"foreign");
 if(f==2)sv.serverId++;
 if(f==3)VM_BeforeFree(gvm);
 if(f==4)com_errorEntered=1;
 if(f==5)svs.time++;
 if(f==6)sv.state=99;
 if(f==7)sv.restarting=!sv.restarting;
 if(f==8){request(&q);nestedOK=!SV_Cod1NativeSoundBeginGameModule(1)&&!SV_Cod1NativeSoundIndex(&q)&&!SV_Cod1NativeSoundEndGameModule();}
 if(f==9)store(CS_SOUNDS,"foreign_marker");
 if(f==10){request(&q);nestedOK=!SV_Cod1NativeSoundIndex(&q);}
 if(f==11)nestedOK=SV_Cod1NativeSoundEndGameModule();
 if(f==12){module.entryPoint=(void*)3;}
 if(f==13){com_errorEntered=1;VM_Cod1InvocationAbort();VM_BeforeFree(gvm);longjmp(errorReturn,1);}
}
static void fresh(GscTurretFactoryLease*l){lifeFault=recording=observed=nestedOK=orderCount=0;args[0]=GAME_RUN_FRAME;args[1]=100;reset(l);}
static void two(GscTurretFactoryLease*l){assert(GscTurretFactorySoundSet(l,1,"loop")&&GscTurretFactorySoundSet(l,2,"cooldown"));}
static int empty_bank(void){int i;for(i=0;i<256;i++)if(C1NS_String(i)[0])return 0;return 1;}
int main(void){GscTurretFactoryLease l;c1nsRequest_t q;char marker[64];int before,i,groups=0;uint64_t serial;
 assert(retained_bank_main()==0);
 fresh(&l);assert(SV_Cod1NativeSoundEndGameModule());before=writes;assert(!GscTurretFactorySoundSet(&l,1,"loop")&&writes==before);++groups;
 fresh(&l);C1NS_Marker(marker,77,7,module.invocationIdentity);store(CS_SOUNDS,marker);store(CS_SOUNDS+1,"loop");assert(!GscTurretFactorySoundSet(&l,1,"loop")&&!writes);assert(SV_Cod1NativeSoundEndGameModule()&&!strcmp(C1NS_String(1),"loop")&&!strcmp(C1NS_String(0),marker));++groups;
 fresh(&l);two(&l);recording=1;assert(SV_Cod1NativeSoundEndGameModule()&&empty_bank());assert(orderCount==3&&order[0]==CS_SOUNDS+1&&order[1]==CS_SOUNDS+2&&order[2]==CS_SOUNDS&&!c1nsModule.vm&&!c1nsOwned.active);++groups;
 fresh(&l);two(&l);sv.serverId=8;sv.state=SS_LOADING;sv.restarting=1;assert(SV_Cod1NativeSoundEndGameModule()&&empty_bank());VM_BeforeFree(gvm);VM_Cod1InvocationAssign(gvm);assert(SV_Cod1NativeSoundBeginGameModule(1));args[0]=GAME_INIT;VM_Cod1InvocationEnter(gvm,args);memset(gscSoundIndices,0,sizeof(gscSoundIndices));memset(l.sounds,0,sizeof(l.sounds));l.items.map_epoch=78;assert(GscTurretFactorySoundSet(&l,1,"new_loop"));C1NS_Marker(marker,78,8,module.invocationIdentity);assert(!strcmp(C1NS_String(0),marker));sv.restarting=0;args[0]=GAME_RUN_FRAME;VM_Cod1InvocationEnter(gvm,args);assert(GscTurretFactorySoundSet(&l,2,"new_cooldown"));++groups;
 fresh(&l);two(&l);VM_Cod1InvocationAssign(gvm);VM_Cod1InvocationEnter(gvm,args);before=writes;assert(!GscTurretFactorySoundSet(&l,3,"other")&&!SV_Cod1NativeSoundEndGameModule()&&writes==before&&!strcmp(C1NS_String(1),"loop"));++groups;
 fresh(&l);two(&l);store(CS_SOUNDS+2,"foreign");before=writes;assert(!SV_Cod1NativeSoundEndGameModule()&&writes==before&&!strcmp(C1NS_String(1),"loop")&&!strcmp(C1NS_String(2),"foreign"));++groups;
 fresh(&l);two(&l);store(CS_SOUNDS,"foreign_marker");before=writes;assert(!SV_Cod1NativeSoundEndGameModule()&&writes==before&&!strcmp(C1NS_String(0),"foreign_marker"));++groups;
 fresh(&l);two(&l);lifeFault=1;before=writes;assert(!SV_Cod1NativeSoundEndGameModule()&&observed==1&&writes==before+1&&!C1NS_String(1)[0]&&!strcmp(C1NS_String(2),"foreign")&&C1NS_String(0)[0]);++groups;
 fresh(&l);two(&l);lifeFault=2;before=writes;assert(!SV_Cod1NativeSoundEndGameModule()&&writes==before+1&&C1NS_String(2)[0]&&!c1nsModule.vm);++groups;
 fresh(&l);assert(SV_Cod1NativeSoundEndGameModule());VM_BeforeFree(gvm);module.beforeFree=next_free;VM_Cod1InvocationAssign(gvm);assert(SV_Cod1NativeSoundBeginGameModule(0));VM_Cod1InvocationEnter(gvm,args);two(&l);nextCalls=0;lifeFault=3;before=writes;assert(!SV_Cod1NativeSoundEndGameModule()&&writes==before+1&&nextCalls==1&&!module.invocationIdentity&&!module.beforeFree);VM_BeforeFree(gvm);assert(nextCalls==1);++groups;
 fresh(&l);lifeFault=10;assert(GscTurretFactorySoundSet(&l,1,"loop")&&nestedOK&&writes==2&&observed==1);++groups;
 fresh(&l);lifeFault=11;assert(!GscTurretFactorySoundSet(&l,1,"loop")&&nestedOK&&empty_bank()&&!c1nsModule.vm&&writes==2);++groups;
 fresh(&l);two(&l);lifeFault=8;assert(SV_Cod1NativeSoundEndGameModule()&&nestedOK&&observed==1&&empty_bank());++groups;
 fresh(&l);two(&l);com_errorEntered=1;before=writes;assert(!SV_Cod1NativeSoundEndGameModule()&&writes==before&&!c1nsModule.vm&&C1NS_String(1)[0]);++groups;
 for(i=4;i<=7;i++){fresh(&l);two(&l);lifeFault=i;before=writes;assert(!SV_Cod1NativeSoundEndGameModule()&&writes==before+1&&observed==1&&!C1NS_String(1)[0]&&C1NS_String(2)[0]&&!c1nsModule.vm);}++groups;
 fresh(&l);two(&l);module.beforeFree=NULL;before=writes;assert(!GscTurretFactorySoundSet(&l,3,"other")&&!SV_Cod1NativeSoundEndGameModule()&&writes==before);SV_Cod1NativeSoundVMFree(gvm);++groups;
 fresh(&l);two(&l);before=writes;assert(GscTurretFactorySoundSet(&l,1,"loop")&&writes==before);request(&q);q.epoch++;assert(!SV_Cod1NativeSoundIndex(&q)&&writes==before);++groups;
 fresh(&l);two(&l);lifeFault=9;before=writes;assert(!SV_Cod1NativeSoundEndGameModule()&&writes==before+1&&!strcmp(C1NS_String(0),"foreign_marker")&&C1NS_String(2)[0]);++groups;
 fresh(&l);fault=1;assert(!GscTurretFactorySoundSet(&l,1,"loop")&&writes==1&&C1NS_String(0)[0]);before=writes;assert(SV_Cod1NativeSoundEndGameModule()&&writes==before+1&&empty_bank());++groups;
 fresh(&l);two(&l);serial=c1nsRevision;c1nsRevision=UINT64_MAX;before=writes;assert(!GscTurretFactorySoundSet(&l,3,"other")&&!SV_Cod1NativeSoundEndGameModule()&&writes==before);VM_BeforeFree(gvm);assert(!SV_Cod1NativeSoundBeginGameModule(0));c1nsRevision=serial+1;++groups;
 fresh(&l);assert(SV_Cod1NativeSoundEndGameModule());{vm_t other;memset(&other,0,sizeof(other));other.dllHandle=(void*)1;other.entryPoint=(void*)2;gvm=&other;VM_Cod1InvocationAssign(gvm);assert(!SV_Cod1NativeSoundBeginGameModule(0));gvm=&module;VM_BeforeFree(gvm);assert(!c1nsHookVM&&!c1nsModule.vm);}++groups;
 fresh(&l);lifeFault=13;if(!setjmp(errorReturn)){GscTurretFactorySoundSet(&l,1,"loop");assert(!"expected abandoned publication");}assert(!c1nsBusy&&!c1nsRetiring&&!c1nsHookVM&&!c1nsModule.vm&&!c1nsOwned.active);com_errorEntered=0;fresh(&l);assert(GscTurretFactorySoundSet(&l,1,"loop"));++groups;
 fresh(&l);assert(groups==22);printf("PASS %d native namespace lifetime groups\n",groups);return 0;
}
