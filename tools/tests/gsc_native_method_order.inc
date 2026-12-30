/* Ordinary native methods. The evidence for compiler order is in
 * docs/research/gsc-vm-bytecode.md, D33 and 457447/457453. The entity
 * identities and deliberately observable effects below are local probes. */
typedef struct {
    Trial t;
    unsigned slots[16];
    int retired;
} OrderProbe;

static GscEntityRef alternate(void){
    GscEntityRef ref=owner;
    ref.slot++;
    ref.generation++;
    return ref;
}
static int order_live(void *context,const GscEntityRef *ref){
    GscEntityRef alt=alternate();
    return validate(context,ref)||(!((OrderProbe*)context)->retired&&ref->epoch==alt.epoch&&
        ref->slot==alt.slot&&ref->generation==alt.generation);
}
static int order_get(void *context,const char *name,const char *key,GscEntityRef *ref,
                     int *found,char *error,size_t cap){
    if(!strcmp(name,"next")&&!strcmp(key,"targetname")){
        *ref=alternate();
        *found=!((OrderProbe*)context)->retired;
        return 1;
    }
    return lookup(context,name,key,ref,found,error,cap);
}
static int order_write(void *context,const GscEntityRef *ref,const float point[3],char *error,size_t cap){
    OrderProbe *s=context;
    Trial *t=&s->t;
    (void)error;(void)cap;
    require(t,order_live(context,ref)&&t->count<16,"bad method output");
    require(t,point[1]==0&&point[2]==0&&point[0]==(int)point[0],"unexpected vector");
    s->slots[t->count]=ref->slot;
    t->output[t->count++]=(int)point[0];
    return 1;
}
static int order_model(void *context,const GscEntityRef *ref,uint32_t target,const GscStringCastValue *args,
                       int argc,char *error,size_t cap){
    OrderProbe *s=context;
    Trial *t=&s->t;
    (void)error;(void)cap;
    require(t,order_live(context,ref)&&t->count<16,"bad model method target");
    if(target==GSC_ENTITY_METHOD_DETACH_ALL){
        require(t,argc==0,"unexpected detachall argument");
    }else{
        require(t,(target==GSC_ENTITY_METHOD_ATTACH||target==GSC_ENTITY_METHOD_DETACH)&&argc==3&&args,"unexpected model method");
        require(t,args[0].type==1&&!strcmp(args[0].string,"example"),"first source argument");
        require(t,args[1].type==1&&!strcmp(args[1].string,"tag"),"second source argument");
        require(t,args[2].type==0,"ignored host slot");
    }
    s->slots[t->count]=ref->slot;
    t->output[t->count++]=target==GSC_ENTITY_METHOD_DETACH_ALL?10:target==GSC_ENTITY_METHOD_ATTACH?11:14;
    return 1;
}
static int order_query(void *context,const GscAttachmentQueryRequest *in,GscAttachmentQueryResult *out,
                       char *error,size_t cap,int (*current)(void *),void *lease){
    OrderProbe *s=context;
    Trial *t=&s->t;
    (void)error;(void)cap;
    require(t,current(lease)&&order_live(context,&in->entity)&&t->count<16,"bad expression method target");
    s->slots[t->count]=in->entity.slot;
    memset(out,0,sizeof(*out));
    if(in->kind==GSC_ATTACH_QUERY_SIZE){
        t->output[t->count++]=12;
        out->kind=GSC_ATTACH_RESULT_INTEGER;out->integer=3;
    }else{
        require(t,in->kind==GSC_ATTACH_QUERY_MODEL_NAME&&in->index==2,"unexpected query argument");
        t->output[t->count++]=13;
        out->kind=GSC_ATTACH_RESULT_STRING;strcpy(out->string,"example");
    }
    return 1;
}
static int order_validate(void *context,const GscEntityRef *ref,char *error,size_t cap){
    (void)error;(void)cap;
    return order_live(context,ref);
}
static int order_team(void *context,const GscEntityRef *ref,const char *team,char *error,size_t cap){
    OrderProbe *s=context;
    Trial *t=&s->t;
    (void)error;(void)cap;
    require(t,order_live(context,ref)&&t->count<16&&!strcmp(team,"allies"),"spawner team target or first cell");
    s->slots[t->count]=ref->slot;
    t->output[t->count++]=15;
    return 1;
}

