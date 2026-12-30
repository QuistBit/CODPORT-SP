/* Link the actual Windows DMA entry points against small controlled callers.
 * The diagnostic output has real QPC time. No physical device is opened. */
#include "pcm/inputs/src/client/snd_local.h"
#include "pcm/inputs/src/win32/win_local.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define CHECK(x) do { if(!(x)) {fprintf(stderr,"failed at %d: %s\n",__LINE__,#x);exit(1);} } while(0)
WinVars_t g_wv;
dma_t dma;
int s_paintedtime;
static cvar_t rate;
cvar_t *s_khz=&rate;
static int queries,starts;
void QDECL Com_Printf(const char *fmt,...){
 CHECK(!strstr(fmt,"Initializing DirectSound"));
 if(strstr(fmt,"[E0331 PCM] software output active"))++starts;
}
void QDECL Com_DPrintf(const char *fmt,...){(void)fmt;}
void S_Shutdown(void){CHECK(0);}
int Cvar_VariableIntegerValue(const char *name){
 CHECK(!strcmp(name,"s_e0331Pcm"));++queries;return 1;
}
static void consume(int frames){
 int last=0;
 for(unsigned step=0;step<250;++step){
  int cursor=SNDDMA_GetDMAPos();
  CHECK(cursor>=last && cursor<=2*frames && !(cursor&1));
  if(cursor==2*frames)return;
  last=cursor;
  Sleep(1);
 }
 CHECK(0);
}
static void entry(int setting,int frequency){
 s_khz->integer=setting;
 s_paintedtime=0;
 CHECK(SNDDMA_Init());
 CHECK(dma.channels==2&&dma.samplebits==16&&dma.speed==frequency&&dma.samples==32768);
 CHECK(!dma.buffer&&SNDDMA_GetDMAPos()==0);
 SNDDMA_Activate();
 SNDDMA_BeginPainting();
 CHECK(dma.buffer);
 for(int i=0;i<512;i++)((uint16_t *)dma.buffer)[i]=(uint16_t)(i+1);
 s_paintedtime=256;
 Sleep(3);
 CHECK(SNDDMA_GetDMAPos()==0);
 SNDDMA_Submit();
 CHECK(!dma.buffer);consume(256);
 Sleep(3);CHECK(SNDDMA_GetDMAPos()==512);
 SNDDMA_BeginPainting();
 CHECK(dma.buffer);
 memset(dma.buffer+1024,0,512);
 s_paintedtime=384;
 SNDDMA_Submit();
 CHECK(!dma.buffer);consume(384);
 SNDDMA_Shutdown();
 CHECK(!dma.samples&&!dma.buffer&&!dma.speed);
 printf("PASS DMA rate=%d committed=384 cursor=768 init=%d opt_in=%d\n",frequency,starts,queries);
}
int main(void){
 entry(22,22050);
 entry(44,44100);
 entry(11,11025);
 entry(22,22050);
 CHECK(starts==4&&queries==4);
 return 0;
}
