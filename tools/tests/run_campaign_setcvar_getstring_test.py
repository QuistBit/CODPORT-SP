"""Check setcvar GetString1 in the campaign VM and the real session publisher.

The sink records copied events and uses GAME's name and payload predicates.
It never calls the engine's register or set traps.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, stage


SESSION = r"""
#include "gsc_session.c"
static GscSession testSession;

void cvar_test_connect(GscCvarHost *out,GscSessionCvarCallback sink,void *user) {
    GscSession *s=&testSession;
    s->busy=s->cvars_enabled=1;s->abort_requested=0;s->view.error[0]=0;
    s->view.state=GSC_SESSION_RUNNING;s->view.session_id=23;s->view.logical_ms=650;
    s->cvars.user=user;s->cvars.publish=sink;
    out->user=s;out->publish=session_cvar_publish;
}
void cvar_test_changed(void) { ++testSession.view.session_id; }
"""

CHECK = r"""
#include <assert.h>
#include <fenv.h>
#include <float.h>
#include <locale.h>
#include <stdio.h>
#include <string.h>
#include "gsc_fixture.c"
#include "gsc_session.h"
#include "cod1_ambient_module.h"
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
void cvar_test_connect(GscCvarHost *,GscSessionCvarCallback,void *);
void cvar_test_changed(void);
/* GAME_PREDICATES */

