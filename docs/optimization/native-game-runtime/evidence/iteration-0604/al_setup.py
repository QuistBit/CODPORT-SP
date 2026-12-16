from pathlib import Path
import hashlib,sys
w=Path(__file__).parent
def read(k):return (w/k).read_text('utf-8-sig')
def write(k,b):
 p=w/k
 if not p.exists() and __name__!='verify':
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
 assert p.read_bytes()==b,p
def sub(x,a,b):
 assert x.count(a)==1,a
 return x.replace(a,b)
resident=read('resident.inc')
resident=resident[:resident.index('#define ALab_Active()')]+resident[resident.index('#define Q_stricmp '):]
resident=resident.replace('static int sclBusy;', '''static int sclBusy;
extern unsigned Sample_Source(void);
extern double Sample_Cursor(void);
static unsigned sampleSource;
static int alBlocks,alNonzero;''')
pcm=read('pcm.c')
pcm=sub(pcm,'static void ALab_ResetStream(int i){assert(i>0&&i<MAX_STREAMING_SOUNDS);}', '#include "snd_al_lab.h"')
pcm=sub(pcm,'#include "resident.inc"',resident)
pcm=sub(pcm,'S_Cod1LoadedCacheReset();', '''S_Cod1LoadedCacheReset();
 assert(ALab_Init(22050,0,NULL)&&ALab_LoadedReady(22050));''')
pcm=sub(pcm,'if(stage==1)startCookie=l->playback;', '''if(stage==1){
      startCookie=l->playback;sampleSource=Sample_Source();
      assert(sampleSource&&fabs(Sample_Cursor())<.001);
   }''')
pcm=sub(pcm,'else if(stage==2)assert(l->playback==startCookie);', '''else if(stage==2){
      assert(l->playback==startCookie&&Sample_Source()==sampleSource);
      assert(fabs(Sample_Cursor()-911)<.001);
   }''')
pcm=sub(pcm,'total+=count;s_paintedtime+=count;', read('al_step.inc')+'   total+=count;s_paintedtime+=count;')
pcm=sub(pcm,'free(raw);pcmFrames=total;', '''assert(alNonzero>10000&&alBlocks>200&&total==290703);
 printf("openal actual=1 blocks=%d wraps=2 cursor=911 same_source=1 audible_blocks_test=1\\n",alBlocks);
 free(raw);pcmFrames=total;''')
pcm=sub(pcm,'module=7;reset_loops(63);\n assert(!numStreamingSounds&&opens==closes&&begins==ends);', '''module=7;reset_loops(63);
 assert(ALab_Active());ALab_Shutdown();assert(!ALab_Active());
 assert(!numStreamingSounds&&opens==closes&&begins==ends);''')
write('al_pcm.c',pcm.encode())
lib=w.parents[3]/'delivery-20261216-E0596/unpacked/soft_oal.dll'
raw=lib.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='606cf8b4c22c7ae00813585279ac045115907bc66d1483eb26355907021ea4b0'
for k in ('loopback','loopback-asan'):write(k+'/soft_oal.dll',raw)
print(len(pcm),len(raw))
