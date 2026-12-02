/* Exercise the parser, linked key space, actual frame allocations and closed
 * registration of wait outputs. No level assets or host-specific operations. */
#include <stdlib.h>
static int refuse_alloc;
static void *test_calloc(size_t n,size_t size) {
    if(refuse_alloc){refuse_alloc=0;return NULL;}
    return calloc(n,size);
}
#define GSC_RUNTIME_CALLOC test_calloc
#include "../../src/game/cod1_gsc/gsc_fixture.c"

void G_Printf(const char *format, ...){(void)format;}
#define CHECK(expr) do { if(!(expr)){fprintf(stderr,"line %d: %s\n%s\n",__LINE__,#expr,why);exit(1);} } while(0)
static char why[512];
static GscRuntime rt;

static void run(int canonical,int compact) {
    char source[4096];
    GscProgram *p=gsc_program_create_with_names();
    Task *t=&rt.tasks[0];
    Frame *f=t->frames;
    StackValue reverse[3]={{0}},invalid={0};
    Value string_value={0},v={0};
    int i,fn,slot,n=0,wait_pc=-1,key,seen=0;
    uint64_t generation;
    size_t empty_bytes=0,active_bytes=0;
    CHECK(p);
    if(canonical)CHECK(gsc_program_select_local_identifier_case(p));
    n+=snprintf(source+n,sizeof(source)-n,"main(){} work(Alpha,b){before=unknown; if(0){");
    for(i=0;i<40;i++)n+=snprintf(source+n,sizeof(source)-n,"key%d=%d;",i,i);
    n+=snprintf(source+n,sizeof(source)-n,"}level waittill(\"pulse\",Output,Output,other);}");
    CHECK(n>0&&(size_t)n<sizeof(source));
    CHECK(gsc_module_compile(p,"probe",source,why,sizeof(why)));
    CHECK(gsc_program_link_with_names(p,"probe",why,sizeof(why)));
    memset(&rt,0,sizeof(rt));rt.program=p;
    if(compact)CHECK(stack_compile(p,&rt.stack_program,&rt.stack_strings,why,sizeof(why)));
    CHECK(p->func_count==2&&!strcmp(p->funcs[0].name,"main"));
    fn=1;
    if(compact){
        const StackLocalLayout *layout=&rt.stack_program.locals[fn];
        CHECK(layout->count==45&&layout->names[0]==p->funcs[fn].params[0]);
        CHECK(!strcmp(layout->names[0],canonical?"alpha":"Alpha"));
        CHECK(stack_local_key(layout,"unknown")==-1);
        CHECK(stack_local_key(layout,canonical?"output":"Output")>=0);
        CHECK(stack_local_key(layout,canonical?"Output":"output")==-1);
        for(i=rt.stack_program.entry[fn];i<rt.stack_program.entry[fn+1];i++)
            if(SB_OP(rt.stack_program.words[i])==SB_LOCAL && SB_ARG(rt.stack_program.words[i])==SB_LOCAL_MISSING)seen++;
        CHECK(seen==1);
    }
    /* A failed push neither occupies the physical frame nor advances its identity. */
    refuse_alloc=1;
    CHECK(!push_frame(&rt,t,0,NULL,0,NULL,1)&&!t->depth&&!f->allocation);
    CHECK(!f->compact&&!f->classic);rt.error[0]=0;
    CHECK(push_frame(&rt,t,0,NULL,0,NULL,1)&&t->depth==1);
    if(compact){empty_bytes=stack_local_frame_bytes(f);CHECK(empty_bytes==sizeof(StackLocalFrame));}
    generation=f->allocation;
    frame_release(f);--t->depth;
    string_value.kind=V_STRING;strcpy(string_value.str,"host argument");
    CHECK(stack_value_pack(&rt.stack_strings,&string_value,reverse+1));
    v.kind=V_NUMBER;v.number=17;
    CHECK(stack_value_pack(&rt.stack_strings,&v,reverse));
    CHECK(push_frame_cells(&rt,t,fn,reverse,2,NULL,2));
    CHECK(f->allocation>generation&&f->local_count==2);
    CHECK(frame_local_read(&rt,f,0,&v)&&v.kind==V_STRING&&!strcmp(v.str,"host argument"));
    CHECK(frame_local_read(&rt,f,1,&v)&&v.kind==V_NUMBER&&v.number==17);
    if(compact){
        active_bytes=stack_local_frame_bytes(f);
        CHECK(active_bytes==sizeof(StackLocalFrame)+MAX_LOCALS*sizeof(StackValue)+45);
        CHECK(f->compact->slots==(unsigned char*)(f->compact->values+MAX_LOCALS));
        CHECK(stack_local_slot(f,SB_LOCAL_MISSING)<0);
        CHECK(stack_local_slot(f,stack_local_key(f->compact->layout,"key39"))<0);
        CHECK(rt.stack_strings.atoms[reverse[1].u.string-1].refs==2);
        invalid.kind=V_STRING;invalid.u.string=UINT32_MAX;
        key=stack_local_key(f->compact->layout,"before");
        CHECK(!stack_assign_cell(&rt,f,key,&invalid,0)&&f->local_count==2&&stack_local_slot(f,key)<0);
        CHECK(strstr(rt.error,"invalid compact local value"));rt.error[0]=0;
    }
    for(i=p->funcs[fn].start;i<p->funcs[fn].end;i++)
        if(p->code[i].kind==I_WAITER)wait_pc=i;
    CHECK(wait_pc>=0);
    CHECK(payload_register(&rt,t,f,NULL,"test",p->code[wait_pc].args,p->code[wait_pc].argc,0,0));
    CHECK(t->event_count==3&&t->event_slots[0]==2&&t->event_slots[1]==2&&t->event_slots[2]==3);
    CHECK(f->local_count==4&&frame_local_read(&rt,f,2,&v)&&v.kind==V_UNDEFINED);
    /* Fill physical cells in reverse lexical order, exercising keys above 31. */
    for(i=39;i>=12;i--){
        char name[24];
        snprintf(name,sizeof(name),"key%d",i);
        CHECK((slot=frame_local_reserve(&rt,f,name,0))==43-i);
        if(compact){key=stack_local_key(f->compact->layout,name);CHECK(stack_local_slot(f,key)==slot);}
    }
    CHECK(f->local_count==MAX_LOCALS && frame_local_reserve(&rt,f,"key0",0)<0);
    CHECK(strstr(rt.error,"local limit"));rt.error[0]=0;
    if(compact){
        memset(&invalid,0,sizeof(invalid));invalid.kind=V_FUNCTION;key=stack_local_key(f->compact->layout,"before");
        CHECK(!stack_assign_cell(&rt,f,key,&invalid,0)&&stack_local_slot(f,key)<0);
        CHECK(strstr(rt.error,"function reference"));rt.error[0]=0;
    }
    task_retire_frames(t);CHECK(!t->depth&&t->retired_depth==1&&!f->allocation);
    task_results_clear(t);CHECK(!t->retired_depth&&!f->classic&&!f->compact);
    CHECK(rt.stack_strings.atoms[reverse[1].u.string-1].refs==1);
    CHECK(!push_frame_cells(&rt,t,fn,reverse,3,NULL,5));
    CHECK(strstr(rt.error,"too many parameters")&&!t->depth&&!f->compact&&!f->classic);
    rt.error[0]=0;
    CHECK(push_frame_cells(&rt,t,fn,NULL,0,NULL,6)&&!f->local_count);
    CHECK(frame_local_find55(f,canonical?"alpha":"Alpha",1)<0);
    task_results_clear(t);
    stack_value_clear(&rt.stack_strings,reverse+1);
    stack_code_free(&rt.stack_program);stack_strings_destroy(&rt.stack_strings);
    gsc_program_free(p);
    printf("frame canonical=%d compact=%d empty=%zu forty-five-keys=%zu classic=%zu\n",
           canonical,compact,empty_bytes,active_bytes,sizeof(ClassicFrameStorage));
}
int main(void){
    run(0,0);run(0,1);run(1,0);run(1,1);
    return 0;
}

