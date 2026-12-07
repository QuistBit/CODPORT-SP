static int shock_read(const char*,void**),shock_free(void*);
#include "resource_retained.inc"
#include "cl_cod1_shock_resource.inc"
static int shockCalls,shockFault,shockFreeFault,shockReads,shockFrees,foreignAborts;
static const c1swRequest_t*shockInput;static void*shockOwned;
static const char normalShock[]=
 "cg_shock_sound \"1\"\n cg_shock_soundFadeInTime \".25\"\n cg_shock_soundFadeOutTime \"2.5\"\n cg_shock_soundLoopFadeTime \"1.5\"\n cg_shock_soundLoopEndDelay \"-3\"\n cg_shock_soundRoomType \"underwater\"\n cg_shock_soundWetLevel \".5\"\n cg_shock_soundModEndDelay \"2\"\n"
 "cg_shock_volume_auto \".1\"\n cg_shock_volume_menu \"1\"\n cg_shock_volume_body \".2\"\n cg_shock_volume_item \".3\"\n cg_shock_volume_weapon \".4\"\n cg_shock_volume_voice \".5\"\n cg_shock_volume_local \"1\"\n cg_shock_volume_music \"1\"\n cg_shock_volume_announcer \"1\"\n cg_shock_volume_shellshock \"1\"\n";
