/* Optional installed-module case. The test runner supplies the shared
 * lookup, VM diagnostics, calendar and prediction host. Read one entire
 * local script as data. The clip, actor and catalog here are synthetic. */
#include <io.h>
#include <fcntl.h>
extern int R243ProgramSelectFlaggedAll(GscProgram*);
extern int R243RuntimeSelectFlaggedAll(GscRuntime*);
static GscAnimationCatalog*def;
int animation_invoke(void*u,const GscActorAnimationRequest*q,char*why,size_t n,
 int(*current)(void*),void*ctx);
static char module[32768];
int predicted_origin(void*,const GscEntityRef*,float*,char*,size_t);
int predicted_angles(void*,const GscEntityRef*,float*,char*,size_t);
static int actor_live(const GscEntityRef*e,uint64_t serial){return same(e,&actor)&&serial==19;}
static int resolve(void*u,const GscEntityRef*e,GscEntityExecutionCertificate*out,char*why,size_t n){
 if(!same(e,&actor))return 0;
 out->owner=actor;out->serial=19;out->current=actor_live;return 1;
}
static int unused_tree(void*u,const GscEntityTreeRequest*q,char*why,size_t n,GscEntityTreeCurrent f,void*ctx){abort();return 0;}
static int presence_current(void*u,const GscEntityRef*e,uint64_t serial){return actor_live(e,serial);}
static int presence_read(void*u,const GscEntityRef*e,uint64_t*serial,char*why,size_t n){
 if(!same(e,&actor))return 0;
 *serial=19;return 1;
}
static GscActorPresenceHost presence={NULL,presence_read,presence_current};
extern GscActorCatalogView R232MapValidationData(const GscRuntime*,const GscAnimationCatalog*,
 GscMapExecutionCertificate,const GscEntityRef*,int(*)(void*),void*,const GscActorPresenceHost*,
 uint64_t,const GscActorAnimationRequest*);