static void order_prepare(OrderProbe *s,const char *source,int stack){
    Trial *t=&s->t;
    GscEntityHost entities={s,order_get,order_write,order_live};
    GscEntityAccessHost access={0};
    GscEntityControlHost controls={0};
    GscSpawnerTeamMethodHost team={s,order_validate,order_team};
    GscEntityMethodHost model={s,order_model};
    GscAttachmentQueryHost query={s,order_query};
    char module[4096];int n;
    memset(s,0,sizeof(*s));
    controls.user=s;
    controls.setorigin=order_write;
    n=snprintf(module,sizeof(module),"%s\n%s",source,sink);
    require(t,n>0&&(size_t)n<sizeof(module),"method fixture size");
    t->program=gsc_program_create_with_names();
    require(t,t->program!=NULL,"create method program");
    require(t,gsc_program_select_endon(t->program),"select endon");
    require(t,gsc_program_select_r237_frame_buckets(t->program),"select scheduler");
    require(t,gsc_program_select_r243_thread_start(t->program),"select thread starts");
    require(t,gsc_program_select_spawner_team_method(t->program),"select spawner method");
    require(t,gsc_program_select_entity_model_methods(t->program),"select model methods");
    require(t,gsc_program_select_attachment_queries(t->program),"select query methods");
    require(t,gsc_module_compile(t->program,"probe",module,t->why,sizeof(t->why)),"parse method");
    require(t,gsc_program_link_with_names(t->program,"probe",t->why,sizeof(t->why)),"link method");
    t->vm=gsc_runtime_new_with_names(t->program,fog,NULL,&entities,&access,&controls,NULL,NULL,NULL,
                                     t->why,sizeof(t->why));
    require(t,t->vm!=NULL,"create method runtime");
    require(t,gsc_runtime_select_endon(t->vm),"enable endon");
    require(t,gsc_runtime_select_r237_frame_buckets(t->vm),"enable scheduler");
    require(t,gsc_runtime_select_r243_thread_start(t->vm),"enable thread starts");
    require(t,gsc_runtime_select_spawner_team(t->vm,&team),"enable spawner method");
    require(t,gsc_runtime_select_entity_methods(t->vm,&model),"enable model methods");
    require(t,gsc_runtime_select_attachment_queries(t->vm,&query),"enable query methods");
    if(stack)require(t,gsc_runtime_select_stack_vm(t->vm,t->why,sizeof(t->why)),"select stack");
}
static void order_error(Trial *t,int when){
    uint64_t gen;
    require(t,gsc_r237_frame_begin(t->vm,when,&gen),"begin error");
    require(t,gsc_r237_run_current_bucket(t->vm,gen),"service before error");
    require(t,!gsc_r237_advance_exclusive(t->vm,gen),"missing expected error");
    require(t,strstr(gsc_runtime_error(t->vm),"zero")!=NULL,"expected division by zero");
}
static void order_case(int stack){
    const char *name=stack?"Stack":"Results";
    GscEntityRef alt=alternate();
    OrderProbe s;
    Trial *t=&s.t;
    const int first=2,second=1;
    /* Identical source shape, first without mutations then with a changed
     * selector. The final GAME write must target the chosen entity. */
    order_prepare(&s,
        "main(){level.who=\"probe\";receive() setorigin(point());}"
        "receive(){return getent(level.who,\"targetname\");}"
        "point(){return (7,0,0);}",stack);
    require(t,gsc_start(t->vm),"pure native operands");
    expect(t,0,7);
    require(t,t->count==1&&s.slots[0]==owner.slot,"pure receiver");
    printf("%s pure slot=%u xyz_x=%d\n",name,s.slots[0],t->output[0]);
    finish(t);
    order_prepare(&s,
        "main(){level.who=\"probe\";receive() setorigin(point());}"
        "receive(){return getent(level.who,\"targetname\");}"
        "point(){level.who=\"next\";return (7,0,0);}",stack);
    require(t,gsc_start(t->vm),"mutable native receiver");
    expect(t,0,7);
    require(t,t->count==1&&s.slots[0]==alt.slot,"selected receiver");
    printf("%s mutable slot=%u xyz_x=%d\n",name,s.slots[0],t->output[0]);
    finish(t);
    /* Each child suspends with the parent call in progress. */
    order_prepare(&s,
        "main(){level.who=\"probe\";receive() setorigin(point());report(8);}"
        "receive(){report(1);wait .001;return getent(level.who,\"targetname\");}"
        "point(){report(2);wait .001;level.who=\"next\";return (7,0,0);}",stack);
    require(t,gsc_start(t->vm),"delayed native receiver");
    expect(t,0,first);
    require(t,t->count==1&&gsc_active_threads(t->vm)==1,"first suspension");
    frame(t,2);
    expect(t,1,second);
    require(t,t->count==2&&gsc_active_threads(t->vm)==1,"second suspension");
    frame(t,3);
    expect(t,2,7);expect(t,3,8);
    require(t,t->count==4&&s.slots[2]==alt.slot,"single resumed effect");
    printf("%s time effects=%d%d slot=%u continuation=%d\n",name,t->output[0],t->output[1],s.slots[2],t->output[3]);
    finish(t);
    /* Notification only queues execution. An endon may retire a queued
     * continuation before either the next operand or GAME can be reached. */
    for(int cancel=0;cancel<=1;cancel++){
        order_prepare(&s,
            "main(){level endon(\"retire\");level.who=\"probe\";receive() setorigin(point());report(8);}"
            "receive(){report(1);level waittill(\"go\");return getent(level.who,\"targetname\");}"
            "point(){report(2);level waittill(\"go\");level.who=\"next\";return (7,0,0);}",stack);
        require(t,gsc_start(t->vm),"event native receiver");
        expect(t,0,first);
        require(t,t->count==1&&gsc_notify(t->vm,"go")&&t->count==1,"queue first operand");
        if(cancel)require(t,gsc_notify(t->vm,"retire"),"cancel queued operand");
        frame(t,1);
        if(cancel)require(t,t->count==1,"cancelled method resumed");
        else{
            expect(t,1,second);
            require(t,t->count==2&&gsc_notify(t->vm,"go")&&t->count==2,"queue second operand");
            frame(t,2);
            expect(t,2,7);expect(t,3,8);
            require(t,t->count==4&&s.slots[2]==alt.slot,"single event effect");
        }
        printf("%s event cancel=%d outputs=%d first=%d\n",name,cancel,t->count,t->output[0]);
        finish(t);
    }
    /* Zero operands still need one receiver and one dispatch, including
     * expression return values and an intervening suspended receiver. */
    order_prepare(&s,
        "main(){receive() detachall();report(receive() getattachsize());}"
        "receive(){report(1);wait .001;return getent(\"probe\",\"targetname\");}",stack);
    require(t,gsc_start(t->vm),"zero-argument methods");
    expect(t,0,1);
    require(t,t->count==1,"premature zero-argument dispatch");
    frame(t,2);
    expect(t,1,10);expect(t,2,1);
    require(t,t->count==3&&s.slots[1]==owner.slot,"missing detachall");
    frame(t,3);
    expect(t,3,12);expect(t,4,3);
    require(t,t->count==5&&s.slots[3]==owner.slot,"missing getattachsize");
    printf("%s zero stmt=detachall expr=getattachsize result=%d\n",name,t->output[4]);
    finish(t);
    /* Mixed inherited and explicitly overridden self. A nested script
     * retaining self suspends once in each actor context. */
    order_prepare(&s,
        "main(){a=getent(\"probe\",\"targetname\");b=getent(\"next\",\"targetname\");a callit(b);}"
        "callit(other){self setorigin(point());other inner();self setorigin((9,0,0));}"
        "inner(){self setorigin(point());}"
        "point(){self setorigin((1,0,0));wait .001;return (7,0,0);}",stack);
    require(t,gsc_start(t->vm),"mixed self methods");
    expect(t,0,1);
    require(t,t->count==1&&s.slots[0]==owner.slot,"inherited first self");
    frame(t,2);
    expect(t,1,7);expect(t,2,1);
    require(t,t->count==3&&s.slots[1]==owner.slot&&s.slots[2]==alt.slot,"overridden self");
    frame(t,3);
    expect(t,3,7);expect(t,4,9);
    require(t,t->count==5&&s.slots[3]==alt.slot&&s.slots[4]==owner.slot,"restored self");
    printf("%s self slots=%u%u%u%u%u\n",name,s.slots[0],s.slots[1],s.slots[2],s.slots[3],s.slots[4]);
    finish(t);
    /* Attachment consumes two cells. An ignored third operand still
     * executes. Check every incomplete step and the final GAME cell order. */
    for(int cancel=0;cancel<=1;cancel++){
        order_prepare(&s,
            "main(){level endon(\"drop\");level.who=\"probe\";receive() attach(word(2,\"example\"),word(3,\"tag\"),word(4,\"ignored\"));report(8);}"
            "receive(){report(1);wait .001;return getent(level.who,\"targetname\");}"
            "word(v,x){report(v);wait .001;level.who=\"next\";return x;}",stack);
        require(t,gsc_start(t->vm),"multiple model operands");
        for(int k=0;k<4;k++){
            expect(t,k,4-k);
            require(t,t->count==k+1&&gsc_active_threads(t->vm)==1,"premature model dispatch");
            if(cancel&&k==1){
                require(t,gsc_notify(t->vm,"drop"),"cancel multi-operand call");
                frame(t,k+2);
                break;
            }
            frame(t,k+2);
        }
        if(cancel){
            require(t,t->count==2,"cancelled multi-operand invocation");
            printf("%s multi cancel effects=%d%d\n",name,t->output[0],t->output[1]);
            finish(t);
            continue;
        }
        expect(t,4,11);expect(t,5,8);
        require(t,t->count==6&&s.slots[4]==alt.slot,"multi-operand receiver");
        printf("%s multi effects=%d%d%d%d slot=%u game=[example,tag,undefined]\n",
               name,t->output[0],t->output[1],t->output[2],t->output[3],s.slots[4]);
        finish(t);
    }
    /* Detach consumes two cells. The spawner only consumes one. Keep
     * the side effect of the ignored trailing expression in both calls. */
    order_prepare(&s,
        "main(){level.who=\"probe\";receive() detach(word(2,\"example\"),word(3,\"tag\"),word(4,\"ignored\"));"
        "level.who=\"probe\";receive() setspawnerteam(word(2,\"allies\"),word(3,\"ignored\"));}"
        "receive(){report(1);return getent(level.who,\"targetname\");}"
        "word(v,x){report(v);level.who=\"next\";return x;}",stack);
    require(t,gsc_start(t->vm),"detach and spawner methods");
    for(int k=0;k<4;k++)expect(t,k,4-k);
    for(int k=0;k<3;k++)expect(t,k+5,3-k);
    expect(t,4,14);expect(t,8,15);
    require(t,t->count==9&&s.slots[4]==alt.slot&&s.slots[8]==alt.slot,"detach and spawner targets");
    printf("%s detach=%d%d%d%d slot=%u team=%d%d%d slot=%u\n",name,t->output[0],t->output[1],t->output[2],
           t->output[3],s.slots[4],t->output[5],t->output[6],t->output[7],s.slots[8]);
    finish(t);
    /* A returning method has its own continuation cursor inside an
     * expression node. Its host effect and the outer call happen once. */
    order_prepare(&s,
        "main(){level.who=\"probe\";x=receive() getattachmodelname(index());if(x==\"example\")report(8);}"
        "receive(){report(1);wait .001;return getent(level.who,\"targetname\");}"
        "index(){report(2);wait .001;level.who=\"next\";return 2;}",stack);
    require(t,gsc_start(t->vm),"expression method");
    expect(t,0,first);require(t,t->count==1,"expression step 1");
    frame(t,2);expect(t,1,second);require(t,t->count==2,"expression step 2");
    frame(t,3);expect(t,2,13);expect(t,3,8);
    require(t,t->count==4&&s.slots[2]==alt.slot,"expression receiver");
    printf("%s expr effects=%d%d slot=%u continuation=%d\n",name,t->output[0],t->output[1],s.slots[2],t->output[3]);
    finish(t);
    /* The initial selector points at an entity which retires during the
     * only argument's wait. No reference to it may have been captured yet. */
    order_prepare(&s,
        "main(){level.who=\"next\";receive() setorigin(point());}"
        "receive(){report(1);return getent(level.who,\"targetname\");}"
        "point(){report(2);wait .001;level.who=\"probe\";return (7,0,0);}",stack);
    require(t,gsc_start(t->vm),"argument before retirement");
    expect(t,0,first);
    require(t,t->count==1,"receiver timing at retirement");
    s.retired=1;
    frame(t,2);expect(t,1,1);expect(t,2,7);
    require(t,t->count==3&&s.slots[2]==owner.slot,"fresh receiver after retirement");
    printf("%s retirement effects=%d%d slot=%u\n",name,t->output[0],t->output[1],s.slots[2]);
    finish(t);
    /* A genuinely stale reference must still fail before a GAME write. */
    order_prepare(&s,
        "main(){a=getent(\"next\",\"targetname\");a setorigin(point());report(8);}"
        "point(){report(2);wait .001;return (7,0,0);}",stack);
    require(t,gsc_start(t->vm),"live local before retirement");
    expect(t,0,2);
    s.retired=1;
    {
        uint64_t gen;
        require(t,gsc_r237_frame_begin(t->vm,2,&gen),"begin stale local");
        require(t,gsc_r237_run_current_bucket(t->vm,gen),"service stale local");
        require(t,!gsc_r237_advance_exclusive(t->vm,gen),"stale local accepted");
        require(t,t->count==1&&strstr(gsc_runtime_error(t->vm),"state receiver is stale or missing")!=NULL,
                "stale local dispatched");
        require(t,strstr(gsc_runtime_error(t->vm),"line 1: state receiver")!=NULL,
                "stale local checked at the wrong step");
        printf("%s stale local error=%s\n",name,gsc_runtime_error(t->vm));
        gsc_runtime_free(t->vm);gsc_program_free(t->program);
    }
    /* Both operands would fail. Their markers identify the first failure
     * independently of error text, at the same scheduler boundary. */
    for(int expr=0;expr<=1;expr++){
        order_prepare(&s,expr?
            "main(){x=receive(0) getattachmodelname(index(0));report(8);}\n"
            "receive(x){report(1);wait .001;return 3/x;}\n"
            "index(x){report(2);wait .001;return 4/x;}":
            "main(){receive(0) setorigin(point(0));report(8);}\n"
            "receive(x){report(1);wait .001;return 3/x;}\n"
            "point(x){report(2);wait .001;return 4/x;}",stack);
        require(t,gsc_start(t->vm),"start first failure");
        expect(t,0,first);
        order_error(t,2);
        require(t,strstr(gsc_runtime_error(t->vm),"line 3: division by zero")!=NULL,
                "wrong error location");
        require(t,strstr(gsc_runtime_error(t->vm),expr?"probe::index/":"probe::point/")!=NULL,
                "wrong failing child");
        require(t,t->count==1,"effect after first operand failed");
        printf("%s failure expr=%d emitted=%d error=%s\n",name,expr,t->output[0],gsc_runtime_error(t->vm));
        gsc_runtime_free(t->vm);gsc_program_free(t->program);
    }
}


