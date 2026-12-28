"""Differential checks for animation script handle validation in the campaign VM."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, stage

CHECK = r"""
#include <assert.h>
#include "gsc_fixture.c"
#include "gsc_script_roots.h"
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

void __cdecl G_Printf(const char *fmt,...){(void)fmt;}
enum { ROOTS=GSC_GLOBAL_SCRIPT_ROOT_COUNT };
static unsigned checks;
static volatile unsigned observed;

static __declspec(noinline) int lookup(const GscProgram*g,const uint32_t*h){
    unsigned k;
    char path[128];
    for(k=0;k<ROOTS;k++){
        snprintf(path,sizeof(path),"animscripts/%s",gsc_global_script_names[k]);
        if(!h[k]||h[k]!=gsc_program_script_function_handle(g,path,"main"))return 0;
    }
    return 1;
}
static __declspec(noinline) int grouped(const GscProgram*g,const uint32_t*h){
    return gsc_program_global_roots_match(g,h,ROOTS);
}
static void check(const GscProgram*g,const uint32_t*h,int expected){
    assert(lookup(g,h)==expected);
    assert(grouped(g,h)==expected);
    checks++;
}
static void add(GscProgram*g,const char*path,const char*src){
    char why[1024];
    int ok=gsc_module_compile(g,path,src,why,sizeof(why));
    if(!ok)fprintf(stderr,"%s %s\n",path,why);
    assert(ok);
}
static GscProgram*make(int names,int size,uint32_t*h){
    char path[128],why[1024];
    int m,k,ok;
    GscProgram*g=names?gsc_program_create_with_names():gsc_program_create_with_function_refs();
    assert(g&&size>=ROOTS+3);
    add(g,"maps/caller","main() { }");
    for(m=1;m<size-ROOTS-1;m++){
        snprintf(path,sizeof(path),m%2?"animscripts/cover_extra_%d":"other/module_%d",m);
        add(g,path,"main() { }");
    }
    for(m=0;m<ROOTS;m++){
        k=(m*5+3)%ROOTS;
        snprintf(path,sizeof(path),"animscripts/%s",gsc_global_script_names[k]);
        add(g,path,"other() { } main() { }");
    }
    add(g,"animscripts/combat_extra","main() { }");
    ok=names?gsc_program_link_with_names(g,"maps/caller",why,sizeof(why)):
        gsc_program_link_with_function_refs(g,"maps/caller",why,sizeof(why));
    if(!ok)fprintf(stderr,"%s\n",why);
    assert(ok&&g->module_count==size);
    for(k=0;k<ROOTS;k++){
        snprintf(path,sizeof(path),"animscripts/%s",gsc_global_script_names[k]);
        h[k]=gsc_program_script_function_handle(g,path,"main");
        assert(h[k]);
    }
    check(g,h,1);
    return g;
}
static void mutations(GscProgram*g,uint32_t*h){
    int i,old=g->module_count;
    uint64_t id=g->function_program_token;
    DevBlock block={0};
    assert(!g->dev_count&&!g->dev_blocks);
    assert(!gsc_program_global_roots_match(g,NULL,ROOTS));
    assert(!gsc_program_global_roots_match(NULL,h,ROOTS));
    assert(!gsc_program_global_roots_match(g,h,ROOTS-1));
    assert(!gsc_program_global_roots_match(g,h,ROOTS+1));
    g->function_program_token=0;check(g,h,0);g->function_program_token=id;
    g->invalid=1;check(g,h,0);g->invalid=0;
    g->linked=0;check(g,h,0);g->linked=1;
    g->module_count=ROOTS-1;check(g,h,0);g->module_count=old;
    g->module_loader_mode=0;check(g,h,1);g->module_loader_mode=1;
    for(i=0;i<ROOTS;i++){
        uint32_t handle=h[i];
        Func*f=g->funcs+handle-1;
        char early[MAX_MODULE_PATH],late[MAX_MODULE_PATH],module[MAX_MODULE_PATH];
        char *p=g->modules[f->module];
        strcpy(early,g->modules[1]);strcpy(late,g->modules[old-1]);strcpy(module,p);
        h[i]=0;check(g,h,0);
        h[i]=UINT32_MAX;check(g,h,0);
        h[i]=h[(i+1)%ROOTS];check(g,h,0);h[i]=handle;
        f->missing_map_tree=1;check(g,h,0);f->missing_map_tree=0;
        strcpy(f->name,"MAIN");check(g,h,g->names_syntax);
        strcpy(f->name,"elsewhere");check(g,h,0);strcpy(f->name,"main");
        strcpy(f[-1].name,"main");check(g,h,0);
        f[-1].missing_map_tree=1;check(g,h,1);f[-1].missing_map_tree=0;
        strcpy(f[-1].name,"other");
        strcpy(g->modules[1],module);check(g,h,0);strcpy(g->modules[1],early);
        strcpy(g->modules[old-1],module);check(g,h,1);strcpy(g->modules[old-1],late);
        strcpy(p,"animscripts/");check(g,h,0);
        strcpy(p,"animscripts/0");check(g,h,0);
        strcpy(p,module);p[0]='A';check(g,h,0);
        strcpy(p,module);strcat(p,"x");check(g,h,0);strcpy(p,module);
        g->dev_blocks=&block;g->dev_count=1;block.scope=GSC_DEV_FILE;
        block.func_start=(int)handle-1;block.func_end=(int)handle;
        g->map_developer_selected=g->developer_selected=1;
        g->developer.enabled=0;check(g,h,0);
        g->developer.enabled=1;check(g,h,1);
        g->dev_blocks=NULL;g->dev_count=0;g->map_developer_selected=g->developer_selected=0;
        check(g,h,1);
    }
}
static void measure(const GscProgram*g,const uint32_t*h,int pairs){
    int k,j,b,order[]={0,1,1,0,1,0,0,1};
    LARGE_INTEGER start,stop,hz;
    ULONG64 before,after;
    enum { REPEAT=256 };
    HANDLE thread=GetCurrentThread();
    assert(QueryPerformanceFrequency(&hz));
    for(k=-4;k<pairs;k++)for(j=0;j<2;j++){
        int (*fn)(const GscProgram*,const uint32_t*);
        int choice=order[((k+4)%4)*2+j];
        fn=choice?grouped:lookup;
        assert(QueryThreadCycleTime(thread,&before));
        assert(QueryPerformanceCounter(&start));
        for(b=0;b<REPEAT;b++)observed+=fn(g,h);
        assert(QueryPerformanceCounter(&stop));
        assert(QueryThreadCycleTime(thread,&after));
        if(k>=0)printf("pair %d %d %d %d %.3f %.3f\n",g->module_count,k,j,choice,
                       (stop.QuadPart-start.QuadPart)*1e9/hz.QuadPart/REPEAT,
                       (double)(after-before)/REPEAT);
    }
}
int main(int argc,char **argv){
    int i,pairs=argc==2?atoi(argv[1]):0,sizes[]={24,64,127,400};
    uint32_t handles[ROOTS];
    for(i=0;i<2;i++){
        GscProgram*g=make(i,64,handles);
        mutations(g,handles);
        gsc_program_free(g);
    }
    for(i=0;i<4;i++){
        GscProgram*g=make(1,sizes[i],handles);
        if(pairs)measure(g,handles,pairs);
        gsc_program_free(g);
    }
    if(pairs)assert(observed==4u*(pairs+4)*2u*256u);
    printf("PASS %u differential checks for %d global animation scripts\n",checks,ROOTS);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--pairs", type=int, default=0,
                        help="also print paired x86 lookup times in ns and thread cycles")
    args = parser.parse_args()
    if not 0 <= args.pairs <= 1000 or (args.asan and args.pairs):
        parser.error("use 0..1000 pairs with an optimized build")
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        (path / "roots.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "roots.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no",
                        "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "roots.exe", str(args.pairs)], cwd=path, check=True)


if __name__ == "__main__":
    main()
