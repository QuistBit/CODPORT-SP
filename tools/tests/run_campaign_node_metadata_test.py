"""Pass mounted node fields through the authored registry and VM read callback.

The test supplies map ownership, a bounded arena and in-memory BSP pairs.
No path placement or entity field fallback is available. The optional local
archives exercise the real declaration parser and every declared node value.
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
#include "gsc_fixture.c"
void __cdecl G_Printf(const char *fmt,...){(void)fmt;}
#include "cod1_angle_normalize14.h"
#define Q_stricmp _stricmp
#define MAX_SPAWN_VARS 64
#define C1CP47_F_RIGS 1
@TYPES@
static struct {int time;}level;
static uint64_t cod1EntityEpoch=17,cod1BspTextReceipt=9,cod1BspTextEpoch=17;
static uint64_t cod1BspTextPending,cod1BspTextPendingEpoch,cod1BspDeclarationEpoch=17;
static struct {uint64_t epoch,receipt;}cod1OrdinaryBsp={17,9};
static cod1BspFieldDeclarationHost_t cod1BspDeclarations;
typedef struct {int status;float position[3];}cod1NodeGoalSource_t;
static int ActorMapAvailable(void){return 1;}
static int Cod1NodeAvailable(void){return cod1NodeOwnerEpoch==cod1EntityEpoch;}
#define ActorOverlap(a,b,c,d) Cod1NodeOverlap(a,b,c,d)
#define ActorArguments(a,b,c,d,e,f) 1
#define EntityError(e,n,s) Cod1NodeError(e,n,s)
static cod1NodeGoalSource_t Cod1PublishedNode(unsigned id){abort();}
static int G_Cod1GscFeature47(int key){abort();}
@METHODS@
static int TrainingRigNodePosition(const Cod1NodeRecord*r,float p[3]){abort();}
static int TrainingGraphOrigin(const Cod1NodeRecord*r,float p[3]){abort();}

static GscRuntime *vm;
static Value ref;
static void declarations(const char *text){
 cod1BspFieldDeclarationTable_t table;
 char error[128];
 assert(G_Cod1ParseBspFieldDeclarations(text,strlen(text),&table,error,sizeof(error)));
 memcpy(cod1BspDeclarations.fields,table.fields,sizeof(table.fields));
 cod1BspDeclarations.count=table.count;cod1BspDeclarations.receipt=9;
 cod1BspDeclarations.current=BspOwnedDeclarationCurrent;
}
static void add(const char*k,const char*v){
 Cod1NodeRecord*r=cod1Nodes;
 int n=r->fields++;
 assert(n<MAX_SPAWN_VARS&&cod1NodeArenaUsed+strlen(k)+strlen(v)+2<sizeof(cod1NodeArena));
 r->key[n]=(uint32_t)cod1NodeArenaUsed;
 strcpy(cod1NodeArena+cod1NodeArenaUsed,k);cod1NodeArenaUsed+=strlen(k)+1;
 r->value[n]=(uint32_t)cod1NodeArenaUsed;
 strcpy(cod1NodeArena+cod1NodeArenaUsed,v);cod1NodeArenaUsed+=strlen(v)+1;
}
static Value readfield(const char*key){
 Value result;
 if(!node_field_read(vm,&ref,key,84,&result)){
  fprintf(stderr,"%s: %s\n",key,vm->error);abort();
 }
 return result;
}
static void reject(const char*key,const char*reason){
 Value result={0},before;
 result.kind=V_STRING;strcpy(result.str,"retained");before=result;
 assert(!node_field_read(vm,&ref,key,84,&result)&&strstr(vm->error,reason));
 assert(!memcmp(&before,&result,sizeof(result))&&!vm->node_query_busy&&!vm->entity_method_busy);
 vm->error[0]=0;
}
static void position_fields(void){
 static const char*const protected_names[]={"target","radius","ORIGIN","AngLes","CLASSNAME",
   "script_delay","script_mg42","SCRIPT_ANIMATION","count","script_squadname"};
 Value one={0},unset={0},read={0},alias=ref,second=ref,stale=ref;
 int slot;unsigned i;
 vm->controls_enabled=1;vm->state_field_limit=GSC_STATE_FIELD_OWNED_LIMIT;
 assert(state_fields_reserve_free(vm,1,1));
 cod1Nodes[1]=cod1Nodes[0];cod1NodeCount=2;second.node.index=1;
 scalar_integer(&one,1);
 assert(state_field_read(vm,&ref,"usedForAttack",84,&read)&&read.kind==V_UNDEFINED);
 assert(state_field_write(vm,&ref,"usedForAttack",&one,84));
 slot=state_field_index(vm,&alias,"usedforattack");assert(slot>=0);
 assert(state_field_read(vm,&alias,"USEDFORATTACK",84,&read)&&read.integer_exact&&read.integer_value==1);
 assert(state_field_read(vm,&second,"usedForAttack",84,&read)&&read.kind==V_UNDEFINED);
 assert(state_field_write(vm,&second,"usedForAttack",&ref,84));
 assert(state_field_read(vm,&second,"usedForAttack",84,&read)&&read.kind==V_NODE&&node_ref_equal(&read.node,&ref.node));
 assert(readfield("usedForAttack").kind==V_UNDEFINED);
 for(i=0;i<sizeof(protected_names)/sizeof(protected_names[0]);i++){
  assert(!state_field_write(vm,&ref,protected_names[i],&one,84)&&strstr(vm->error,"read-only"));
  vm->error[0]=0;assert(state_field_index(vm,&ref,protected_names[i])<0);
 }
 assert(!state_field_write(vm,&ref,"undeclared",&one,84)&&strstr(vm->error,"declared conversion"));
 vm->error[0]=0;
 ++stale.node.generation;
 assert(state_field_index(vm,&stale,"usedForAttack")<0);
 assert(!state_field_write(vm,&stale,"usedForAttack",&unset,84)&&strstr(vm->error,"stale"));vm->error[0]=0;
 ++cod1NodeEpoch;
 assert(!state_field_read(vm,&alias,"usedForAttack",84,&read)&&strstr(vm->error,"stale"));vm->error[0]=0;
 stale=ref;stale.node.epoch=cod1NodeEpoch;
 assert(state_field_read(vm,&stale,"usedForAttack",84,&read)&&read.kind==V_UNDEFINED);
 --cod1NodeEpoch;
 assert(state_field_index(vm,&ref,"usedForAttack")==slot);
 assert(state_field_write(vm,&alias,"usedforattack",&unset,84));
 assert(state_field_index(vm,&ref,"usedForAttack")<0);
 assert(state_field_read(vm,&ref,"usedForAttack",84,&read)&&read.kind==V_UNDEFINED);
 assert(state_field_read(vm,&second,"usedForAttack",84,&read)&&read.kind==V_NODE);
 state_fields_release(vm);vm->controls_enabled=0;cod1NodeCount=1;
 puts("PASS node script fields share aliases, isolate positions and publications, and preserve metadata");
}
static void synthetic(void){
 Value a[2]={{0}},v;
 cod1NodeOwnerEpoch=cod1EntityEpoch;cod1NodeEpoch=74;cod1NodeCount=1;
 cod1Nodes->radius=12.5f;cod1Nodes->type=1;
 add("target","emplacement");add("Script_MG42","0");add("script_mg42","1");
 add("script_delay","1");add("script_animation","1");add("script_fallback","0");add("count","16777217");
 add("undeclared","1");add("script_wait","1e9999");
 declarations("int script_mg42 float script_delay string script_animation int script_fallback int count float script_wait");
 a[0].kind=a[1].kind=V_STRING;strcpy(a[0].str,"emplacement");strcpy(a[1].str,"target");
 assert(node_query_call(vm,GSC_NODE_QUERY_ONE,a,2,84,&ref)&&ref.kind==V_NODE&&ref.node.epoch==74);
 v=readfield("script_mg42");assert(v.integer_exact&&v.integer_value==1);
 v=readfield("count");assert(v.integer_exact&&v.integer_value==16777217);
 v=readfield("script_animation");assert(v.kind==V_STRING&&!strcmp(v.str,"1"));
 v=readfield("script_delay");assert(v.kind==V_NUMBER&&!v.integer&&v.number==1);
 v=readfield("script_fallback");assert(v.integer_exact&&!v.integer_value);
 v=readfield("radius");assert(v.kind==V_NUMBER&&!v.integer&&v.number==12.5f);
 assert(readfield("script_squadname").kind==V_UNDEFINED&&readfield("absent").kind==V_UNDEFINED);
 position_fields();
 reject("undeclared","declared conversion");reject("script_wait","declared conversion");
 ++cod1BspTextReceipt;reject("script_mg42","declared conversion");--cod1BspTextReceipt;
 ++cod1BspDeclarationEpoch;reject("script_mg42","declared conversion");--cod1BspDeclarationEpoch;
 ++cod1OrdinaryBsp.epoch;reject("script_mg42","declared conversion");--cod1OrdinaryBsp.epoch;
 ++cod1NodeEpoch;reject("script_mg42","stale");--cod1NodeEpoch;
 declarations("float script_mg42 int script_delay float script_fallback int script_animation int undeclared");
 reject("script_mg42","wrong value kind");reject("script_delay","wrong value kind");
 reject("script_fallback","wrong value kind");reject("script_animation","wrong value kind");
 reject("undeclared","unsupported present");
 puts("PASS getnode by target, exact typed fields, absent keys, retired owners and mismatched VM kinds");
}
static unsigned number(void){unsigned n;assert(fread(&n,4,1,stdin)==1);return n;}
static void read_token(char*s,size_t n){
 unsigned k=number();assert(k<n&&fread(s,1,k,stdin)==k);s[k]=0;
}
static void mounted(void){
 static char keys[COD1_BSP_DECLARATION_TEXT_MAX+1];
 unsigned i,n,mg=0;
 read_token(keys,sizeof(keys));if(!*keys)return;
 declarations(keys);
 assert(cod1BspDeclarations.count==sizeof(vehicleCustomFields)/sizeof(vehicleCustomFields[0]));
 for(i=0;i<cod1BspDeclarations.count;i++){
  const cod1BspFieldDeclaration_t*d=cod1BspDeclarations.fields+i;
  assert(bsp_declared_field_kind(d->name)==(d->type==1?GSC_VEHICLE_VALUE_STRING:
    d->type==4?GSC_VEHICLE_VALUE_FLOAT:GSC_VEHICLE_VALUE_INT32));
 }
 n=number();
 for(i=0;i<n;i++){
  char key[128],text[512];Value v;
  read_token(key,sizeof(key));read_token(text,sizeof(text));cod1Nodes->fields=0;cod1NodeArenaUsed=0;
  add(key,text);v=readfield(key);
  if(!Q_stricmp(key,"script_mg42"))mg++;
  switch(bsp_declared_field_kind(key)){
  case GSC_VEHICLE_VALUE_STRING:assert(v.kind==V_STRING&&!strcmp(v.str,text));break;
  case GSC_VEHICLE_VALUE_FLOAT:assert(v.kind==V_NUMBER&&!v.integer&&v.number==(float)atof(text));break;
  case GSC_VEHICLE_VALUE_INT32:assert(v.integer_exact&&v.integer_value==atoi(text));break;
  default:abort();
  }
 }
 assert(mg&&n>=mg);
 printf("PASS %u mounted declarations, %u authored node metadata assignments including %u script_mg42\n",
        cod1BspDeclarations.count,n,mg);
}
int main(void){
 GscProgram*g=gsc_program_create();
 _setmode(_fileno(stdin),_O_BINARY);
 vm=calloc(1,sizeof(*vm));assert(g&&vm&&gsc_program_select_node_queries(g));
 vm->program=g;vm->state_enabled=vm->arrays_enabled=1;
 assert(gsc_runtime_select_node_queries(vm,G_Cod1NodeQueryHost()));
 synthetic();mounted();free(vm);gsc_program_free(g);return 0;
}
"""


