/* Public parse/link/start/wait path. These services are required by the
 * objectives profile, but this local-only program must never invoke them. */
static int literal_lookup(void *u,const char *n,const char *k,GscEntityRef *v,int *found,char *why,size_t cap) {
    CHECK(0); return 0;
}
static int literal_origin(void *u,const GscEntityRef *r,const float xyz[3],char *why,size_t cap) {
    CHECK(0); return 0;
}
static int literal_entity(void *u,const GscEntityRef *r) { CHECK(0); return 0; }
static int literal_fog(void *u,const GscFogEvent *e) { CHECK(0); return 0; }

static void bound_literals(void) {
    GscEntityHost entities={NULL,literal_lookup,literal_origin,literal_entity};
    GscEntityAccessHost access={0};
    GscEntityControlHost controls={0};
    char source[2048]="main(){a=\"same\";b=&\"same\";c=\"\";", why[256]={0};
    GscProgram *program=gsc_program_create_with_objectives();
    GscRuntime *runtime;
    uint32_t shared=0;
    int i, plain=0, localized=0, allocation_count;
    CHECK(program);
    for(i=0;i<17;i++) {
        size_t used=strlen(source);
        snprintf(source+used,sizeof(source)-used,"x=\"literal%d\";",i);
    }
    strcat(source,"wait 0.05;}");
    CHECK(gsc_module_compile(program,"literal",source,why,sizeof(why)));
    CHECK(gsc_program_link_with_objectives(program,"literal",why,sizeof(why)));
    for(i=0;i<2;i++) {
        int pc;
        runtime=gsc_runtime_new_with_objectives(program,literal_fog,NULL,&entities,&access,&controls,
                         NULL,NULL,NULL,NULL,NULL,NULL,why,sizeof(why));
        if(!runtime)fprintf(stderr,"runtime: %s\n",why);
        CHECK(runtime);
        if(i==0) {
            /* Fail after 16 distinct literals already have live references. */
            fail_at=allocations+4;
            CHECK(!gsc_runtime_select_stack_vm(runtime,why,sizeof(why)));
            CHECK(strstr(why,"string literal allocation failed"));
            CHECK(!runtime->stack_program.words && !runtime->stack_strings.atoms && !held);
            fail_at=0;
        }
        CHECK(gsc_runtime_select_stack_vm(runtime,why,sizeof(why)));
        CHECK(runtime->stack_strings.live==19);
        for(pc=0;pc<runtime->stack_program.count;pc++) {
            uint32_t word=runtime->stack_program.words[pc];
            int op=SB_OP(word), id=SB_ARG(word);
            const StackStringAtom *atom;
            if(op!=SB_STRING && op!=SB_ISTRING)continue;
            atom=stack_string_atom(&runtime->stack_strings,(uint32_t)id);
            CHECK(atom && atom->refs==1);
            if(!strcmp(atom->text,"same")) {
                if(!shared)shared=(uint32_t)id;
                CHECK(shared==(uint32_t)id);
            }
            if(op==SB_STRING)++plain;
            else { ++localized; CHECK((uint32_t)id==shared); }
        }
        allocation_count=allocations;
        if(i==0) {
            CHECK(gsc_start(runtime) && gsc_active_threads(runtime)==1);
            CHECK(runtime->stack_strings.atoms[shared-1].refs==3);
            CHECK(gsc_advance(runtime,100) && !gsc_active_threads(runtime));
            CHECK(runtime->stack_strings.atoms[shared-1].refs==1);
        } else {
            /* Normal admission also refuses this program without objectives.
             * Test the independent runtime check on the already linked code. */
            runtime->objectives_enabled=0;
            CHECK(!gsc_start(runtime));
            CHECK(strstr(gsc_runtime_error(runtime),"unsupported localized string runtime semantics"));
        }
        CHECK(allocations==allocation_count);
        gsc_runtime_free(runtime);
        CHECK(!held);
    }
    CHECK(plain==38 && localized==2);
    gsc_program_free(program);
}

static void unresolved_literals(void) {
    GscProgram *program=gsc_program_create_with_objectives();
    char why[256]={0};
    StackCompiler c={0};
    StackStrings pool={0};
    int i, raw=0, iraw=0;
    CHECK(program);
    CHECK(gsc_module_compile(program,"raw","main(){a=\"bad\\q\";b=&\"bad\\q\";}",why,sizeof(why)));
    c.ir=program; c.pool=&pool;
    for(i=0;i<program->expr_count;i++) {
        int kind=program->expr[i].kind;
        if(kind!=E_RAW_STRING && kind!=E_RAW_LOCALIZED_STRING)continue;
        CHECK(sb_expr(&c,i,0));
        CHECK(SB_OP(c.code.words[c.code.count-1])==SB_ATOM &&
              SB_ARG(c.code.words[c.code.count-1])==i);
        if(kind==E_RAW_STRING)++raw; else ++iraw;
    }
    CHECK(raw==1 && iraw==1 && !pool.live);
    CHECK(sb_emit(&c,SB_STRING,0xffffff));
    CHECK(SB_ARG(c.code.words[c.code.count-1])==0xffffff);
    CHECK(!sb_emit(&c,SB_STRING,0x1000000));
    stack_code_free(&c.code);
    gsc_program_free(program);
}
