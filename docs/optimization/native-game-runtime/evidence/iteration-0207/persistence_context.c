#include "../qcommon/vm_local.h"
#include "sv_cod1_shared_api.h"
#include "../qcommon/cod1_shared_dobj.h"
static vm_t vm_image;vm_t *gvm=&vm_image;
static cvar_t mapcv,reloadcv;cvar_t *sv_mapname=&mapcv,*sv_reloading=&reloadcv;
int com_frameTime=7000;
static int loading_state,copy_failure,map_available=1,vm_restore,vm_restarts,vm_initializations,vm_shutdowns,vm_frames,entered_world,spawn_calls,copied_size,read_size,read_position,fog_offset;
static unsigned module_observations;
static byte save_bytes[4096],copy_bytes[4096];static size_t save_size;
static char argument[128]="checkpoint",queued_command[256],save_filename[128],old_owner[128],new_owner[128],infoString[SAVE_INFOSTRING_LENGTH];
static int sv_gameEntityClientCount,sv_cod1EntityParseInit,sv_cod1EntityParseRewound;
void trap_SetConfigstring(int,const char*);
void trap_GetConfigstring(int,char*,int);
void trap_FS_Read(void*,int,fileHandle_t);
void trap_FS_FCloseFile(fileHandle_t);
void QDECL G_Error(const char*,...);
static qboolean G_ReadBoundedInfoString(fileHandle_t,qboolean);
static void observed_cvar(const char*,const char*);
static int QDECL config_syscall(int call,...){va_list ap;int index;va_start(ap,call);index=va_arg(ap,int);if(call==G_SET_CONFIGSTRING){const char*text=va_arg(ap,const char*);SV_SetConfigstring(index,text);}else{char*out;int size;assert(call==G_GET_CONFIGSTRING);out=va_arg(ap,char*);size=va_arg(ap,int);SV_GetConfigstring(index,out,size);}va_end(ap);return 0;}
static int(QDECL*syscall)(int,...)=config_syscall;
static void observed_cvar(const char*name,const char*value){if(!strcmp(name,"sv_running"))runcv.integer=atoi(value);else if(!strcmp(name,"savegame_loading"))loading_state=atoi(value);else if(!strcmp(name,"savegame_filename")){snprintf(save_filename,sizeof(save_filename),"%s",value);}}
int Cvar_VariableIntegerValue(const char*name){return !strcmp(name,"savegame_loading")?loading_state:0;}
char*Cmd_Argv(int index){assert(index==1);return argument;}
void Cbuf_ExecuteText(int mode,const char*text){assert(mode==EXEC_APPEND);snprintf(queued_command,sizeof(queued_command),"%s",text);}
int FS_ReadFile(const char*name,void**out){if(!strncmp(name,"maps/",5))return map_available?1:-1;if(!out)return copy_failure?-1:copied_size;*out=malloc(save_size);assert(*out);memcpy(*out,save_bytes,save_size);read_size=(int)save_size;return(int)save_size;}
fileHandle_t FS_FOpenFileWrite(const char*name){assert(!strcmp(name,"save/current.svg"));return 31;}
int FS_Write(const void*p,int n,fileHandle_t f){assert(f==31&&n>=0&&n<=(int)sizeof(copy_bytes));if(copy_failure)return n? n-1:0;memcpy(copy_bytes,p,n);copied_size=n;return n;}
void FS_FCloseFile(fileHandle_t f){assert(f==31||f==32);}
void Hunk_FreeTempMemory(void*p){assert(p);free(p);}
void trap_FS_Read(void*out,int n,fileHandle_t f){assert(f==32&&n>=0&&read_position>=0&&(size_t)(read_position+n)<=save_size);memcpy(out,save_bytes+read_position,n);read_position+=n;}
void trap_FS_FCloseFile(fileHandle_t f){FS_FCloseFile(f);}
void QDECL G_Error(const char*fmt,...){(void)fmt;assert(0);}
int BotLibNeedsShutdown(void){return 0;}
int BotLibIsSetup(void){return 0;}
int SV_BotLibShutdown(void){module_observations++;return 0;}
void SV_ResetFrameSlices(void){module_observations++;}
void SV_Cod1PrecacheClearScene(void){module_observations++;}
static void SV_Cod1NavigationBeginGameModule(void){module_observations++;}
static void SV_Cod1AmbientBeginGameModule(void){module_observations++;}
qboolean CM_HasV59(void){return qfalse;}
char*CM_EntityString(void){static char empty[]="";return empty;}
void SV_ClearWorld(void){module_observations++;}
int Com_Milliseconds(void){return 1234;}
void SV_SetXAnimPublishSupport(qboolean enabled){assert(!enabled);}
void SV_SetSharedDObjSupport(qboolean enabled){assert(!enabled);}
void SV_SetFrameSliceSupport(qboolean enabled){assert(!enabled);}
void SV_SpawnServer(char*map,qboolean kill){assert(map&&!*queued_command&&!kill);spawn_calls++;}
void SV_ClientEnterWorld(client_t*c,usercmd_t*cmd){assert(c&&cmd&&c->state==CS_ACTIVE);entered_world++;}
vm_t*VM_Restart(vm_t*v){assert(v==&vm_image);vm_restarts++;return v;}
void VM_Free(vm_t*v){assert(v==&vm_image);module_observations++;}
void*VM_ExplicitArgPtr(vm_t*v,int result){assert(v==&vm_image&&!result);return NULL;}
int QDECL VM_Call(vm_t*v,int op,...){va_list ap;assert(v==&vm_image);va_start(ap,op);
 if(op==GAME_COD1_STATE_ABI){assert(va_arg(ap,int)==sizeof(playerState_t)&&va_arg(ap,int)==sizeof(usercmd_t));va_end(ap);return COD1_STATE_ABI;}
 if(op==GAME_SHUTDOWN){(void)va_arg(ap,int);assert(!c1LocalizedMap.module);vm_shutdowns++;}
 else if(op==GAME_INIT){int time=va_arg(ap,int),seed=va_arg(ap,int),restart=va_arg(ap,int),skip=va_arg(ap,int);assert(time==svs.time&&seed==1234&&restart&&skip&&c1LocalizedMap.module&&!c1LocalizedMap.held);assert(!svs.clients[0].gentity);vm_initializations++;
  if(vm_restore){read_position=fog_offset;assert(G_ReadBoundedInfoString(32,qtrue));trap_SetConfigstring(CS_FOGVARS,infoString);}
  assert(SV_Cod1LocalizedAcquire(new_owner,sizeof(new_owner)));assert(strcmp(new_owner,old_owner));assert(!SV_Cod1TrySetLocalizedConfigstring(CS_COD1_LOCALIZED_STRINGS+2,"RESTORED","",old_owner));assert(SV_Cod1TrySetLocalizedConfigstring(CS_COD1_LOCALIZED_STRINGS+2,"RESTORED","",new_owner));
 }else if(op==GAME_RUN_FRAME){assert(va_arg(ap,int)==svs.time);vm_frames++;}
 else if(op==GAME_CLIENT_CONNECT){assert(va_arg(ap,int)==0&&!va_arg(ap,int)&&!va_arg(ap,int));}
 else assert(op==GAME_FRAME_SLICE_API);
 va_end(ap);return 0;}
