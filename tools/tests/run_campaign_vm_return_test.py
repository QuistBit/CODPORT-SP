"""Campaign return boundaries with a real parser, callback host and inline threads."""
import argparse
from pathlib import Path
import subprocess
import tempfile
from run_campaign_vehicle_event_test import CAMPAIGN, ROOT, stage

CHECK = r"""
#define main standalone_main
#include "gsc_stack_compare.c"
#undef main

/* This is a second allocation, not the reporter. Only a genuine callback
 * invalidates it. The public VM owns every task, frame and operand. */
typedef struct { Trial trial; int live, armed, retired, observed; } Context;
static const GscEntityRef target={1,4,8};

static int check_entity(void *u,const GscEntityRef *q){
    Context *c=u;
    if(validate(NULL,q)){
        if(c->armed){c->live=0;c->armed=0;c->retired++;}
        return 1;
    }
    return c->live&&q->epoch==target.epoch&&q->generation==target.generation&&q->slot==target.slot;
}
static int resolve(void *u,const char *name,const char *key,GscEntityRef *q,int *found,char *why,size_t cap){
    Context *c=u;
    if(!strcmp(name,"relay")){
        *q=target;
        *found=c->live;
        return 1;
    }
    if(!strcmp(name,"retire")){
        ++c->retired;
        c->live=0;
        *found=0;
        return 1;
    }
    if(!strcmp(name,"arm")){
        c->armed=1;
        *found=0;
        return 1;
    }
    if(!strcmp(name,"observed"))++c->observed;
    return lookup(&c->trial,name,key,q,found,why,cap);
}
static void setup(Context *c,int stack,const char *text){
    Trial *t=&c->trial;
    GscEntityHost entities={c,resolve,record,check_entity};
    GscEntityAccessHost access={0};
    GscEntityControlHost controls={0};
    char module[4096];
    int n;
    memset(c,0,sizeof(*c));
    c->live=1;
    controls.user=t;
    controls.setorigin=record;
    n=snprintf(module,sizeof(module),"%s\n%s",text,sink);
    require(t,n>0&&n<(int)sizeof(module),"source size");
    t->program=gsc_program_create_with_names();
    require(t,t->program!=NULL,"program");
    require(t,gsc_program_select_endon(t->program),"endon");
    require(t,gsc_program_select_r237_frame_buckets(t->program),"frame buckets");
    require(t,gsc_program_select_r243_thread_start(t->program),"threads");
    require(t,gsc_module_compile(t->program,"probe",module,t->why,sizeof(t->why)),"parse");
    require(t,gsc_program_link_with_names(t->program,"probe",t->why,sizeof(t->why)),"link");
    t->vm=gsc_runtime_new_with_names(t->program,fog,NULL,&entities,&access,&controls,
                                     NULL,NULL,NULL,t->why,sizeof(t->why));
    require(t,t->vm!=NULL,"runtime");
    require(t,gsc_runtime_select_endon(t->vm),"select endon");
    require(t,gsc_runtime_select_r237_frame_buckets(t->vm),"select buckets");
    require(t,gsc_runtime_select_r243_thread_start(t->vm),"select threads");
    if(stack)require(t,gsc_runtime_select_stack_vm(t->vm,t->why,sizeof(t->why)),"select stack");
}
static int run(Context *c,int stack,int id,const char *text,int map,int count,int retired,
               int first,int second,const char *error){
    Trial *t=&c->trial;
    GscMapExecutionCertificate pin={1,map_current};
    int ok,good;
    setup(c,stack,text);
    ok=map?gsc_start_with_map(t->vm,&pin,trial_current,t):gsc_start(t->vm);
    good=error?(!ok&&strstr(gsc_runtime_error(t->vm),error)!=NULL):
               (ok&&!gsc_active_threads(t->vm)&&!gsc_runtime_error(t->vm)[0]);
    good=good&&!c->observed&&c->retired==retired&&t->count==count;
    if(count)good=good&&t->output[0]==first;
    if(count>1)good=good&&t->output[1]==second;
    if(!good)fprintf(stderr,"%s case %d status %d active %d callbacks %d writes %d (%d %d) retired %d %s\n",
        stack?"stack":"results",id,ok,gsc_active_threads(t->vm),c->observed,t->count,
        t->output[0],t->output[1],c->retired,gsc_runtime_error(t->vm));
    gsc_runtime_free(t->vm);
    gsc_program_free(t->program);
    return !good;
}

int main(void){
    int stack,failures=0;
    Context c;
    for(stack=0;stack<=1;stack++){
        /* A host can retire an active nested self without retiring the
         * successful return's owner. The pop must not erase the evidence. */
        failures+=run(&c,stack,1,
            "main(){e=getent(\"relay\",\"targetname\");e call();report(9);}"
            "call(){return getent(\"retire\",\"targetname\");}",0,0,1,0,0,NULL);
        failures+=run(&c,stack,2,
            "main(){e=getent(\"relay\",\"targetname\");q=e call();report(9);}"
            "call(){return getent(\"retire\",\"targetname\");}",0,0,1,0,0,NULL);
        failures+=run(&c,stack,3,
            "main(){e=getent(\"relay\",\"targetname\");e call();report(9);}"
            "call(){v=getent(\"retire\",\"targetname\");w=getent(\"observed\",\"targetname\");}",0,0,1,0,0,NULL);
        /* Receiver validation can succeed while the active self chain
         * disappears. Neither a host effect nor a new frame is allowed. */
        failures+=run(&c,stack,4,
            "main(){e=getent(\"relay\",\"targetname\");x=getent(\"probe\",\"targetname\");e call(x);report(9);}"
            "call(x){q=getent(\"arm\",\"targetname\");x setorigin((7,0,0));}",0,0,1,0,0,NULL);
        failures+=run(&c,stack,5,
            "main(){e=getent(\"relay\",\"targetname\");x=getent(\"probe\",\"targetname\");e call(x);report(9);}"
            "call(x){q=getent(\"arm\",\"targetname\");x body();}body(){report(7);}",0,0,1,0,0,NULL);
        /* A clean return is allowed, and a dead *value* alone is not a
         * dead executing self. Unused level and consumed level differ. */
        failures+=run(&c,stack,6,
            "main(){e=getent(\"relay\",\"targetname\");e call();report(9);}"
            "call(){return level;}",0,1,0,9,0,NULL);
        failures+=run(&c,stack,7,
            "main(){x=call();report(9);}call(){return level;}",0,0,0,0,0,"whole level result");
        failures+=run(&c,stack,8,
            "main(){x=thread body();report(9);}body(){return level;}",1,0,0,0,0,"whole level result");
        failures+=run(&c,stack,9,
            "main(){thread body();report(9);}body(){return level;}",1,1,0,9,0,NULL);
        failures+=run(&c,stack,10,
            "main(){report(thread body());report(9);}body(){return 7;}",1,2,0,7,9,NULL);
        failures+=run(&c,stack,11,
            "main(){x=thread outer();if(isdefined(x))report(99);report(9);}"
            "outer(){level endon(\"kill\");level thread kill();report(99);return 5;}"
            "kill(){level notify(\"kill\");report(7);}",1,2,0,7,9,NULL);
        failures+=run(&c,stack,12,
            "main(){e=getent(\"relay\",\"targetname\");q=call(e);report(9);}"
            "call(e){q=getent(\"retire\",\"targetname\");return e;}",0,1,1,9,0,NULL);
        failures+=run(&c,stack,13,
            "main(){f=which();[[f]](9);}which(){return ::report;}",0,1,0,9,0,NULL);
        failures+=run(&c,stack,14,
            "main(){v=thread body();report(v[0]);}body(){v[0]=7;return v;}",1,1,0,7,0,NULL);
        failures+=run(&c,stack,15,
            "main(){a=body();report(a[0]);}body(){v[0]=7;return v;}",0,1,0,7,0,NULL);
        failures+=run(&c,stack,16,
            "main(){s=thread body();if(s==\"retained\")report(7);}body(){return \"retained\";}",1,1,0,7,0,NULL);
    }
    printf("Campaign return and owner failures = %d\n",failures);
    return !!failures;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        for name in ("tools/tests/gsc_stack_compare.c", "tools/tests/gsc_stack_roots.inc",
                     "src/game/g_cod1_trigger_queue.h"):
            target = path / name
            target.parent.mkdir(parents=True, exist_ok=True)
            source = CAMPAIGN / name
            target.write_bytes((source if source.is_file() else ROOT / name).read_bytes())
        (path / "tools/tests/check.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "tools/tests/check.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no"],
                       cwd=path, check=True)
        subprocess.run([path / "check.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
