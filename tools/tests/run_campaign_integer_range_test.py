"""Check both integer commands from linked GSC down to the shared GAME stream."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN, stage

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <limits.h>
#include <stdint.h>
#include "gsc_fixture.c"
#include "gsc_session.h"

enum {COD1_RNG_POLICY_FRESH_SP=1,COD1_RNG_POLICY_LEGACY=2,GT_SINGLE_PLAYER=2,qtrue=1,qfalse=0};
typedef int qboolean;
#define COD1_GSC_TEST_WIP 1
static struct {int integer;}g_gametype={GT_SINGLE_PLAYER};
static struct {int time,restarted;}level;
static uint64_t gscTestMapEpoch=2,gscTestId;
static GscSession *gscTestSession;
static int gscTestEntityMode=42,gscTestStopRequested,gscTestCompleted;
static int attempts,seen,scenario;
static uint32_t expected;
static int32_t values[12];
static uint64_t G_Cod1EntityMapEpoch(void){return gscTestMapEpoch;}
static int G_Cod1MapEntities(void){return 1;}
static int GscTestModuleReadCurrent(void){return 1;}
static void GscTestError(char*e,size_t n,const char*s){if(n)snprintf(e,n,"%s",s);}
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
static int trap_Cvar_VariableIntegerValue(const char*key){return 0;}
static int trap_Milliseconds(void){return -19033;}
#include "g_cod1_rng_owner.inc"
#include "gsc_host/g_cod1_randomint_host.inc"

/* Independent 64-bit calculation, including floor division for negative
 * signed low products. No implementation-defined unsigned-to-signed cast. */
static int64_t signedword(int64_t v){
 int64_t u=v%INT64_C(4294967296);
 if(u>INT32_MAX)u-=INT64_C(4294967296);
 if(u<INT32_MIN)u+=INT64_C(4294967296);
 return u;
}
static int32_t reference(int64_t lo,int64_t hi,int64_t sample){
 int64_t product=signedword((hi-lo)*sample);
 int64_t whole=product>=0?product/32768:-((32767-product)/32768);
 return (int32_t)signedword(lo+whole);
}
static void arithmetic(void){
 const int32_t cases[][2]={{2,4},{3,5},{3,8},{10,25},{10,45},{-38,-1},{-5,17},
  {INT32_MIN,INT32_MAX},{INT32_MIN,0},{0,INT32_MAX},{INT32_MAX-1,INT32_MAX},{-100000,100000}};
 for(int j=0;j<12;j++){
  int32_t a=cases[j][0],b=cases[j][1];
  int32_t n=randomint_signed((uint32_t)b-(uint32_t)a);
  for(unsigned i=0;i<32768;i++)assert(randomint_project(a,n,i)==reference(a,b,i));
 }
 puts("PASS 393216 integer projections with multiplication, subtraction and final addition wrap");
}
static int rng(void*u,uint64_t id,int t,GscRandomIntRequest*q,char*err,size_t n){
 const int endpoints[][2]={{10,45},{0,0},{-7,5},{2,4},{0,0},{3,8},{10,25}};
 ++attempts;
 if(!scenario){
  assert(attempts<=7&&q->operation_id==attempts&&t==(attempts==7?100:0));
  assert(q->low==endpoints[attempts-1][0]&&q->high==endpoints[attempts-1][1]);
  if(attempts==2||attempts==5)assert(q->bound==(attempts==2?7:2));
 }
 if(scenario==5)q->bound++;
 if(scenario==6)gscTestMapEpoch++;
 if(!GscTestRandomIntDraw(u,id,t,q,err,n))return 0;
 expected=(uint32_t)(UINT64_C(214013)*expected+2531011u);
 assert(cod1RngOwner.state==expected&&q->draw15==expected/131072u);
 values[attempts-1]=reference(q->low,(q->low||q->high)?q->high:q->bound,q->draw15);
 if(scenario==7){q->low++;q->high++;}
 if(scenario==8)q->draw15=32768;
 return scenario!=9;
}
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){
 *f=1;*e=(GscEntityRef){gscTestMapEpoch,71,1};return 1;
}
static int entity_write(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){
 const int order[]={0,1,2,3,6};
 assert(e->slot==71&&e->epoch==gscTestMapEpoch&&seen<5&&p[0]==values[order[seen]]);
 ++seen;return 1;
}
static int valid(void*u,const GscEntityRef*e){return e->slot==71&&e->epoch==gscTestMapEpoch;}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*err,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int gate(void*u,uint64_t id,int t,int kind,int phase,int*on,char*e,size_t n){*on=0;return 1;}
static int console_emit_test(void*u,uint64_t id,int t,const GscConsoleEvent*v,char*e,size_t n){abort();return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*e){abort();return 0;}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/numbers.gsc")){
  text="main(){maps\\shared::work(10,45);wait .05;maps\\shared::save(randomIntRange(10,25));}";
  if(scenario==1)text="main(){randomintrange(3,3);}";
  if(scenario==2)text="main(){a=randomintrange(4,-2);}";
  if(scenario==3)text="main(){a=randomintrange(4);}";
  if(scenario==4)text="main(){x=undefined;a=randomintrange(x,4);}";
  if(scenario>=5)text="main(){a=randomintrange(3,5);}";
  if(scenario==11)text="main(){a=randomintrange(3,5);}randomintrange(a,b){return a;}";
 }
 if(!strcmp(path,"maps/shared.gsc"))text=
  "work(a,b){save(randomIntRange(a,b));save(randomint(7));"
  "save(randomintrange(-7.875,5.75));save(randomintrange(2,4));"
  "randomintrange(3,8,randomint(2));}"
  "save(v){e=getent(\"log\",\"targetname\");e setorigin((v,0,0));}";
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static void verify(int stack,int bad){
 char error[512]={0};
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,entity_write,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,console_emit_test,console_emit_test};
 GscPlayerNativeHost p={NULL,player};
 GscSessionRandomIntHost draws={NULL,rng};
 GscSession*s;
 int ok;
 scenario=bad;attempts=seen=0;level.time=700;
 gscTestMapEpoch++;G_Cod1RngOwnerBegin(0);expected=(uint32_t)trap_Milliseconds();
 assert(G_Cod1RngOwnerReady()&&cod1RngOwner.state==expected);
 controls.setorigin=entity_write;
 s=gscTestSession=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,&draws,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s mode=%d scenario=%d %s\n",#call,stack,bad,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 if(bad!=10){
  MUST(gsc_session_select_integer_range(s,error,sizeof(error)));
  assert(!gsc_session_select_integer_range(s,error,sizeof(error)));
 }
 ok=gsc_session_load(s,"maps/numbers.gsc",1,&gscTestId,error,sizeof(error));
 if(bad==10){
  assert(!ok&&!attempts&&error[0]);
 }else{
  MUST(ok);
  if(stack)MUST(gsc_session_select_stack_vm(s,gscTestId,error,sizeof(error)));
  ok=gsc_session_start(s,gscTestId,level.time,error,sizeof(error));
  if(!bad){
   MUST(ok);
   assert(attempts==6&&seen==4);
   level.time+=100;MUST(gsc_session_advance(s,gscTestId,level.time,error,sizeof(error)));
   assert(attempts==7&&seen==5);
  }else if(bad==11){MUST(ok);assert(!attempts);}
  else assert(!ok&&attempts==(bad>=5)&&error[0]&&!seen);
 }
 assert(cod1RngOwner.state==expected);
 if(bad>=7&&bad<=9)assert(expected!=(uint32_t)trap_Milliseconds());
 MUST(gsc_session_destroy(s,error,sizeof(error)));
 G_Cod1RngOwnerEnd();gscTestSession=NULL;
 #undef MUST
}
int main(void){
 arithmetic();
 for(int stack=0;stack<=1;stack++){
  for(int bad=0;bad<=11;bad++)verify(stack,bad);
  printf("PASS mode=%d linked integer draws, shared stream, wait, shadow, 10 refusals\n",stack);
 }
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        (path / "numbers.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", CAMPAIGN / "src/game", "/I", ROOT / "src/game", "numbers.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no"],
                       cwd=path, check=True)
        subprocess.run([path / "numbers.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
