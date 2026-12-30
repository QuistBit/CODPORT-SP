int touchTrial,touchFault,touchGap;
int pointCase,pointFault,enemyTrial;
void compareRanks(void);
void comparePrior(void);
int sightTrial,loopFault,modelTrial,modelFault;
int wide,fault=2,variant,placedFlow;
int startNow(void){return placedFlow&&variant<6?1150:17050;}
#include "support.inc"
#include "g_cod1_actor_scripted_controller.h"
#include "g_cod1_actor_script_state.h"
const GscEntityLinkHost*G_Cod1EntityLinkHost(void);
const GscActorScriptedStartHost*G_Cod1ActorDirectStartHost(void);
const GscActorScriptedStartHost*G_Cod1ActorExplicitStopHost(void);
#include "gsc_host/g_cod1_select_thread_entities.inc"
#include "gsc_host/g_cod1_map_controller_bind.inc"
void runSelector(int ordinal);
static int association(void*u,const GscEntityTreeRequest*q,char*e,size_t c,GscEntityTreeCurrent cur,void*p){abort();}
static int entity(void*u,const GscEntityTreeRequest*q,char*e,size_t c,GscEntityTreeCurrent cur,void*p){abort();}
const GscActorScriptedPrefixHost *G_Cod1ActorScriptedPrefixHost(void);
const GscEntityFieldHost *G_Cod1ActorTrainingFieldHost(void);
static int direct(void*u,const GscActorScriptedPrefixRequest*q,char*e,size_t c,int(*cur)(void*),void*p){abort();}
static int stop(void*u,const GscActorScriptedPrefixRequest*q,char*e,size_t c,int(*cur)(void*),void*p){abort();}
const GscActorPresenceHost *G_Cod1ActorPresenceHost(void);
char ai[512],initScript[512];
static int initCalls,returns;
static int commits,preps,hooks,entries;
extern int validations,accepted,invokes,injected,mode;
int invoke(void*,const GscActorAnimationRequest*,char*,size_t,int(*)(void*),void*);
int validate(void*,const GscEntityRef*,uint64_t,int,char*,size_t,int(*)(void*),void*);
int liveActor(const GscEntityRef*,uint64_t);
void finish(void);
void exercise(const GscPlacedInitRun*);
int exercisePlaced(const GscActorBootstrapServices*,GscPlacedInitRun*,char*,size_t);
int observeReturn(void*,const GscPlacedInitReturnRequest*,char*,size_t,int(*)(void*),void*);
const GscActorLookHost *probeLook(void);
static int owner(const GscEntityRef*r,uint64_t serial){return MapCurrent(r->epoch)&&commits==1&&liveActor(r,serial);}
static int commit(void*u,const GscEntityScriptEntry*e,char*why,size_t cap){
    CHECK(!commits&&!strcmp(e->module,"aitype/probe")&&!strcmp(e->function,"main"));
    commits++;live=45;return owner(&e->entity,45);
}
static int prepare_actor(void*u,const GscEntityScriptEntry*e,GscEntityExecutionCertificate*out,char*why,size_t cap){
    CHECK(!preps&&owner(&e->entity,45));
    out->owner=e->entity;out->serial=45;out->current=owner;
    ++preps;return 1;
}
static GscPreparedEntityEntry placed;
static int construct(void*u,const GscActorBootstrapServices*api,char*why,size_t cap){
    GscPreparedEntityEntryHost native={NULL,commit,prepare_actor};
    GscPreparedEntityEntryRun result={0};
    memset(&placed,0,sizeof(placed));placed.entry.entity=ref;
    strcpy(placed.entry.module,"aitype/probe");strcpy(placed.entry.function,"main");
    CHECK(api->current(api->context));
    if(!api->construct_entity(api->context,&placed,&native,&result,why,cap))return 0;
    CHECK(result.stage==GSC_PREPARED_ENTRY_PREPARED&&!result.entry.task_serial);return 1;
}
static int boot(void*u,const GscActorBootstrapServices*api,char*why,size_t cap){
    GscEntityHookBootstrapEntry root={0};GscEntityHookBootstrapResult result={0};
    root.kind=GSC_HOOK_ROOT_GLOBAL;root.map_certificate=(GscMapExecutionCertificate){77,MapCurrent};
    strcpy(root.module,"maps/session_probe");strcpy(root.function,"seed");
    CHECK(api->current(api->context));
    if(!api->start_entity_hooks(api->context,&root,1,NULL,&result,why,cap))return 0;
    CHECK(result.attempted==1&&result.runs[0].status==GSC_ENTITY_ENTRY_RETURNED);hooks++;
    GscEntityExecutionCertificate certificate={0};GscEntityScriptRun run={0};
    certificate.owner=ref;certificate.serial=45;certificate.current=owner;
    entries++;
    int ok=api->enter_constructed_entity(api->context,&placed.entry,&certificate,&run,why,cap);
    if(!ok){char reason[512]={0};api->copy_error(api->context,reason,sizeof(reason));printf("entry refused %s %s\n",reason,why);}
    if(!ok)return 0;
    CHECK(run.status==GSC_ENTITY_ENTRY_RETURNED&&run.task_serial);
    GscPlacedInitRun trace={0};initCalls++;
    if(placedFlow){
        /* Use the same caller-owned copy as Cod1ActorPrefixRun. */
        GscActorBootstrapServices view=*api;
        CHECK(!api->storage_separate(api->context,api,sizeof(*api)));
        CHECK(api->storage_separate(api->context,&view,sizeof(view)));
        ok=exercisePlaced(&view,&trace,why,cap);
        if(ok)++returns;
        return ok;
    }
    ok=api->placed_init_initial(api->context,&ref,&certificate,&trace,why,cap);
    if(ok){
        CHECK(trace.entry_scope_released&&trace.entry.status==GSC_ENTITY_ENTRY_RETURNED&&trace.entry.task_serial&&
            trace.runtime_identity&&trace.catalog_identity&&trace.program_identity&&!trace.active_children);
        returns++;exercise(&trace);
    }
    return ok;
}
static int admission(uint64_t receipt){return receipt==37&&map_live&&validPlan;}
void publish(GscSession *,uint64_t,GscActorCatalogView);
void prepared(GscSession *,uint64_t,GscActorCatalogView);
static int trial;
static const char*leaves[5]={"pisser_pissidle","chess_standguy_thinktwitch","chess_sitguy_thinktwitch","chess_standguy_thinkidle","chess_sitguy_thinkidle"};
static const int ordinals[5]={914,918,927,919,928};
void runFrame(int ordinal,int n);
void exerciseMore(int ordinal,int terminal);
static void run(void){
    touchGap=trial==1?50:30;
    sizes[0]=input("../iteration-0418/human.atr",atr[0],sizeof(atr[0]));
    sizes[1]=input("../iteration-0418/other.atr",atr[1],sizeof(atr[1]));
    input("../iteration-0418/scripted.txt",init,sizeof(init));
    const char*nodes="setLookAtAnimNodes(%look_straight,%look_left,%look_right);";
    GscAnimationCatalog *a0=gsc_animation_catalog_parse("generic_human",atr[0],sizes[0],error,sizeof(error));
    GscAnimationCatalogEntry row;
    for(int k=0;k<5;k++){
        CHECK(a0&&gsc_animation_catalog_entry(a0,ordinals[k]-1,&row));
        CHECK(row.ordinal==ordinals[k]&&!row.flags&&!strcmp(row.name,leaves[k]));
    }
    gsc_animation_catalog_free(a0);
    snprintf(ai,sizeof(ai),"main(){level.a=self;} precache(){} spawner(){}");
    snprintf(initScript,sizeof(initScript),"#using_animtree(\"generic_human\");\nmain(){%s%s} worker(){self %s}",
        fault==2?"self ":fault==3?"self thread worker();":"",fault==2?nodes:"",nodes);
    char body[1400]={0},call[220]={0};
    if(trial)snprintf(call,sizeof(call),"level.a animscripted(\"sample\",(1,-2,3),(10,22,44),%%%s);",leaves[trial-1]);
    int size=snprintf(body,sizeof(body),"%sif (!isdefined(level.a.codeScripted[\"anim\"]) || "
        "!isdefined(level.a.codeScripted[\"origin\"]) || !isdefined(level.a.codeScripted[\"angles\"]) || "
        "!isdefined(level.a.codeScripted[\"root\"]) || level.a.codeScripted[\"notifyName\"] != \"sample\" || "
        "level.a.codeScripted[\"animMode\"] != \"normal\") { %s }",call,call);
    CHECK(size>=0&&size<sizeof(body));
    snprintf(source,sizeof(source),"#using_animtree(\"generic_human\");\nseed(){level.seed=41;}report(a,b,c,d,e,f,g,h,i,j){level.report=d;}main(){anim.println=::report;%s%slevel.end=1;level.a waittill(\"sample\",payload);seen=getent(payload,\"targetname\");wait 1;"
        "u=%%%s;v=%%%s;w=%%%s;xx=%%%s;yy=%%%s;}",variant>=6?"wait 0.05;":"",trial?body:"",leaves[0],leaves[1],leaves[2],leaves[3],leaves[4]);
    if(modelTrial){
        const char*start="level.a attach(\"xmodel/weapon_MP40\",\"tag_weapon_right\");"
            "level.a attach(\"xmodel/gear_german_helmet\",\"tag_helmet\");"
            "level.a attach(\"xmodel/gear_german_mp40_w\",\"tag_belt_frontleft\");"
            "level.a attach(\"xmodel/gear_german_load1_w\",\"tag_belt_backleft\");"
            "level.a attach(\"xmodel/gear_german_load2_w\",\"tag_belt_backright\");";
        const char*added=modelTrial==1?
            "level.a attach(\"xmodel/weapon_MP40\",\"tag_weapon_right\");"
            "level.a detach(\"xmodel/weapon_MP40\",\"tag_weapon_right\");":
            modelTrial==2?"level.a detach(\"xmodel/weapon_MP40\",\"tag_weapon_right\");":
            modelTrial==4?"level.a detachall();":
            "level.a detach(\"xmodel/weapon_MP40\",\"tag_weapon_right\");"
            "level.a attach(\"xmodel/weapon_MP40\",\"TAG_WEAPON_LEFT\");";
        if(modelFault==11)added="level.a detach(\"xmodel/weapon_MP40\",\"tag_weapon_left\");";
        if(modelFault==12)added="level.a attach(\"xmodel/weapon_MP40\",\"tag_weapon_right\");";
        char*where=strstr(source,"wait 1;");CHECK(where&&strlen(source)+strlen(start)+strlen(added)<sizeof(source));
        memmove(where+strlen(added),where,strlen(where)+1);
        memcpy(where,added,strlen(added));
        if(modelTrial!=1){
            where=strstr(source,"level.a animscripted(");CHECK(where);
            memmove(where+strlen(start),where,strlen(where)+1);
            memcpy(where,start,strlen(start));
        }
    }
    if(touchTrial&&touchTrial!=3){
        const char*start=touchTrial==4?"level.b=getent(\"brush\",\"targetname\");thread ta();thread tb();":
          "level.b=getent(\"brush\",\"targetname\");thread tb();thread ta();";
        const char*listeners=
          "tb(){level.b waittill(\"touch\",who); if(who!=level.a){q=getent(\"bad_touch\",\"targetname\");}"
          " q=getent(\"brush_ok\",\"targetname\"); wait 1;}"
          "ta(){level.a waittill(\"touch\",who); if(who!=level.b){q=getent(\"bad_touch\",\"targetname\");}"
          " q=getent(\"actor_ok\",\"targetname\"); wait 1;}";
        char*where=strstr(source,"level.a animscripted(");CHECK(where);
        CHECK(strlen(source)+strlen(start)+strlen(listeners)+1<sizeof(source));
        memmove(where+strlen(start),where,strlen(where)+1);
        memcpy(where,start,strlen(start));strcat(source,listeners);
    }
    int terminal=trial==3&&backend&&!wide;
    if(terminal){
        char*where=strstr(source,"wait 1;");CHECK(where);memset(where,' ',7);
    }
    if(wide){
        GscAnimationCatalog *cat=gsc_animation_catalog_parse("generic_human",atr[0],sizes[0],error,sizeof(error));
        size_t k;unsigned n=0;CHECK(cat);
        *strrchr(source,'}')=0;
        for(k=0;k<gsc_animation_catalog_count(cat)&&n<40;k++){
            GscAnimationCatalogEntry row;int len;size_t room=sizeof(source)-strlen(source);
            CHECK(gsc_animation_catalog_entry(cat,k,&row));
            if(!(row.flags&1)||strspn(row.name,"_abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")!=strlen(row.name)||
               (row.name[0]>='0'&&row.name[0]<='9'))continue;
            len=snprintf(source+strlen(source),room,"a=%%%s;",row.name);
            CHECK(len>0&&(size_t)len+2<room);n++;
        }
        gsc_animation_catalog_free(cat);CHECK(n==40);strcat(source,"}");
    }
    initCalls=returns=commits=preps=hooks=entries=0;mode=scenario;
#include "select.inc"
    GscSessionScriptRootsPlan roots={77,37,NULL,plan,"session_probe"};
    CHECK(gsc_session_select_script_roots(s,&roots,error,sizeof(error)));
    CHECK(gsc_session_select_map_source_float(s,error,sizeof(error)));
    GscSessionActorProgramPlan decl={77,37,NULL,plan,1,{"aitype/probe"}};
    CHECK(gsc_session_select_map_actor_program(s,&decl,error,sizeof(error)));
    CHECK(gsc_session_select_map_actor_animations(s,&an,error,sizeof(error)));
    CHECK(gsc_session_select_map_actor_look(s,probeLook(),error,sizeof(error)));
    CHECK(gsc_session_select_map_script_state(s,&st,error,sizeof(error)));
    CHECK(gsc_session_select_map_scripted_pair(s,&a,&b,error,sizeof(error)));
    GscActorScriptedStartHost z=*G_Cod1ActorExplicitStopHost();
    CHECK(gsc_session_select_map_scripted_stop(s,&z,error,sizeof(error)));
    CHECK(GscMapControllerBind(s,error,sizeof(error)));
    CHECK(gsc_session_prepare_program(s,"maps/session_probe.gsc",1,&id,error,sizeof(error)));
    GscActorCatalogView compiled=gsc_session_map_actor_catalog_view(s,id,37,selection.map_certificate,0);
    CHECK(compiled.source&&compiled.program&&compiled.declared==2077&&!compiled.instance);
    publish(s,id,compiled);
    GscMapExecutionCertificate cm={37,admission};
#include "admit.inc"
    if(modelTrial){
        extern const GscEntityMethodHost*G_Cod1ActorConstructorMethodHost(void);
        h.methods=*G_Cod1ActorConstructorMethodHost();
        if(modelFault){
            extern int FixtureMethod(void*,const GscEntityRef*,uint32_t,const GscStringCastValue*,int,char*,size_t);
            h.methods.invoke=FixtureMethod;
        }
    }
    h.construct=construct;h.placed_init_initial=1;
    if(placedFlow)h.placed_init_return=observeReturn;
    CHECK(gsc_session_admit_actor_bootstrap(s,id,&h,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(s,id,error,sizeof(error)));
    GscActorCatalogView liveView=gsc_session_map_actor_catalog_view(s,id,37,selection.map_certificate,1);
    CHECK(liveView.source==compiled.source&&liveView.program==compiled.program&&liveView.instance&&liveView.space);
    prepared(s,id,liveView);
    if(backend)CHECK(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
    CHECK(gsc_session_construct_actors(s,id,error,sizeof(error)));
    CHECK(commits==1&&preps==1&&!hooks&&!validations);
    int rc=gsc_session_start(s,id,startNow(),error,sizeof(error));
    GscSessionTiming timing;CHECK(gsc_session_timing(s,&timing));
    printf("vm=%d case=%d constructed=%d hooks=%d entries=%d init=%d returned=%d checks=%d accepted=%d invokes=%d injected=%d rc=%d state=%d reason=%s\n",
        backend,fault,commits,hooks,entries,initCalls,returns,validations,accepted,invokes,injected,rc,timing.state,error);
    CHECK(hooks==1&&entries==1&&initCalls==1&&returns==(!placedFlow||variant<10));
    CHECK(accepted==validations&&invokes==validations&&!timing.busy);
    CHECK(rc==(!placedFlow||variant<10)&&timing.state==(rc?GSC_SESSION_RUNNING:GSC_SESSION_FAILED));
    CHECK(reads==releases);
    int target=variant<6?1:2;
    for(int n=1;n<=target;n++){
        int id=trial&&n==target?ordinals[trial-1]:0;
        runFrame(id,n);
        runSelector(id);
    }
    finish();CHECK(gsc_session_destroy(s,error,sizeof(error)));
}
int refusal,stepFault,updateFault,endFault,worldFault,checkContacts;
int main(void){
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);
    compareRanks();comparePrior();puts("ranking end");
    scenario=3;
    placedFlow=1;
    for(int k=0;k<10;k++){
        worldFault=k+1;backend=k&1;wide=(k>>1)&1;trial=1+k%3;
        variant=(k&4)?7:5;run();
    }
    worldFault=0;
    for(int k=0;k<12;k++){
        backend=(k&1);wide=(k>>1)&1;trial=3;
        endFault=k+1;variant=((k&4)?7:5);run();
    }
    endFault=0;
    stepFault=0;
    for(int k=0;k<8;k++){
        backend=(k&1);wide=(k>>1)&1;trial=1+k%3;
        updateFault=k+1;variant=((k&4)?6:4)+1;
        run();
    }
    updateFault=0;
    for(int late=0;late<=1;late++)for(backend=0;backend<2;backend++)for(wide=0;wide<2;wide++)for(trial=0;trial<4;trial++){
        checkContacts=!!trial;variant=(late?7:5);run();checkContacts=0;
    }
    for(refusal=1;refusal<=8;refusal++){
        backend=(refusal-1)&1;wide=((refusal-1)>>1)&1;
        trial=1+((refusal-1)%3);variant=(refusal<5?4:6)+((wide+trial)&1);run();
    }
    refusal=0;
    for(int k=0;k<16;k++){
        backend=(k&1);wide=(k>>1)&1;trial=1+k%3;
        stepFault=k<8?-1:k-7;variant=((k&4)?6:4)+(stepFault>0);
        run();
    }
    stepFault=0;
    puts("controller contacts begin");
    for(checkContacts=2;checkContacts<=9;checkContacts++){
        int k=checkContacts-2;
        backend=k&1;wide=(k>>1)&1;trial=1;variant=5;run();
    }
    puts("controller sight begin");
    checkContacts=1;
    for(int k=0;k<12;k++){
        sightTrial=-(k+1);backend=k&1;wide=(k>>1)&1;trial=1+k%3;
        variant=((k/3)&1)?7:5;run();
    }
    for(sightTrial=1;sightTrial<=28;sightTrial++){
        int k=sightTrial-1;
        backend=k&1;wide=(k>>1)&1;trial=1;variant=5;run();
    }
    puts("controller loop begin");
    checkContacts=1;sightTrial=-1;
    for(backend=0;backend<2;backend++)for(wide=0;wide<2;wide++)for(int late=0;late<=1;late++){
        variant=late?7:5;
        for(trial=4;trial<=5;trial++)run();
    }
    for(loopFault=1;loopFault<=5;loopFault++)for(int j=0;j<3;j++){
        trial=j?j+3:2;
        backend=(loopFault+j)&1;wide=(loopFault>>1)&1;variant=((j+loopFault)&2)?7:5;run();
    }
    puts("controller attachment begin");loopFault=0;checkContacts=1;sightTrial=-1;
    for(int k=0;k<8;++k){
        backend=k&1;wide=(k>>1)&1;variant=(k&4)?7:5;
        for(int j=0;j<3;j++){
            trial=j?j+3:2;modelTrial=(trial==5?2:3);run();
        }
    }
    for(int k=0;k<4;k++){
        backend=(k>>1)&1;wide=k&1;variant=k&1?7:5;trial=5;modelTrial=k<2?1:4;run();
    }
    for(modelFault=1;modelFault<=16;++modelFault){
        int k=modelFault-1;
        backend=k&1;wide=(k>>1)&1;variant=(k&4)?7:5;
        trial=k%3==0?2:k%3==1?4:5;modelTrial=(modelFault==16?3:2);run();
    }
    puts("controller point begin");
    modelTrial=modelFault=loopFault=0;checkContacts=1;
    for(pointCase=1;pointCase<=12;pointCase++)for(int k=0;k<4;k++){
        sightTrial=pointCase==1?-7:-11;
        backend=k&1;wide=(k>>1)&1;variant=k&1?7:5;trial=1+k%3;
        run();
    }
    pointCase=2;sightTrial=23;
    for(pointFault=1;pointFault<=24;pointFault++){
        int k=pointFault-1;
        backend=k&1;wide=(k>>1)&1;variant=(k&4)?7:5;trial=1+k%3;
        run();
    }
    puts("controller enemy begin");
    pointCase=1;pointFault=0;
    for(enemyTrial=1;enemyTrial<=8;enemyTrial++){
        int k=enemyTrial-1;
        sightTrial=(k&1)?-8:-7;backend=(k>>1)&1;wide=(k>>2)&1;variant=(k&2)?7:5;trial=1;
        run();
    }
    puts("controller trigger begin");
    checkContacts=1;sightTrial=pointCase=pointFault=enemyTrial=touchFault=0;
    for(touchTrial=1;touchTrial<=4;touchTrial++){
        for(int k=0;k<8;k++){
            backend=k&1;wide=(k>>1)&1;variant=(k&4)?7:5;
            for(trial=1;trial<=5;trial++)run();
        }
    }
    puts("controller denial begin");
    for(touchFault=1;touchFault<=18;touchFault++){
        for(int k=0;k<2;k++){
            touchTrial=k?4:1;backend=k;wide=(k+touchFault)&1;variant=k?7:5;
            trial=1;run();
        }
    }
    puts("PASS 485");
    return 0;
}
