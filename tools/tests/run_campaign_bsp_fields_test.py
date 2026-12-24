"""Exercise authored actor fields in the real BSP constructor and retained VM bag."""
import argparse
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import zipfile

from run_campaign_vehicle_event_test import CAMPAIGN, ROOT, stage

CHECK = r"""
#include <assert.h>
#include <fcntl.h>
#include <io.h>
#include "gsc_fixture.c"
void __cdecl G_Printf(const char *fmt,...){(void)fmt;}

#define MAX_SPAWN_VARS 64
typedef struct {
 struct {unsigned rawFieldCount,rawBytes,privateFieldCount,privateFieldsAvailable;}snapshot;
 unsigned short keyOffset[64],valueOffset[64],privateDecl[64],privateValue[64];
 char raw[4096];
 uint64_t declarationReceipt;
} Cod1PlacedActorRecord;
typedef struct {char name[128];unsigned type;} cod1BspFieldDeclaration_t;
static struct {unsigned count;uint64_t receipt;cod1BspFieldDeclaration_t fields[512];}cod1BspDeclarations;
/* Host predicates */
#include "g_cod1_bsp_initial.inc"

static GscEntityRef live={17,201,3};
static GscRuntime *vm;
static GscPreparedEntityEntry q;
static int commits,prepares,fault;
static char error[512];
static int fog(void*u,const GscFogEvent*e){assert(0);return 0;}
static int valid(void*u,const GscEntityRef*e){return state_ref_equal(e,&live);}
static int classify(void*u,const GscEntityRef*e,const char*k,char*why,size_t n){
 assert(valid(u,e));return fault==1&&strstr(k,"followmax")?1:0;
}
static int current(const GscEntityRef*e,uint64_t serial){return valid(NULL,e)&&serial==9;}
static int commit(void*u,const GscEntityScriptEntry*e,char*why,size_t n){
 assert(valid(NULL,&e->entity)&&vm->entity_prepare_busy);
 commits++;return fault!=2;
}
static int prepare(void*u,const GscEntityScriptEntry*e,GscEntityExecutionCertificate*c,char*why,size_t n){
 assert(valid(NULL,&e->entity)&&vm->entity_prepare_busy&&gsc_bsp_fields_current(vm,&q));
 prepares++;c->owner=e->entity;c->serial=9;c->current=current;return 1;
}
static void declare(const char*k,unsigned type){
 assert(cod1BspDeclarations.count<512);
 cod1BspFieldDeclaration_t*d=cod1BspDeclarations.fields+cod1BspDeclarations.count++;
 strcpy(d->name,k);d->type=type;
}
static void add(Cod1PlacedActorRecord*r,const char*k,const char*v){
 unsigned j=r->snapshot.rawFieldCount++,a=r->snapshot.rawBytes,b=a+(unsigned)strlen(k)+1;
 assert(j<64&&b+strlen(v)+1<=sizeof(r->raw));
 r->keyOffset[j]=(unsigned short)a;r->valueOffset[j]=(unsigned short)b;
 strcpy(r->raw+a,k);strcpy(r->raw+b,v);r->snapshot.rawBytes=b+(unsigned)strlen(v)+1;
}
static void request(Cod1PlacedActorRecord *r){
 memset(&q,0,sizeof(q));q.entry.entity=live;
 strcpy(q.entry.module,"maps/actors");strcpy(q.entry.function,"main");
 r->snapshot.privateFieldsAvailable=PlacedCollectFields(r);
 assert(PlacedActorInitialFields(r,&q));
}
static int construct(void){
 GscPreparedEntityEntryHost h={NULL,commit,prepare};
 GscPreparedEntityEntryRun out={0};error[0]=0;
 int ok=gsc_construct_bsp_entity(vm,&q,&h,&out,error,sizeof(error));
 if(ok)assert(out.fields==q.field_count&&out.stage==GSC_PREPARED_ENTRY_PREPARED);
 return ok;
}
static void checked(void){
 if(!construct()){fprintf(stderr,"constructor: %s\n",error);abort();}
 assert(gsc_bsp_fields_current(vm,&q)&&!gsc_active_threads(vm));
}
static void sample(void){
 Cod1PlacedActorRecord r={0};
 declare("script_followmin",5);declare("script_followmax",5);declare("script_moveoverride",5);
 declare("script_string",1);declare("script_accuracy",4);declare("script_radius",4);
 declare("health",5);
 add(&r,"health","350");add(&r,"unknown","9");
 add(&r,"script_followmin","0");add(&r,"SCRIPT_FOLLOWMAX","1");add(&r,"script_followmax","2");
 add(&r,"script_moveoverride","1");add(&r,"script_string","000042");
 add(&r,"script_accuracy","0.4suffix");add(&r,"script_radius","-0.0");
 request(&r);
 assert(q.field_count==6&&q.fields[0].type==5&&!q.fields[0].integer&&q.fields[1].integer==2&&
        q.fields[2].integer==1&&!strcmp(q.fields[3].string,"000042")&&q.fields[3].type==1&&
        q.fields[4].type==4&&q.fields[4].number==.4f&&signbit(q.fields[5].number));
 cod1BspDeclarations.receipt++;assert(!PlacedActorInitialFields(&r,&q));cod1BspDeclarations.receipt--;
 GscPreparedEntityEntry saved=q;
 for(int i=0;i<6;i++){
  q=saved;
  if(i==0)q.fields[1].type=2;
  if(i==1)q.fields[4].number=NAN;
  if(i==2)q.fields[5].number=INFINITY;
  if(i==3)q.fields[2]=q.fields[0];
  if(i==4)q.fields[1].string[0]='7';
  if(i==5)memset(q.fields[3].string,'x',sizeof(q.fields[3].string));
  assert(!construct()&&!commits&&!prepares);
 }
 q=saved;fault=1;assert(!construct()&&!commits&&!prepares);fault=0;
 fault=2;assert(!construct()&&commits==1&&!prepares);fault=0;
 checked();assert(commits==2&&prepares==1&&!construct());
 for(int i=0;i<7;i++){
  q=saved;
  if(i==0)q.fields[0].type=4;
  if(i==1)q.fields[1].integer++;
  if(i==2)q.fields[4].number=.3f;
  if(i==3)q.fields[3].string[0]='3';
  if(i==4)q.fields[5].number=0;
  if(i==5)q.fields[2]=q.fields[1];
  if(i==6)q.entry.entity.generation++;
  assert(!gsc_bsp_fields_current(vm,&q));
 }
 ++live.slot;memset(&r,0,sizeof(r));
 add(&r,"script_followmax","16777217");add(&r,"script_accuracy","no conversion");
 request(&r);checked();q.fields[0].integer--;assert(!gsc_bsp_fields_current(vm,&q));
 ++live.slot;memset(&r,0,sizeof(r));add(&r,"script_accuracy","1e9999");assert(!PlacedCollectFields(&r));
 puts("PASS typed actor fields, exact integer and signed zero, duplicate order, native precedence and atomic refusals");
}
static unsigned integer(void){
 unsigned n;assert(fread(&n,4,1,stdin)==1);return n;
}
static void token(char *s,unsigned cap){
 unsigned n=integer();assert(n<cap&&fread(s,1,n,stdin)==n);s[n]=0;
}
static void inspect(GscProgram*g,GscEntityHost*ent,GscEntityFieldHost*fields){
 unsigned total=0,kinds[6]={0},n=integer(),i,j;
 char key[1024],raw[4096];
 cod1BspDeclarations.count=0;
 for(i=0;i<n;++i){token(key,128);declare(key,integer());}
 n=integer();
 for(i=0;i<n;i++){
  Cod1PlacedActorRecord record={0};
  unsigned fresh=integer(),pairs=integer();
  if(fresh){
   gsc_runtime_free(vm);live.epoch++;live.slot=200;
   vm=gsc_runtime_new_bsp_constructor(g,fog,NULL,ent,fields,error,sizeof(error));assert(vm);
  }
  live.slot++;
  for(j=0;j<pairs;j++){
   token(key,sizeof(key));token(raw,sizeof(raw));add(&record,key,raw);
  }
  request(&record);checked();
  for(j=0;j<q.field_count;j++){assert(q.fields[j].type<6);++kinds[q.fields[j].type];}
  total+=q.field_count;
 }
 assert(fgetc(stdin)==EOF);
 printf("PASS %u placed actors, %u declarations in VM (%u string, %u float, %u int)\n",
    n,total,kinds[1],kinds[4],kinds[5]);
}
int main(void){
 GscProgram*g=gsc_program_create_with_dynamic_randomfloat();
 GscEntityHost ent={0};GscEntityFieldHost fields={0};
 ent.validate=valid;fields.classify=classify;cod1BspDeclarations.receipt=1;
 assert(g&&gsc_module_compile(g,"maps/actors","main(){wait 0.05;}",error,sizeof(error)));
 assert(gsc_program_link_with_dynamic_randomfloat(g,"maps/actors",error,sizeof(error)));
 vm=gsc_runtime_new_bsp_constructor(g,fog,NULL,&ent,&fields,error,sizeof(error));assert(vm);
 _setmode(_fileno(stdin),_O_BINARY);
 sample();inspect(g,&ent,&fields);gsc_runtime_free(vm);gsc_program_free(g);return 0;
}
"""


