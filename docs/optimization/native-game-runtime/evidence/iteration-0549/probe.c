/* Test-only access to the actual numeric operation and its scope selector. */
#include "gsc_fixture.c"
#include <assert.h>
static int decisions,permit=1;
static int exact_map(uint64_t n){assert(n==73);++decisions;return permit;}
static int invoke_cell(GscRuntime*r,int tag,uint32_t payload,int32_t expected,int allow){
    Value v,stage,prior;int ok;
    memset(&v,0,sizeof(v));memset(&stage,0x55,sizeof(stage));prior=stage;
    if(tag==4){v.kind=V_NUMBER;memcpy(&v.number,&payload,4);}
    else if(tag==5)scalar_integer(&v,(int32_t)payload);
    else v.kind=V_UNDEFINED;
    r->error[0]=0;
    ok=r232_source_float_cast(r,GSC_CAST_INT,&v,19,&stage);
    assert(ok==allow);
    if(!ok){assert(!memcmp(&stage,&prior,sizeof(stage)));return 0;}
    assert(!r->error[0]&&stage.kind==V_NUMBER&&stage.integer==1&&stage.integer_exact&&stage.integer_value==expected);
    return 1;
}
void compare_cells(void){
    static GscProgram program;
    static GscRuntime run;
    static Task task;
    static char modules[1][MAX_MODULE_PATH];
    static Func fn;
    FILE*f=fopen("numeric.bin","rb");int accepted=0,neg=0;
    assert(f);run.program=&program;run.executing_task=&task;
    program.module_count=program.func_count=1;program.modules=modules;program.funcs=&fn;
    task.depth=1;task.status=TASK_READY;task.serial=1;
    strcpy(modules[0],"maps/unrelated");
    task.map_certificate=(GscMapExecutionCertificate){73,exact_map};
    program.r232_source_float_selected=program.float_arithmetic_selected=1;
    program.map_source_float_selected=run.map_source_float_enabled=run.float_arithmetic_enabled=1;
    for(;;){
        uint32_t v[3];size_t n=fread(v,1,sizeof(v),f);
        if(!n&&feof(f))break;
        assert(n==sizeof(v)&&(v[0]==4||v[0]==5));
        run.state_enabled=(accepted&1);
        accepted+=invoke_cell(&run,v[0],v[1],(int32_t)v[2],1);
    }
    fclose(f);
    assert(accepted==2216&&decisions==accepted);
    const uint32_t invalid[]={0x4b800001u,0xcb800001u,0x7f800000u,0xff800000u,0x7fc00000u,0xff800001u};
    for(int j=0;j<6;++j){invoke_cell(&run,4,invalid[j],0,0);++neg;}
    invoke_cell(&run,0,0,0,0);++neg;
#define DENY(x,y) do{x;invoke_cell(&run,4,0x3fc00000,1,0);++neg;y;}while(0)
    DENY(program.map_source_float_selected=0,program.map_source_float_selected=1);
    DENY(run.map_source_float_enabled=0,run.map_source_float_enabled=1);
    DENY(run.float_arithmetic_enabled=0,run.float_arithmetic_enabled=1);
    DENY(program.r232_source_float_selected=0,program.r232_source_float_selected=1);
    DENY(task.map_certificate.receipt=0,task.map_certificate.receipt=73);
    DENY(task.map_certificate.current=NULL,task.map_certificate.current=exact_map);
    DENY(task.status=TASK_DEAD,task.status=TASK_READY);
    DENY(run.executing_task=NULL,run.executing_task=&task);
    DENY(task.depth=0,task.depth=1);
    DENY(run.entity_certificate_busy=1,run.entity_certificate_busy=0);
    run.map_source_float_enabled=program.map_source_float_selected=0;
    invoke_cell(&run,4,0x3fc00000,1,0);++neg;
    task.map_certificate=(GscMapExecutionCertificate){0};
    strcpy(modules[0],"animscripts/combat");
    invoke_cell(&run,4,0xbfe00000,-1,1);
    strcpy(modules[0],"animscripts/mg42/common");
    invoke_cell(&run,4,0x3fe00000,1,1);
    strcpy(modules[0],"animscripts/look");
    invoke_cell(&run,4,0xbfe00000,-1,0);++neg;
    run.map_source_float_enabled=program.map_source_float_selected=1;
    task.map_certificate=(GscMapExecutionCertificate){73,exact_map};
    for(int state=0;state<2;state++){
        run.state_enabled=state;
        for(int p=2;p>=0;p-=2){
            memset(&task,0,sizeof(task));
            task.depth=1;task.status=TASK_READY;task.serial=2+neg;
            task.map_certificate=(GscMapExecutionCertificate){73,exact_map};permit=p;
            invoke_cell(&run,4,0x3fc00000,1,0);++neg;
            if(p)assert(run.error[0]);
            else assert(task.status==TASK_DEAD);
        }
    }
    assert(decisions==accepted+4);
    printf("cells %d %d %d\n",accepted,neg,decisions);
}
