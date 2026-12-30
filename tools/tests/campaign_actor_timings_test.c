/* Production timing module with controlled clocks and an in-memory log. */
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define COD1_ACTOR_TELEMETRY 1
#include "cod1_actor_timings.h"
typedef struct {int integer;} cvar_t;
static cvar_t enabled={1},speed={0},logging={2},cap={60};
static cvar_t *com_logfile=&logging,*com_speeds=&speed,*com_maxfps=&cap;
static int logfile=7,active=1,writes,badClock;
static c1atServer_t server={17,1000,7,0,"pathfinder"};
static uint64_t fake=1000;
static char output[32768];
static int FS_Initialized(void){return 1;}
static int R241TraceRendererSmpActive(void){return 1;}
static int ReadTime(LARGE_INTEGER *v){v->QuadPart=fake;return !badClock;}
static int ReadHz(LARGE_INTEGER *v){v->QuadPart=1000000;return !badClock;}
static void Com_WriteLog(const char *text){
    assert(strlen(output)+strlen(text)<sizeof(output)&&C1AT_Clock()==0);
    strcat(output,text);++writes;
    fake+=7;
}
int SV_ReadActorTiming(c1atServer_t *out){*out=server;return active;}
#define QueryPerformanceCounter ReadTime
#define QueryPerformanceFrequency ReadHz
#include "cod1_actor_timings.inc"
#undef QueryPerformanceCounter
#undef QueryPerformanceFrequency
static void span(int k,unsigned us){
    uint64_t a=C1AT_Clock();fake+=us;C1AT_Span(k,a);
}
static void flip(int ok,unsigned us){
    c1atFlip_t f=C1AT_FlipBegin();fake+=us;C1AT_FlipEnd(f,ok);
}
static DWORD WINAPI render(LPVOID arg){
    assert(arg==NULL&&!C1AT_Clock());
    flip(1,250);
    fake+=15000;
    flip(1,500);
    return 0;
}
static void handoff(void){
    HANDLE t=CreateThread(NULL,0,render,NULL,0,NULL);
    assert(t&&WaitForSingleObject(t,5000)==WAIT_OBJECT_0);
    CloseHandle(t);
}
static void stop(void){
    C1AT_Close();
    assert(!c1atActive&&!c1atQueue.epoch&&!c1atRun.bytes);
}
int main(void){
    c1atFlip_t open;
    uint64_t mark;
    unsigned i;
    com_actorTelemetry=&enabled;
    enabled.integer=0;C1AT_Open();assert(!C1AT_Clock()&&!C1AT_FlipBegin().epoch);
    enabled.integer=1;active=0;C1AT_Open();assert(!C1AT_Clock());
    active=1;logfile=0;C1AT_Open();assert(!C1AT_Clock());logfile=7;
    logging.integer=0;C1AT_Open();assert(!C1AT_Clock());logging.integer=2;
    speed.integer=4;C1AT_Open();assert(!C1AT_Clock());
    enabled.integer=2;badClock=1;C1AT_Open();assert(!C1AT_Clock());
    badClock=0;C1AT_Open();assert(C1AT_Clock());stop();
    enabled.integer=1;speed.integer=0;
    C1AT_Open();assert(C1AT_Clock());
    span(C1AT_CAP,250);
    mark=C1AT_Clock();
    for(i=0;i<4;i++){span(C1AT_STEP,57500);server.time+=50;}
    span(C1AT_PUBLISH,1500);C1AT_Span(C1AT_SERVER,mark);
    span(C1AT_EVENT,1000);
    mark=C1AT_Clock();handoff();C1AT_Span(C1AT_CLIENT,mark);
    C1AT_End(2048,250,200,0);
    assert(!writes&&!c1atActive&&c1atFrame.swaps==2&&c1atFrame.intervals==1);
    C1AT_Open();span(C1AT_CAP,50);
    mark=C1AT_Clock();
    span(C1AT_FLUSH,1100);fake+=100;C1AT_Span(C1AT_WRITE,mark);
    span(C1AT_SLICE,350);span(C1AT_BARRIER,17);
    server.residual=32;
    open=C1AT_FlipBegin();C1AT_End(2049,25,25,1);
    stop();assert(writes==1);
    assert(strstr(output,"t=1000,1200 delta=250,200 residual=7,7 config=60,0,1,2,0 "));
    assert(strstr(output,"us=248500,231500,15750,250,230000,1500,0,0 input=1000,0,0 "));
    assert(strstr(output,"swap=2,750,500,1,15500,15500,0,0 bad=0 due=4,57500,57500,57500,57500\n"));
    assert(strstr(output,"log=1,1200,1100,0,0 "));
    assert(strstr(output,"due=0\n"));
    printf("%s",output);
    C1AT_Open();C1AT_FlipEnd(open,1);assert(c1atQueue.read==c1atQueue.write);
    flip(0,200);flip(1,400);
    C1AT_End(2050,1,1,0);
    assert(c1atFrame.swaps==1&&!c1atFrame.intervals&&c1atFrame.failed==1);
    C1AT_Open();
    for(i=0;i<C1AT_RING+5;i++)flip(1,200);
    C1AT_End(2051,1,1,0);
    assert(c1atFrame.swaps==C1AT_RING-1&&c1atFrame.dropped==6&&!c1atRun.previous);
    C1AT_Open();mark=C1AT_Clock();C1AT_Span(C1AT_SERVER,mark+1);C1AT_End(2052,1,1,0);
    assert(c1atFrame.invalid);
    C1AT_Open();server.id++;C1AT_End(2053,1,1,0);
    assert(!c1atRun.epoch&&!strstr(output,"frame=2053 "));
    C1AT_Open();span(C1AT_CAP,500000);C1AT_End(2054,1,1,0);
    assert(c1atRun.overhead==7&&!c1atRun.bytes);
    C1AT_Open();span(C1AT_CAP,1);C1AT_End(2055,1,1,0);stop();
    assert(strstr(output,"log=0,0,0,0,7 "));
    output[0]=0;
    for(i=0;i<100;i++){
        C1AT_Open();span(C1AT_CAP,1000);C1AT_End(2100+i,1,1,0);
    }
    stop();
    unsigned lines=0;
    for(char *p=output;*p;p++)lines+=*p=='\n';
    assert(lines==100);
    puts("PASS actor timing gates, threaded swaps, four due, partial, loss, batch, map change");
    return 0;
}