static const char*shockText=normalShock;
static int shock_dispatch(int operation,...){va_list ap;const c1swRequest_t*q;c1swResource_t*out;int ok;assert(operation==C1SW_SYSCALL);shockCalls++;va_start(ap,operation);q=va_arg(ap,const c1swRequest_t*);out=va_arg(ap,c1swResource_t*);va_end(ap);shockInput=q;ok=CL_Cod1ShockResource(q,out);shockInput=NULL;return ok;}
#define syscall shock_dispatch
#include "shock_trap.inc"
#undef syscall
#include "cg_cod1_shock_resource.inc"
static int shock_read(const char*path,void**out){int mode=shockFault;size_t n=strlen(shockText);shockFault=0;assert(!shockOwned&&(!strcmp(path,"scripts/test.shock")||!strcmp(path,"scripts/second.shock")));shockOwned=malloc(n+1);assert(shockOwned);memcpy(shockOwned,shockText,n+1);*out=shockOwned;shockReads++;
 if(mode==1)cl.serverId++;
 if(mode==2){assert(shockInput);((c1swRequest_t*)shockInput)->name[0]='X';}
 if(mode==3)CG_Cod1ShockResourceReset();
 if(mode==4){vmInvocation_t parent=vmCurrentInvocation;int a[2]={12345,0};uint64_t id=VM_Cod1InvocationEnter(cgvm,a);VM_Cod1InvocationLeave(&parent,id);}
 if(mode==5){VM_Cod1InvocationAbort();}
 if(mode==6)cl.gameState.stringData[cl.gameState.stringOffsets[CS_COD1_SCRIPT_SHELLSHOCK+1]]='X';
 if(mode==7){c1swResource_t poison;memset(&poison,0xa5,sizeof(poison));assert(shockInput&&!CL_Cod1ShockResource(shockInput,&poison));}
 return (int)n;
}
static int shock_free(void*p){if(!p||p!=shockOwned)return 0;shockOwned=NULL;free(p);shockFrees++;if(shockFreeFault==1){shockFreeFault=0;cl.serverId++;}else if(shockFreeFault==2){shockFreeFault=0;VM_Cod1InvocationAbort();}return 1;}
static void foreign_abort(void*p){(void)p;foreignAborts++;}
static void resource_world(void){position_world(0);CG_Cod1ShockResourceReset();config(CS_COD1_SCRIPT_SHELLSHOCK,"c1s 1 000000000000000100000000000000020000000000000003");config(CS_COD1_SCRIPT_SHELLSHOCK+1,"test");cgState=cl.gameState;shockCalls=shockReads=shockFrees=shockFault=shockFreeFault=0;shockText=normalShock;assert(!shockOwned&&!swResourceBusy&&!swResourceData&&!swResourceAbort);}
static void poison_result(c1swResource_t*out){memset(out,0xa5,sizeof(*out));}
static void unchanged(const c1swResource_t*out){unsigned i;for(i=0;i<sizeof(*out);i++)assert(((const unsigned char*)out)[i]==0xa5);}
int main(void){int groups=0,i;const c1swResource_t*r;c1swResource_t out;c1swRequest_t q;uint64_t cookie,revision;float classes[30];char text[4096];
 _Static_assert(sizeof(c1swRequest_t)==248,"resource request ABI");_Static_assert(sizeof(c1swResource_t)==84,"sound projection ABI");assert(!BodyMain());
 resource_world();class_shock_record("0 3 1 100 50");bindSnapshot.ps.clientNum=0;CG_Cod1PlayerShock();assert(shockReads==1&&swCGRows[1].ready==1);r=CG_Cod1ShockAcquire(1);assert(r&&shockReads==1&&r->fade_in==250&&r->fade_out==2500&&r->loop_fade==1500&&r->loop_end==-3000&&r->mod_end==2000&&r->targets[2]==.2f&&r->targets[4]==.4f&&r->wet==.5f&&!strcmp(r->room,"underwater"));++groups;
 revision=snmRevision;memcpy(classes,snmClasses,sizeof(classes));assert(CG_Cod1ShockAcquire(1)==r&&shockReads==1&&snmRevision==revision&&!memcmp(classes,snmClasses,sizeof(classes)));CG_Cod1ShockConfigChanged(CS_COD1_SCRIPT_SHELLSHOCK+1);assert(CG_Cod1ShockAcquire(1)&&shockReads==2);++groups;
 config(CS_COD1_SCRIPT_SHELLSHOCK+1,"second");cgState=cl.gameState;assert(CG_Cod1ShockAcquire(1)&&shockReads==3);CG_Cod1ShockResourceReset();assert(CG_Cod1ShockAcquire(1)&&shockReads==4);++groups;
 resource_world();assert(SWCG_Request(1,&q));poison_result(&out);q.bytes--;assert(!trap_Cod1ShockResource(&q,&out));q.bytes++;q.result_bytes--;assert(!trap_Cod1ShockResource(&q,&out));q.result_bytes++;q.index=0;assert(!trap_Cod1ShockResource(&q,&out));q.index=1;strcpy(q.name,"../test");assert(!trap_Cod1ShockResource(&q,&out));assert(!shockReads);unchanged(&out);++groups;
 resource_world();assert(SWCG_Request(1,&q));q.scene[6]='1';poison_result(&out);assert(!trap_Cod1ShockResource(&q,&out));q.scene[6]='0';q.bank[0]='X';assert(!trap_Cod1ShockResource(&q,&out));assert(!shockReads);unchanged(&out);++groups;
 resource_world();assert(SWCG_Request(1,&q));idle();poison_result(&out);assert(!CL_Cod1ShockResource(&q,&out));unchanged(&out);class_enter();currentVM=&bindGame;assert(!trap_Cod1ShockResource(&q,&out));currentVM=cgvm;assert(!shockReads);++groups;
 resource_world();for(i=1;i<=7;i++){resource_world();assert(SWCG_Request(1,&q));shockFault=i;poison_result(&out);if(i==3||i==7)assert(trap_Cod1ShockResource(&q,&out));else{assert(!trap_Cod1ShockResource(&q,&out));unchanged(&out);}assert(!shockOwned&&!swResourceBusy&&!swResourceData&&!swResourceAbort&&shockReads==shockFrees);}++groups;
 for(i=1;i<=2;i++){resource_world();assert(SWCG_Request(1,&q));shockFreeFault=i;poison_result(&out);assert(!trap_Cod1ShockResource(&q,&out));unchanged(&out);assert(!shockOwned&&!swResourceBusy&&!swResourceData&&!swResourceAbort);}++groups;
 resource_world();foreignAborts=0;cookie=VM_Cod1InvocationArmAbort(foreign_abort,NULL);assert(cookie&&SWCG_Request(1,&q));poison_result(&out);assert(!trap_Cod1ShockResource(&q,&out)&&!shockReads&&!foreignAborts);VM_Cod1InvocationClearAbort(cookie);unchanged(&out);++groups;
 resource_world();shockFault=3;assert(!CG_Cod1ShockAcquire(1)&&!swCGRows[1].ready&&!swCGRows[1].loading);assert(CG_Cod1ShockAcquire(1)&&shockReads==2);++groups;
 poison_result(&out);assert(!C1SW_Parse("/*",2,&out));unchanged(&out);assert(!C1SW_Parse("cg_shock_sound \"1\"",18,&out));unchanged(&out);snprintf(text,sizeof(text),"// comment\n/* header */\n%s\ncg_shock_soundWetLevel \"3\"\n",normalShock);assert(C1SW_Parse(text,strlen(text),&out)&&out.wet==1);++groups;
 snprintf(text,sizeof(text),"%s\ncg_shock_soundFadeInTime \"1e30\"\n",normalShock);poison_result(&out);assert(!C1SW_Parse(text,strlen(text),&out));unchanged(&out);snprintf(text,sizeof(text),"%s\nunknown_shock_field \"1\"\n",normalShock);assert(!C1SW_Parse(text,strlen(text),&out));unchanged(&out);++groups;
 if(vmCurrentInvocation.invocation)idle();CG_Cod1ShockResourceReset();S_Cod1NativeAliasClear();ALab_Shutdown();S_AL_MapReset();S_Cod1NativeClockRetire();assert(groups==12&&!shockOwned&&!swResourceBusy&&!swResourceData&&!swResourceAbort&&!bindingAllocations);printf("SHOCK_RESOURCE groups=%d passed; actual CG record acquisition/cache -> typed current CL -> owned FS/complete sound parse, reset/reentry/abort/borrowed/output seals; no dynamic nonunit authority\n",groups);return 0;
}
