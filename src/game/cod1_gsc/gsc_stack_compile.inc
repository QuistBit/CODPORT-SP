/* Compile once after binding. The runtime sees a sequence of operations and
 * resolved branches; it never walks expression children or loop records. */
typedef struct {
    const GscProgram *ir;
    StackStrings *pool;
    StackProgram code;
    int *labels, *branches;
    int line, fn;
    char *error;
    size_t error_size;
} StackCompiler;

typedef struct StackControl {
    struct StackControl *outer;
    int owner, breaks, continues;
} StackControl;

static void stack_code_free(StackProgram *p) {
    int i;
    for(i=0;i<p->function_count;i++)free(p->locals[i].names);
    free(p->locals);
    free(p->words);
    free(p->entry);
    memset(p,0,sizeof(*p));
}

static int sb_error(StackCompiler *c,const char *reason) {
    if(c->error && c->error_size) {
        if(c->ir && c->fn>=0 && c->fn<c->ir->func_count) {
            const Func *f=&c->ir->funcs[c->fn];
            snprintf(c->error,c->error_size,"%s::%s line %d: %s",
                     c->ir->modules[f->module],f->name,c->line,reason);
        } else snprintf(c->error,c->error_size,"stack compiler: %s",reason);
    }
    return 0;
}

/* The 24-bit operand also sets the maximum addressable program extent. */
#define SB_MAX_WORDS 0xffffff
static int sb_word(StackCompiler *c,uint32_t word) {
    StackProgram *p=&c->code;
    if(p->count==p->capacity) {
        int capacity;
        uint32_t *fresh;
        if(p->count==SB_MAX_WORDS)return sb_error(c,"program exceeds word address range");
        capacity=p->capacity?p->capacity*2:256;
        if(capacity>SB_MAX_WORDS)capacity=SB_MAX_WORDS;
        fresh=realloc(p->words,(size_t)capacity*sizeof(*fresh));
        if(!fresh)return sb_error(c,"bytecode allocation failed");
        p->words=fresh;
        p->capacity=capacity;
    }
    p->words[p->count++]=word;
    return 1;
}

static int sb_emit(StackCompiler *c,int opcode,int operand) {
    if(operand<0 || operand>SB_MAX_WORDS)return sb_error(c,"operand exceeds word range");
    return sb_word(c,((uint32_t)operand<<8)|(uint32_t)opcode);
}

static void sb_patch(StackCompiler *c,int at,int target) {
    c->code.words[at]=(uint32_t)SB_OP(c->code.words[at])|((uint32_t)target<<8);
}

/* Pending sibling jumps form a list inside their unused destination fields.
 * Only the compiler visits the list. Zero terminates it; offsets use +1. */
static int sb_link_jump(StackCompiler *c,int *head) {
    int at=c->code.count;
    if(!sb_emit(c,SB_JUMP,*head))return 0;
    *head=at+1;
    return 1;
}
static void sb_patch_list(StackCompiler *c,int head,int target) {
    while(head) {
        int at=head-1;
        head=SB_ARG(c->code.words[at]);
        sb_patch(c,at,target);
    }
}

static int sb_expr(StackCompiler *c,int id,int depth);

