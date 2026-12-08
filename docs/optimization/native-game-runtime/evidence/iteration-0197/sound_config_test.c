/* Actual Cvar/init/restart/Win32 selection components. Device/critical/VM,
 * command argv, filesystem writer and allocator are explicit authored leaves.
 * Original local ENGINE bootstrap consumes the actual native cvar record. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "q_shared.h"
#include "qcommon.h"
#include "cvar.c"
static unsigned allocations,groups,deviceCalls,shutdownCalls,videoRestarts;
static int argcLeaf;static char*argvLeaf[4];static char archive[32768],events[128];static unsigned eventCount;
static struct{char name[48];xcommand_t callback;}commands[64];static unsigned commandCount;
static void event(char c){assert(eventCount<sizeof(events)-1);events[eventCount++]=c;events[eventCount]=0;}
void QDECL Com_Printf(const char*f,...){(void)f;}void QDECL Com_DPrintf(const char*f,...){(void)f;}void QDECL Com_Error(int n,const char*f,...){(void)n;(void)f;abort();}
void*Z_Malloc(int n){void*p=calloc(1,n);assert(p);allocations++;return p;}void Z_Free(void*p){assert(p&&allocations);allocations--;free(p);}char*CopyString(const char*s){char*p=Z_Malloc((int)strlen(s)+1);strcpy(p,s);return p;}
int Cmd_Argc(void){return argcLeaf;}char*Cmd_Argv(int i){return i>=0&&i<argcLeaf?argvLeaf[i]:"";}char*Cmd_Args(void){return "";}char*Cmd_ArgsFrom(int i){(void)i;return "";}
void Cmd_AddCommand(const char*n,xcommand_t f){unsigned i;for(i=0;i<commandCount;i++)if(!strcmp(commands[i].name,n)){commands[i].callback=f;return;}assert(commandCount<64&&strlen(n)<48);strcpy(commands[commandCount].name,n);commands[commandCount++].callback=f;}
void Cmd_RemoveCommand(const char*n){(void)n;}
int Com_Filter(char*f,char*n,int c){(void)f;(void)n;(void)c;assert(0);return 0;}
void QDECL FS_Printf(fileHandle_t f,const char*format,...){va_list ap;int count;assert(f==1);va_start(ap,format);count=_vsnprintf(archive+strlen(archive),sizeof(archive)-strlen(archive),format,ap);va_end(ap);assert(count>=0);}
static void command(const char*n,const char*a,const char*b){unsigned i;argcLeaf=1+(a!=NULL)+(b!=NULL);argvLeaf[0]=(char*)n;argvLeaf[1]=(char*)a;argvLeaf[2]=(char*)b;for(i=0;i<commandCount;i++)if(!strcmp(commands[i].name,n)){commands[i].callback();return;}assert(0);}
static cvar_t *s_volume,*s_testsound,*s_khz,*s_show,*s_mixahead,*s_mixPreStep,*s_musicVolume,*s_currentMusic,*s_separation,*s_doppler,*s_mute,*s_defaultsound,*cl_cacheGathering,*s_wavonly,*s_debugMusic,*s_nocompressed;
static struct{int speed;}dma;static struct{int s_soundStarted,s_soundMute;float volTarget;}snd;static int s_soundtime,s_paintedtime;static void*crit;
static void unexpected(void){assert(0);}
void Com_Memset(void*p,const int v,const size_t n){(void)p;(void)v;(void)n;unexpected();}static void S_Play_f(void){unexpected();}static void S_Music_f(void){unexpected();}static void S_QueueMusic_f(void){unexpected();}static void S_StreamingSound_f(void){unexpected();}static void S_SoundList_f(void){unexpected();}static void S_SoundInfo_f(void){unexpected();}static void S_StopAllSounds(void){unexpected();}static void S_ChannelSetup(void){unexpected();}static void S_AL_LabInit(void){unexpected();}static int S_Cod1NativeClockBegin(void){unexpected();return 0;}
void*Sys_InitializeCriticalSection(void){return(void*)1;}void Sys_EnterCriticalSection(void*p){assert(p==(void*)1);}
static void S_Cod1OriginalAbort(void){event('a');}static void S_Cod1NativeClockRetire(void){event('c');}static void S_AL_LabShutdown(void){event('l');}static void SNDDMA_Shutdown(void){event('d');shutdownCalls++;}static void CL_Vid_Restart_f(void){event('v');videoRestarts++;}
#include "snd_cod1_menu.inc"
#include "original_bootstrap.inc"
static qboolean SNDDMA_Init(void){cvar_t*quality=Cvar_FindVar("mss_khz");unsigned original;assert(quality);originalStereoPtr=Cvar_FindVar("mss_stereo");assert(originalStereoPtr);original=original_rate(quality);assert(C1SW_DigitalChannels()==originalSelectedChannels);
#include "native_rate_selection.inc"
 assert(dma.speed==(int)original);deviceCalls++;event('i');return qfalse;}
#include "native_sound_init.inc"
#include "native_sound_shutdown.inc"
#include "native_sound_restart.inc"
static cvar_t*quality(void){cvar_t*v=Cvar_FindVar("mss_khz");assert(v);return v;}
static void clear(void){cvar_t*v,*next;for(v=cvar_vars;v;v=next){next=v->next;if(v->name)Z_Free(v->name);if(v->string)Z_Free(v->string);if(v->resetString)Z_Free(v->resetString);if(v->latchedString)Z_Free(v->latchedString);}memset(cvar_indexes,0,sizeof(cvar_indexes));memset(hashTable,0,sizeof(hashTable));memset(cvarReadLookups,0,sizeof(cvarReadLookups));cvar_vars=cvar_cheats=NULL;cvar_numIndexes=cvar_modifiedFlags=0;assert(!allocations);commandCount=eventCount=deviceCalls=shutdownCalls=videoRestarts=0;events[0]=archive[0]=0;memset(&snd,0,sizeof(snd));s_khz=NULL;Cvar_Init();}
static void start(void){S_Init();assert(!snd.s_soundStarted&&deviceCalls&&!(quality()->flags&CVAR_USER_CREATED)&&(quality()->flags&(CVAR_ARCHIVE|CVAR_LATCH))==33&&!strcmp(quality()->resetString,"44"));}
static void restart(void){unsigned calls=deviceCalls;eventCount=0;events[0]=0;snd.s_soundStarted=1;CL_Snd_Restart_f();assert(!strcmp(events,"acldiv")&&deviceCalls==calls+1&&!snd.s_soundStarted&&shutdownCalls&&videoRestarts);}
int main(int argc,char**argv){unsigned i;const char*values[]={"11","22","44","48","0","44.1","","invalid"};_set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);SetErrorMode(SEM_NOGPFAULTERRORBOX);setvbuf(stdout,NULL,_IONBF,0);assert(argc==2);original_load(argv[1]);
 clear();assert(Cvar_Flags("not_registered")==-1&&!Cvar_FindVar("not_registered"));Cvar_Get("flagless","0",0);assert(!Cvar_Flags("flagless"));start();assert(quality()->integer==44&&dma.speed==44100&&!strcmp(s_khz->string,"44"));groups++;
 for(i=0;i<8;i++){clear();command("set","mss_khz",values[i]);command("set","s_khz","11");start();assert(!strcmp(quality()->string,values[i])&&!strcmp(s_khz->string,values[i]));groups++;}
 clear();command("seta","s_khz","22");start();assert(quality()->integer==22&&dma.speed==22050&&!strcmp(quality()->resetString,"44"));Cvar_Set("s_khz","11");restart();assert(quality()->integer==22&&s_khz->integer==22);groups++;
 clear();Cvar_Get("s_khz","22",CVAR_ARCHIVE);start();assert(quality()->integer==44&&dma.speed==44100);groups++;
 clear();command("set","ui_mss_khz","11");command("set","ui_mss_3d_provider","Creative Labs EAX 3 (TM)");start();assert(quality()->integer==44&&!strcmp(s_cod1Provider->string,"Miles Fast 2D Positional Audio"));restart();assert(quality()->integer==44&&Cvar_VariableIntegerValue("ui_mss_khz")==11);groups++;
 clear();start();command("set","ui_mss_khz","11");command("setfromcvar","mss_khz","ui_mss_khz");assert(quality()->integer==44&&quality()->latchedString&&!strcmp(quality()->latchedString,"11")&&s_khz->integer==44&&dma.speed==44100);{char*pending=quality()->latchedString;int count=cvar_numIndexes;assert(Cvar_Flags("mss_khz")==33&&quality()->latchedString==pending&&cvar_numIndexes==count);}restart();assert(quality()->integer==11&&!quality()->latchedString&&dma.speed==11025);groups++;
 clear();start();command("set","mss_khz","22");assert(quality()->integer==44&&quality()->latchedString);archive[0]=0;Cvar_WriteVariables(1);assert(strstr(archive,"seta mss_khz \"22\"\n")&&strstr(archive,"seta s_khz \"44\"\n"));{char saved[32768],name[128],value[1024],*line,*end;strcpy(saved,archive);clear();line=saved;while(*line){end=strchr(line,'\n');assert(end);*end=0;if(sscanf(line,"seta %127s \"%1023[^\"]\"",name,value)==2)command("seta",name,value);line=end+1;}start();assert(quality()->integer==22&&dma.speed==22050);}groups++;
 clear();start();command("set","mss_khz","11");restart();assert(dma.speed==11025);Cvar_Reset("mss_khz");assert(quality()->integer==11&&quality()->latchedString&&!strcmp(quality()->latchedString,"44"));restart();assert(dma.speed==44100&&!quality()->latchedString);groups++;
 clear();start();command("setfromcvar","mss_khz","missing_source");assert(quality()->integer==44&&!quality()->latchedString);groups++;
 clear();command("set","mss_3d_provider","Creative Labs EAX 3 (TM)");start();assert(S_Cod1SoundMenuUseOpenAL());restart();assert(S_Cod1SoundMenuUseOpenAL()&&quality()->integer==44);groups++;
 clear();start();command("set","ui_mss_3d_provider","Creative Labs EAX 3 (TM)");command("setfromcvar","mss_3d_provider","ui_mss_3d_provider");assert(s_cod1Provider->flags==33&&s_cod1Provider->latchedString&&!S_Cod1SoundMenuUseOpenAL());archive[0]=0;Cvar_WriteVariables(1);assert(strstr(archive,"seta mss_3d_provider \"Creative Labs EAX 3 (TM)\"\n"));restart();assert(!s_cod1Provider->latchedString&&S_Cod1SoundMenuUseOpenAL());command("set","ui_mss_3d_provider","Miles Fast 2D Positional Audio");command("setfromcvar","mss_3d_provider","ui_mss_3d_provider");assert(S_Cod1SoundMenuUseOpenAL()&&s_cod1Provider->latchedString);restart();assert(!S_Cod1SoundMenuUseOpenAL());groups++;
 clear();{char text[MAX_STRING_TOKENS];memset(text,'x',sizeof(text));text[MAX_STRING_TOKENS-4]=0;argcLeaf=4;argvLeaf[0]="set";argvLeaf[1]="bounded";argvLeaf[2]=text;argvLeaf[3]="tail";Cvar_Set_f();assert(strlen(Cvar_FindVar("bounded")->string)==MAX_STRING_TOKENS-3&&Cvar_FindVar("bounded")->string[MAX_STRING_TOKENS-4]==' ');}groups++;
 clear();{char text[MAX_STRING_TOKENS];memset(text,'y',sizeof(text));text[MAX_STRING_TOKENS-3]=0;command("set","bounded",text);assert(!*Cvar_FindVar("bounded")->string);}groups++;
 {const char*stereo[]={"0","-1","2","","invalid",".5"};for(i=0;i<6;i++){clear();command("set","mss_stereo",stereo[i]);start();assert(C1SW_DigitalChannels()==(Cvar_FindVar("mss_stereo")->integer?2u:1u)&&Cvar_Flags("mss_stereo")==33&&!strcmp(Cvar_FindVar("mss_stereo")->resetString,"1"));groups++;}}
 clear();command("set","ui_mss_stereo","0");start();assert(C1SW_DigitalChannels()==2&&Cvar_FindVar("ui_mss_stereo")->integer==0);groups++;
 clear();start();command("setfromcvar","mss_stereo","ui_mss_stereo");assert(C1SW_DigitalChannels()==2);command("set","mss_stereo","0");assert(C1SW_DigitalChannels()==2&&Cvar_FindVar("mss_stereo")->integer==1&&Cvar_FindVar("mss_stereo")->latchedString);archive[0]=0;Cvar_WriteVariables(1);assert(strstr(archive,"seta mss_stereo \"0\"\n"));restart();assert(C1SW_DigitalChannels()==1&&!Cvar_FindVar("mss_stereo")->latchedString);Cvar_Reset("mss_stereo");assert(C1SW_DigitalChannels()==1);restart();assert(C1SW_DigitalChannels()==2);groups++;
 clear();assert(groups==28);original_close();printf("PASS SOUND_CONFIG groups=%u actualCvar_init_restart_archive_originalBootstrap_rate; hardware/argv/FS/allocator/vid boundaries authored\n",groups);return 0;}
