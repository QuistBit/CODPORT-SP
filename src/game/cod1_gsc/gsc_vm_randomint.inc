/* R133 retains its literal-only selection. Dynamic, numeric and interval
 * arguments require their additional Program selectors. The typed GAME
 * owner commits the shared draw before result publication. A later fault
 * in a callback, an assignment or the scheduler cannot rewind it. */
static int randomint_runtime_preflight(const GscProgram *g,const GscPreflightRange *range,
    const GscRandomIntHost *host,char *error,size_t size) {
    int n;
    for(n=range->code_start;n<range->code_end;n++) {
        const Instr *i=&g->code[n];
        int kind;
        if(i->kind!=I_CALL)continue;
        if(i->target==-1-RANDOMINT_RANGE_STATEMENT_TARGET)kind=GSC_RANDOMINT_RANGE;
        else if(i->target==-1-RANDOMINT_TARGET_BASE-GSC_RANDOMINT_DRAW)kind=GSC_RANDOMINT_DRAW;
        else continue;
        if(!g->randomint_mode || i->module[0] ||
           randomint_descriptor(g,i->name,i->args,i->argc)!=kind ||
           find_func(g,i->owner_module,i->name)>=0 || !host || !host->draw) {
            if(error&&size)snprintf(error,size,"line %d: randomint requires its selected literal-int32 draw host",i->line);
            return 0;
        }
    }
    for(n=range->expr_start;n<range->expr_end;n++) {
        const Expr *e=&g->expr[n];
        if(e->call_binding!=GSC_EXPR_TARGET_RANDOMINT_NATIVE)continue;
        if(!g->randomint_mode || e->kind!=E_NATIVE_CALL || e->module[0] ||
           (e->target!=GSC_RANDOMINT_DRAW&&e->target!=GSC_RANDOMINT_RANGE) ||
           randomint_descriptor(g,e->name,e->args,e->argc)!=e->target ||
           find_func(g,e->owner_module,e->name)>=0 ||
           !host || !host->draw) {
            if(error&&size)snprintf(error,size,"line %d: randomint expression requires its selected literal-int32 draw host",e->line);
            return 0;
        }
    }
    return 1;
}
static int randomint_context(const GscRuntime *r,int now) {
    return r && r->randomint_enabled && r->names_enabled &&
        r->scalar_switch_enabled && r->program &&
        r->program->computed_randomint_mode==r->computed_randomint_enabled &&
        r->program->dynamic_randomint_mode==r->dynamic_randomint_enabled &&
        r->program->numeric_randomint_mode==r->numeric_randomint_enabled &&
        r->program->dynamic_randomfloat_mode==r->dynamic_randomfloat_enabled &&
        !r->error[0] && r->now_ms==now && now>=0;
}
/* Preserve signed x86 results without relying on signed C overflow. */
static int32_t randomint_signed(uint32_t x){
    return x<=INT32_MAX?(int32_t)x:-1-(int32_t)(UINT32_MAX-x);
}
/* 34A20 / 34AE0. Subtraction, product and final sum each keep the low
 * word. The 15-bit arithmetic shift happens before adding the lower bound. */
static int32_t randomint_project(int32_t low,int32_t bound,uint32_t draw){
    uint32_t product=draw*(uint32_t)bound;
    uint32_t shifted=product>>15;
    if(product&UINT32_C(0x80000000))shifted|=UINT32_C(0xfffe0000);
    return randomint_signed(shifted+(uint32_t)low);
}
static int randomint_argument(GscRuntime*r,const Value*arg,int line,int32_t*out){
    Value converted;
    /* Existing GetInt handles finite numbers with int32 truncation. */
    if(r->numeric_randomint_enabled)
        return scalar_cast(r,GSC_CAST_INT,arg,line,&converted)&&scalar_get_integer(r,&converted,line,out);
    if(arg->kind!=V_NUMBER||arg->integer!=1)
        return rfail(r,line,"randomint argument 0 is outside selected int32 domain");
    return scalar_get_integer(r,arg,line,out);
}
static int randomint_call(GscRuntime *r,int kind,const Value *args,int argc,
    int line,Value *out) {
    GscRandomIntRequest request,reply;Value result;char error[256];
    int32_t bound,first;int accepted,now;
    if(!r||!r->randomint_enabled||!r->names_enabled||!r->scalar_switch_enabled||r->error[0]||!out||
       !(kind==GSC_RANDOMINT_DRAW||(kind==GSC_RANDOMINT_RANGE&&r->program->integer_range_selected&&
         r->numeric_randomint_enabled))||argc<0||argc>(r->dynamic_randomint_enabled?MAX_PARAMS:1)||
       (!args&&argc))return rfail(r,line,"invalid random integer invocation");
    if(!argc)return rfail(r,line,"randomint missing GetInt argument 0");
    if(!randomint_argument(r,args,line,&first))return 0;
    memset(&request,0,sizeof(request));
    if(kind==GSC_RANDOMINT_RANGE){
        if(argc<2)return rfail(r,line,"randomIntRange missing GetInt argument 1");
        request.low=first;
        if(!randomint_argument(r,args+1,line,&request.high))return 0;
        if(request.high<=request.low)return rfail(r,line,"randomIntRange requires increasing bounds");
        bound=randomint_signed((uint32_t)request.high-(uint32_t)first);
    }else{
        bound=first;
        if(bound<=0)return rfail(r,line,"randomint bound must be positive");
    }
    if(!r->randomint.draw)return rfail(r,line,"randomint draw host unavailable");
    if(!r->next_randomint_operation)return rfail(r,line,"randomint operation token exhausted");
    now=r->now_ms;
    if(!randomint_context(r,now))return rfail(r,line,"randomint runtime capability changed before draw");
    request.bound=bound;request.draw15=UINT32_MAX;
    request.operation_id=r->next_randomint_operation;
    r->next_randomint_operation=request.operation_id==UINT64_MAX?0:request.operation_id+1;
    reply=request;error[0]=0;
    accepted=r->randomint.draw(r->randomint.user,now,&reply,error,sizeof(error));
    error[sizeof(error)-1]=0;
    if(r->error[0])return 0;
    if(!randomint_context(r,now))return rfail(r,line,"randomint callback changed runtime clock or selected capability");
    if(accepted!=1)return rfail(r,line,"randomint draw host refused: %s",error[0]?error:"unspecified host failure");
    if(!randomint_reply_valid(&request,&reply))return rfail(r,line,"randomint draw host changed intent or returned invalid draw");
    scalar_integer(&result,randomint_project(request.low,bound,reply.draw15));
    *out=result;return 1;
}