static int sb_special_name(const char *name) {
    return literal_name(name)||!strcmp(name,"self")||!strcmp(name,"level")||
           !strcmp(name,"anim")||!strcmp(name,"game");
}
static int sb_add_local(StackCompiler *c,const char *name) {
    StackLocalLayout *l=&c->code.locals[c->fn];
    if(stack_local_key(l,name)>=0)return 1;
    if(l->count==l->capacity) {
        int cap=l->capacity?l->capacity*2:4;
        const char **fresh;
        if(cap>SB_LOCAL_MISSING)return sb_error(c,"too many local keys");
        fresh=realloc(l->names,(size_t)cap*sizeof(*fresh));
        if(!fresh)return sb_error(c,"local key allocation failed");
        l->names=fresh;l->capacity=cap;
    }
    l->names[l->count++]=name;
    return 1;
}
static int sb_add_target(StackCompiler *c,int id) {
    const GscProgram *g=c->ir;
    while(id>=0 && id<g->expr_count && g->expr[id].kind==E_INDEX)id=g->expr[id].a;
    return id<0 || id>=g->expr_count || g->expr[id].kind!=E_VAR || sb_add_local(c,g->expr[id].name);
}
static int sb_bind_locals(StackCompiler *c,const Func *f) {
    int pc,k;
    /* A repeated name reuses its key. For it and all following formals
     * the positional shortcut no longer applies. Bind those by name. */
    for(k=0;k<f->argc;k++){
        if(!sb_add_local(c,f->params[k]))return 0;
        if(c->code.locals[c->fn].count!=k+1||
           sb_special_name(f->params[k])||strlen(f->params[k])>=sizeof(((Local*)0)->name))
            c->code.locals[c->fn].special_formals|=1u<<k;
    }
    for(pc=f->start;pc<f->end;pc++) {
        const Instr *i=&c->ir->code[pc];
        int skip=developer_skip_region(c->ir,pc);
        if(skip>pc){pc=skip-1;continue;}
        if(i->kind==I_SET && !sb_add_local(c,i->name))return 0;
        if((i->kind==I_GAME_SET||i->kind==I_MUTATE) && !sb_add_target(c,i->dest))return 0;
        if(i->kind==I_FOR && i->dest>=0 && i->dest<c->ir->loop_count) {
            const ForNode *loop=&c->ir->loops[i->dest];
            if(!sb_add_target(c,loop->init_target)||!sb_add_target(c,loop->step_target))return 0;
        }
        if(i->kind==I_WAITER || (i->kind==I_METHOD &&
           i->receiver_binding_kind==GSC_RECEIVER_TARGET_ENTITY_EVENT && i->receiver_event_target==ENTITY_EVENT_WAITTILL))
            for(k=1;k<i->argc;k++)if(!sb_add_target(c,i->args[k]))return 0;
    }
    return 1;
}

static int sb_arguments(StackCompiler *c,const int *args,int argc,int depth) {
    if(argc<0 || argc>MAX_PARAMS)return sb_error(c,"invalid argument count");
    while(argc)if(!sb_expr(c,args[--argc],depth))return 0;
    return 1;
}

