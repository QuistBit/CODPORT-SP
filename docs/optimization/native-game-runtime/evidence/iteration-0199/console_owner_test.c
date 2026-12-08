#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "q_shared.h"
#include "qcommon.h"
#define MAXPRINTMSG 4096
static fileHandle_t logfile;static qboolean logNeedsFlush;static char*rd_buffer;static int rd_buffersize;static void(*rd_flush)(char*);
static cvar_t dedicated,logging,asyncLogging;cvar_t*com_dedicated=&dedicated,*com_logfile=&logging,*com_asyncLog=&asyncLogging;
qboolean com_errorEntered;
static FILE*stream;static unsigned groups,serial,opens,flushes,publishes,asyncCalls;static int ready=1,failOpen,openDebug,asyncValue;static char directory[64],consoleOutput[32768],systemOutput[32768],redirected[32768];
static void append(char*out,const char*s){assert(strlen(out)+strlen(s)<32768);strcat(out,s);}
void CL_ConsolePrint(char*s){append(consoleOutput,s);}void Sys_Print(const char*s){append(systemOutput,s);}
void QDECL Com_Error(int n,const char*f,...){(void)n;(void)f;abort();}
qboolean FS_Initialized(void){return ready;}
fileHandle_t FS_FOpenFileWrite(const char*name){char path[256];assert(!strcmp(name,"console.log"));opens++;if(openDebug)Com_Printf("fs open observer\n");if(failOpen)return 0;assert(!stream);snprintf(path,sizeof(path),"%s/%s",directory,name);stream=fopen(path,"wb");assert(stream&&!setvbuf(stream,NULL,_IOFBF,16384));return 1;}
int FS_Write(const void*p,int n,fileHandle_t f){assert(f==1&&stream&&n>=0);return(int)fwrite(p,1,(size_t)n,stream);}
void FS_EnableAsyncLog(fileHandle_t f,int enabled){assert(f==1&&stream);asyncCalls++;asyncValue=enabled;}
void FS_Flush(fileHandle_t f){assert(f==1&&stream&&!fflush(stream));flushes++;}
void FS_FlushLog(fileHandle_t f,int wait){assert(f==1&&!wait&&stream&&!fflush(stream));publishes++;}
#include "actual_logger.inc"
static void read_file(const char*name,char*out,size_t size){char path[256];FILE*f;size_t n;snprintf(path,sizeof(path),"%s/%s",directory,name);f=fopen(path,"rb");if(!f){*out=0;return;}n=fread(out,1,size-1,f);out[n]=0;assert(!ferror(f)&&!fclose(f));}
static void reset(void){FILE*f;char path[256];if(stream){Com_FlushLog();assert(!fclose(stream));stream=NULL;}logfile=0;logNeedsFlush=qfalse;ready=1;failOpen=openDebug=0;logging.integer=2;dedicated.integer=0;asyncLogging.integer=0;com_errorEntered=qfalse;opens=flushes=publishes=asyncCalls=0;consoleOutput[0]=systemOutput[0]=redirected[0]=0;assert(!rd_buffer&&!rd_flush);snprintf(directory,sizeof(directory),"case-%02u",++serial);assert(CreateDirectoryA(directory,NULL));snprintf(path,sizeof(path),"%s/rtcwconsole.log",directory);f=fopen(path,"wb");assert(f&&fputs("historical sentinel",f)>=0&&!fclose(f));}
static void legacy_untouched(void){char text[128];read_file("rtcwconsole.log",text,sizeof(text));assert(!strcmp(text,"historical sentinel"));}
static void redirected_flush(char*s){append(redirected,s);}
int main(void){char text[16384],buffer[64],longText[MAXPRINTMSG*2];_set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);SetErrorMode(SEM_NOGPFAULTERRORBOX);
 reset();logging.integer=0;Com_Printf("disabled\n");assert(!opens&&!stream&&!strcmp(systemOutput,"disabled\n"));legacy_untouched();groups++;
 reset();ready=0;Com_Printf("before fs\n");assert(!opens&&!stream);ready=1;Com_Printf("after fs\n");assert(opens==1&&logfile);read_file("console.log",text,sizeof(text));assert(strstr(text,"logfile opened on")&&strstr(text,"after fs\n")&&!strstr(text,"before fs\n"));legacy_untouched();groups++;
 reset();openDebug=1;asyncLogging.integer=1;Com_Printf("immediate\n");assert(opens==1&&asyncValue==1&&asyncCalls&&flushes);read_file("console.log",text,sizeof(text));assert(strstr(systemOutput,"fs open observer\n")&&!strstr(text,"fs open observer")&&strstr(text,"immediate\n"));legacy_untouched();groups++;
 reset();Com_Printf("initial\n");logging.integer=1;{unsigned before=flushes;Com_Printf("deferred\n");assert(logNeedsFlush&&flushes==before);read_file("console.log",text,sizeof(text));assert(!strstr(text,"deferred\n"));Com_PublishLog();assert(!logNeedsFlush&&publishes==1);read_file("console.log",text,sizeof(text));assert(strstr(text,"deferred\n"));Com_FlushLog();assert(flushes==before);}legacy_untouched();groups++;
 reset();Com_Printf("initial\n");logging.integer=1;com_errorEntered=qtrue;{unsigned before=flushes;Com_Printf("error text\n");assert(!logNeedsFlush&&flushes==before+1);read_file("console.log",text,sizeof(text));assert(strstr(text,"error text\n"));}legacy_untouched();groups++;
 reset();failOpen=1;Com_Printf("refused\n");assert(opens==1&&!logfile&&strstr(systemOutput,"cannot create console.log")&&!strstr(systemOutput,"rtcwconsole.log"));failOpen=0;Com_Printf("retry\n");assert(opens==2&&logfile);read_file("console.log",text,sizeof(text));assert(strstr(text,"retry\n")&&!strstr(text,"refused\n"));legacy_untouched();groups++;
 reset();dedicated.integer=1;Com_Printf("dedicated\n");assert(!*consoleOutput&&strstr(systemOutput,"dedicated\n"));read_file("console.log",text,sizeof(text));assert(strstr(text,"dedicated\n"));legacy_untouched();groups++;
 reset();Com_BeginRedirect(buffer,sizeof(buffer),redirected_flush);Com_Printf("redirected %d\n",7);assert(!opens&&!stream&&!*systemOutput);Com_EndRedirect();assert(!strcmp(redirected,"redirected 7\n")&&!rd_buffer&&!rd_flush);legacy_untouched();groups++;
 reset();Com_Printf("initial\n");memset(longText,'x',sizeof(longText)-1);longText[sizeof(longText)-1]=0;Com_Printf("%s",longText);read_file("console.log",text,sizeof(text));assert(strlen(text)>MAXPRINTMSG&&strlen(text)<MAXPRINTMSG+256&&text[strlen(text)-1]=='x');legacy_untouched();groups++;
 Com_FlushLog();assert(!fclose(stream));stream=NULL;printf("PASS CONSOLE_OWNER groups=%u legacy_untouched=9 recursion_failure_retry_redirect_flush_modes=PASS\n",groups);return 0;}