static GscProgram prog;
static GscRuntime runtime;
static GscCvarEvent seen[2];
static int calls,admitted,checks,fault;
enum { SETCV_NORMAL, SETCV_DENY_REGISTER, SETCV_DENY_SET, SETCV_COPY_WRITE, SETCV_RETIRE, SETCV_SESSION_CHANGE };
static int sink(void *user,uint64_t id,int time,const GscCvarEvent *input,char *err,size_t cap){
    assert(user==&runtime&&id==23&&time==650&&input&&err&&cap);
    assert(calls<2&&input->phase==(calls?GSC_CVAR_SET:GSC_CVAR_REGISTER));
    if(calls)assert(GscTestCvarPayloadSame(&seen[0],input));
    seen[calls++]=*input;
    if(!GscTestCvarPayload(input))return 0;
    ++admitted;
    if(input->phase==GSC_CVAR_REGISTER){
        if(fault==SETCV_DENY_REGISTER)return 0;
        if(fault==SETCV_COPY_WRITE){
            GscCvarEvent *copy=(GscCvarEvent*)input;
            copy->name[0]='!';copy->value[0]='#';copy->operation_id++;
        }
        if(fault==SETCV_RETIRE)runtime.executing_task->status=TASK_DEAD;
        if(fault==SETCV_SESSION_CHANGE)cvar_test_changed();
    }else if(fault==SETCV_DENY_SET)return 0;
    return 1;
}
static void reset(int mode){
    ++checks;fault=mode;calls=admitted=0;
    runtime.program=&prog;prog.cvars_mode=prog.r232_source_float_selected=1;
    runtime.now_ms=650;runtime.error[0]=0;runtime.next_cvar_operation=43;
    runtime.cvars_enabled=runtime.names_enabled=runtime.scalar_switch_enabled=1;
    runtime.vector_arithmetic_enabled=1;
    runtime.executing_task=NULL;runtime.state_enabled=0;
    if(mode==SETCV_RETIRE){
        runtime.executing_task=runtime.tasks;runtime.state_enabled=1;
        runtime.executing_task->status=TASK_READY;
    }
    cvar_test_connect(&runtime.cvars,sink,&runtime);
}
static void floating(Value *v,uint32_t bits){
    memset(v,0,sizeof(*v));v->kind=V_NUMBER;memcpy(&v->number,&bits,4);
}
static void ordinary(Value *v,const char *s){
    memset(v,0,sizeof(*v));v->kind=V_STRING;strcpy(v->str,s);
}
static void copied(const char *name,const char *text,uint64_t operation){
    assert(calls==2&&admitted==2&&GscTestCvarPayloadSame(&seen[0],&seen[1]));
    for(int k=0;k<2;k++){
        assert(seen[k].native_flags==UINT32_C(0x1000)&&seen[k].operation_id==operation);
        assert(!strcmp(seen[k].name,name)&&seen[k].length==strlen(text));
        assert(!memcmp(seen[k].value,text,strlen(text)+1));
    }
}
static int issue(const Value *a,int count){
    Value result,before[4],original;
    assert(count>=0&&count<=4);
    if(count)memcpy(before,a,(size_t)count*sizeof(Value));
    memset(&result,0x55,sizeof(result));memcpy(&original,&result,sizeof(result));
    int ok=cvar_call(&runtime,GSC_CVAR_SETVAR,a,count,45,&result);
    if(count)assert(!memcmp(before,a,(size_t)count*sizeof(Value)));
    if(ok)assert(result.kind==V_UNDEFINED&&!runtime.error[0]);
    else assert(runtime.error[0]&&!memcmp(&original,&result,sizeof(result)));
    return ok;
}
static void success(Value *a,int count,const char *text){
    reset(SETCV_NORMAL);assert(issue(a,count));copied(a[0].str,text,43);
    assert(runtime.next_cvar_operation==44);
}
static void denied(Value *a,int count){
    assert(!issue(a,count)&&!calls&&!admitted&&runtime.next_cvar_operation==43);
}
static void spell(void){
    static const struct {uint32_t bits;const char *expect;} cases[]={
        {0x3e4ccccdu,"0.2"},{0x3f800000u,"1"},{0x80000000u,"0"},
        {0x38d1b717u,"0.0001"},{0x3727c5acu,"1e-005"},{0x49742400u,"1e+006"},
        {0x497423f7u,"999999"},{0x497423f8u,"1e+006"},
        {0x3f9e0652u,"1.23457"},{0x7f7fffffu,"3.40282e+038"},{1,"1.4013e-045"}
    };
    Value a[4]={{0}};
    ordinary(&a[0],"test_scale");
    a[2].kind=V_ARRAY;a[2].array=UINT32_MAX;
    for(size_t n=0;n<sizeof(cases)/sizeof(cases[0]);n++){
        floating(&a[1],cases[n].bits);
        success(a,3,cases[n].expect);
    }
    scalar_integer(&a[1],INT32_MAX);
    a[1].number=0;success(a,2,"2147483647");
    scalar_integer(&a[1],INT32_MIN);success(a,2,"-2147483648");
    floating(&a[1],0xc2400000u);a[1].integer=1;success(a,2,"-48");
    memset(a+1,0,sizeof(a[1]));a[1].kind=V_VECTOR;
    a[1].vector[0]=-.125f;a[1].vector[1]=1.375f;a[1].vector[2]=-0.f;
    success(a,3,"(-0.13, 1.38, 0.00)");
}
static void negatives(void){
    static const int rejected[]={V_UNDEFINED,V_ENTITY,V_LEVEL,V_FUNCTION,V_ARRAY,
        V_STRUCT,V_ANIMATION,V_ANIM,V_HUDELEM,V_NODE,V_VEHICLE_NODE,999};
    static const uint32_t invalid[]={0x7f800000u,0xff800000u,0x7fc00000u};
    Value a[4]={{0}};
    ordinary(&a[0],"test_scale");floating(&a[1],0x3e4ccccdu);
    reset(SETCV_NORMAL);denied(a,0);assert(strstr(runtime.error,"missing GetString argument 0"));
    reset(SETCV_NORMAL);denied(a,1);assert(strstr(runtime.error,"missing GetType argument 1"));
    reset(SETCV_NORMAL);prog.r232_source_float_selected=0;denied(a,2);
    reset(SETCV_NORMAL);runtime.scalar_switch_enabled=0;denied(a,2);
    reset(SETCV_NORMAL);runtime.cvars_enabled=0;denied(a,2);
    reset(SETCV_NORMAL);runtime.names_enabled=0;denied(a,2);
    reset(SETCV_NORMAL);runtime.cvars.publish=NULL;denied(a,2);
    for(size_t i=0;i<sizeof(rejected)/sizeof(rejected[0]);i++){
        a[1].kind=rejected[i];reset(SETCV_NORMAL);denied(a,2);
    }
    floating(&a[1],0x3e4ccccdu);a[1].integer=1;reset(SETCV_NORMAL);denied(a,2);
    floating(&a[1],0x4f000000u);a[1].integer=1;reset(SETCV_NORMAL);denied(a,2);
    a[1].integer=2;reset(SETCV_NORMAL);denied(a,2);
    for(int i=0;i<3;i++){
        floating(&a[1],invalid[i]);reset(SETCV_NORMAL);denied(a,2);
        for(int j=0;j<3;j++){
            memset(&a[1],0,sizeof(a[1]));a[1].kind=V_VECTOR;
            memcpy(a[1].vector+j,invalid+i,4);reset(SETCV_NORMAL);denied(a,2);
        }
    }
    memset(&a[1],0,sizeof(a[1]));a[1].kind=V_VECTOR;
    reset(SETCV_NORMAL);runtime.vector_arithmetic_enabled=0;denied(a,2);
    for(int i=0;i<3;i++)a[1].vector[i]=FLT_MAX;
    reset(SETCV_NORMAL);denied(a,2);
    a[1].kind=V_STRING;memset(a[1].str,'x',sizeof(a[1].str));
    reset(SETCV_NORMAL);denied(a,2);
    floating(&a[1],0x3e4ccccdu);
    memset(a[0].str,'x',sizeof(a[0].str));reset(SETCV_NORMAL);denied(a,2);
    scalar_integer(&a[0],42);reset(SETCV_NORMAL);denied(a,2);
    ordinary(&a[0],"test_scale");a[0].kind=V_LOCALIZED_STRING;reset(SETCV_NORMAL);denied(a,2);
    const char *names[]={"","x y","x;y","x\"y","x\\y",COD1_AMBIENT_MODULE_CVAR,"SV_COD1_AMBIENT_MODULE"};
    for(size_t i=0;i<sizeof(names)/sizeof(names[0]);i++){
        ordinary(&a[0],names[i]);reset(SETCV_NORMAL);
        assert(!issue(a,2)&&calls==1&&!admitted&&runtime.next_cvar_operation==44);
    }
}
static void transitions(void){
    Value a[4]={{0}};
    Parser parser={0};uint32_t bits;
    parser.source=".2";parser.length=2;parser.line=45;parser.col=1;
    next(&parser);
    assert(!parser.failed&&parser.tok.type==T_NUMBER&&!parser.tok.integer);
    assert(float_arithmetic_decimal_nearest(parser.tok.word,&bits)&&bits==UINT32_C(0x3e4ccccd));
    ordinary(&a[0],"test_scale");floating(&a[1],bits);
    reset(SETCV_NORMAL);
    assert(invoke_builtin_statement(&runtime,CVAR_TARGET_BASE+GSC_CVAR_SETVAR,a,2,45));
    copied("test_scale","0.2",43);
    reset(SETCV_COPY_WRITE);assert(issue(a,2));copied("test_scale","0.2",43);
    reset(SETCV_RETIRE);assert(issue(a,2)&&calls==1&&admitted==1);
    reset(SETCV_SESSION_CHANGE);assert(!issue(a,2)&&calls==1&&admitted==1);
    reset(SETCV_DENY_REGISTER);assert(!issue(a,2)&&calls==1);
    reset(SETCV_DENY_SET);assert(!issue(a,2)&&calls==2);
    reset(SETCV_NORMAL);runtime.next_cvar_operation=UINT64_MAX;assert(issue(a,2));
    copied("test_scale","0.2",UINT64_MAX);assert(!runtime.next_cvar_operation);
    assert(!issue(a,2)&&calls==2&&!runtime.next_cvar_operation);
    ordinary(a+1,"@\"%s;\\");a[2].kind=V_ENTITY;
    reset(SETCV_NORMAL);prog.r232_source_float_selected=0;
    assert(issue(a,3));copied("test_scale","@\"%s;\\",43);
    ordinary(a+1,"TXT_TOKEN");a[1].kind=V_LOCALIZED_STRING;
    success(a,2,"TXT_TOKEN\x15");scalar_integer(a+2,7);
    success(a,3,"TXT_TOKEN\x15""7");
    floating(a+2,0x3e4ccccdu);reset(SETCV_NORMAL);denied(a,3);
}
int main(void){
    const int rounds[]={FE_TONEAREST,FE_DOWNWARD,FE_UPWARD,FE_TOWARDZERO};
    const char *locales[]={"C","de-DE","German_Germany.1252","fr-FR"};
    int alternate=0;
    for(size_t i=0;i<sizeof(locales)/sizeof(locales[0]);i++){
        if(!setlocale(LC_NUMERIC,locales[i]))continue;
        if(i&&!strcmp(localeconv()->decimal_point,"."))continue;
        for(int j=0;j<4;j++){
            assert(!fesetround(rounds[j])&&fegetround()==rounds[j]);
            spell();
        }
        if(i){alternate=1;break;}
    }
    assert(!fesetround(FE_TONEAREST)&&setlocale(LC_NUMERIC,"C"));
    negatives();transitions();
    printf("Cvar cases=%d rounding_modes=4 alternate_decimal_locale=%d\n",checks,alternate);
    return 0;
}
"""


def driver():
    source = (ROOT / "src/game/gsc_host/g_cod1_cvar_host.inc").read_text(encoding="utf-8")
    a = source.index("static int GscTestCvarProtected(")
    b = source.index("static void GscTestCvarAbandon(", a)
    return CHECK.replace("/* GAME_PREDICATES */", source[a:b])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "cv.c").write_text(driver(), encoding="utf-8")
        (path / "cvsession.c").write_text(SESSION, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", "/fp:strict",
                        *flags, "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon", "cv.c", "cvsession.c",
                        "src/game/cod1_gsc/gsc_native_imports.c", "/link", "/opt:ref",
                        "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "cv.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