static int sb_expr(StackCompiler *c,int id,int depth) {
    const Expr *e;
    int branch=-1;
    if(id<0 || id>=c->ir->expr_count)return sb_error(c,"invalid expression index");
    if(depth>128)return sb_error(c,"expression nesting limit");
    e=&c->ir->expr[id];
    switch(e->kind) {
      case E_VAR:
        if(!sb_special_name(e->name)){
            int key=stack_local_key(&c->code.locals[c->fn],e->name);
            return sb_emit(c,SB_LOCAL,key<0?SB_LOCAL_MISSING:key);
        }
        return sb_emit(c,SB_ATOM,id);
      case E_STRING: case E_LOCALIZED_STRING: {
        const char *end=(const char *)memchr(e->name,0,sizeof(e->name));
        uint32_t id;
        if(!end)return sb_error(c,"unterminated string literal");
        id=stack_string_intern(c->pool,e->name,(size_t)(end-e->name),0);
        if(!id)return sb_error(c,"string literal allocation failed");
        if(id>SB_MAX_WORDS)return sb_error(c,"string literal exceeds word range");
        return sb_emit(c,e->kind==E_STRING?SB_STRING:SB_ISTRING,(int)id);
      }
      case E_NUMBER: case E_RAW_STRING: case E_RAW_LOCALIZED_STRING:
      case E_EMPTY_ARRAY: case E_FUNC_REF:
      case E_ANIM_REF: case E_ANIMTREE_VALUE:
        return sb_emit(c,SB_ATOM,id);
      case E_UNARY: case E_CAST: case E_FIELD: case E_ISDEFINED:
        if(!sb_expr(c,e->a,depth+1))return 0;
        return sb_emit(c,e->kind==E_FIELD?SB_FIELD:e->kind==E_ISDEFINED?SB_CALL_EXPR:SB_UNARY,id);
      case E_INDEX:
        /* ENGINE 4567C5 emits the index first, then the base at 4567CF. */
        return sb_expr(c,e->b,depth+1) && sb_expr(c,e->a,depth+1) && sb_emit(c,SB_INDEX,id);
      case E_BINARY:
        if(!sb_expr(c,e->a,depth+1))return 0;
        if(e->kind==E_BINARY && (e->op==T_AND || e->op==T_OR)) {
            branch=c->code.count;
            if(!sb_emit(c,e->op==T_AND?SB_AND:SB_OR,0))return 0;
        }
        if(!sb_expr(c,e->b,depth+1) || !sb_emit(c,SB_BINARY,id))return 0;
        if(branch>=0)sb_patch(c,branch,c->code.count);
        return 1;
      case E_VECTOR:
        /* Original 0x457AEC emits the reversed operand list; op 0x56 reads
         * x from the top, then y and z underneath it. */
        return sb_arguments(c,e->args,3,depth+1) && sb_emit(c,SB_VECTOR,id);
      case E_NATIVE_CALL: case E_SCOPED_CALL: case E_METHOD_CALL:
      case E_DYNAMIC_CALL: case E_THREAD_CALL:
        if(!sb_arguments(c,e->args,e->argc,depth+1))return 0;
        if(e->kind==E_METHOD_CALL && !sb_expr(c,e->a,depth+1))return 0;
        if(e->kind==E_DYNAMIC_CALL || e->kind==E_THREAD_CALL) {
            if(e->b>=0 && !sb_expr(c,e->b,depth+1))return 0;
            if(e->a>=0 && !sb_expr(c,e->a,depth+1))return 0;
        }
        return sb_emit(c,SB_CALL_EXPR,id);
      default:return sb_error(c,"unknown expression kind");
    }
}

/* Keep every constituent of a writable array path on the operand stack.
 * Calls inside a key or RHS can suspend; no pending AST node is needed. */
static int sb_assign(StackCompiler *c,int lhs,int rhs,int op) {
    const GscProgram *g=c->ir;
    int root=lhs,keys[48],count=0,n,field;
    if(lhs<0 || lhs>=g->expr_count)return sb_error(c,"invalid assignment target");
    while(g->expr[root].kind==E_INDEX) {
        if(count==(int)(sizeof(keys)/sizeof(keys[0])))return sb_error(c,"array path exceeds host capacity");
        keys[count++]=g->expr[root].b;
        root=g->expr[root].a;
        if(root<0 || root>=g->expr_count)return sb_error(c,"invalid indexed target");
    }
    field=g->expr[root].kind==E_FIELD;
    if(!field && g->expr[root].kind!=E_VAR)return sb_error(c,"invalid assignment root");
    if(!op && (field || count)) {
        /* Plain assignment emits RHS at ENGINE 4584E5, then the lvalue.
         * Index emission at 456806 precedes recursion into its base. For
         * array[first()][last()] this evaluates last(), then first(). */
        if(!sb_expr(c,rhs,0))return 0;
        for(n=0;n<count;n++)if(!sb_expr(c,keys[n],0))return 0;
        if(field && !sb_expr(c,g->expr[root].a,0))return 0;
        return sb_emit(c,SB_PUT,root) &&
               sb_word(c,(uint32_t)count|(array_assignment_clear(g,rhs,0)?256u:0u));
    }
    if(field && !sb_expr(c,g->expr[root].a,0))return 0;
    if(count || op) {
        if(field) {
            if(!sb_emit(c,SB_DUP,0) || !sb_emit(c,SB_FIELD,root))return 0;
        } else if(!sb_expr(c,root,0))return 0;
    }
    for(n=count-1;n>=0;n--)
        if(!sb_expr(c,keys[n],0) || !sb_emit(c,SB_PATH_KEY,0))return 0;
    if(count && op && !sb_emit(c,SB_DUP,0))return 0;
    if(rhs>=0) {
        if(!sb_expr(c,rhs,0))return 0;
    } else if(!sb_emit(c,SB_ONE,0))return 0;
    if(op && (!sb_emit(c,SB_MUTATE,lhs) || !sb_word(c,(uint32_t)op)))return 0;
    if(!count && !field && !sb_special_name(g->expr[root].name) && strlen(g->expr[root].name)<sizeof(((Local*)0)->name))
        return sb_emit(c,SB_SET_LOCAL,stack_local_key(&c->code.locals[c->fn],g->expr[root].name));
    if(!count)return sb_emit(c,SB_STORE,root);
    return sb_emit(c,SB_STORE_PATH,root) &&
           sb_word(c,(uint32_t)count|(array_assignment_clear(g,rhs,op)?256u:0u));
}

