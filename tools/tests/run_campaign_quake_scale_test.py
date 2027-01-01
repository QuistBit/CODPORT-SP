"""Campaign earthquake scale coercion and Cvar round-trip on the x86 VM."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, stage


CHECK = r"""
#include <assert.h>
#include <fenv.h>
#include <locale.h>
#include <stdio.h>
#include <string.h>
#include "gsc_fixture.c"
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}

static GscProgram program;
static GscRuntime vm;
static GscQuakeEvent seen;
static int writes,reads,emits;
static char stored[128];

static int publish(void *user,int now,const GscCvarEvent *e,char *why,size_t cap){
    assert(user==&vm&&now==1000&&why&&cap&&writes<2);
    assert(e->phase==(writes?GSC_CVAR_SET:GSC_CVAR_REGISTER));
    assert(!strcmp(e->name,"test_scale")&&!strcmp(e->value,"0.2"));
    if(writes)strcpy(stored,e->value);
    ++writes;
    return 1;
}
static int read_cvar(void *user,int now,GscNativeQuery *q,char *why,size_t cap){
    assert(user==&vm&&now==1000&&why&&cap&&writes==2&&!reads);
    assert(q->kind==GSC_QUERY_CVAR_STRING&&!strcmp(q->name,"test_scale"));
    strcpy(q->string_value,stored);
    ++reads;
    return 1;
}
static int record_quake(void *user,int now,const GscQuakeEvent *e,char *why,size_t cap){
    assert(user==&vm&&now==1000&&why&&cap);
    seen=*e;
    ++emits;
    return 1;
}
static void text_value(Value *v,const char *s){
    memset(v,0,sizeof(*v));v->kind=V_STRING;strcpy(v->str,s);
}
static void issue(const Value *args,int argc,const char *failure,float expected){
    Value before[4];
    int prior=emits,ok;
    memcpy(before,args,sizeof(before));
    vm.error[0]=0;
    ok=invoke_builtin_statement(&vm,QUAKE_TARGET_BASE+GSC_QUAKE_EARTHQUAKE,args,argc,50);
    assert(!memcmp(before,args,sizeof(before)));
    if(failure){
        assert(!ok&&emits==prior&&strstr(vm.error,failure));
    }else{
        assert(ok&&!vm.error[0]&&emits==prior+1&&seen.scale==expected);
        assert(seen.origin[0]==-16&&seen.origin[1]==48&&seen.origin[2]==120);
        assert(seen.duration_ms==100&&seen.radius==2250);
    }
}
static void precision(void){
    static const char *locales[]={"C","de-DE","German_Germany.1252","fr-FR"};
    static const int modes[]={FE_TONEAREST,FE_DOWNWARD,FE_UPWARD,FE_TOWARDZERO};
    Value v;float result;uint32_t bits;
    text_value(&v,"0.2");
    for(size_t i=0;i<sizeof(locales)/sizeof(locales[0]);i++){
        if(!setlocale(LC_NUMERIC,locales[i]))continue;
        for(int k=0;k<4;k++){
            assert(!fesetround(modes[k]));
            assert(quake_float_get(&vm,&v,1,0,50,&result));
            memcpy(&bits,&result,sizeof(bits));
            assert(bits==UINT32_C(0x3e4ccccd)&&fegetround()==modes[k]);
        }
    }
    assert(!fesetround(FE_TONEAREST)&&setlocale(LC_NUMERIC,"C"));
}
int main(void){
    static const char *invalid[]={""," ",".","+","-.","--1","+-1","0.2f","0.2 ",
        " 0.2","0,2","1.2.3","1e999","0x1p0","NaN","-inf","1234567890123456789"};
    Value pair[2]={{0}},args[4]={{0}},tmp;
    vm.program=&program;vm.now_ms=1000;
    program.cvars_mode=program.native_queries_mode=program.quake_mode=program.r232_source_float_selected=1;
    vm.cvars_enabled=vm.names_enabled=vm.scalar_switch_enabled=vm.native_queries_enabled=vm.quake_enabled=1;
    vm.next_cvar_operation=vm.next_native_query_operation=1;
    vm.cvars.user=&vm;vm.cvars.publish=publish;
    vm.native_queries.user=&vm;vm.native_queries.query=read_cvar;
    vm.quake.user=&vm;vm.quake.emit=record_quake;
    precision();
    text_value(pair,"test_scale");pair[1].kind=V_NUMBER;pair[1].number=.2f;
    assert(invoke_builtin_statement(&vm,CVAR_TARGET_BASE+GSC_CVAR_SETVAR,pair,2,47));
    assert(native_query_call(&vm,GSC_QUERY_CVAR_STRING,pair,1,50,args));
    assert(writes==2&&reads==1&&args[0].kind==V_STRING&&!strcmp(args[0].str,"0.2"));
    args[1].kind=V_NUMBER;args[1].number=.1f;
    args[2].kind=V_VECTOR;args[2].vector[0]=-16;args[2].vector[1]=48;args[2].vector[2]=120;
    scalar_integer(args+3,2250);
    issue(args,4,NULL,.2f);
    text_value(args,"+.125");issue(args,4,NULL,.125f);
    text_value(args,"-1.5");issue(args,4,NULL,-1.5f);
    text_value(args,"0");issue(args,4,NULL,0);
    for(size_t i=0;i<sizeof(invalid)/sizeof(invalid[0]);i++){
        text_value(args,invalid[i]);issue(args,4,"GetFloat argument 0",0);
    }
    memset(args[0].str,'1',sizeof(args[0].str));issue(args,4,"GetFloat argument 0",0);
    text_value(args,"0.2");args[0].kind=V_LOCALIZED_STRING;issue(args,4,"GetFloat argument 0",0);
    text_value(args,"0.2");issue(args,0,"missing GetFloat argument 0",0);
    issue(args,1,"missing GetFloat argument 1",0);
    tmp=args[1];text_value(args+1,"0.1");issue(args,4,"GetFloat argument 1",0);args[1]=tmp;
    tmp=args[3];text_value(args+3,"2250");issue(args,4,"GetFloat argument 3",0);args[3]=tmp;
    vm.scalar_switch_enabled=0;issue(args,4,"GetFloat argument 0",0);vm.scalar_switch_enabled=1;
    program.r232_source_float_selected=0;issue(args,4,"GetFloat argument 0",0);
    args[0]=pair[1];issue(args,4,NULL,.2f);
    scalar_integer(args,2);issue(args,4,NULL,2);
    assert(writes==2&&reads==1&&emits==6);
    puts("earthquake scale: cvar round-trip, strict decimal domain and ordered getters passed");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "quake.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", "/fp:strict",
                        *flags, "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon", "quake.c",
                        "src/game/cod1_gsc/gsc_native_imports.c", "src/game/cod1_gsc/gsc_session.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "quake.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
