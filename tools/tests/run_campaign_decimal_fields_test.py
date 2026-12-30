"""Exercise GSC integer literals through Results, Stack and real Actor field handlers.

Uses the single-Actor allocation fixture from run_campaign_actor_float_test.
No mission script, engine process or packaged data is required.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_actor_float_test as actor
from run_campaign_vehicle_event_test import ROOT, stage

HOST = r"""
static int writes,invalid;
static int unavailable(void*u,const GscEntityRef*ref,const char*name,GscStringCastValue*v,char*err,size_t cap){
    assert(!"unexpected actor field read");
    return 0;
}
static int checked_write(void*u,const GscEntityRef*ref,const char*name,const GscStringCastValue*v,char*err,size_t cap){
    static const char *names[]={"health","bravery","maxsightdistsqrd"};
    assert(EntityValidate(NULL,ref)&&v->type==5);
    if(invalid){
        assert(writes==0&&!strcmp(name,"bravery")&&v->integer==1410065407);
    }else{
        assert(writes<3&&!strcmp(name,names[writes]));
        assert(v->integer==(writes==0?1410065407:1215752192));
    }
    ++writes;
    return ActorTrainingWrite(u,ref,name,v,err,cap);
}
void ready_fields(GscEntityFieldHost *host,int fail){
    memset(host,0,sizeof(*host));
    host->classify=ActorScriptClassify;
    host->read=unavailable;
    host->write=checked_write;
    memset(cod1Actors,0,sizeof(cod1Actors));
    memset(g_entities,0,sizeof(g_entities));
    cod1Actors->serial=42;cod1Actors->alive=cod1Actors->nativeDataInitialized=1;
    g_entities[1].r.svFlags=SVF_NOCLIENT;
    g_entities[1].health=100;
    writes=0;invalid=fail;
}
void readback_fields(int stack){
    if(invalid){
        assert(writes==1&&g_entities[1].health==100&&cod1Actors->trainingFields.bravery==0.0f);
        printf("%s negative: 1410065407 refused for exact float, no write\n",stack?"Stack":"Results");
    }else{
        assert(writes==3&&g_entities[1].health==1410065407);
        assert(cod1Actors->nativeData.entity.health==1410065407);
        assert(cod1Actors->nativeData.entity.maxhealth==1410065407);
        assert(cod1Actors->trainingFields.bravery==1215752192.0f);
        assert(cod1Actors->defaults.allocation.maxsightdistsqrd==1215752192.0f);
        printf("%s accepted: %d writes, health=%d, bravery=%.0f, maxsightdistsqrd=%.0f\n",
               stack?"Stack":"Results",writes,g_entities[1].health,cod1Actors->trainingFields.bravery,
               cod1Actors->defaults.allocation.maxsightdistsqrd);
    }
}
"""

ROUTE = r"""
#undef G_Printf
void G_Printf(const char *format, ...){
    (void)format;
}
static int no_fog(void *u,const GscFogEvent *v){
    assert(!"unexpected fog command");
    return 0;
}
static int no_origin(void *u,const GscEntityRef *r,const float p[3],char *why,size_t size){
    assert(!"unexpected setorigin");
    return 0;
}
static int find_actor(void *u,const char *name,const char *key,GscEntityRef *r,int *found,char *why,size_t size){
    assert(!strcmp(name,"probe")&&!strcmp(key,"targetname"));
    *found=1;
    *r=owner;
    return 1;
}

static void field_test(int stack,int bad){
    const char *normal="main(){actor=getent(\"probe\",\"targetname\");actor do_fields();}"
       "do_fields(){hp=(9999999999);wait .001;self.health=(hp);"
       "self.bravery=100000000000;self.maxsightdistsqrd=100000000000;}";
    const char *invalid="main(){actor=getent(\"probe\",\"targetname\");actor.bravery=9999999999;}";
    GscEntityHost entities={NULL,find_actor,no_origin,EntityValidate};
    GscEntityAccessHost access={0};
    GscEntityControlHost controls={0};
    GscEntityFieldHost fields;
    GscProgram *program=gsc_program_create_with_names();
    GscRuntime *vm;
    char why[512]={0};
    uint64_t generation;
    ready_fields(&fields,bad);
    controls.setorigin=no_origin;
    assert(program);
    assert(gsc_program_select_r237_frame_buckets(program));
    assert(gsc_module_compile(program,"field_probe",bad?invalid:normal,why,sizeof(why)));
    assert(gsc_program_link_with_names(program,"field_probe",why,sizeof(why)));
    vm=gsc_runtime_new_with_names(program,no_fog,NULL,&entities,&access,&controls,NULL,NULL,NULL,why,sizeof(why));
    if(!vm)fprintf(stderr,"runtime allocation: %s\n",why);
    assert(vm&&gsc_runtime_select_r237_frame_buckets(vm));
    assert(gsc_runtime_select_entity_fields(vm,&fields));
    if(stack)assert(gsc_runtime_select_stack_vm(vm,why,sizeof(why)));
    if(bad){
        assert(!gsc_start(vm));
        assert(strstr(gsc_runtime_error(vm),"bravery requires"));
    }else{
        assert(gsc_start(vm)&&gsc_active_threads(vm)==1&&writes==0);
        assert(gsc_r237_frame_begin(vm,2,&generation));
        assert(gsc_r237_run_current_bucket(vm,generation));
        assert(gsc_r237_advance_exclusive(vm,generation));
        assert(!gsc_active_threads(vm));
    }
    readback_fields(stack);
    gsc_runtime_free(vm);
    gsc_program_free(program);
}

int main(void){
    if(field_vectors())return 2;
    for(int stack=0;stack<2;++stack){
        field_test(stack,0);
        field_test(stack,1);
    }
    return 0;
}
"""


def run(folder, asan):
    stage(folder)
    name = "src/game/cod1_gsc/gsc_entity_native_fields.inc"
    if not (folder / name).is_file():
        source = ROOT / "tools/source-revisions/campaign" / name
        (folder / name).write_bytes((source if source.is_file() else ROOT / name).read_bytes())
    # One fixture owns the entity, its allocation and all field callbacks.
    # Run its existing direct controls before checking the public VM paths.
    fields = (actor.GAME / "gsc_host/g_cod1_actor_script_fields.inc").read_text(encoding="utf-8")
    code = "#define main field_vectors\n" + actor.source() + "\n#undef main\n"
    code += actor.function(fields, "ActorScriptClassify") + "\n" + HOST + ROUTE
    host = folder / "src/game/gsc_host/decimal_host.c"
    host.parent.mkdir(exist_ok=True)
    host.write_text(code, encoding="utf-8")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if asan else ["/O2"]
    subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", "/fp:strict",
                    *flags, "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                    "src/game/gsc_host/decimal_host.c",
                    "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_native_imports.c",
                    "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no",
                    "/stack:8388608"], cwd=folder, check=True)
    subprocess.run([folder / "decimal_host.exe"], cwd=folder, check=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--asan", action="store_true")
    args = cli.parse_args()
    with tempfile.TemporaryDirectory() as work:
        run(Path(work), args.asan)
