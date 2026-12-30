#include "support.inc"
static int association(void*u,const GscEntityTreeRequest*q,char*e,size_t c,GscEntityTreeCurrent cur,void*p){abort();}
static int entity(void*u,const GscEntityTreeRequest*q,char*e,size_t c,GscEntityTreeCurrent cur,void*p){abort();}
static int prefix(void*u,const GscActorScriptedPrefixRequest*q,GscEntityExecutionCertificate*out,int*admit,char*e,size_t c,int(*cur)(void*),void*p){abort();}
static int direct(void*u,const GscActorScriptedPrefixRequest*q,char*e,size_t c,int(*cur)(void*),void*p){abort();}
static int stop(void*u,const GscActorScriptedPrefixRequest*q,char*e,size_t c,int(*cur)(void*),void*p){abort();}
static int ActorScriptClassify(void *u,const GscEntityRef *q,const char *name,char *e,size_t cap){abort();}
static int ActorTrainingRead(void *u,const GscEntityRef *q,const char *name,GscStringCastValue *out,char *e,size_t cap){abort();}
static int ActorScriptFieldWrite(void *u,const GscEntityRef *q,const char *name,const GscStringCastValue *v,char *e,size_t cap){abort();}
static int boot(void*u,const GscActorBootstrapServices*api,char*why,size_t cap){abort();}
static int admission(uint64_t receipt){return receipt==37&&map_live&&validPlan;}
void publish(GscSession *,uint64_t,GscActorCatalogView);
void prepared(GscSession *,uint64_t,GscActorCatalogView);
static void run(void){
    sizes[0]=input("../iteration-0418/human.atr",atr[0],sizeof(atr[0]));
    sizes[1]=input("../iteration-0418/other.atr",atr[1],sizeof(atr[1]));
    input("../iteration-0418/scripted.txt",init,sizeof(init));
    strcpy(source,"#using_animtree(\"generic_human\");\nmain(){wait 0.05;}");
    if(scenario){
        GscAnimationCatalog *cat=gsc_animation_catalog_parse("generic_human",atr[0],sizes[0],error,sizeof(error));
        size_t k;unsigned n=0;CHECK(cat);
        *strrchr(source,'}')=0;
        for(k=0;k<gsc_animation_catalog_count(cat)&&n<40;k++){
            GscAnimationCatalogEntry row;int len;size_t room=sizeof(source)-strlen(source);
            CHECK(gsc_animation_catalog_entry(cat,k,&row));
            if(row.flags&1||strspn(row.name,"_abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")!=strlen(row.name)||
               (row.name[0]>='0'&&row.name[0]<='9'))continue;
            len=snprintf(source+strlen(source),room,"a=%%%s;",row.name);
            CHECK(len>0&&(size_t)len+2<room);n++;
        }
        gsc_animation_catalog_free(cat);CHECK(n==40);strcat(source,"}");
    }
#include "select.inc"
    CHECK(gsc_session_select_map_source_float(s,error,sizeof(error)));
    GscSessionActorProgramPlan decl={77,37,NULL,plan,1,{"aitype/probe"}};
    CHECK(gsc_session_select_map_actor_program(s,&decl,error,sizeof(error)));
    CHECK(gsc_session_select_map_actor_animations(s,&an,error,sizeof(error)));
    CHECK(gsc_session_select_map_script_state(s,&st,error,sizeof(error)));
    CHECK(gsc_session_select_map_scripted_pair(s,&a,&b,error,sizeof(error)));
    GscActorScriptedStartHost z={s,stop};
    CHECK(gsc_session_select_map_scripted_stop(s,&z,error,sizeof(error)));
    CHECK(gsc_session_prepare_program(s,"diagnostic/tree.gsc",1,&id,error,sizeof(error)));
    GscActorCatalogView compiled=gsc_session_map_actor_catalog_view(s,id,37,selection.map_certificate,0);
    CHECK(compiled.source&&compiled.program&&compiled.declared==2077&&!compiled.instance);
    publish(s,id,compiled);
    GscMapExecutionCertificate cm={37,admission};
#include "admit.inc"
    CHECK(gsc_session_admit_actor_bootstrap(s,id,&h,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(s,id,error,sizeof(error)));
    GscActorCatalogView liveView=gsc_session_map_actor_catalog_view(s,id,37,selection.map_certificate,1);
    CHECK(liveView.source==compiled.source&&liveView.program==compiled.program&&liveView.instance&&liveView.space);
    CHECK(scenario?(liveView.nodes>32&&!liveView.rows_available):(liveView.nodes<=32&&liveView.rows_available));
    prepared(s,id,liveView);
    CHECK(reads==releases);
    CHECK(gsc_session_destroy(s,error,sizeof(error)));
}
int main(void){run();scenario=1;run();return 0;}
