/* Installed original MSS opens a real local output driver. No voices/assets
 * or original instructions/tables are embedded; actual device facts are local. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static unsigned rd(const unsigned char*p,unsigned o){unsigned n;memcpy(&n,p+o,4);return n;}
int main(int argc,char**argv){HMODULE module;unsigned char*base,*driver;int(__stdcall*startup)(void);void(__stdcall*shutdown)(void);int(__stdcall*preference)(unsigned,int);void*(__stdcall*open)(unsigned,unsigned,unsigned,unsigned);void(__stdcall*close)(void*);unsigned(__stdcall*latency)(void*);const char*(__stdcall*error)(void);unsigned rates[]={11025,22050,44100},i,channels,success=0;
 _set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);SetErrorMode(SEM_NOGPFAULTERRORBOX);setvbuf(stdout,NULL,_IONBF,0);assert(argc==2);module=LoadLibraryExA(argv[1],NULL,LOAD_WITH_ALTERED_SEARCH_PATH);assert(module);base=(void*)module;
 startup=(void*)GetProcAddress(module,"_AIL_startup@0");shutdown=(void*)GetProcAddress(module,"_AIL_shutdown@0");preference=(void*)GetProcAddress(module,"_AIL_set_preference@8");open=(void*)GetProcAddress(module,"_AIL_open_digital_driver@16");close=(void*)GetProcAddress(module,"_AIL_close_digital_driver@4");latency=(void*)GetProcAddress(module,"_AIL_digital_latency@4");error=(void*)GetProcAddress(module,"_AIL_last_error@0");assert(startup&&shutdown&&preference&&open&&close&&latency&&error);assert(startup());
 printf("PREFERENCES old1=%d route15=%u cap14=%u ms45=%u special36=%u\n",preference(1,77),rd(base,0x5664c),rd(base,0x56648),rd(base,0x566c4),rd(base,0x566a0));
 for(i=0;i<3;i++)for(channels=1;channels<=2;channels++){
  driver=open(rates[i],2,channels,0); /* actual original ENGINE passes width2, not16 */
  if(!driver){printf("UNAVAILABLE rate=%u channels=%u error=%s\n",rates[i],channels,error());continue;}
  success++;printf("DRIVER requested_rate=%u requested_bits=2 channels=%u rate=%u format=%u channels_latched=%u width=%u scalar_count=%u frames=%u build_bytes=%u pcm_bytes=%u mono_bytes=%u voices=%u route15=%u primary_bytes=%u bytes_per_second=%u latency_ms=%u ds=%u wave=%u\n",rates[i],channels,rd(driver,0x14),rd(driver,0x18),rd(driver,0x20),rd(driver,0x24),rd(driver,0x28),rd(driver,0x2c),rd(driver,0x3c),rd(driver,0x64),rd(driver,0x340),rd(driver,0x38),rd(base,0x5664c),rd(driver,0xec),rd(driver,0x94),latency(driver),rd(driver,0xa8)!=0,rd(driver,0x30)!=0);
  assert(rd(driver,0x14)==rates[i]&&rd(driver,0x20)==channels&&rd(driver,0x24)==2&&rd(driver,0x38)==77&&rd(driver,0x28)==rd(driver,0x2c)*channels&&rd(driver,0x3c)==rd(driver,0x28)*4&&rd(driver,0x340)==rd(driver,0x2c)*4&&rd(driver,0x64)==rd(driver,0x28)*2);close(driver);
 }
 shutdown();assert(FreeLibrary(module));printf("PASS DRIVER_QUANTUM local_device_success=%u attempts=6 original_open_original_init_original_latency_original_close\n",success);return 0;}