static int sb_block(StackCompiler *c,int start,int end,StackControl *control);

static int sb_loop(StackCompiler *c,int id,int end,StackControl *outer,int *next) {
    const GscProgram *g=c->ir;
    const Instr *i=&g->code[id];
    const ForNode *loop=NULL;
    StackControl control={outer,id,0,0};
    int body_start,body_end,cond,top,test=-1,step;
    if(i->kind==I_FOR) {
        if(i->dest<0 || i->dest>=g->loop_count)return sb_error(c,"invalid for loop");
        loop=&g->loops[i->dest];
        body_start=loop->body_start; body_end=loop->body_end; cond=loop->cond_expr;
        if(loop->init_target>=0 &&
           (!sb_emit(c,SB_STMT,id) || !sb_assign(c,loop->init_target,loop->init_expr,0)))return 0;
    } else if(i->kind==I_WHILE) {
        const WhileNode *node;
        if(i->dest<0 || i->dest>=g->while_count)return sb_error(c,"invalid while loop");
        node=&g->whiles[i->dest];
        body_start=node->body_start; body_end=node->body_end; cond=node->cond_expr;
    } else {
        const DoWhileNode *node;
        if(i->dest<0 || i->dest>=g->do_while_count)return sb_error(c,"invalid do loop");
        node=&g->do_whiles[i->dest];
        body_start=node->body_start; body_end=node->body_end; cond=node->cond_expr;
    }
    if(body_start!=id+1 || body_end<body_start || body_end>end)return sb_error(c,"invalid loop extent");
    top=c->code.count;
    if(i->kind!=I_DO_WHILE) {
        if(!sb_emit(c,SB_STMT,id))return 0;
        if(cond>=0) {
            if(!sb_expr(c,cond,0))return 0;
            test=c->code.count;
            if(!sb_emit(c,SB_JZ,0))return 0;
        }
    }
    if(!sb_block(c,body_start,body_end,&control))return 0;
    step=c->code.count;
    c->line=i->line;
    if(loop && loop->step_kind!=FOR_NO_STEP) {
        int op=0;
        if(loop->step_kind==FOR_INCREMENT)op=GSC_MUT_INC;
        if(loop->step_kind==FOR_DECREMENT)op=GSC_MUT_DEC;
        if(loop->step_kind==FOR_COMPOUND_ASSIGN)op=loop->step_op;
        if(!sb_emit(c,SB_STMT,id) || !sb_assign(c,loop->step_target,loop->step_expr,op))return 0;
    }
    if(i->kind==I_DO_WHILE) {
        if(!sb_emit(c,SB_STMT,id) || !sb_expr(c,cond,0))return 0;
        test=c->code.count;
        if(!sb_emit(c,SB_JZ,0))return 0;
    }
    if(!sb_emit(c,SB_JUMP,top))return 0;
    if(test>=0)sb_patch(c,test,c->code.count);
    sb_patch_list(c,control.continues,step);
    sb_patch_list(c,control.breaks,c->code.count);
    *next=body_end;
    return 1;
}

