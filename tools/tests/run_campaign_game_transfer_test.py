"""Cross-map game[] over linked GSC modules, normal and stack dispatch."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN, stage

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include "gsc_fixture.c"
#include "gsc_session.h"
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
static int phase,stack,results;
static unsigned char bytes[GSC_GAME_TRANSFER_MAX],again[GSC_GAME_TRANSFER_MAX];
static int cert(uint64_t n){return n==41;}
static int setvar(void*u,uint64_t id,int t,const GscCvarEvent*q,char*e,size_t n){
 assert(!strcmp(q->name,"seen")&&!strcmp(q->value,"yes"));
 if(q->phase==GSC_CVAR_SET)results++;
 return 1;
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
 if(!strcmp(path,"maps/before.gsc"))text="main(){maps\\data::save();wait .05;game[\"count\"]++;}";
 if(!strcmp(path,"maps/after.gsc"))text="main(){maps\\data::check();}";
 if(!strcmp(path,"maps/data.gsc")){
  if(!phase)text=
   "save(){"
   "item[\"name\"]=\"one\";item[\"gear\"][0][\"tag\"]=\"label\";"
   "item[\"gear\"][0][\"model\"]=\"helmet\";"
   "game[\"who\"]=item;game[\"count\"]=1;game[\"big\"]=2147483647;"
   "game[\"v\"]=(1.0,2.0,-3.0);game[\"f\"]=2.25;game[\"local\"]=&\"HELLO\";"
   "game[\"vanish\"]=::save;level.old=42;game[\"gaveweapons\"]=1;}";
  else text=
   "check(){if(!isdefined(game[\"count\"]))return;"
   "if(game[\"count\"]!=2||game[\"big\"]!=2147483647)return;"
   "if(game[\"who\"][\"gear\"][0][\"tag\"]!=\"label\"||game[\"who\"][\"name\"]!=\"one\")return;"
   "if(game[\"v\"][2]!=-3||game[\"f\"]!=2.25||isdefined(level.old)||isdefined(game[\"vanish\"]))return;"
   "if(game[\"gaveweapons\"]==1&&isdefined(game[\"local\"]))setcvar(\"seen\",\"yes\");}";
 }
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
#define MUST(call) do{if(!(call)){fprintf(stderr,"%s mode=%d phase=%d %s\n",#call,stack,phase,error);abort();}}while(0)
static void trial(void){
 char error[512]={0};size_t len=0,n;
 uint64_t id=0;
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,entity_write,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,console_emit_test,console_emit_test};
 GscSessionCvarHost cvar={NULL,setvar};
 GscPlayerNativeHost p={NULL,player};
 GscMapExecutionCertificate map={41,cert};
 GscSession*s;
 for(phase=0;phase<=2;phase++){
  results=0;
  controls.setorigin=entity_write;
  s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,&cvar,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
  MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
  MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
  MUST(gsc_session_select_map_game_array(s,error,sizeof(error)));
  MUST(gsc_session_select_sparse_numeric_arrays(s,error,sizeof(error)));
  MUST(gsc_session_select_r238_array_value_cow(s,error,sizeof(error)));
  MUST(gsc_session_load(s,phase?"maps/after.gsc":"maps/before.gsc",1,&id,error,sizeof(error)));
  if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
  MUST(!gsc_session_game_pack(s,id,bytes,sizeof(bytes)));
  if(phase==1){
   /* All failures leave the same prepared target available. */
   unsigned char cycle[]={'G','S','G',1,1,0,1,0,1,0,0,0,6,1,0};
   unsigned char orphan[]={'G','S','G',1,2,0,0,0};
   unsigned char hole[]={'G','S','G',1,1,0,1,0,1,0,0,1,1,0,0,0,0};
   unsigned char duplicate[]={'G','S','G',1,1,0,2,0,1,0,1,1,'a',1,0,0,0,0,1,0,1,1,'a',1,0,0,0,0};
   unsigned char nonfinite[]={'G','S','G',1,1,0,1,0,1,0,0,0,2,0,0,128,127};
   MUST(!gsc_session_game_unpack(s,id+1,bytes,len));
   MUST(!gsc_session_game_unpack(s,id,cycle,sizeof(cycle)));
   MUST(!gsc_session_game_unpack(s,id,orphan,sizeof(orphan)));
   MUST(!gsc_session_game_unpack(s,id,hole,sizeof(hole)));
   MUST(!gsc_session_game_unpack(s,id,duplicate,sizeof(duplicate)));
   MUST(!gsc_session_game_unpack(s,id,nonfinite,sizeof(nonfinite)));
   for(n=0;n<len;n++)MUST(!gsc_session_game_unpack(s,id,bytes,n));
   MUST(!gsc_session_game_unpack(s,id,bytes,len+1));
   MUST(gsc_session_game_unpack(s,id,bytes,len));
   MUST(!gsc_session_game_unpack(s,id,bytes,len));
  }
  MUST(gsc_session_start(s,id,100,error,sizeof(error)));
  if(!phase){
   MUST(gsc_session_game_pack(s,id,again,sizeof(again))>8);
   MUST(gsc_session_advance(s,id,150,error,sizeof(error)));
   MUST(!gsc_session_game_pack(s,id+1,bytes,sizeof(bytes)));
   len=gsc_session_game_pack(s,id,bytes,sizeof(bytes));MUST(len>100&&len<1024);
   MUST(memcmp(bytes,again,len));
   memset(again,0xa5,len);
   MUST(!gsc_session_game_pack(s,id,again,len-1));
   for(n=0;n<len;n++)MUST(again[n]==0xa5);
  }else if(phase==1){
   MUST(results==1);
   MUST(!gsc_session_game_unpack(s,id,bytes,len));
   MUST(gsc_session_game_pack(s,id,again,len)==len&&!memcmp(bytes,again,len));
  }else MUST(!results&&gsc_session_game_pack(s,id,again,sizeof(again))==8);
  MUST(gsc_session_destroy(s,error,sizeof(error)));
 }
 printf("PASS mode=%d linked campaign transfer %u bytes, all prefixes, graph checks and fresh map\n",stack,(unsigned)len);
}
/* Recreate the array arena layout after BSP promotion. One entry belongs
 * to a different root. Both named members in the packet share one child. */
static void occupied_arena(void){
 const unsigned char shared[]={'G','S','G',1,2,0,3,0,
  1,0,1,1,'a',6,2,0,1,0,1,1,'b',6,2,0,2,0,0,0,1,0xff,0xff,0xff,0x7f};
 GscRuntime *r=calloc(1,sizeof(*r));ArrayEntry old={0};size_t n;
 assert(r);
 r->bsp_promoted=r->game_array_enabled=r->arrays_enabled=1;r->array_token=71;
 r->game_array_root.kind=V_ARRAY;r->game_array_root.array=2;r->game_array_root.object_token=71;
 old.owner=1;old.key.kind=V_NUMBER;scalar_integer(&old.value,19);
 r->arrays[0].numeric_count=r->arrays[0].count=1;r->array_entries[0]=old;
 r->array_entry_count=1;r->array_count=GSC_ARRAY_CONTAINER_CAPACITY;
 assert(!gsc_runtime_game_unpack(r,shared,sizeof(shared)));
 r->array_count=3;r->array_entry_count=GSC_ARRAY_ENTRY_CAPACITY-2;
 assert(!gsc_runtime_game_unpack(r,shared,sizeof(shared)));
 r->array_entry_count=1;
 assert(!r->game_imported&&!r->arrays[1].count);
 assert(gsc_runtime_game_unpack(r,shared,sizeof(shared)));
 assert(!memcmp(&old,&r->array_entries[0],sizeof(old))&&r->array_count==4&&r->array_entry_count==4);
 for(int i=1;i<=2;i++)assert(r->array_entries[i].owner==2&&r->array_entries[i].value.array==4&&r->array_entries[i].value.object_token==71);
 assert(r->array_entries[3].owner==4&&r->array_entries[3].value.integer_exact&&r->array_entries[3].value.integer_value==INT32_MAX);
 assert(r->arrays[1].count==2&&r->arrays[3].count==1&&r->arrays[3].numeric_count==1);
 r->started=1;n=gsc_runtime_game_pack(r,again,sizeof(again));
 assert(n==sizeof(shared)&&!memcmp(shared,again,n));
 free(r);
 puts("PASS shared array, preserved arena, remapped IDs, token, capacities, exact int32");
}

static int array_fog(void*u,const GscFogEvent*v){abort();return 0;}
static int array_alive(void*u,const GscEntityRef*e){return e->slot==17&&e->epoch==47&&e->generation==5;}
static int array_cert(const GscEntityRef*e,uint64_t serial){return array_alive(NULL,e)&&serial==313;}
static int array_record(void*u,const GscEntityRef*e,const float*p,char*err,size_t cap){
 assert(array_alive(u,e)&&p[0]==17&&p[1]==21&&p[2]==91);
 ++results;return 1;
}
/* Execute a real suspended entity call. The same collection/snapshot pair
 * used after INIT must preserve its locals and the shared level array. */
static void suspended_arrays(void){
 GscProgram*g=gsc_program_create_with_structs();
 GscRuntime*r;char error[512]={0};
 GscEntityHost entities={NULL,lookup,array_record,array_alive};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscEntityScriptEntry entry={0};GscEntityScriptRun out={0};
 GscEntityExecutionCertificate owner={0};GscMapExecutionCertificate map={41,cert};
 PlacedCohortWitness *before,*after;
 results=0;
 controls.setorigin=array_record;
 MUST(g&&gsc_program_select_r233_owned_numeric_delete(g)&&gsc_program_select_r238_array_value_cow(g));
 MUST(gsc_module_compile(g,"maps/caller","main(){}",error,sizeof(error)));
 MUST(gsc_module_compile(g,"aitype/fixture",
    "main(){ for(i=0;i<130;i++) temp=variant(i);"
    " a=variant(17); b=variant(91); level.keep=a; wait 0.1;"
    " a[0]=21; self setorigin((level.keep[0],a[0],b[0])); }"
    "variant(i){ a=[]; a[0]=i; return a; }",error,sizeof(error)));
 MUST(gsc_program_link_with_structs(g,"maps/caller",error,sizeof(error)));
 r=gsc_runtime_new_with_structs(g,array_fog,NULL,&entities,&access,&controls,
        NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));

 MUST(r&&gsc_runtime_select_sparse_numeric_arrays(r)&&gsc_runtime_select_r233_owned_numeric_delete(r));
 MUST(gsc_runtime_select_r238_array_value_cow(r));
 if(stack)MUST(gsc_runtime_select_stack_vm(r,error,sizeof(error)));
 MUST(gsc_start(r));
 owner.owner=(GscEntityRef){47,17,5};owner.current=array_cert;owner.serial=313;
 entry.entity=owner.owner;strcpy(entry.module,"aitype/fixture");strcpy(entry.function,"main");
 if(!gsc_execute_constructed_entity(r,&entry,&owner,&out)){
  fprintf(stderr,"constructed call failed, mode=%d, %s\n",stack,gsc_runtime_error(r));abort();
 }
 assert(out.status==GSC_ENTITY_ENTRY_SLEEPING&&gsc_active_threads(r)==1&&!results&&r->array_count>=132);
 before=placed_cohort_snapshot(r,43,0,&owner,&map);assert(before);
 int old=r->array_count;
 r->entity_sequence_busy=1;assert(array_collect_safe_point(r)&&r->array_count==old);
 r->entity_sequence_busy=0;
 assert(placed_cohort_same(r,before,0,1)&&array_collect_safe_point(r));
 assert(r->array_count<6&&!placed_cohort_same(r,before,0,1));
 after=placed_cohort_snapshot(r,43,1,&owner,&map);
 assert(after&&placed_cohort_same(r,after,0,1));
 placed_cohort_free(r,before);placed_cohort_free(r,after);
 MUST(gsc_advance(r,100));
 assert(results==1&&!gsc_active_threads(r));
 gsc_runtime_free(r);gsc_program_free(g);
 printf("PASS mode=%d suspended entity locals and level aliases survive array compaction and fresh snapshot\n",stack);
}
int main(void){
 occupied_arena();
 for(stack=0;stack<=1;stack++){trial();suspended_arrays();}
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "transfer.c").write_text(CHECK, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", CAMPAIGN / "src/game", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "transfer.c", "src/game/cod1_gsc/gsc_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "transfer.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
