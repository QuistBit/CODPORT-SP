"""Check console argument ordering and the campaign vector display path on x86."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
VM = ROOT / "src/game/cod1_gsc"
FIXTURE = r"""
#include <assert.h>
#include <float.h>
#include <stdio.h>
#include <string.h>
#include "gsc_fixture.h"
#include "gsc_string_cast.inc"
enum { V_NUMBER=1,V_VECTOR,V_STRING,V_LOCALIZED_STRING,V_ENTITY,TASK_DEAD=7 };
typedef struct { int kind,integer; float number;char str[128];float vector[3]; } Value;
struct GscProgram { int carbine_items_selected,r232_source_float_selected; };
typedef struct { int status; } Task;
struct GscRuntime {
 GscProgram *program;
 GscConsoleHost console;
 int now_ms,console_enabled,names_enabled,console_int32_enabled,entity_prepare_busy;
 int objectives_enabled,vector_arithmetic_enabled,state_enabled;
 Task*executing_task;char error[80];
};
static int rfail(GscRuntime*r,int line,const char*reason,...){
 assert(line==95);r->error[0]=1;return 0;
}
static int refresh_state_context(GscRuntime*r,Task*t){return r->executing_task==t;}
static int scalar_get_integer(GscRuntime*r,const Value*v,int line,int32_t*out){
 *out=(int32_t)v->number;return 1;
}
#define MAX_PARAMS 16
/* FUNCTIONS */
static GscRuntime r;
static int admitted,block,entry,sinks,refuse;
static GscConsoleEvent events[8];
static int gate(void*u,int now,int kind,int phase,int*out,char*err,size_t cap){
 assert(u==&r&&now==1000&&r.entity_prepare_busy);
 assert(kind==GSC_CONSOLE_PRINTLN||kind==GSC_CONSOLE_PRINT);
 if(phase==GSC_CONSOLE_GATE_ENTRY){entry++;*out=!block;}
 else{assert(phase==GSC_CONSOLE_GATE_ARGUMENTS);*out=admitted;}
 return 1;
}
static int sink(void*u,int now,const GscConsoleEvent*e,char*err,size_t cap){
 assert(u==&r&&now==1000&&r.entity_prepare_busy&&sinks<8);
 assert(e->length==strlen(e->text));events[sinks++]=*e;
 return refuse!=sinks;
}
static int issue(int kind,const Value*args,int n){
 int ok;
 sinks=entry=0;
 r.error[0]=0;
 ok=console_statement(&r,kind,args,n,95);
 assert(!r.entity_prepare_busy&&ok==!r.error[0]);
 return ok;
}
int main(void){
 GscProgram p={1,1};Value a[4]={0},saved[4];int i;
 r.program=&p;r.console.user=&r;r.console.query_gate=gate;
 r.console.print=sink;r.console.println=sink;
 r.console_enabled=r.names_enabled=r.console_int32_enabled=r.vector_arithmetic_enabled=admitted=1;
 r.now_ms=1000;
 a[0].kind=V_STRING;strcpy(a[0].str,"origin ");
 a[1].kind=V_VECTOR;a[1].vector[0]=-4462;a[1].vector[1]=2727;a[1].vector[2]=152;
 a[2].kind=V_NUMBER;a[2].number=1.5f;
 a[3].kind=V_NUMBER;a[3].integer=1;a[3].number=-34;
 memcpy(saved,a,sizeof(a));
 assert(issue(GSC_CONSOLE_PRINTLN,a,4)&&entry==1&&sinks==5);
 for(i=0;i<4;i++)assert(events[i].argument_index==i&&events[i].phase==GSC_CONSOLE_ARGUMENT);
 assert(!strcmp(events[0].text,"origin ")&&!strcmp(events[1].text,"(-4462.00, 2727.00, 152.00)"));
 assert(!strcmp(events[2].text,"1.5")&&!strcmp(events[3].text,"-34"));
 assert(events[4].phase==GSC_CONSOLE_NEWLINE&&!strcmp(events[4].text,"\n")&&events[4].argument_index==-1);
 assert(!memcmp(saved,a,sizeof(a)));
 a[1].vector[0]=-.125f;a[1].vector[1]=1.375f;a[1].vector[2]=-0.f;
 assert(issue(GSC_CONSOLE_PRINT,a+1,1)&&!entry&&sinks==1&&!strcmp(events[0].text,"(-0.13, 1.38, 0.00)"));
 block=1;assert(issue(GSC_CONSOLE_PRINTLN,a,2)&&entry&&!sinks);block=0;
 admitted=0;assert(issue(GSC_CONSOLE_PRINTLN,a,2)&&sinks==1&&events[0].phase==GSC_CONSOLE_NEWLINE);
 assert(issue(GSC_CONSOLE_PRINT,a,2)&&!sinks);admitted=1;
 p.r232_source_float_selected=0;assert(!issue(GSC_CONSOLE_PRINTLN,a,2)&&sinks==1);
 p.r232_source_float_selected=1;r.vector_arithmetic_enabled=0;
 assert(!issue(GSC_CONSOLE_PRINTLN,a,2)&&sinks==1);r.vector_arithmetic_enabled=1;
 refuse=2;assert(!issue(GSC_CONSOLE_PRINTLN,a,4)&&sinks==2);refuse=0;
 for(i=0;i<3;i++){
  unsigned bits=0x7f800000u;memcpy(&a[1].vector[i],&bits,4);
  assert(!issue(GSC_CONSOLE_PRINTLN,a,4)&&sinks==1);a[1]=saved[1];
 }
 for(i=0;i<3;i++)a[1].vector[i]=FLT_MAX;
 assert(!issue(GSC_CONSOLE_PRINTLN,a,2)&&sinks==1);
 a[1].kind=V_ENTITY;assert(!issue(GSC_CONSOLE_PRINTLN,a,2)&&sinks==1);
 /* A campaign without the training weapon set prints health fractions
  * and raw localized save descriptions using the same display types. */
 p.carbine_items_selected=0;
 a[0].kind=V_STRING;strcpy(a[0].str,"fraction ");
 a[1].kind=V_NUMBER;a[1].integer=0;a[1].number=.625f;
 a[2].kind=V_LOCALIZED_STRING;strcpy(a[2].str,"SAVE_DESCRIPTION");
 assert(!issue(GSC_CONSOLE_PRINTLN,a,3)&&sinks==2);
 r.objectives_enabled=1;
 assert(issue(GSC_CONSOLE_PRINTLN,a,3)&&entry==1&&sinks==4&&
        !strcmp(events[1].text,"0.625")&&!strcmp(events[2].text,"SAVE_DESCRIPTION")&&
        events[3].phase==GSC_CONSOLE_NEWLINE);
 p.r232_source_float_selected=0;
 assert(!issue(GSC_CONSOLE_PRINTLN,a,3)&&sinks==1);
 assert(!issue(GSC_CONSOLE_PRINT,a+2,1)&&!sinks);
 p.carbine_items_selected=1;
 assert(issue(GSC_CONSOLE_PRINT,a,3)&&sinks==3);
 p.carbine_items_selected=0;p.r232_source_float_selected=1;
 { unsigned bits=0x7f800000u;memcpy(&a[1].number,&bits,4); }
 assert(!issue(GSC_CONSOLE_PRINTLN,a,3)&&sinks==1);
 puts("PASS console vector, float, localized display, ordering, gates, rounding, rejections and newline");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    dispatch = (GAME / "cod1_gsc/gsc_fixture.c").read_text(encoding="utf-8")
    console = (VM / "gsc_vm_console.inc").read_text(encoding="utf-8")
    parts = []
    for src, start in ((dispatch, "static unsigned console_static_issues("),
                       (console, "static GscConsoleCallback console_callback("),
                       (console, "static int console_context("),
                       (console, "static int console_statement(")):
        i = src.index(start)
        parts.append(src[i:src.index("\n}", i)+2])
    flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        out = Path(work)
        (out / "display.c").write_text(FIXTURE.replace("/* FUNCTIONS */", "\n".join(parts)), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(VM), "/I" + str(GAME),
                        "/I" + str(VM.parent), "/I" + str(ROOT / "src/qcommon"),
                        "display.c", "/link", "/incremental:no"], check=True, cwd=out)
        subprocess.run([out / "display.exe"], check=True, cwd=out)


if __name__ == "__main__":
    main()