/* Case records keep the parser's bound int/string constants. Destinations
 * live in the bytecode table. Matching consumes one evaluated selector. */
static int sb_switch(StackCompiler *c,int id,int end,StackControl *outer,int *next) {
    const GscProgram *g=c->ir;
    const Instr *i=&g->code[id];
    const SwitchNode *node;
    StackControl control={outer,id,0,0};
    int table,n,pairs=0,at;
    if(i->dest<0 || i->dest>=g->switch_count)return sb_error(c,"invalid switch");
    node=&g->switches[i->dest];
    if(node->body_start!=id+1 || node->body_end<id+1 || node->body_end>end)
        return sb_error(c,"invalid switch extent");
    if(!sb_expr(c,i->expr,0) || !sb_emit(c,SB_SWITCH,id))return 0;
    table=c->code.count;
    if(!sb_word(c,0) || !sb_word(c,0))return 0;
    for(n=node->first_case;n>=0;n=g->cases[n].next_case) {
        if(n==node->default_case)continue;
        if(!sb_word(c,(uint32_t)n) || !sb_word(c,0))return 0;
        pairs++;
    }
    if(!sb_block(c,node->body_start,node->body_end,&control))return 0;
    c->code.words[table]=(uint32_t)(node->default_case<0?c->code.count:
        c->labels[g->cases[node->default_case].body_start]);
    c->code.words[table+1]=(uint32_t)pairs;
    for(at=table+2;pairs--;at+=2) {
        const CaseNode *label=&g->cases[c->code.words[at]];
        c->code.words[at+1]=(uint32_t)c->labels[label->body_start];
    }
    sb_patch_list(c,control.breaks,c->code.count);
    *next=node->body_end;
    return 1;
}

static int sb_stmt(StackCompiler *c,int id,int end,StackControl *control,int *pending,int *next) {
    const Instr *i=&c->ir->code[id];
    int argc=i->argc;
    c->line=i->line;
    if(i->kind==I_FOR || i->kind==I_WHILE || i->kind==I_DO_WHILE)
        return sb_loop(c,id,end,control,next);
    if(!sb_emit(c,SB_STMT,id))return 0;
    switch(i->kind) {
      case I_EMPTY:return 1;
      case I_SET:
        if(!sb_expr(c,i->expr,0))return 0;
        if(sb_special_name(i->name)||strlen(i->name)>=sizeof(((Local*)0)->name))return sb_emit(c,SB_SET,id);
        return sb_emit(c,SB_SET_LOCAL,stack_local_key(&c->code.locals[c->fn],i->name));
      case I_GAME_SET: case I_MUTATE:
        return sb_assign(c,i->dest,i->expr,i->kind==I_MUTATE?i->op:0);
      case I_WAIT:return sb_expr(c,i->expr,0) && sb_emit(c,SB_WAIT,id);
      case I_RETURN:
        if(i->expr>=0 && !sb_expr(c,i->expr,0))return 0;
        return sb_emit(c,SB_RETURN,i->expr>=0);
      case I_CALL: case I_THREAD: case I_METHOD: case I_METHOD_THREAD:
      case I_DYNAMIC_CALL: case I_DYNAMIC_THREAD:
        /* The trailing names in a waittill are output slots, never reads. */
        if(i->kind==I_METHOD && i->receiver_binding_kind==GSC_RECEIVER_TARGET_ENTITY_EVENT &&
           i->receiver_event_target==ENTITY_EVENT_WAITTILL)argc=1;
        if(!sb_arguments(c,i->args,argc,0))return 0;
        if(i->receiver>=0 && !sb_expr(c,i->receiver,0))return 0;
        if((i->kind==I_DYNAMIC_CALL || i->kind==I_DYNAMIC_THREAD) && !sb_expr(c,i->expr,0))return 0;
        return sb_emit(c,SB_CALL_STMT,id);
      case I_WAITER: case I_NOTIFY:
        if(argc>0) {
            if(!sb_arguments(c,i->args,i->kind==I_WAITER?1:argc,0))return 0;
        } else if(!sb_expr(c,i->expr,0))return 0;
        return sb_emit(c,SB_EVENT,id);
      case I_JZ: case I_JUMP:
        if(i->kind==I_JZ && !sb_expr(c,i->expr,0))return 0;
        c->branches[id]=c->code.count;
        if(!sb_emit(c,i->kind==I_JZ?SB_JZ:SB_JUMP,*pending))return 0;
        *pending=id+1;
        return 1;
      case I_BREAK: case I_CONTINUE:
        while(control && control->owner!=i->target)control=control->outer;
        if(!control)return sb_error(c,"invalid control transfer");
        return sb_link_jump(c,i->kind==I_BREAK?&control->breaks:&control->continues);
      case I_SWITCH:
        return sb_switch(c,id,end,control,next);
      default:return sb_error(c,"unknown statement kind");
    }
}

