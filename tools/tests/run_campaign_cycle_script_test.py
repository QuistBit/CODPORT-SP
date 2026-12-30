"""Verify angle, animation and cycle-delta transfer in both Session profiles."""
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
#include "gsc_declaration_namespace.h"
#include "cod1_animation_start_pose14.h"
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
static int live,writes,calls,scenario;
static int cert(uint64_t serial){return live&&serial==51;}
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){
 *f=1;*e=(GscEntityRef){51,17,6};return 1;
}
static int entity_write(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){
 assert(e->slot==17&&e->epoch==51&&writes==0&&calls==2);
 assert(fabsf(p[0]-7)<1e-5f&&fabsf(p[1]-14)<1e-5f&&p[2]==9);
 writes++;return 1;
}
static int valid(void*u,const GscEntityRef*e){return e->slot==17&&e->epoch==51;}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*err,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int gate(void*u,uint64_t id,int t,int kind,int phase,int*on,char*e,size_t n){*on=0;return 1;}
static int console_emit_test(void*u,uint64_t id,int t,const GscConsoleEvent*v,char*e,size_t n){abort();return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*e){abort();return 0;}
static int query(void*u,const GscStartOriginRequest*q,GscStartOriginReply*r,char*e,size_t n,int(*current)(void*),void*c){
 const float a[]={7,14,9},b[]={11,17,13};
 assert(current(c)&&q->runtime_identity&&q->catalog_identity&&q->ordinal==1&&!q->flags);
 assert(!strcmp(q->name,"stride")&&!strcmp(q->tree,"rig")&&q->query_kind==3);
 assert(!q->origin[0]&&!q->origin[1]&&!q->origin[2]);
 assert(!q->angles[0]&&q->angles[1]==90&&!q->angles[2]);
 assert(q->now_ms==calls*50);
 calls++;
 if(scenario==1)((GscStartOriginRequest*)q)->angles[1]=0;
 if(scenario==2)live=0;
 if(scenario==3)return 0;
 if(scenario==4)return 1;
 return C1ASP14_Cycle(q->angles,a,b,r->vector);
}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/cycle.gsc")){
  text="#using_animtree(\"rig\");main(){a=%stride;"
       "getCycleOriginOffset((0,90,0),a);wait .05;maps\\delta::advance((0,90,0),a);}";
  if(scenario==5)text="#using_animtree(\"rig\");main(){a=undefined;x=getCycleOriginOffset((0,90,0),a);}";
  if(scenario==6)text="#using_animtree(\"rig\");main(){x=getCycleOriginOffset(%stride);}";
  if(scenario==7)text="#using_animtree(\"rig\");main(){getCycleOriginOffset(1,%stride);}";
  if(scenario==8)text="#using_animtree(\"rig\");main(){x=getCycleOriginOffset((0,0,0),\"stride\");}";
  if(scenario==9)text="#using_animtree(\"rig\");main(){x=getCycleOriginOffset((0,0,0),%stride);} getCycleOriginOffset(a,b){return a;}";
 }
 if(!strcmp(path,"maps/delta.gsc"))text=
  "advance(angles,clip){offset=(10,10,5);offset+=getCycleOriginOffset(angles,clip);"
  "e=getent(\"log\",\"targetname\");e setorigin(offset);}";
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static void verify(int stack,int map,int bad){
 char error[512]={0};
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,entity_write,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,console_emit_test,console_emit_test};
 GscPlayerNativeHost p={NULL,player};
 GscStartOriginHost h={NULL,query};
 GscSessionMapAnimationSelection selection={0};
 GscSession*s;
 uint64_t id;
 int ok;
 scenario=bad;calls=writes=0;live=1;
 controls.setorigin=entity_write;
 selection.map_certificate=(GscMapExecutionCertificate){51,cert};
 selection.names.count=1;strcpy(selection.names.names[0],"rig");
 selection.catalogs[0].atr_bytes="stride\n";selection.catalogs[0].atr_size=7;
 s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s stack=%d map=%d case=%d %s\n",#call,stack,map,bad,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 if(map){
  MUST(gsc_session_select_root_map(s,&selection.map_certificate,error,sizeof(error)));
  MUST(gsc_session_select_map_animation_namespace(s,&selection,error,sizeof(error)));
  MUST(gsc_session_select_map_start_pose(s,&h,error,sizeof(error)));
 }else{
  MUST(gsc_session_select_declaration_namespace(s,&selection,error,sizeof(error)));
  MUST(gsc_session_select_declaration_start_pose(s,&h,error,sizeof(error)));
 }
 ok=gsc_session_load(s,"maps/cycle.gsc",1,&id,error,sizeof(error));
 if(bad>=6&&bad<=8)MUST(!ok&&!calls&&error[0]);
 else{
  MUST(ok);
  if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
  ok=gsc_session_start(s,id,0,error,sizeof(error));
  if(!bad){
   MUST(ok&&calls==1&&!writes);
   MUST(gsc_session_advance(s,id,50,error,sizeof(error))&&calls==2&&writes==1);
  }else if(bad==9)MUST(ok&&!calls);
  else MUST(!ok&&calls==(bad!=5)&&error[0]&&!writes);
 }
 MUST(gsc_session_destroy(s,error,sizeof(error)));
 #undef MUST
}
int main(void){
 for(int stack=0;stack<=1;stack++)for(int map=0;map<=1;map++){
  for(int bad=0;bad<=9;bad++)verify(stack,map,bad);
  printf("PASS mode=%d map=%d statement, leaf argument, wait, cycle accumulation, shadow, 8 refusals\n",stack,map);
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
        (path / "cycle.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "cycle.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no"],
                       cwd=path, check=True)
        subprocess.run([path / "cycle.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
