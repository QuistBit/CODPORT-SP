/* 0x22 and 0x56. Evaluation visits rightmost expressions first. The
 * consuming native and vector constructor still see source-indexed cells.
 * See docs/research/gsc-vm-bytecode.md and GSC_STACK_VM_EXPERIMENT.md. */
static int operands_fog(void *context,const GscFogEvent *fog_event){
    Trial *t=context;
    require(t,t->count<16&&fog_event->density==.5f&&fog_event->red==.125f&&
            fog_event->green==.25f&&fog_event->blue==.75f&&fog_event->transition_ms==375,
            "setExpFog source arguments");
    t->output[t->count++]=8;
    return 1;
}
static void operands_failure(int stack,int kind){
    const char *heads[]={
        "main(){e=getent(first(0),last(0));report(9);}",
        "main(){setExpFog(first(0),0,0,0,last(0));report(9);}",
        "main(){v=(first(0),0,last(0));report(9);}"
    };
    Trial t={0};
    char source[512];
    int n=snprintf(source,sizeof(source),"%s\n"
                   "first(v){report(1);wait .001;return 1/v;}\n"
                   "last(v){report(3);wait .001;return 3/v;}",heads[kind]);
    require(&t,n>0&&(size_t)n<sizeof(source),"operand error module");
    prepare(&t,source,stack);
    require(&t,gsc_start(t.vm),"start competing failures");
    expect(&t,0,3);
    order_error(&t,2);
    require(&t,t.count==1&&strstr(gsc_runtime_error(t.vm),"line 3: division by zero")&&
            strstr(gsc_runtime_error(t.vm),"probe::last/"),"first failure in the wrong operand");
    printf("%s native error kind=%d first=%d %s\n",stack?"Stack":"Results",kind,t.output[0],
           gsc_runtime_error(t.vm));
    gsc_runtime_free(t.vm);gsc_program_free(t.program);
}
static void operands_order(int stack){
    const char *name=stack?"Stack":"Results";
    Trial t;
    /* The second expression changes what the first operand looks up. */
    prepare(&t,
        "main(){level.name=\"absent\";e=getent(word(),field());report(4+isdefined(e));}"
        "word(){report(1);wait .001;return level.name;}"
        "field(){report(2);wait .001;level.name=\"probe\";return \"targetname\";}",stack);
    require(&t,gsc_start(t.vm),"start suspended getent");
    expect(&t,0,2);require(&t,t.count==1,"getent step 1");
    frame(&t,2);
    expect(&t,1,1);require(&t,t.count==2,"getent step 2");
    frame(&t,3);
    expect(&t,2,5);require(&t,t.count==3,"getent dispatch");
    printf("%s getent effects=%d%d found=%d\n",name,t.output[0],t.output[1],t.output[2]-4);
    finish(&t);
    /* Each child sleeps. The last source slot stays live through the next
     * suspension. Cancellation before dispatch must make no fog callback. */
    for(int cancel=0;cancel<=1;cancel++){
        prepare_effects(&t,
            "main(){level endon(\"drop\");setExpFog(value(1,.5),value(2,.125),value(3,.25),"
            "value(4,.75),value(5,.375));report(9);}"
            "value(n,x){report(n);wait .001;return x;}",stack,0,operands_fog,&t);
        require(&t,gsc_start(t.vm),"start suspended native statement");
        for(int k=0;k<5;k++){
            expect(&t,k,5-k);
            require(&t,t.count==k+1&&gsc_active_threads(t.vm)==1,"setExpFog partial result");
            if(cancel&&k==1){
                require(&t,gsc_notify(t.vm,"drop"),"cancel native statement");
                frame(&t,k+2);
                break;
            }
            frame(&t,k+2);
        }
        if(cancel){
            require(&t,t.count==2,"cancelled native callback");
            printf("%s fog cancelled=%d%d\n",name,t.output[0],t.output[1]);
        }else{
            expect(&t,5,8);expect(&t,6,9);
            require(&t,t.count==7,"one fog effect");
            printf("%s fog effects=%d%d%d%d%d sequence=%d%d\n",name,t.output[0],t.output[1],
                   t.output[2],t.output[3],t.output[4],t.output[5],t.output[6]);
        }
        finish(&t);
    }
    /* Values are the invocation numbers. The final coordinates reveal
     * evaluation order independently of the markers and dispatch count. */
    prepare(&t,
        "main(){level.n=0;v=(part(1),part(2),part(3));report(v[0]*100+v[1]*10+v[2]);}"
        "part(v){report(v);wait .001;level.n=level.n+1;return level.n;}",stack);
    require(&t,gsc_start(t.vm),"start suspended vector");
    for(int k=0;k<3;k++){
        expect(&t,k,3-k);
        require(&t,t.count==k+1,"vector component repeated");
        frame(&t,k+2);
    }
    expect(&t,3,321);
    require(&t,t.count==4,"vector finish");
    printf("%s vector effects=%d%d%d coordinates=%d\n",name,t.output[0],t.output[1],t.output[2],t.output[3]);
    finish(&t);
    for(int kind=0;kind<3;kind++)operands_failure(stack,kind);
}

/* In Direct an expression cannot call a script. Native lookups and
 * borrowed fields provide observable inputs without scheduler changes. */
