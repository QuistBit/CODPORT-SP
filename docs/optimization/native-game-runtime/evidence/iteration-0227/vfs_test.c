#include <windows.h>
#include <io.h>
#include <direct.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include "game/q_shared.h"
#include "qcommon/qcommon.h"
#define CHECK(x) ((x)?(void)0:(fprintf(stderr,"FAIL %d %s\n",__LINE__,#x),ExitProcess(3)))
static void*allocations[300000];static unsigned allocation_count,live,temp_live,groups;
static void*owned_alloc(size_t n){unsigned char*p=calloc(1,(n?n:1)+16);CHECK(p&&allocation_count<300000);*(unsigned*)p=allocation_count;allocations[allocation_count++]=p;live++;return p+16;}
void Z_Free(void*p){unsigned char*base=(unsigned char*)p-16;unsigned i;CHECK(p);i=*(unsigned*)base;CHECK(i<allocation_count&&allocations[i]==base);allocations[i]=NULL;free(base);live--;}
void*Z_Malloc(int n){CHECK(n>=0);return owned_alloc((size_t)n);}
char*CopyString(const char*s){char*p=owned_alloc(strlen(s)+1);strcpy(p,s);return p;}
void*Hunk_AllocateTempMemory(int n){temp_live++;return Z_Malloc(n);}
void Hunk_FreeTempMemory(void*p){CHECK(temp_live);temp_live--;Z_Free(p);}
void Hunk_ClearTempMemory(void){CHECK(!temp_live);}
void QDECL Com_Printf(const char*fmt,...){CHECK(fmt);CHECK(!strstr(fmt,"overflow"));}
void QDECL Com_DPrintf(const char*fmt,...){CHECK(fmt);}
void QDECL Com_Error(int code,const char*fmt,...){(void)code;CHECK(fmt);fprintf(stderr,"unexpected engine error\n");ExitProcess(4);}
void QDECL Sys_Error(const char*fmt,...){CHECK(fmt);ExitProcess(5);}
int Com_Filter(char*f,char*n,int c){(void)f;(void)n;(void)c;CHECK(0);return 0;}
int Com_FilterPath(char*f,char*n,int c){(void)f;(void)n;(void)c;CHECK(0);return 0;}
qboolean CL_GameCommand(void){CHECK(0);return qfalse;}
qboolean SV_GameCommand(void){CHECK(0);return qfalse;}
qboolean UI_GameCommand(void){CHECK(0);return qfalse;}
void CL_ForwardCommandToServer(const char*s){(void)s;CHECK(0);}
void Sys_EndStreamedFile(fileHandle_t f){(void)f;CHECK(0);}
void Sys_StreamSeek(fileHandle_t f,int o,int origin){(void)f;(void)o;(void)origin;CHECK(0);}
qboolean com_fullyInitialized;
cvar_t *com_journal,*com_cl_running,*com_sv_running;fileHandle_t com_journalDataFile;
void Com_Memcpy(void*d,const void*s,const size_t n){memcpy(d,s,n);}
void Com_Memset(void*d,const int v,const size_t n){memset(d,v,n);}
qboolean Com_SafeMode(void){CHECK(0);return qfalse;}
void Com_StartupVariable(const char*s){(void)s;CHECK(0);}
void Sys_Print(const char*s){CHECK(s);CHECK(0);}
char*Sys_DefaultCDPath(void){CHECK(0);return NULL;}
char*Sys_DefaultInstallPath(void){CHECK(0);return NULL;}
char*Sys_DefaultHomePath(void){CHECK(0);return NULL;}
void Com_AppendCDKey(const char*s){(void)s;CHECK(0);}
void Com_ReadCDKey(const char*s){(void)s;CHECK(0);}
/* GENERATED_UI_GATE */
/* GENERATED_OS_LIST */
#include "qcommon/cod1_log_win.inc"
#include "qcommon/files.c"
#include "qcommon/cod1_user_config_owner.h"
static void expect_text(const char*name,const char*expected){void*p;int n=FS_ReadFile(name,&p);CHECK(n==(int)strlen(expected)&&p&&!memcmp(p,expected,(size_t)n));FS_FreeFile(p);CHECK(!FS_LoadStack()&&!temp_live);groups++;}
static void write_os(const char*root,const char*game,const char*name,const char*text){char p[1024];FILE*f;snprintf(p,sizeof(p),"%s/%s/%s",root,game,name);f=fopen(p,"wb");CHECK(f&&fwrite(text,1,strlen(text),f)==strlen(text)&&!fclose(f));}
static void assert_closed(void){unsigned i;CHECK(!FS_LoadStack()&&!temp_live);for(i=1;i<MAX_FILE_HANDLES;i++)CHECK(!fsh[i].handleFiles.file.o);}
static void original_resource(const char*name,const char*private_name,const char*expected_dir){char p[1024];FILE*f;void*data;long n;unsigned char*expected;int got;snprintf(p,sizeof(p),"%s/%s",expected_dir,private_name);f=fopen(p,"rb");CHECK(f&&!fseek(f,0,SEEK_END));n=ftell(f);CHECK(n>0&&!fseek(f,0,SEEK_SET));expected=malloc((size_t)n);CHECK(expected&&fread(expected,1,(size_t)n,f)==(size_t)n&&!fclose(f));got=FS_ReadFile(name,&data);CHECK(got==n&&data&&!memcmp(data,expected,(size_t)n));FS_FreeFile(data);free(expected);assert_closed();groups++;}
static void set_paths(const char*base,const char*home){fs_debug=Cvar_Get("fs_debug","0",0);fs_copyfiles=Cvar_Get("fs_copyfiles","0",0);fs_restrict=Cvar_Get("fs_restrict","0",0);fs_cdpath=Cvar_Get("fs_cdpath","",0);fs_basepath=Cvar_Get("fs_basepath",base,0);fs_homepath=Cvar_Get("fs_homepath",home,0);}
static void pack_refs(unsigned expected){searchpath_t*sp;unsigned count=0;for(sp=fs_searchpaths;sp;sp=sp->next)if(sp->pack){count+=sp->pack->referenced[0]!=0;CHECK(!sp->pack->referenced[1]&&!sp->pack->referenced[2]&&!sp->pack->referenced[3]);}CHECK(count==expected);}
static void check_reference_reads(void){FS_ClearPakReferences(0);pack_refs(0);CHECK(FS_FOpenFileRead("ref_probe.gsc",NULL,qfalse)>0);pack_refs(0);expect_text("priority.cfg","pak1\n");pack_refs(0);groups++;expect_text("ref_probe.gsc","gsc\n");pack_refs(1);FS_ClearPakReferences(FS_UI_REF|FS_CGAME_REF);pack_refs(1);FS_ClearPakReferences(0);expect_text("vm/ui.qvm","module\n");pack_refs(1);expect_text("vm/cgame.qvm","module\n");expect_text("vm/qagame.qvm","module\n");pack_refs(1);groups++;FS_ClearPakReferences(0);expect_text("a","short\n");pack_refs(1);FS_ClearPakReferences(0);CHECK(FS_FOpenFileRead("missing_reference_probe.gsc",NULL,qfalse)==0);pack_refs(0);assert_closed();groups++;}
int main(int argc,char**argv){char base[1024],home[1024],path[1024];void*p;fileHandle_t h;unsigned i,before;FILE*f;CHECK(argc==4);Swap_Init();Cbuf_Init();Cmd_Init();Cvar_Init();snprintf(base,sizeof(base),"%s/base",argv[3]);snprintf(home,sizeof(home),"%s/home",argv[3]);set_paths(base,home);FS_InitLocalizedSearch();CHECK((fs_language->flags&(CVAR_ARCHIVE|CVAR_LATCH))==(CVAR_ARCHIVE|CVAR_LATCH)&&fs_language->integer==0);CHECK((fs_ignoreLocalized->flags&(CVAR_LATCH|CVAR_CHEAT))==(CVAR_LATCH|CVAR_CHEAT)&&fs_ignoreLocalized->integer==0);FS_AddGameDirectory(argv[1],"main");FS_PublishLanguageAvailability();CHECK(se.entries.size>0);{SEPaths found={0};unsigned j;SE_Discover("localizedstrings",&found);CHECK(!se_error&&found.size==51);for(j=0;j<found.size;j++)Z_Free(found.items[j]);Z_Free(found.items);printf("StringEd_Steam_files=51 entries=%u\n",se.entries.size);}CHECK(Cvar_VariableIntegerValue("cl_languagesavailable")==1&&!language_gate());original_resource("default.cfg","localized_english_pak0.pk3-default.cfg.private",argv[2]);original_resource("configure.cfg","configure.cfg.private",argv[2]);original_resource("configure.csv","configure.csv.private",argv[2]);FS_AddGameDirectory(base,"main");FS_PublishLanguageAvailability();check_reference_reads();CHECK(Cvar_VariableIntegerValue("cl_languagesavailable")==3);CHECK(language_gate());Cbuf_AddText("set cl_languagesavailable 0\n");Cbuf_Execute();CHECK(Cvar_VariableIntegerValue("cl_languagesavailable")==0);FS_PublishLanguageAvailability();CHECK(Cvar_VariableIntegerValue("cl_languagesavailable")==3&&language_gate());expect_text("directory_only.cfg","english-directory\n");expect_text("parent_independent.cfg","plain-pak\n");{searchpath_t *sp;int empty=0,cvs=0,child=0;for(sp=fs_searchpaths;sp;sp=sp->next)if(sp->dir){if(!strcmp(sp->dir->gamedir,"main_german"))empty++;if(!strcmp(sp->dir->gamedir,"main_polish"))cvs++;if(!strcmp(sp->dir->gamedir,"main_italian"))child++;}CHECK(!empty&&!cvs&&child==1);}CHECK(!strcmp(fs_gamedir,"main"));expect_text("priority.cfg","pak1\n");before=live;FS_AddGameDirectory(base,"main");CHECK(live==before);groups++;FS_AddGameDirectory(home,"main");expect_text("priority.cfg","home\n");CHECK(FS_ReadFile("absent-native.cfg",&p)==-1&&!p);groups++;Cvar_Set("vfs_owner","baseline");C1_QueueUserConfig();Cbuf_Execute();CHECK(!strcmp(Cvar_VariableString("vfs_owner"),"legacy"));groups++;write_os(home,"main","config.cfg","");CHECK(FS_ReadFile("config.cfg",NULL)==0);Cvar_Set("vfs_owner","baseline");C1_QueueUserConfig();Cbuf_Execute();CHECK(!strcmp(Cvar_VariableString("vfs_owner"),"baseline"));groups++;write_os(home,"main","config.cfg","seta vfs_owner \"native\"\n");C1_QueueUserConfig();Cbuf_Execute();CHECK(!strcmp(Cvar_VariableString("vfs_owner"),"native"));groups++;h=FS_FOpenFileWrite(C1_USER_CONFIG_NAME);CHECK(h);Cvar_WriteVariables(h);FS_FCloseFile(h);Cvar_Set("vfs_owner","changed");C1_QueueUserConfig();Cbuf_Execute();CHECK(!strcmp(Cvar_VariableString("vfs_owner"),"native"));assert_closed();groups++;FS_AddGameDirectory(base,"mod");FS_AddGameDirectory(home,"mod");expect_text("priority.cfg","mod\n");CHECK(!strcmp(fs_gamedir,"mod"));h=FS_FOpenFileWrite(C1_USER_CONFIG_NAME);CHECK(h);FS_Printf(h,"seta vfs_owner \"modwrite\"\n");FS_FCloseFile(h);C1_QueueUserConfig();Cbuf_Execute();CHECK(!strcmp(Cvar_VariableString("vfs_owner"),"modwrite"));assert_closed();groups++;snprintf(path,sizeof(path),"%s/mod/config.cfg",home);f=fopen(path,"rb");CHECK(f&&!fclose(f));CHECK(fs_languageTranslate&&fs_languageTranslate->flags==CVAR_LATCH);CHECK(!strcmp(FS_StringEdTranslate("PROBE_LINE"),"one\ntwo"));Cvar_Set("cl_languagetranslate","0");{const char*key="PROBE_LINE";CHECK(FS_StringEdTranslate(key)==key);}Cvar_Set("cl_languagetranslate","1");CHECK(!strcmp(FS_StringEdGet("PROBE_LINE",0),"one\ntwo")&&!strcmp(FS_StringEdGet("PROBE_TEXT",0),"overlaid"));Cvar_Set("cl_language","1");FS_PublishLanguageAvailability();CHECK(!strcmp(FS_StringEdGet("PROBE_LINE",0),"traduit")&&!FS_StringEdGet("PROBE_TEXT",0));Cvar_Set("cl_language","7");FS_PublishLanguageAvailability();CHECK(fs_language->integer==7&&!se.entries.size&&!FS_StringEdGet("PROBE_LINE",0));Cvar_Set("cl_language","0");FS_PublishLanguageAvailability();CHECK(!strcmp(FS_StringEdGet("PROBE_LINE",0),"one\ntwo"));FS_Shutdown(qtrue);CHECK(!FS_StringEdGet("PROBE_LINE",0));CHECK(!FS_Initialized());FS_AddGameDirectory(base,"locale");expect_text("locale.cfg","english\n");CHECK(FS_FOpenFileRead("french_only.cfg",NULL,qfalse)==0);CHECK(FS_FileIsInPAK("french_only.cfg",NULL)==-1);{int count;char**list=FS_ListFiles("",".cfg",&count);int j;for(j=0;j<count;j++)CHECK(strcmp(list[j],"french_only.cfg"));FS_FreeFileList(list);}Cvar_Set("cl_language","1");expect_text("locale.cfg","french\n");Cvar_Set("fs_ignoreLozalized","1");CHECK(FS_ReadFile("locale.cfg",NULL)==-1);Cvar_Set("fs_ignoreLozalized","0");Cvar_Set("cl_language","1");FS_PublishLanguageAvailability();CHECK(fs_language->integer==0&&!fs_language->latchedString&&Cvar_VariableIntegerValue("cl_languagesavailable")==2);FS_Shutdown(qtrue);CHECK(!FS_Initialized());for(i=0;i<allocation_count;i++)if(allocations[i])free(allocations[i]);printf("PASS VFS groups=%u original_resources=3 real_files_ZIP_Cvar_cmd=1 empty_native_authoritative=1 legacy_read_only=1 home_game_writes=1 foreign_locale_filtered=1 localized_directories=PASS availability_count_and_UI_gate=PASS native_PK3_localization=PASS StringEd_catalog=PASS selection_and_translation=PASS reference_reads=PASS\n",groups);return 0;}
