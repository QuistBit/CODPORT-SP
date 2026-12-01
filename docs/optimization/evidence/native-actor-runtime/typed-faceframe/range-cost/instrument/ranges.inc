/* Private, x86 GAME. Counts the selected old expressions only. Each range
 * ends before any caller callback or the next expression. */
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
enum {
 FF_READ_OTHER, FF_READ_SELECT, FF_READ_BEGIN, FF_READ_PUBLIC_STEP, FF_READ_PUBLIC_DRAIN,
 FF_READ_SCRIPTED_SELECT, FF_READ_SCRIPTED_SAMPLE, FF_READ_INSPECT,
 FF_READ_PREPARED, FF_READ_CTRL_STEP, FF_READ_CTRL_DRAIN, FF_READ_NORMAL, FF_READ_SOURCE,
 FF_CTRL_STEP_BUFFERS, FF_PUBLIC_STEP_RESUME, FF_SOURCE_BUFFERS, FF_SITES
};
static const char *const ffName[FF_SITES]={
 "read_clone", "face_select", "face_begin", "public_step_read", "public_drain_read",
 "scripted_select", "scripted_sample", "turret_inspect", "controller_prepared_read",
 "controller_step_read", "controller_drain_read", "normal_record_read", "source_publish_read",
 "controller_step_arguments", "public_step_resume_private", "source_publish_arguments"
};
typedef struct { unsigned calls,measured; long long ticks; } FFRange;
static FFRange ffRange[FF_SITES];
static FILE *ffCSV;
static uint64_t ffEpoch;
static int ffNow,ffSample,ffInitialized,ffActive,ffErrors;
static long long ffHz,ffCalibration,ffStart;
static long long FFQpc(void){LARGE_INTEGER q;QueryPerformanceCounter(&q);return q.QuadPart;}
static void FFFlush(void){
 int i;
 if(!ffCSV)return;
 for(i=0;i<FF_SITES;i++)if(ffRange[i].calls){
  fprintf(ffCSV,"%llu,%d,%d,%s,%u,%u,%lld,%lld,%lld,%d\n",(unsigned long long)ffEpoch,ffNow,ffSample,
    ffName[i],ffRange[i].calls,ffRange[i].measured,ffRange[i].ticks,ffHz,ffCalibration,ffErrors);
 }
 memset(ffRange,0,sizeof(ffRange));
}
static void FFClose(void){if(ffCSV){FFFlush();fclose(ffCSV);ffCSV=NULL;}}
static void FFMark(int id){
 if(!ffInitialized){
  const char*path=getenv("CODPORT_FACEFRAME_RANGES");int i;long long start;volatile long long v=0;LARGE_INTEGER h;
  ffInitialized=1;
  if(!path||!path[0])return;
  ffCSV=fopen(path,"ab+");if(!ffCSV)return;
  fseek(ffCSV,0,SEEK_END);
  if(ftell(ffCSV)==0)fputs("epoch,tick,sampled,site,calls,timed,self_qpc,hz,calibration_4096,overlaps\n",ffCSV);
  QueryPerformanceFrequency(&h);ffHz=h.QuadPart;
  start=FFQpc();for(i=0;i<4096;i++)v+=FFQpc()&1;ffCalibration=FFQpc()-start;
  atexit(FFClose);
 }
 if(!ffCSV)return;
 if(ffActive)++ffErrors;
 if(ffEpoch!=cod1EntityEpoch||ffNow!=level.time){
  int t=level.time/50;
  FFFlush();ffEpoch=cod1EntityEpoch;ffNow=level.time;ffSample=level.time>=0 && t%8==((t/8)*5+3)%8;
 }
 ++ffRange[id].calls;ffActive=id+1;
 if(ffSample)ffStart=FFQpc();
}
static int FFDone(int id,int answer){
 if(ffCSV){
  if(ffSample){long long end=FFQpc();ffRange[id].ticks+=end-ffStart;++ffRange[id].measured;}
  if(ffActive!=id+1)++ffErrors;
  ffActive=0;
 }
 return answer;
}
#define FF_RANGE(site,expr) (FFMark(site),FFDone(site,(expr)))