static int operand_alive(void *ctx,const GscEntityRef *ref){
    (void)ctx;
    return ref->epoch==1&&ref->generation==1&&ref->slot>=1&&ref->slot<=6;
}
static int operand_find(void *ctx,const char *name,const char *key,GscEntityRef *ref,
                        int *found,char *error,size_t cap){
    Trial *t=ctx;
    int slot=!strcmp(name,"unit")?6:name[0]-'0';
    (void)error;(void)cap;
    *ref=(GscEntityRef){1,(uint32_t)slot,1};
    require(t,t->count<16&&operand_alive(ctx,ref)&&!strcmp(key,"targetname"),"direct lookup");
    t->output[t->count++]=slot;
    *found=1;
    return 1;
}
static int operand_text(void *ctx,const GscEntityRef *ref,const char *key,char *out,size_t len,
                        int *found,char *error,size_t cap){
    Trial *t=ctx;
    (void)error;(void)cap;
    require(t,operand_alive(ctx,ref)&&ref->slot<=2&&!strcmp(key,"targetname")&&len>10,"direct text");
    snprintf(out,len,"%s",ref->slot==1?"unit":"targetname");
    *found=1;
    return 1;
}
static int operand_point(void *ctx,const GscEntityRef *ref,float out[3],char *error,size_t cap){
    const float values[]={0,.5f,.125f,.25f,.75f,.375f};
    Trial *t=ctx;
    (void)error;(void)cap;
    require(t,operand_alive(ctx,ref)&&ref->slot<=5,"direct vector field");
    out[0]=(float)ref->slot;out[1]=values[ref->slot];out[2]=0;
    return 1;
}
static int operand_write(void *ctx,const GscEntityRef *ref,const float point[3],char *error,size_t cap){
    Trial *t=ctx;
    (void)error;(void)cap;
    require(t,t->count<16&&operand_alive(ctx,ref)&&ref->slot==6,"direct receiver");
    require(t,point[0]==1&&point[1]==2&&point[2]==3,"direct vector coordinates");
    t->output[t->count++]=7;
    return 1;
}
static void direct_operands(void){
    static const char *sources[]={
        "main(){getent(getent(\"1\",\"targetname\").targetname,getent(\"2\",\"targetname\").targetname)"
        " setorigin((getent(\"1\",\"targetname\").origin[0],getent(\"2\",\"targetname\").origin[0],"
        "getent(\"3\",\"targetname\").origin[0]));"
        "setExpFog(getent(\"1\",\"targetname\").origin[1],getent(\"2\",\"targetname\").origin[1],"
        "getent(\"3\",\"targetname\").origin[1],getent(\"4\",\"targetname\").origin[1],"
        "getent(\"5\",\"targetname\").origin[1]);}",
        "main(){x=0;z=\"bad\";v=(1/x,getent(\"2\",\"targetname\").origin[0],z);}",
        "main(){z=\"bad\";v=(getent(\"1\",\"targetname\").origin[0],getent(\"2\",\"targetname\").origin[0],z);}"
    };
    for(int i=0;i<3;i++){
        Trial t={0};
        GscEntityHost entities={&t,operand_find,operand_write,operand_alive};
        GscEntityAccessHost access={0};
        GscEntityControlHost controls={0};
        access.user=&t;access.getorigin=operand_point;
        controls.user=&t;controls.setorigin=operand_write;controls.getstring=operand_text;
        t.program=gsc_program_create_with_modules();
        require(&t,t.program!=NULL,"direct operand program");
        require(&t,gsc_module_compile(t.program,"probe",sources[i],t.why,sizeof(t.why)),"direct operand parse");
        require(&t,gsc_program_link_with_arrays(t.program,"probe",t.why,sizeof(t.why)),"direct operand link");
        t.vm=gsc_runtime_new_with_arrays(t.program,operands_fog,&t,&entities,&access,&controls,NULL,t.why,sizeof(t.why));
        require(&t,t.vm&&!strcmp(gsc_runtime_executor_name(t.vm),"direct"),"direct operand runtime");
        if(!i){
            const int trace[]={3,2,1,2,1,6,7,5,4,3,2,1,8};
            require(&t,gsc_start(t.vm),"run direct operands");
            require(&t,t.count==sizeof(trace)/sizeof(trace[0]),"direct effect count");
            for(int j=0;j<t.count;j++)expect(&t,j,trace[j]);
            printf("Direct vector=%d%d%d getent=%d%d fog=%d%d%d%d%d\n",
                   t.output[0],t.output[1],t.output[2],t.output[3],t.output[4],
                   t.output[7],t.output[8],t.output[9],t.output[10],t.output[11]);
            finish(&t);
        }else{
            /* Validation belongs to the constructor. An expression failure
             * stops evaluation before the constructor can inspect z. */
            require(&t,!gsc_start(t.vm),"expected direct vector error");
            require(&t,strstr(gsc_runtime_error(t.vm),i==1?"division by zero":"vector component")!=NULL,
                    "vector validation at the wrong step");
            expect(&t,0,2);
            if(i==2)expect(&t,1,1);
            require(&t,t.count==i,"direct effects before constructor");
            printf("Direct vector failure=%d reads=%d %s\n",i,t.count,gsc_runtime_error(t.vm));
            gsc_runtime_free(t.vm);gsc_program_free(t.program);
        }
    }
}
