/* Focused ownership checks against the complete production VM. This is not
 * a replacement scheduler, native heap simulation or game acceptance. */
#include "gsc_fixture.c"
void G_Printf(const char *format,...) {va_list a;va_start(a,format);vfprintf(stderr,format,a);va_end(a);}
#define CHECK(x) do{if(!(x)){fprintf(stderr,"line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
static int groups,fences;
static void string_after_release(int kind,int length){
    GscRuntime *r=calloc(1,sizeof(*r));StackTask s={0};Value input={0},argv,fresh={0},result;
    uint32_t first;int n;
    CHECK(r);s.strings=&r->stack_strings;input.kind=kind;
    for(n=0;n<length;n++)input.str[n]=(char)('a'+n%23);
    CHECK(stack_push(r,&s,&input,1));first=s.values[0].u.string;
    CHECK(r->stack_strings.live==1 && r->stack_strings.atoms[first-1].refs==1);
    argv=stack_host_value(&s,0);
    CHECK(!memcmp(&argv,&input,sizeof(input)));
    stack_truncate(&s,0);CHECK(!r->stack_strings.live);
    fresh.kind=V_STRING;strcpy(fresh.str,"replacement atom");
    CHECK(stack_push(r,&s,&fresh,1) && s.values[0].u.string==first);
    CHECK(!memcmp(&argv,&input,sizeof(input)));
    /* A returned inline string is independent of the retired/reused atom. */
    CHECK(stack_push(r,&s,&argv,1));result=stack_host_value(&s,1);
    CHECK(!memcmp(&result,&input,sizeof(input)));
    stack_truncate(&s,0);CHECK(!r->stack_strings.live);
    free(s.values);stack_strings_destroy(&r->stack_strings);free(r);groups++;
}
static void array_borrow_and_collection(void){
    GscRuntime *r=calloc(1,sizeof(*r));GscProgram *g=calloc(1,sizeof(*g));Task *t;Frame *f;
    const char *names[]={"saved"};StackLocalLayout layout={names,1,1};
    Value value={0},borrowed,readback;int refs[GSC_ARRAY_CONTAINER_CAPACITY],budget=100;
    int n,high=GSC_ARRAY_CONTAINER_CAPACITY/2+1;
    CHECK(r&&g);r->program=g;r->arrays_enabled=r->r238_array_value_cow_enabled=1;
    for(n=0;n<high;n++)CHECK(array_new(r,1,&value));
    CHECK(value.array==(uint32_t)high);r->task_count=1;t=task_at(r,0);t->status=TASK_READY;t->depth=1;
    f=t->frames;f->compact=calloc(1,stack_local_storage_bytes(&layout));CHECK(f->compact);
    stack_local_init_storage(f->compact,&layout,&r->stack_strings);
    CHECK(frame_local_reserve(r,f,"saved",1)==0 && frame_local_store(r,f,0,&value,1));
    t->stack=calloc(1,sizeof(*t->stack));CHECK(t->stack);t->stack->strings=&r->stack_strings;
    CHECK(stack_push(r,t->stack,&value,1));borrowed=stack_host_value(t->stack,0);
    CHECK(r238_cow_references(r,NULL,refs,1) && refs[high-1]==2);
    r->advancing=1;r->executing_task=r->array_dispatch_root=t;r->execution_budget=&budget;
    {int *busy[]={&r->entity_entry_depth,&r->entity_sequence_busy,&r->entity_prepare_busy,
      &r->entity_certificate_busy,&r->entity_field_busy,&r->entity_method_busy,
      &r->hud_elements_busy,&r->entity_inheritance_busy,&r->r243_thread_start_depth};
     for(n=0;n<9;n++){*busy[n]=1;CHECK(array_collect_at_boundary(r,t) && r->array_count==high);*busy[n]=0;fences++;}}
    t->host_entry_pins=1;CHECK(array_collect_at_boundary(r,t)&&r->array_count==high);t->host_entry_pins=0;fences++;
    t->initial_thread_result=&readback;CHECK(array_collect_at_boundary(r,t)&&r->array_count==high);t->initial_thread_result=NULL;fences++;
    r->execution_budget=NULL;CHECK(array_collect_at_boundary(r,t)&&r->array_count==high);r->execution_budget=&budget;fences++;
    CHECK(!r->error[0] && t->stack->values[0].u.reference.id==(uint32_t)high);
    r->advancing=0;r->executing_task=r->array_dispatch_root=NULL;r->execution_budget=NULL;
    CHECK(array_collect_safe_point(r) && r->array_count==1);
    CHECK(frame_local_read(r,f,0,&readback) && readback.array==1);
    CHECK(t->stack->values[0].u.reference.id==1);
    CHECK(!array_value_valid(r,borrowed.array));
    /* A C-stack Value is a borrow; it cannot cross a genuine remapping point. */
    CHECK(r238_cow_references(r,NULL,refs,1) && refs[0]==2);
    stack_truncate(t->stack,0);
    CHECK(r238_cow_references(r,NULL,refs,1) && refs[0]==1);
    task_results_clear(t);stack_strings_destroy(&r->stack_strings);free(g);free(r);groups++;
}
int main(void){
    const int lengths[]={0,7,127};int kind,n;
    CHECK(sizeof(void*)==4 && sizeof(Value)==280 && sizeof(StackValue)==32);
    for(kind=0;kind<2;kind++)for(n=0;n<3;n++)string_after_release(kind?V_LOCALIZED_STRING:V_STRING,lengths[n]);
    array_borrow_and_collection();
    CHECK(groups==7 && fences==12);
    printf("PASS lifetime_groups=7 string_release_recycle_cases=6 collector_fences=12 COW_refs=2_to_1 real_handle_remap=PASS borrowed_Value_cannot_cross_GC=PASS production_owners_only=1\n");
    return 0;
}
