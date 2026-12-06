#define Sys_Milliseconds legacy_milliseconds
#include "native_fresh_base.inc"
#undef Sys_Milliseconds
static cvar_t freshScale,freshPause;cvar_t*com_timescale=&freshScale,*cl_paused=&freshPause;static uint32_t freshTick=1000;
int Sys_Milliseconds(void){return(int)freshTick;}
#include "snd_cod1_native_clock.inc"
static int freshFault,freshChecks;
static int freshCurrent(void*u){int f=freshFault;++freshChecks;
 if(freshChecks==2){freshFault=0;if(f==1)S_Cod1NativeAliasClear();if(f==2)S_Cod1LoadedInvalidate(s_knownSfx+3);if(f==3)S_Cod1NativeClockFrame();if(f==4)cl.serverId++;}
 return CNR_Current(u);
}
static void freshWorld(CNRLease*l,unsigned index){setup();freshScale.value=1;freshPause.integer=0;freshTick=1000;assert(S_Cod1NativeClockBegin());assert(CG_Cod1NativeSoundRegister(index));memset(l,0,sizeof(*l));l->state=cl.gameState;l->server=cl.serverId;l->client_state=cls.state;l->scope=snaRows[index]->scope;assert(VM_Cod1InvocationRead(cgvm,&l->call)&&CNR_Current(l));freshFault=freshChecks=0;}
int main(void){CNRLease l;SNAFresh r,poison;unsigned groups=0,k;uint64_t generation;int before;assert(!InheritedResourceMain());memset(&poison,0xa5,sizeof(poison));
 freshWorld(&l,1);srand(1);before=draws;assert(S_Cod1NativeAliasFresh(&l.scope,0,0,0,&r,freshCurrent,&l)&&draws==before+2&&r.effective_rate==22050&&r.clock.now==1000&&r.end_stamp==1000&&r.loop&&S_Cod1NativeAliasFreshCurrent(&r));++groups;
 before=draws;assert(S_Cod1NativeAliasFreshCurrent(&r)&&draws==before);generation=r.alias_generation;assert(CG_Cod1NativeSoundRegister(1)&&snaRows[1]->generation==generation);++groups;
 freshWorld(&l,2);assert(S_Cod1NativeAliasFresh(&l.scope,0,7,0,&r,freshCurrent,&l)&&!r.loop&&r.offset_ms==7&&r.end_stamp==993);++groups;
 freshWorld(&l,1);r=poison;assert(!S_Cod1NativeAliasFresh(&l.scope,64,0,0,&r,freshCurrent,&l)&&!draws&&!memcmp(&r,&poison,sizeof(r)));++groups;
 freshWorld(&l,1);S_Cod1NativeClockRetire();r=poison;assert(!S_Cod1NativeAliasFresh(&l.scope,0,0,0,&r,freshCurrent,&l)&&!draws&&!memcmp(&r,&poison,sizeof(r)));++groups;
 freshWorld(&l,1);assert(S_Cod1LoadedInvalidate(s_knownSfx+snaRows[1]->handles[0]));r=poison;assert(!S_Cod1NativeAliasFresh(&l.scope,0,0,0,&r,freshCurrent,&l)&&!draws&&!memcmp(&r,&poison,sizeof(r)));++groups;
 for(k=1;k<=4;k++){freshWorld(&l,1);freshFault=k;r=poison;assert(!S_Cod1NativeAliasFresh(&l.scope,0,0,0,&r,freshCurrent,&l)&&draws==2&&!memcmp(&r,&poison,sizeof(r)));++groups;}
 freshWorld(&l,1);assert(S_Cod1NativeAliasFresh(&l.scope,0,0,0,&r,freshCurrent,&l));S_Cod1NativeClockFrame();assert(!S_Cod1NativeAliasFreshCurrent(&r));++groups;
 freshWorld(&l,1);assert(S_Cod1NativeAliasFresh(&l.scope,0,0,0,&r,freshCurrent,&l));S_Cod1LoadedLoaded(s_knownSfx+r.handle);assert(!S_Cod1NativeAliasFreshCurrent(&r));++groups;
 freshWorld(&l,1);assert(S_Cod1NativeAliasFresh(&l.scope,0,0,0,&r,freshCurrent,&l));S_Cod1NativeAliasClear();assert(!S_Cod1NativeAliasFreshCurrent(&r));++groups;
 assert(CG_Cod1NativeSoundRegister(1)&&snaRows[1]->generation!=r.alias_generation&&!S_Cod1NativeAliasFreshCurrent(&r));++groups;
 freshWorld(&l,1);snaRowSerial=UINT64_MAX;S_Cod1NativeAliasClear();assert(!CG_Cod1NativeSoundRegister(1));++groups;
 printf("PASS %u actual native fresh groups; actual VM/cache/clock/math, authored loader/platform leaves\n",groups);return 0;}
