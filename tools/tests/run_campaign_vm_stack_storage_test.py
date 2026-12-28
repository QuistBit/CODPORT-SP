"""Compare bytecode name ownership to the complete R243 address walk."""
import argparse
from pathlib import Path
import subprocess
import tempfile
from run_campaign_vehicle_event_test import stage

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include "gsc_fixture.c"

void __cdecl G_Printf(const char *fmt,...){(void)fmt;}

static unsigned checks;
static void check(GscRuntime *r,const void *p,size_t n,int expected){
    int tracked=r->stack_name_owners.tracked;
    int a=gsc_runtime_r243_controller_storage_separate(r,p,n),b;
    /* Incomplete tracking forces the independent full walk. */
    r->stack_name_owners.tracked=-1;
    b=gsc_runtime_r243_controller_storage_separate(r,p,n);
    r->stack_name_owners.tracked=tracked;
    assert(a==b&&(expected<0||a==expected));
    ++checks;
}
static void bank(GscRuntime *r,const void *p,size_t bytes){
    uintptr_t base=(uintptr_t)p;
    size_t i;
    assert(p&&bytes);
    for(i=0;i<bytes;i++)check(r,(const void *)(base+i),1,0);
    check(r,(const void *)(base-1),2,0);
    check(r,(const void *)(base-1),1,-1);
    check(r,(const void *)(base+bytes),1,-1);
}
int main(void){
    char why[256]={0};
    int i,pass;
    GscProgram *g;
    GscRuntime *r;
    _set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);_set_error_mode(_OUT_TO_STDERR);
    g=gsc_program_create();assert(g);
    assert(gsc_module_compile(g,"animscripts/stop",
        "main(){wait .05;} extra(a,b){x=1;y=2;z=3;w=4;v=5;} leaf(k){label=\"test\";}",why,sizeof(why)));
    assert(gsc_program_link(g,"animscripts/stop",why,sizeof(why)));
    for(pass=0;pass<2;pass++){
        r=gsc_runtime_new(g,NULL,NULL,why,sizeof(why));assert(r);
        check(r,why,sizeof(why),1);
        assert(gsc_runtime_select_stack_vm(r,why,sizeof(why)));
        assert(r->stack_program.function_count==g->func_count&&g->func_count==3);
        assert(r->stack_owner_layouts==r->stack_program.locals&&r->stack_name_owners.tracked==g->func_count);
        assert(!controller_owners_may_overlap(&r->stack_name_owners,g->func_count,why,sizeof(why)));
        assert(!controller_owners_may_overlap(&g->parameter_owners,g->func_count,why,sizeof(why)));
        check(r,why,sizeof(why),1);
        for(i=0;i<g->func_count;i++){
            const StackLocalLayout *l=&r->stack_program.locals[i];
            if(l->capacity)bank(r,l->names,(size_t)l->capacity*sizeof(*l->names));
            if(g->funcs[i].params_capacity)bank(r,g->funcs[i].params,
                (size_t)g->funcs[i].params_capacity*sizeof(*g->funcs[i].params));
        }
        check(r,r->stack_program.words,1,0);
        check(r,r->stack_program.entry,1,0);
        check(r,r->stack_program.locals,1,0);
        check(r,r->stack_strings.atoms,1,0);
        check(r,NULL,1,-1);
        check(r,why,0,-1);
        check(r,(const void *)(UINTPTR_MAX-1),4,-1);
        /* Inside a conservative envelope is not itself a rejection. */
        r->stack_name_owners.low=1;r->stack_name_owners.high=UINTPTR_MAX;
        check(r,why,sizeof(why),1);
        /* A changed root directory cannot inherit even disjoint bounds. */
        r->stack_name_owners.low=r->stack_name_owners.high=1;
        r->stack_owner_layouts=NULL;
        check(r,r->stack_program.locals[1].names,1,0);
        gsc_runtime_free(r);
    }
    gsc_program_free(g);
    printf("R243 bytecode storage checks: %u\n",checks);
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
        (path / "names.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "names.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no"],
                       cwd=path, check=True)
        subprocess.run([path / "names.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