def corpus(paths):
    if not paths:
        return bytes(8)
    features = (CAMPAIGN / "src/game/gsc_host/g_cod1_campaign_features47.h").read_text(encoding="utf-8")
    maps = re.findall(r"X\([A-Z0-9_]+,([a-z0-9_]+),(?:WORLD|BRIEFING|COURSE)\)", features)
    lookup = {}
    for path in paths:
        with zipfile.ZipFile(path) as pack:
            for info in pack.infolist():
                key = info.filename.lower().replace("\\", "/")
                if key == "radiant/keys.txt" or key.endswith(".bsp"):
                    lookup[key] = path, info

    def uint(n):
        return struct.pack("<I", n)

    def word(s):
        return uint(len(s)) + s

    tags = {b"string": 1, b"int": 5, b"float": 4}
    path, entry = lookup["radiant/keys.txt"]
    with zipfile.ZipFile(path) as pack:
        declarations = re.findall(rb"(?im)^\s*(int|string|float)\s+([A-Za-z0-9_]+)", pack.read(entry))
    values = [word(name.lower()) + uint(tags[kind.lower()]) for kind, name in declarations]
    rows = []
    for name in maps:
        path, entry = lookup["maps/" + name + ".bsp"]
        with zipfile.ZipFile(path) as pack, pack.open(entry) as stream:
            header = stream.read(272)
            assert header[:8] == b"IBSP" + uint(59)
            size, start = struct.unpack_from("<II", header, 8 + 29 * 8)
            assert 0 < size <= 1048576 and 272 <= start <= entry.file_size - size
            stream.seek(start)
            entities = stream.read(size)
        fresh = 1
        for row in re.findall(rb"\{([^{}]*)\}", entities):
            pairs = re.findall(rb'"([^"]+)"\s*"([^"]*)"', row)
            fields = {}
            for key, value in pairs:
                fields.setdefault(key.lower(), value)
            if fields.get(b"classname", b"").lower().startswith(b"actor_") and not int(fields.get(b"spawnflags", b"0")) & 1:
                rows.append(uint(fresh) + uint(len(pairs)) + b"".join(word(k) + word(v) for k, v in pairs))
                fresh = 0
    return uint(len(values)) + b"".join(values) + uint(len(rows)) + b"".join(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("archives", type=Path, nargs="*")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        location = Path("src/game/gsc_host")
        host = (CAMPAIGN / location / "g_cod1_placed_actor_intake.inc").read_text(encoding="utf-8")
        parts = [host[host.index("static int " + n + "("):host.index("\n}", host.index("static int " + n + "(")) + 2]
                 for n in ("PlacedTextEqual", "PlacedPlainText", "PlacedNativeKey")]
        (path / "placed.c").write_text(CHECK.replace("/* Host predicates */", "\n".join(parts)), encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc", "/I" + str(ROOT / location),
                        "placed.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no", "/stack:8388608"],
                       cwd=path, check=True)
        subprocess.run([path / "placed.exe"], input=corpus(args.archives), cwd=path, check=True)


if __name__ == "__main__":
    main()
