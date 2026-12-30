"""Run installed, unmodified aitype, character and xmodelalias hooks in the VM.

Read mounted data in memory only. Use controlled host sinks for models, fields, teams,
items and random input. Compare ordered requests in the two VM modes. This isolates script calls and array lifetime from loading
an actual renderer, actor controller or navigation world.
"""
import argparse
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import zipfile

from campaign_bsp_census import campaign_index, entity_rows
from run_campaign_vehicle_event_test import CAMPAIGN, ROOT, stage

CHECK = r"""
#include <assert.h>
#include <fcntl.h>
#include <io.h>
#include <stdio.h>
#include "gsc_fixture.c"
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
static int gear,stack,teams,models,items,queries,peak,receipts;
static int modelCount,itemCount,parts,assigned,draws;
/* Compare each emitted name and receiver in sequence. Never store source
 * text, model bytes or the process-local pointers in a report. */
typedef struct {int kind;unsigned slot;char name[128];} Observation;
static Observation expected[8192];
static int emitted,baseline;
static void observe(int kind,unsigned slot,const char*name){
 assert(name&&strlen(name)<128&&emitted<8192);
 Observation *v=expected+emitted++;
 if(!stack){v->kind=kind;v->slot=slot;strcpy(v->name,name);}
 else assert(emitted<=baseline&&v->kind==kind&&v->slot==slot&&!strcmp(v->name,name));
}
static char modelNames[1024][128],itemNames[128][128];
static GscEntityScriptEntry placed[128];
static unsigned placedCount,actorSlot,fields;
static int seen(char names[][128],int count,const char*name){
 for(int i=0;i<count;i++)if(!_stricmp(names[i],name))return 1;
 return 0;
}
static void remember(char names[][128],int*count,int limit,const char*name){
 if(!seen(names,*count,name)){
  assert(*count<limit&&strlen(name)<128);
  strcpy(names[(*count)++],name);
 }
}
static const char*fieldnames[]={"team","accuracy","health","weapon","secondaryweapon",
                                "grenadeweapon","scariness","bravery","grenadeammo"};
static int field_index(const char*k){
 for(int i=0;i<9;i++)if(!_stricmp(fieldnames[i],k))return i;
 return -1;
}
static char world[128];
static GscEntityHookBootstrapEntry plan[GSC_ENTITY_HOOK_BOOTSTRAP_MAX];
static int fog(void*u,const GscFogEvent*v){abort();return 0;}
static int alive(void*u,const GscEntityRef*e){
 return e->epoch==47&&e->generation==5&&e->slot>0&&e->slot<=GSC_MAP_ENTITY_SLOTS;
}
static int current(const GscEntityRef*e,uint64_t serial){return alive(NULL,e)&&serial==e->slot+100;}
static int owns(uint64_t n){return n==113;}
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){abort();return 0;}
static int origin(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){abort();return 0;}
static int classify(void*u,const GscEntityRef*e,const char*k,char*s,size_t n){
 assert(alive(u,e)&&e->slot==actorSlot);
 return field_index(k)>=0?GSC_ENTITY_FIELD_VALUE:GSC_ENTITY_FIELD_DYNAMIC;
}
static int readfield(void*u,const GscEntityRef*e,const char*k,GscStringCastValue*v,char*s,size_t n){
 abort();return 0;
}
static int writefield(void*u,const GscEntityRef*e,const char*k,const GscStringCastValue*v,char*s,size_t n){
 int i=field_index(k);
 assert(alive(u,e)&&e->slot==actorSlot&&i>=0&&!(fields&(1u<<i)));
 if(i==0)assert(v->type==1&&(!strcmp(v->string,"allies")||!strcmp(v->string,"axis")));
 else if(i>=3&&i<=5)assert(v->type==1&&(!v->string[0]||seen(itemNames,itemCount,v->string)));
 else assert(v->type==4||v->type==5);
 if(v->type==1)observe(10+i,actorSlot,v->string);
 fields|=1u<<i;return 1;
}
static int setmodel(void*u,const GscEntityRef*e,const char*v,char*s,size_t n){
 assert(alive(u,e)&&e->slot==actorSlot&&seen(modelNames,modelCount,v));
 observe(1,actorSlot,v);++assigned;return 1;
}
static int gate(void*u,int now,int k,int f,int*out,char*e,size_t n){abort();return 0;}
static int output(void*u,int now,const GscConsoleEvent*v,char*e,size_t n){abort();return 0;}
static int draw(void*u,int now,GscRandomIntRequest*q,char*e,size_t n){
 /* Fixed input draws make the interpreter and stack runs comparable. */
 assert(!now&&actorSlot&&q->bound>0);
 q->draw15=((unsigned)++draws*11113u)&32767u;return 1;
}
static int metadata(void*u,const GscEntityRef*e,const char*k,char*out,size_t z,int*found,char*s,size_t n){abort();return 0;}
static int method(void*u,const GscEntityRef*e,uint32_t k,const GscStringCastValue*v,int c,char*s,size_t n){
 assert(alive(u,e)&&e->slot==actorSlot&&k==GSC_ENTITY_METHOD_ATTACH&&c>=1);
 assert(v->type==1&&seen(modelNames,modelCount,v->string));observe(2,actorSlot,v->string);++parts;return 1;
}
static int attachment(void*u,const GscAttachmentQueryRequest*q,GscAttachmentQueryResult*r,
 char*s,size_t n,int(*fn)(void*),void*c){abort();return 0;}
static int model(void*u,int now,const GscResourceEvent*v,char*err,size_t cap){
 assert(!now&&v->kind==GSC_RESOURCE_MODEL&&v->name[0]);observe(3,0,v->name);++models;remember(modelNames,&modelCount,1024,v->name);return 1;
}
static int item(void*u,int now,const GscPrecacheItemEvent*v,char*err,size_t cap){
 assert(!now&&v->name[0]);observe(4,0,v->name);++items;remember(itemNames,&itemCount,128,v->name);return 1;
}
static int query(void*u,int now,GscNativeQuery*q,char*err,size_t cap){
 assert(!now&&q->kind==GSC_QUERY_CVAR_INTEGER&&!_stricmp(q->name,"g_useGear"));
 ++queries;q->integer_value=gear;return 1;
}
static int check(void*u,const GscEntityRef*e,char*err,size_t cap){return alive(u,e);}
static int team(void*u,const GscEntityRef*e,const char*name,char*err,size_t cap){
 assert(alive(u,e)&&(!strcmp(name,"allies")||!strcmp(name,"axis")));
 observe(5,e->slot,name);++teams;return 1;
}
static unsigned number(void){
 unsigned n;assert(fread(&n,4,1,stdin)==1);return n;
}
static void name(char*out){
 unsigned n=number();assert(n&&n<128&&fread(out,1,n,stdin)==n);out[n]=0;
}
static int record(void *user,size_t done){
 GscRuntime *r=user;
 assert(done==++receipts&&r->entity_sequence_busy&&!r->executing_task&&r->entity_prepare_busy);
 if(r->array_count>peak)peak=r->array_count;
 return 1;
}
#define MUST(x) do{if(!(x)){fprintf(stderr,"%s VM=%d gear=%d after=%d %s %s %s\n",world,stack,gear,receipts,#x,error,r?gsc_runtime_error(r):"");abort();}}while(0)
static void trial(GscProgram*g,int count,int spawners){
 GscEntityFieldHost native={NULL,classify,readfield,writefield,NULL};
 GscEntityHost entities={NULL,lookup,origin,alive};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscResourceHost resources={NULL,NULL,model};
 GscConsoleHost console={NULL,gate,output,output};
 GscRandomIntHost random={NULL,draw};
 controls.getstring=metadata;
 GscNativeQueryHost queriesHost={NULL,query};
 GscPrecacheItemHost precache={NULL,item};
 GscEntityMethodHost methods={NULL,method};
 GscSpawnerTeamMethodHost spawner={NULL,check,team};
 GscAttachmentQueryHost attachments={NULL,attachment};
 GscEntityHookBootstrapResult result;
 GscEntityHookBootstrapHost hooks={0};
 char error[512]={0};GscRuntime*r=NULL;
 controls.setorigin=origin;access.setmodel=setmodel;
 teams=models=items=queries=receipts=peak=0;
 emitted=actorSlot=modelCount=itemCount=draws=assigned=parts=0;
 r=gsc_runtime_new_with_dynamic_randomfloat(g,fog,NULL,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,&resources,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,&precache,NULL,NULL,&queriesHost,NULL,NULL,&random,NULL,NULL,NULL,error,sizeof(error));
 MUST(r);
 MUST(gsc_runtime_select_entity_fields(r,&native));
 MUST(gsc_runtime_select_sparse_numeric_arrays(r)&&gsc_runtime_select_r233_owned_numeric_delete(r));
 MUST(gsc_runtime_select_r238_array_value_cow(r)&&gsc_runtime_select_entity_methods(r,&methods));
 MUST(gsc_runtime_select_spawner_team(r,&spawner)&&gsc_runtime_select_attachment_queries(r,&attachments));
 MUST(gsc_runtime_select_r237_frame_buckets(r)&&gsc_runtime_select_r243_thread_start(r));
 if(stack)MUST(gsc_runtime_select_stack_vm(r,error,sizeof(error)));
 hooks.user=r;hooks.after_initial=record;
 MUST(gsc_start_entity_hooks(r,plan,count,&hooks,&result,error,sizeof(error)));
 MUST(r->bootstrap_returned&&!gsc_active_threads(r)&&result.attempted==count&&receipts==count);
 for(int i=0;i<count;i++)MUST(result.runs[i].status==GSC_ENTITY_ENTRY_RETURNED);
 MUST(teams==spawners&&models&&items);
 /* Only the script part of a placed row is exercised. Native INIT and
  * its children have a separate ownership and suspension test. */
 const int hookCount=r->array_count;
 for(unsigned i=0;i<placedCount;i++){
  GscEntityExecutionCertificate owner={0};GscEntityScriptRun out={0};
  owner.owner=placed[i].entity;actorSlot=owner.owner.slot;fields=0;
  owner.serial=actorSlot+100;owner.current=current;
  MUST(gsc_execute_constructed_entity(r,placed+i,&owner,&out));
  MUST(out.status==GSC_ENTITY_ENTRY_RETURNED&&!gsc_active_threads(r));
  MUST(fields==511u&&assigned==(int)i+1);
  MUST(array_collect_safe_point(r));
 }
 if(stack)MUST(emitted==baseline);else baseline=emitted;
 printf("world=%s mode=%d gear=%d calls=%d teams=%d models=%d items=%d queries=%d peak=%d after_hooks=%d placed=%u parts=%d\n",
        world,stack,gear,count,teams,models,items,queries,peak,hookCount,placedCount,parts);
 gsc_runtime_free(r);
}
static void scenario(void){
 char codeName[128],error[512]={0};GscProgram*g=gsc_program_create_with_dynamic_randomfloat();
 GscRuntime*r=NULL;
 name(world);
 unsigned count=number(),spawners=0;
 assert(count&&count<=GSC_ENTITY_HOOK_BOOTSTRAP_MAX);
 memset(plan,0,sizeof(plan));
 for(unsigned i=0;i<count;i++){
  GscEntityHookBootstrapEntry *p=plan+i;
  name(p->module);unsigned slot=number();
  p->map_certificate.receipt=113;p->map_certificate.current=owns;
  if(slot){
   p->kind=GSC_HOOK_ROOT_ENTITY;strcpy(p->function,"spawner");++spawners;
   p->entity_certificate.owner=(GscEntityRef){47,slot,5};
   p->entity_certificate.serial=100+slot;p->entity_certificate.current=current;
  }else{
   p->kind=GSC_HOOK_ROOT_GLOBAL;strcpy(p->function,"precache");
  }
 }
 MUST(g&&gsc_program_select_large_sources(g)&&gsc_program_select_local_identifier_case(g));
 MUST(gsc_program_select_entity_model_methods(g)&&gsc_program_select_attachment_queries(g));
 MUST(gsc_program_select_spawner_team_method(g)&&gsc_program_select_r233_owned_numeric_delete(g));
 MUST(gsc_program_select_r238_array_value_cow(g)&&gsc_program_select_r237_frame_buckets(g));
 MUST(gsc_program_select_r243_thread_start(g));
 placedCount=number();assert(placedCount<=128);memset(placed,0,sizeof(placed));
 for(unsigned i=0;i<placedCount;i++){
  name(placed[i].module);strcpy(placed[i].function,"main");
  placed[i].entity=(GscEntityRef){47,number(),5};
 }
 unsigned modules=number();
 for(unsigned i=0;i<modules;i++){
  name(codeName);unsigned size=number();assert(size&&size<1048576);
  char*source=malloc(size+1);assert(source&&fread(source,1,size,stdin)==size);source[size]=0;
  MUST(gsc_module_compile(g,codeName,source,error,sizeof(error)));free(source);
 }
 MUST(gsc_program_link_with_dynamic_randomfloat(g,plan[0].module,error,sizeof(error)));
 for(gear=0;gear<=1;gear++)for(stack=0;stack<=1;stack++)trial(g,count,spawners);
 gsc_program_free(g);
}
int main(void){
 _setmode(_fileno(stdin),_O_BINARY);
 unsigned worlds=number();assert(worlds);
 for(unsigned i=0;i<worlds;i++)scenario();
 assert(fgetc(stdin)==EOF);
 printf("PASS %u installed actor graphs, placed script entries and matching requests in both VMs, with and without optional equipment\n",worlds);
 return 0;
}
"""