def source():
    def section(text, start, end):
        offset = text.index(start)
        return text[offset:text.index(end, offset)]

    game = Path("src/game")
    base = ROOT / game / "gsc_host"
    active = CAMPAIGN / game
    actor = (active / "g_cod1_actor.h").read_text(encoding="utf-8")
    fields = (active / "gsc_host/g_cod1_placed_actor_intake.inc").read_text(encoding="utf-8")
    initial = (base / "g_cod1_bsp_initial.inc").read_text(encoding="utf-8")
    declarations = (base / "g_cod1_bsp_declarations.inc").read_text(encoding="utf-8")
    nodes = (active / "g_cod1_node_registry.inc").read_text(encoding="utf-8")
    types = (section(actor, "#define COD1_BSP_FIELD_DECLARATIONS_MAX", "int G_Cod1ParseBspFieldDeclarations(") +
             section(nodes, "#define COD1_NODE_ARENA_BYTES", "/* Retain the last publication") +
             section(nodes, "static size_t cod1NodeArenaUsed", "/* Only the parser"))
    methods = (section(fields, "static int PlacedTextEqual(", "static int PlacedPlainText(") +
               section(fields, "static int PlacedDeclarationsCurrent(", "int G_Cod1EntitySelectBspFieldDeclarations(") +
               section(declarations, "static int BspDeclarationToken(", "int G_Cod1EntitySelectBspFieldDeclarationText(") +
               section(initial, "static int PlacedDeclaredValue(", "static int PlacedCollectFields(") +
               section(fields, "static int OrdinaryBspCurrent(", "int G_Cod1BspFieldsBegin(") +
               fields[fields.index("int G_Cod1BspNodeField("):] +
               section(nodes, "static const char *Cod1NodeRaw(", '#include "g_cod1_node_path_goal.h"') +
               section(nodes, "static int Cod1NodeLease(", "/* Keep the existing entry"))
    return CHECK.replace("@TYPES@", types).replace("@METHODS@", methods)


def corpus(paths):
    if not paths:
        return bytes(4)
    maps, lookup = campaign_index(paths)
    path, entry = lookup["radiant/keys.txt"]
    with zipfile.ZipFile(path) as pack:
        text = pack.read(entry)
    names = {name.lower() for name in re.findall(rb"(?im)^\s*(?:int|string|float)\s+([A-Za-z0-9_]+)", text)}
    names -= {b"spawnflags", b"radius", b"script_noteworthy"}

    def word(s):
        return struct.pack("<I", len(s)) + s

    values = []
    for name in maps:
        for pairs, fields in entity_rows(lookup, name):
            if fields.get(b"classname", b"").lower().startswith(b"node_"):
                values.extend(word(k) + word(v) for k, v in pairs if k.lower() in names)
    return word(text) + struct.pack("<I", len(values)) + b"".join(values)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("archives", type=Path, nargs="*")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "metadata.c").write_text(source(), encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I" + str(ROOT / "src/qcommon"), "metadata.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no", "/stack:8388608"],
                       cwd=path, check=True)
        subprocess.run([path / "metadata.exe"], input=corpus(args.archives), cwd=path, check=True)


if __name__ == "__main__":
    main()
