/* Synthetic GSC program, two VM implementations. Real GAME deletion host
 * matching the shipping selectors. Only the name lookup is a test observer. */
#include "entity-setup.inc"
static GscEntityRef newborn;
static int reused_now,log_count,observer[12],emit_at;
static int observe_item(void*unused,const char*n,const char*k,GscEntityRef*out,
                        int*found,char*msg,size_t cap){
    assert(!strcmp(k,"targetname"));
    *found=0;
    if(!strcmp(n,"held")){
        const GscEntityRef *q=reused_now?&newborn:&target;
        if(EntityValidate(NULL,q)){*out=*q;*found=1;}
        return 1;
    }
    assert(log_count<10);
    int val=atoi(n);
    assert(val>0&&val<900);
    if(val>=60)assert(!EntityValidate(NULL,&target)&&!G_Cod1ItemLifecycleOwns(&target));
    observer[log_count++]=val;
    emit_at=level.time;
    return 1;
}
static int no_spawn(void*u,const GscActorSpawnRequest*r,GscActorSpawnTicket*t,int*c,char*m,size_t z){abort();}
static int no_finish(void*u,const GscActorSpawnTicket*t,int q,char*m,size_t z){abort();}
static int no_fog(void*u,const GscFogEvent*r){abort();}
static const char program_text[]=
 "main(){e=getent(\"held\",\"targetname\");e.keep[0]=401;level.kept=e.keep;"
 "thread listener();thread canceled();thread remove();wait .10;"
 "if(isdefined(e))emit(\"910\");else emit(\"81\");"
 "fresh=getent(\"held\",\"targetname\");"
 "if(!isdefined(fresh))emit(\"911\");else if(fresh==e)emit(\"912\");"
 "else if(isdefined(fresh.keep))emit(\"913\");else emit(\"82\");"
 "if(level.kept[0]==401)emit(\"83\");else emit(\"914\");}"
 "listener(){e=getent(\"held\",\"targetname\");e waittill(\"death\");emit(\"70\");"
 "if(isdefined(e))emit(\"915\");else emit(\"71\");}"
 "canceled(){e=getent(\"held\",\"targetname\");e endon(\"death\");wait .10;emit(\"916\");}"
 "remove(){wait .05;e=getent(\"held\",\"targetname\");e delete();emit(\"60\");}"
 "emit(n){unused=getent(n,\"targetname\");}";
#define PROVE(x) do{if(!(x)){fprintf(stderr,"VM line %d %s %s %s\n",__LINE__,#x,why,r?gsc_runtime_error(r):"");exit(1);}}while(0)
static void run_vm(int stack,int attach){
    char why[1024]={0};
    GscProgram*g=gsc_program_create_with_names();
    GscRuntime*r=NULL;
    GscEntityHost names=*G_Cod1EntityHost();
    const GscActorSpawnHost no_actor={NULL,no_spawn,no_finish};
    names.lookup=observe_item;
    desired=attach%2?13:0;
    log_count=reused_now=emit_at=0;
    setup_item(14,1,attach);
    int before=unlinks;
    PROVE(g&&gsc_program_select_endon(g)&&gsc_program_select_entity_operations(g));
    PROVE(gsc_program_select_delete_transactions(g));
    PROVE(gsc_module_compile(g,"maps/probe",program_text,why,sizeof(why)));
    PROVE(gsc_program_link_with_names(g,"maps/probe",why,sizeof(why)));
    r=gsc_runtime_new_with_names(g,no_fog,NULL,&names,G_Cod1EntityAccessHost(),
        G_Cod1EntityControlHost(),G_Cod1EntityCollectionHost(),G_Cod1EntityPredicateHost(),
        &no_actor,why,sizeof(why));
    PROVE(r);
    PROVE(gsc_runtime_select_endon(r));
    PROVE(gsc_runtime_select_entity_operations(r,G_Cod1EntityDeleteHost()));
    PROVE(gsc_runtime_select_delete_transactions(r,G_Cod1EntityDeleteTransactionHost()));
    if(stack)PROVE(gsc_runtime_select_stack_vm(r,why,sizeof(why)));
    PROVE(gsc_start(r));
    PROVE(gsc_active_threads(r)==4&&!log_count&&EntityDeleteEligible(&target));
    level.time+=50;
    int accepted=gsc_advance(r,50);
    gentity_t*e=g_entities+target.slot;
    printf("flow stack=%d attach=%d rc=%d unlink=%d live=%d item=%d notices=%d",
        stack,attach,accepted,unlinks-before,e->inuse,G_Cod1ItemLifecycleOwns(&target),log_count);
    PROVE(unlinks-before==1);
#if PRIOR
    PROVE(!accepted&&strstr(gsc_runtime_error(r),"delete transaction refused: R204 delete"));
    PROVE(!e->r.linked&&e->inuse&&G_Cod1ItemLifecycleOwns(&target)&&!log_count);
    printf(" prior-refusal\n");
#else
    PROVE(accepted&&!e->r.linked&&!e->inuse&&!G_Cod1ItemLifecycleOwns(&target));
    PROVE(log_count==3&&observer[0]==60&&observer[1]==70&&observer[2]==71&&emit_at==level.time);
    PROVE(gsc_active_threads(r)==1);
    PROVE(G_Cod1EntityDeleteRetiredIdentity(&target,NULL));
    G_InitGentity(e);e->health=734;replacement=*e;
    PROVE(G_Cod1EntityCapture(e,&newborn)&&newborn.generation!=target.generation);
    reused_now=1;
    level.time+=50;
    PROVE(gsc_advance(r,100));
    PROVE(log_count==6&&observer[3]==81&&observer[4]==82&&observer[5]==83&&emit_at==level.time);
    PROVE(!gsc_active_threads(r)&&!memcmp(&replacement,e,sizeof(*e))&&EntityValidate(NULL,&newborn));
    PROVE(!EntityValidate(NULL,&target));
    printf(" t50=%d,%d,%d t100=%d,%d,%d active=%d\n",observer[0],observer[1],observer[2],
           observer[3],observer[4],observer[5],gsc_active_threads(r));
#endif
    gsc_runtime_free(r);gsc_program_free(g);
}
int main(void){
    cwTableHost_t reader={&readcount,registry_current,registry_list,registry_read};
    _set_error_mode(_OUT_TO_STDERR);
    setvbuf(stdout,NULL,_IONBF,0);dllEntry(engine);
    assert(_setmode(_fileno(stdin),_O_BINARY)!=-1);
    assert(CW_LoadOriginalTable(&reader)==48&&readcount==48);
    for(int stack=0;stack<2;++stack)for(int pose=0;pose<6;++pose)run_vm(stack,pose);
    printf("PASS deletion VM cases=12\n");
    return 0;
}