def word(n):
    return struct.pack("<I", n)


def field(data):
    return word(len(data)) + data


def corpus(paths, selected):
    maps, lookup = campaign_index(paths)
    scripts = {}
    for path in paths:
        with zipfile.ZipFile(path) as pack:
            for info in pack.infolist():
                key = info.filename.lower().replace("\\", "/")
                if key.startswith(("aitype/", "character/", "xmodelalias/")) and key.endswith(".gsc"):
                    scripts[key[:-4].encode("ascii")] = pack.read(info)
    jobs = []
    kinds = set()
    for name in maps:
        if selected and name not in selected:
            continue
        hooks = []
        placed = []
        unique = set()
        actors = 0
        for _, fields in entity_rows(lookup, name):
            kind = fields.get(b"classname", b"").lower()
            if not kind.startswith(b"actor_"):
                continue
            actors += 1
            module = b"aitype/" + kind[6:]
            if int(fields.get(b"spawnflags", b"0")) & 1:
                hooks.append((module, actors))
            else:
                placed.append((module, actors))
            if module not in unique:
                hooks.append((module, 0))
                unique.add(module)
        if not hooks:
            continue
        kinds.update(unique)
        graph = {}
        for module in unique:
            graph[module] = scripts[module]
        pending = list(graph)
        while pending:
            source = graph[pending.pop()]
            for dependency in re.findall(rb"(?i)\b((?:character|xmodelalias|aitype)[\\/][a-z0-9_]+)::", source):
                key = dependency.replace(b"\\", b"/").lower()
                if key not in graph:
                    graph[key] = scripts[key]
                    pending.append(key)
        jobs.append(field(name.encode("ascii")) + word(len(hooks)) +
                    b"".join(field(k) + word(index) for k, index in hooks) + word(len(placed)) +
                    b"".join(field(k) + word(index) for k, index in placed) + word(len(graph)) +
                    b"".join(field(k) + field(data) for k, data in sorted(graph.items())))
    assert jobs
    print(f"Installed {len(kinds)} distinct actor classes across {len(jobs)} maps", flush=True)
    return word(len(jobs)) + b"".join(jobs)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--map", action="append")
    parser.add_argument("archives", type=Path, nargs="+")
    args = parser.parse_args()
    data = corpus(args.archives, args.map)
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "hooks.c").write_text(CHECK, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", CAMPAIGN / "src/game", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "hooks.c", "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "hooks.exe"], input=data, cwd=path, check=True)


if __name__ == "__main__":
    main()
