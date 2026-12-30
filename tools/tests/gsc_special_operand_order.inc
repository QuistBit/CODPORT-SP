/* Observe where VM expression evaluation ends and the selected GAME
 * getter protocol begins. No requests are forwarded outside this test. */
typedef struct {
    Trial t;
    int health;
    int model;
} SpecialOperands;
static void special_emit(void *ctx,int n){
    Trial *t=ctx;
    require(t,t->count<16,"too many special host events");
    t->output[t->count++]=n;
}
static int special_start(void *ctx,int now){
    special_emit(ctx,6);
    return now==0;
}
static int special_string(void *ctx,int now,const GscPrecacheStringEvent *event,char *err,size_t cap){
    (void)err;(void)cap;
    special_emit(ctx,8);
    return !now&&!strcmp(event->name,"token");
}
static int special_save_query(void *ctx,int now,GscSaveGameQuery *q,char *err,size_t cap){
    SpecialOperands *s=ctx;
    (void)err;(void)cap;
    if(q->kind==GSC_SAVE_GAME_PLAYER_HEALTH){
        special_emit(ctx,6);q->player_health=s->health;
    }else if(q->kind==GSC_SAVE_GAME_MAPNAME){
        special_emit(ctx,7);strcpy(q->text,"probe");
    }else return 0;
    return !now;
}
static int special_save_publish(void *ctx,int now,const GscSaveGameEvent *e,char *err,size_t cap){
    (void)err;(void)cap;
    special_emit(ctx,8);
    return !now&&!strcmp(e->filename,"autosave\\probe-take")&&
           !strcmp(e->description,"DESC")&&!strcmp(e->image,"image");
}
static int special_fx_query(void *ctx,int now,GscTagFxQuery *q,char *err,size_t cap){
    SpecialOperands *s=ctx;
    (void)err;(void)cap;
    if(now||q->index!=7||!validate(ctx,&q->entity))return 0;
    if(q->phase==GSC_TAG_FX_MODEL){
        special_emit(ctx,6);
        if(s->model){
            q->model_present=1;q->model_identity=21;strcpy(q->model_name,"body");
        }
    }else if(q->phase==GSC_TAG_FX_BONE){
        special_emit(ctx,7);
        if(q->model_identity!=21||strcmp(q->tag,"tag"))return 0;
        q->bone_index=2;
    }else return 0;
    return 1;
}
static int special_fx_publish(void *ctx,int now,const GscTagFxEvent *e,char *err,size_t cap){
    (void)err;(void)cap;
    special_emit(ctx,8);
    return !now&&validate(ctx,&e->entity)&&e->model_identity==21&&e->index==7&&!strcmp(e->token,"07tag");
}
static int special_weapon(void *ctx,const char *name,char output[128],char *err,size_t cap,
                          int (*current)(void *),void *lease){
    (void)err;(void)cap;
    if(strcmp(name,"weapon")||!current(lease))return 0;
    special_emit(ctx,8);
    strcpy(output,"model");
    return current(lease);
}
static void special_operands(int stack){
    static const struct { const char *name,*source; int args; const char *host; } cases[]={
        {"precache","precacheString(m(1,\"token\"),m(2,7));",2,"689"},
        {"empty","precacheString(m(1,\"\"),m(2,7));",2,"69"},
        {"weapon","w=getWeaponModel(m(1,\"weapon\"),m(2,\"ignored\"));if(w!=\"model\")report(0);",2,"89"},
        {"save","saveGame(m(1,\"take\"),m(2,&\"DESC\"),m(3,\"image\"),m(4,17));",4,"6789"},
        {"dead","saveGame(m(1,\"take\"),m(2,77),m(3,\"image\"),m(4,17));",4,"69"},
        {"tag","playFxOnTag(m(1,7),m(2,getent(\"probe\",\"targetname\")),m(3,\"tag\"));",3,"6789"},
        {"missing","playFxOnTag(m(1,7),m(2,getent(\"probe\",\"targetname\")),"
                   "m(3,getent(\"probe\",\"targetname\")));",3,"6"}
    };
    for(int k=0;k<(int)(sizeof(cases)/sizeof(cases[0]));k++){
        SpecialOperands s={0};
        Trial *t=&s.t;
        GscEntityHost entities={&s,lookup,record,validate};
        GscEntityAccessHost access={0};
        GscEntityControlHost controls={0};
        GscPrecacheStringHost strings={&s,special_start,special_string};
        GscSaveGameHost save={&s,special_save_query,special_save_publish};
        GscTagFxHost tag={&s,special_fx_query,special_fx_publish};
        GscWeaponModelHost weapon={&s,special_weapon};
        char module[1500];
        int n=snprintf(module,sizeof(module),"main(){%sreport(9);}m(n,x){report(n);return x;}\n%s",
                       cases[k].source,sink);
        require(t,n>0&&(size_t)n<sizeof(module),"special test source");
        s.health=k==4?0:100;s.model=k!=6;
        controls.user=&s;controls.setorigin=record;
        t->program=gsc_program_create_with_precache_string();
        require(t,t->program!=NULL,"special program");
        require(t,gsc_program_select_weapon_model_query(t->program),"select weapon query");
        require(t,gsc_module_compile(t->program,"probe",module,t->why,sizeof(t->why)),"special compile");
        require(t,gsc_program_link_with_precache_string(t->program,"probe",t->why,sizeof(t->why)),"special link");
        t->vm=gsc_runtime_new_with_precache_string(t->program,fog,NULL,&entities,&access,&controls,
            NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
            NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
            &save,&tag,NULL,&strings,t->why,sizeof(t->why));
        require(t,t->vm!=NULL,"special runtime");
        require(t,gsc_runtime_select_weapon_model(t->vm,&weapon),"enable weapon query");
        if(stack)require(t,gsc_runtime_select_stack_vm(t->vm,t->why,sizeof(t->why)),"special stack VM");
        if(s.model)require(t,gsc_start(t->vm),cases[k].name);
        else require(t,!gsc_start(t->vm)&&strstr(gsc_runtime_error(t->vm),"entity with no model"),
                     "model check must precede tag conversion");
        for(int j=0;j<cases[k].args;j++)expect(t,j,cases[k].args-j);
        for(int j=0;cases[k].host[j];j++)expect(t,cases[k].args+j,cases[k].host[j]-'0');
        require(t,t->count==cases[k].args+(int)strlen(cases[k].host),"extra special operation");
        printf("%s special %s ",stack?"Stack":"Results",cases[k].name);
        for(int j=0;j<t->count;j++)printf("%d",t->output[j]);
        putchar('\n');
        if(s.model)finish(t);
        else{gsc_runtime_free(t->vm);gsc_program_free(t->program);}
    }
}