/* Resolve each lexical block before its enclosing block. In particular,
 * an if at the end of a for body must target the step, while an if around
 * the entire for must target the following source statement. Both can have
 * the very same IR destination. */
static int sb_block(StackCompiler *c,int start,int end,StackControl *control) {
    int id,next,pending=0;
    for(id=start;id<end;id=next) {
        int skip=developer_skip_region(c->ir,id);
        c->labels[id]=c->code.count;
        if(skip>id) {
            next=skip<end?skip:end;
            while(++id<next)c->labels[id]=c->code.count;
            continue;
        }
        next=id+1;
        if(!sb_stmt(c,id,end,control,&pending,&next))return 0;
    }
    c->labels[end]=c->code.count;
    while(pending) {
        int at,target;
        id=pending-1;
        at=c->branches[id]; target=c->ir->code[id].dest;
        if(target<start || target>end)return sb_error(c,"branch escaped lexical block");
        pending=SB_ARG(c->code.words[at]);
        sb_patch(c,at,c->labels[target]);
    }
    return 1;
}

/* Publish only a completely compiled program. Leave an existing image intact
 * on failure so its dependent runtime can still unwind normally. */
static int stack_compile(const GscProgram *g,StackProgram *out,StackStrings *pool,char *error,size_t error_size) {
    StackCompiler c={0};
    int fn,ok=0;
    c.ir=g; c.pool=pool; c.error=error; c.error_size=error_size; c.fn=-1;
    if(!g || !out || !g->linked)return sb_error(&c,"requires a linked program");
    c.labels=malloc(((size_t)g->code_count+1)*sizeof(*c.labels));
    c.branches=malloc(((size_t)g->code_count+1)*sizeof(*c.branches));
    c.code.entry=calloc((size_t)g->func_count+1,sizeof(*c.code.entry));
    c.code.locals=calloc((size_t)g->func_count+1,sizeof(*c.code.locals));
    if(!c.labels || !c.branches || !c.code.entry || !c.code.locals) {
        sb_error(&c,"function/branch table allocation failed");
        goto finish;
    }
    c.code.function_count=g->func_count;
    for(fn=0;fn<g->func_count;fn++) {
        const Func *f=&g->funcs[fn];
        c.fn=fn;
        c.code.entry[fn]=c.code.count;
        if(!sb_bind_locals(&c,f) || !sb_block(&c,f->start,f->end,NULL) || !sb_emit(&c,SB_RETURN,0))goto finish;
    }
    c.code.entry[g->func_count]=c.code.count;
    stack_code_free(out);
    *out=c.code;
    ok=1;
finish:
    if(!ok)stack_code_free(&c.code);
    free(c.labels);
    free(c.branches);
    return ok;
}