/* The older direct profile permits a statement method, but cannot call a
 * script expression. Record the observable host reads in its two operands. */
typedef struct {
    OrderProbe s;
    int change,read;
} DirectOrder;
static int direct_get(void *context,const char *name,const char *key,GscEntityRef *ref,
                      int *found,char *error,size_t cap){
    DirectOrder *d=context;
    Trial *t=&d->s.t;
    int unit=!strcmp(name,"unit");
    (void)error;(void)cap;
    require(t,t->count<2&&!strcmp(key,"targetname")&&(unit||!strcmp(name,"position")),"direct lookup");
    t->output[t->count++]=unit?1:2;
    *ref=unit&&d->change&&d->read?alternate():owner;
    *found=1;
    return 1;
}
static int direct_origin(void *context,const GscEntityRef *ref,float point[3],char *error,size_t cap){
    DirectOrder *d=context;
    (void)error;(void)cap;
    require(&d->s.t,!d->read&&validate(context,ref),"direct point read");
    d->read=1;
    point[0]=7;point[1]=0;point[2]=0;
    return 1;
}
static void direct_order(void){
    const char *source="main(){getent(\"unit\",\"targetname\") setorigin(getent(\"position\",\"targetname\").origin);}";
    for(int change=0;change<=1;change++){
        DirectOrder d={0};
        Trial *t=&d.s.t;
        GscEntityHost entities={&d,direct_get,order_write,order_live};
        GscEntityAccessHost access={0};
        GscEntityControlHost controls={0};
        d.change=change;
        controls.user=&d;controls.setorigin=order_write;
        access.user=&d;access.getorigin=direct_origin;
        t->program=gsc_program_create_with_modules();
        require(t,t->program!=NULL,"create direct profile");
        require(t,gsc_module_compile(t->program,"probe",source,t->why,sizeof(t->why)),"parse direct profile");
        require(t,gsc_program_link_with_controls(t->program,"probe",t->why,sizeof(t->why)),"link direct profile");
        t->vm=gsc_runtime_new_with_controls(t->program,fog,NULL,&entities,&access,&controls,t->why,sizeof(t->why));
        require(t,t->vm&&!strcmp(gsc_runtime_executor_name(t->vm),"direct"),"select direct profile");
        require(t,gsc_start(t->vm),"run direct method");
        expect(t,0,2);expect(t,1,1);expect(t,2,7);
        require(t,d.read&&t->count==3&&d.s.slots[2]==(change?alternate().slot:owner.slot),"direct target");
        printf("Direct changed=%d effects=%d%d slot=%u\n",change,t->output[0],t->output[1],d.s.slots[2]);
        finish(t);
    }
}
