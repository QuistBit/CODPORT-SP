"""Two linked scripts, both VM lanes, real team counters and request validation."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, stage

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "gsc_fixture.c"
#include "gsc_session.h"
#include "g_cod1_badplace_links.h"

void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
static int scenario,attempts;
static C1BPPool pool;
static C1DPNode nodes[]={{0,1,1,{30,-1,0}},{1,0,0,{5,-1,0}}};
static C1DPLink links[]={{1,0,0,{0,0x41c80000}}};
static C1BPGraph graph={nodes,links,2,1};

static int apply(void *u,const GscBadplaceRequest *q,char *e,size_t cap,int(*current)(void*),void *lease){
 C1BPPlan p;C1BPShape shape;
 int ms=0,ok;
 assert(current(lease)==1&&q->program&&u==&pool);
 attempts++;
 if(scenario==7){((GscBadplaceRequest*)q)->teams^=2;assert(!current(lease));return 1;}
 if(scenario==8)return 0;
 assert(!strcmp(q->name,"gate A"));
 if(q->kind!=GSC_BP_DELETE){
  assert(C1BPDuration(q->duration,&ms));
  assert(C1BPDefine(&shape,q->origin,q->radius,q->height,q->kind==GSC_BP_ARC?q->direction:NULL,q->right,q->left));
 }
 assert(C1BPBegin(&p,&pool,&graph));
 ok=C1BPChange(&p,q->name,700+q->now_ms,ms,q->kind==GSC_BP_DELETE?NULL:&shape,q->teams);
 if(ok&&current(lease))C1BPPublish(&p,&pool,links);
 C1BPEnd(&p);
 if(attempts==1){
  assert(q->kind==GSC_BP_CYLINDER&&q->teams==6&&!q->now_ms&&links[0].payload[0]==0x10100);
 }else if(attempts==2){
  assert(q->kind==GSC_BP_ARC&&q->teams==12&&q->now_ms==50&&q->right==20&&!q->left);
  assert(links[0].payload[0]==0x1010000&&pool.slot[0].end==3750);
 }else{
  assert(attempts==3&&q->kind==GSC_BP_DELETE&&q->now_ms==100&&!links[0].payload[0]);
 }
 return ok;
}
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){abort();return 0;}
static int entity_write(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){abort();return 0;}
static int valid(void*u,const GscEntityRef*e){abort();return 0;}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*err,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int gate(void*u,uint64_t id,int t,int kind,int phase,int*on,char*e,size_t n){*on=0;return 1;}
static int console_emit_test(void*u,uint64_t id,int t,const GscConsoleEvent*v,char*e,size_t n){abort();return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*e){abort();return 0;}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/zones.gsc")){
  text="main(){key=\"gate A\";maps\\shared::mark(key);wait .05;"
       "maps\\shared::replace(key);wait .05;badplace_delete(key);}";
  if(scenario==1)text="main(){badplace_delete(\"\");}";
  if(scenario==2)text="main(){badplace_cylinder(\"x\",3,1,8,2,\"axis\");}";
  if(scenario==3)text="main(){badplace_arc(\"x\",3,(0,0,0),1,2,(1,0,0),5,-1,\"axis\");}";
  if(scenario==4)text="main(){badplace_cylinder(\"x\",3,(0,0,0),8,2,\"team\");}";
  if(scenario==5)text="main(){badplace_cylinder(\"x\",3,(0,0,0),8,2,\"axis\",undefined);}";
  if(scenario==6)text="main(){badplace_cylinder(\"x\",undefined,(0,0,0),8,2,\"axis\");}";
  if(scenario>=7)text="main(){badplace_delete(\"x\");}";
  if(scenario==9)text="main(){badplace_delete(\"\");}badplace_delete(x){return;}";
  if(scenario==11)text="main(){badplace_delete(\"x\",1);}";
  if(scenario==12)text="main(){badplace_arc(\"x\",1,(0,0,0),8,4,(1,0,0),5,7);}";
 }
 if(!strcmp(path,"maps/shared.gsc"))text=
  "mark(k){badplace_cylinder(k,-1,(0,0,0),16,32,\"Axis\",\"allies\",\"AXIS\");}"
  "replace(k){badplace_arc(k,3,(0,0,0),16,32,(1,0,0),20,0,\"allies\",\"nEUTRAL\");}";
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static void verify(int stack,int bad){
 char error[512]={0};
 GscEntityHost entities={NULL,lookup,entity_write,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionHost source={1,NULL,script,release,fog};
 GscSessionConsoleHost console={NULL,gate,console_emit_test,console_emit_test};
 GscPlayerNativeHost p={NULL,player};
 GscBadplaceHost h={&pool,apply};
 GscSession*s;
 uint64_t id;
 int ok;
 scenario=bad;attempts=0;
 memset(&pool,0,sizeof(pool));links[0].payload[0]=0;
 controls.setorigin=entity_write;
 s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s mode=%d scenario=%d %s\n",#call,stack,bad,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 if(bad!=10){
  MUST(gsc_session_select_badplace(s,&h,error,sizeof(error)));
  assert(!gsc_session_select_badplace(s,&h,error,sizeof(error)));
 }
 ok=gsc_session_load(s,"maps/zones.gsc",1,&id,error,sizeof(error));
 if(bad>=10){
  assert(!ok&&!attempts&&error[0]);
 }else{
  MUST(ok);
  if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
  ok=gsc_session_start(s,id,700,error,sizeof(error));
  if(!bad){
   MUST(ok&&attempts==1);
   MUST(gsc_session_advance(s,id,750,error,sizeof(error))&&attempts==2);
   MUST(gsc_session_advance(s,id,800,error,sizeof(error))&&attempts==3);
  }else if(bad==9){MUST(ok);assert(!attempts);}
  else assert(!ok&&attempts==(bad>=7)&&error[0]&&!links[0].payload[0]);
 }
 MUST(gsc_session_destroy(s,error,sizeof(error)));
 #undef MUST
}
int main(void){
 for(int stack=0;stack<=1;stack++){
  for(int bad=0;bad<=12;bad++)verify(stack,bad);
  printf("PASS mode=%d linked zone replacement and release, wait, shadow, 11 refusals\n",stack);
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
        (path / "zones.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src/game", "zones.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no"],
                       cwd=path, check=True)
        subprocess.run([path / "zones.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