static int animation_validate(void*u,const GscEntityRef*e,uint64_t id,int32_t now,char*why,size_t n,
 int(*current)(void*),void*ctx){
 Trial*t=u;
 if(!current(ctx)||!same(e,&actor))return 0;
 GscMapExecutionCertificate map={77,map_current};
 GscActorCatalogView view=R232MapValidationData(t->vm,def,map,e,current,ctx,&presence,19,NULL);
 return view.source&&view.instance==id&&current(ctx)==1;
}
static void start(Trial*t,int stack,int composed,const char*main){
    GscEntityHost entities={t,lookup,record,alive};
    GscEntityAccessHost access={NULL,NULL,predicted_origin,predicted_angles,NULL};
    GscEntityControlHost controls={0};
    GscMapExecutionCertificate map={77,map_current};
    memset(t,0,sizeof(*t));
    controls.user=t;controls.setorigin=record;
    t->program=gsc_program_create_with_dynamic_randomfloat();
    check(t,t->program!=NULL,"program");

    GscProgram*g=t->program;
    const char*atr="initial\nidle\nmarker\n";
    GscMapAnimationNames names={0};
    GscMapAnimationNamespaceSelection resources={0};
    GscActorAnimationHost h={t,animation_validate,animation_invoke};
    strcpy(names.names[0],"generic_human");names.count=1;
    def=gsc_animation_catalog_parse("generic_human",atr,strlen(atr),t->why,sizeof(t->why));
    resources.map_certificate=map;resources.catalogs[0]=def;
    check(t,def&&gsc_program_select_anim_data(g)&&
       gsc_program_select_map_animation_namespace(g,&names)&&
       gsc_program_select_entity_tree(g)&&gsc_program_select_actor_presence(g)&&
       gsc_program_select_map_actor_animations(g)&&R243ProgramSelectFlaggedAll(g)&&
       gsc_program_select_r233_owned_numeric_delete(g)&&gsc_program_select_r238_array_value_cow(g),"animation program");

    check(t,gsc_program_select_actor_method(g),"actor method profile");

    check(t,gsc_program_select_endon(g)&&gsc_program_select_waittillmatch(g)&&
          gsc_program_select_owned_wait_delivery(g)&&gsc_program_select_r237_frame_buckets(g)&&
          gsc_program_select_r243_thread_start(g)&&gsc_program_select_r243_same_bucket_wait(g),"program options");

    check(t,gsc_module_compile(g,"animscripts/predict",module,t->why,sizeof(t->why)),"predict");
    check(t,gsc_module_compile(g,"maps/caller",main,t->why,sizeof(t->why)),"caller");
    check(t,gsc_module_compile(g,"shared/record",
          "preload(){}emit(i){e=getent(\"actor\",\"targetname\");e setorigin((i,0,0));}",
          t->why,sizeof(t->why)),"record");
    check(t,gsc_program_link_with_dynamic_randomfloat(g,"maps/caller",t->why,sizeof(t->why)),"link");
    t->vm=gsc_runtime_new_with_dynamic_randomfloat(g,fog,NULL,&entities,&access,&controls,
        NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
        NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
        NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,t->why,sizeof(t->why));
    check(t,t->vm!=NULL,"runtime");

    GscRuntime*r=t->vm;
    GscEntityTreeHost tree={NULL,unused_tree};
    check(t,gsc_runtime_select_anim_data(r,&map)&&
       gsc_runtime_select_map_animation_namespace(r,&resources)&&
       gsc_runtime_select_entity_tree(r,&tree)&&gsc_runtime_select_actor_presence(r,&presence)&&
       gsc_runtime_select_map_actor_animations(r,&h)&&R243RuntimeSelectFlaggedAll(r)&&
       gsc_runtime_select_sparse_numeric_arrays(r)&&gsc_runtime_select_r238_array_value_cow(r)&&
       gsc_runtime_select_r233_owned_numeric_delete(r),"animation runtime");

    check(t,gsc_runtime_select_endon(r)&&gsc_runtime_select_waittillmatch(r)&&
          gsc_runtime_select_owned_wait_delivery(r)&&gsc_runtime_select_r237_frame_buckets(r)&&
          gsc_runtime_select_r243_thread_start(r)&&gsc_runtime_select_r243_same_bucket_wait(r),"runtime options");
    if(stack)check(t,gsc_runtime_select_stack_vm(r,t->why,sizeof(t->why)),"stack");

    GscActorMethodHost host={NULL,prediction_call};
    check(t,gsc_runtime_select_actor_method(r,&host),"actor method host");

    GscThreadEntityAuthorityHost authority={NULL,resolve};
    check(t,gsc_runtime_select_r243_thread_entities(r,&authority),"thread authority");
    prediction_start(r);
    if(composed){
        GscResourceBootstrapEntry entry={"shared/record","preload",map};
        GscResourceBootstrapResult result;
        check(t,gsc_start_resource_hooks(r,&entry,1,&result,t->why,sizeof(t->why))&&
              result.attempted==1,"resource bootstrap");
        check(t,gsc_start_composed_map_after_bootstrap(r,&map,current,t),"composed start");
    }else check(t,gsc_start_with_map(r,&map,current,t),"start");
}

void prepare_tick(int);
extern int prediction_move,after_preload,installed;
static void exercise(int stack,int composed){
    Trial t;
    char main[768];
    const char*call=installed==1?
       "done=e animscripts\\predict::tumbleWall(\"saved\");if(done)shared\\record::emit(31);":
       "done=e animscripts\\predict::stumbleWall(.125);if(!done)shared\\record::emit(31);";
    int size=snprintf(main,sizeof(main),
       "#using_animtree(\"generic_human\");main(){clip=%%marker;e=getent(\"actor\",\"targetname\");"
       "e BeginPrediction();e animscripts\\predict::start();%s"
       "e EndPrediction();e animscripts\\predict::playback();e animscripts\\predict::end();"
       "shared\\record::emit(32);}",call);
    assert(size>0&&size<sizeof(main));
    after_preload=composed;
    start(&t,stack,composed,main);
    for(int i=1;i<=4;i++){prepare_tick(50*i);bucket(&t,50*i);}
    expect(&t,0,31);expect(&t,1,32);
    prediction_finish();
    finish(&t,2);
    gsc_animation_catalog_free(def);
}
int main(void){
    assert(_setmode(_fileno(stdin),_O_BINARY)>=0);
    size_t n=fread(module,1,sizeof(module),stdin);
    assert(n&&n<sizeof(module)&&!ferror(stdin));
    module[n]=0;
    for(installed=1;installed<=2;installed++)
        for(prediction_move=0;prediction_move<=1;prediction_move++)
            for(int stack=0;stack<=1;stack++)
                for(int composed=0;composed<=1;composed++)exercise(stack,composed);
    puts("PASS 16 installed GSC chains: stumbleWall and tumbleWall, marker, empty wake, end, rollback, playback");
    return 0;
}
