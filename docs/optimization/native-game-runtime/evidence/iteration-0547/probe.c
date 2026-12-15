/* Actual GAME allocation, SP_trigger_damage, collection and Session authority.
 * The engine replies to cvar, inline model and link calls in this process. */
#define G_Cod1DirectFogVisibility TestFog
#include "g_cod1_entity_host.c"
#include <assert.h>
#include <stdio.h>
#include <stdarg.h>
#include "sample.h"
#include "g_cod1_actor_thread_authority.h"
extern void dllEntry(int (QDECL *)(int,...));
extern void birth(gentity_t *);
extern void enable_map(int);
extern int admitted(const GscEntityRef*);
extern void revoke_record(unsigned);
extern int G_Cod1DamageTriggerThreadCurrent(const GscEntityRef*,uint64_t);
static int binds,links,native,mutation,early,pass,refused,recycles,retired;
static char labels[1024][16],models[1024][16];
static GscEntityRef selected;
static const Row*chosen;
static GscEntityExecutionCertificate saved;
qboolean TestFog(cod1DirectFogVisibility_t*out){abort();}
static int QDECL engine(int op,...){
    va_list ap;va_start(ap,op);int rc=0;
    switch(op){
    case G_CVAR_VARIABLE_INTEGER_VALUE:{
        const char*name=va_arg(ap,const char*);
        if(!strcmp(name,"g_cod1GscEntityTest"))rc=43;
        else if(!strcmp(name,"g_cod1GscTest")||!strcmp(name,"g_cod1GscTrainingGrenades"))rc=1;
        else if(!strcmp(name,"g_cod1GscNativeThreads"))rc=native;
        else if(strcmp(name,"savegame_loading")){fprintf(stderr,"unexpected cvar %s\n",name);abort();}
        break;}
    case G_SET_BRUSH_MODEL:{
        gentity_t*t=va_arg(ap,gentity_t*);
        const char*n=va_arg(ap,const char*);
        GscEntityRef r;
        assert(G_Cod1EntityCapture(t,&r)&&t->model==n&&n[0]=='*');
        assert(!admitted(&r)&&!G_Cod1DamageTriggerThreadCurrent(&r,r.generation));
        ++early;++binds;t->s.modelindex=atoi(n+1);t->r.bmodel=qtrue;
        if(mutation==1)G_Cod1EntityBorn(t);
        if(mutation==2)t->r.bmodel=qfalse;
        break;}
    case G_LINKENTITY:{
        gentity_t*t=va_arg(ap,gentity_t*);
        GscEntityRef r;assert(G_Cod1EntityCapture(t,&r));
        t->r.linked=qtrue;assert(!admitted(&r)&&!G_Cod1DamageTriggerThreadCurrent(&r,r.generation));
        ++early;++links;
        if(mutation==3)G_Cod1EntityBorn(t);
        if(mutation==4)t->r.linked=qfalse;
        if(mutation==5)t->s.modelindex++;
        break;}
    case G_UNLINKENTITY:va_arg(ap,gentity_t*)->r.linked=qfalse;break;
    case G_MILLISECONDS:rc=125;break;
    case G_PRINT:case G_ERROR:fprintf(stderr,"op %d %s\n",op,va_arg(ap,const char*));abort();
    default:fprintf(stderr,"unexpected op %d\n",op);abort();}
    va_end(ap);return rc;
}
static void reset(int mode){
    dllEntry(engine);native=mode;
    enable_map(1);g_gametype.integer=GT_SINGLE_PLAYER;
    memset(g_entities,0,sizeof(g_entities));memset(&level,0,sizeof(level));
    level.maxclients=1;level.clients=g_clients;level.gentities=g_entities;level.num_entities=MAX_CLIENTS;
    level.time=5000;level.previousTime=4950;level.framenum=100;
    G_Cod1EntityMapBegin();
    level.spawning=qtrue;mutation=0;
}
static void ready(void){
    level.numSpawnVars=0;level.spawning=qfalse;G_Cod1EntityMapReady();
}
static gentity_t* spawn_row(const Row*r){
    unsigned id=r->slot;
    gentity_t*t=g_entities+id;
    assert(MAX_CLIENTS==128&&id>=MAX_CLIENTS&&id<ENTITYNUM_WORLD&&!t->inuse);
    if(id>=(unsigned)level.num_entities)level.num_entities=id+1;
    memset(t,0,sizeof(*t));t->s.number=id;t->inuse=qtrue;G_Cod1EntityBorn(t);
    t->classname="trigger_damage";t->spawnflags=r->flags;
    sprintf(labels[id],"c%d",r->group);if(r->group)t->targetname=labels[id];
    sprintf(models[id],"*%d",r->model);t->model=models[id];
    float wait;char text[48];memcpy(&wait,&r->wait,4);sprintf(text,"%.9g",wait);
    level.numSpawnVars=1;level.spawnVars[0][0]="wait";level.spawnVars[0][1]=text;
    birth(t);level.numSpawnVars=0;level.spawnVars[0][0]=level.spawnVars[0][1]=NULL;
    return t;
}
static int resolve(const GscEntityRef*r,GscEntityExecutionCertificate*cert){
    const GscThreadEntityAuthorityHost*host=G_Cod1ScriptThreadAuthorityHost();
    char error[256]={0};return host->resolve(host->user,r,cert,error,sizeof(error));
}
static int live(const GscEntityExecutionCertificate*c){
    return c->current(&c->owner,c->serial);
}
static void verify(const Row*r){
    GscEntityRef ref,other;
    GscEntityExecutionCertificate c;
    gentity_t*t=g_entities+r->slot;
    assert(G_Cod1EntityCapture(t,&ref)&&admitted(&ref));
    assert(!memcmp(&t->wait,&r->wait,4)&&r->model==t->s.modelindex&&r->flags==t->spawnflags);
    assert(resolve(&ref,&c)&&c.current==G_Cod1DamageTriggerThreadCurrent&&
        c.serial==ref.generation&&!memcmp(&c.owner,&ref,sizeof(ref))&&live(&c));
    ++pass;other=ref;other.generation++;
    assert(!c.current(&ref,0)&&!c.current(&other,other.generation)&&!c.current(&ref,c.serial+1));
    other=ref;other.epoch++;assert(!c.current(&other,c.serial));
    other=ref;other.slot=MAX_GENTITIES;assert(!c.current(&other,c.serial));refused+=5;
#define CHECK_REVOKE(x,y) do{x;assert(!live(&c));y;assert(live(&c));++refused;}while(0)
    CHECK_REVOKE(t->client=g_clients,t->client=NULL);
    CHECK_REVOKE(t->s.modelindex++,t->s.modelindex--);
    CHECK_REVOKE(t->classname="script_brushmodel",t->classname="trigger_damage");
    CHECK_REVOKE(t->r.linked=0,t->r.linked=1);
    CHECK_REVOKE(t->r.bmodel=0,t->r.bmodel=1);
    CHECK_REVOKE(t->r.contents=0,t->r.contents=CONTENTS_TRIGGER);
    CHECK_REVOKE(t->inuse=0,t->inuse=1);
    CHECK_REVOKE(level.spawning=1,level.spawning=0);
    CHECK_REVOKE(level.restarted=1,level.restarted=0);
    CHECK_REVOKE(enable_map(0),enable_map(1));
    CHECK_REVOKE(cod1EntityReady=0,cod1EntityReady=1);
    CHECK_REVOKE(cod1EntityRetired[ref.slot]=1,cod1EntityRetired[ref.slot]=0);
    t->targetname=NULL;assert(live(&c));t->targetname=r->group?labels[r->slot]:NULL;
    t->health++;assert(live(&c));t->health--;
    saved=c;
#undef CHECK_REVOKE
}
static void finish_map(void){
    G_Cod1EntityMapEnd();assert(!live(&saved));++retired;
}
int validate(const GscEntityRef*r){return EntityValidate(NULL,r);}
const GscEntityCollectionHost* collection(void){return G_Cod1EntityCollectionHost();}
const GscThreadEntityAuthorityHost* authority(void){return G_Cod1ScriptThreadAuthorityHost();}
void put_time(int now){level.previousTime=level.time;level.time=now;}
static int eligible(const Row*r){return native||!r->flags||r->flags==3;}
int load_map(int idx,int mode){
    int i,n=0;
    reset(mode);
    for(i=0;i<NROW;i++)if(rows[i].map==idx&&eligible(&rows[i])){
        gentity_t*t=spawn_row(&rows[i]);GscEntityRef ref;GscEntityExecutionCertificate tmp;
        assert(G_Cod1EntityCapture(t,&ref)&&!resolve(&ref,&tmp));++n;
    }
    ready();return n;
}
int compare_group(int j){
    const Group*g=groups+j;GscEntityRef out[1024];
    char key[64],err[256]={0};int i=0,k=0;size_t n=1111;
    sprintf(key,"c%d",g->group);
    assert(collection()->lookup_array(NULL,key,"targetname",out,1024,&n,err,sizeof(err)));
    for(i=0;i<NROW;i++)if(rows[i].map==g->map&&rows[i].group==g->group&&eligible(&rows[i])){
        GscEntityRef r;GscEntityExecutionCertificate c;
        assert(G_Cod1EntityCapture(g_entities+rows[i].slot,&r)&&k<n&&!memcmp(&r,out+k,sizeof(r)));
        assert(resolve(&r,&c)&&live(&c));
        if(!k){selected=r;saved=c;chosen=rows+i;}
        ++k;
    }
    assert(k==n&&(!native||k==g->count));
    if(n>1){
        size_t sentinel=7000;GscEntityRef prev=*out;
        assert(!collection()->lookup_array(NULL,key,"targetname",out,n-1,&sentinel,err,sizeof(err)));
        assert(sentinel==7000&&!memcmp(&prev,out,sizeof(prev)));
    }
    return k;
}
void change_owner(int action){
    if(action==1){
        GscEntityRef replacement;
        const Row*r=chosen;
        GscEntityExecutionCertificate c;
        assert(r&&live(&saved));G_FreeEntity(g_entities+selected.slot);
        assert(!live(&saved)&&!G_Cod1EntitySameAllocation(&selected));
        level.spawning=1;gentity_t*t=spawn_row(r);level.spawning=0;
        assert(G_Cod1EntityCapture(t,&replacement)&&replacement.generation!=selected.generation);
        assert(!live(&saved)&&resolve(&replacement,&c)&&live(&c));++recycles;
    }else if(action==2)revoke_record(selected.slot);
    else if(action==3)g_entities[selected.slot].s.modelindex++;
    else if(action==4)g_entities[selected.slot].targetname=NULL;
    if(action)assert(live(&saved)==(action==4));
}
void end_run(void){G_Cod1EntityMapEnd();}
void census(void){
    int i,j,m,origs=0,sets=0,matched=0,legacy=0;
    for(m=1;m>=0;--m)for(i=0;i<33;i++){
        int n=load_map(i,m);
        if(n){
            for(j=0;j<NROW;j++)if(rows[j].map==i&&eligible(&rows[j]))verify(&rows[j]);
            for(j=0;j<NGROUP;j++)if(groups[j].map==i){
                int got=compare_group(j);
                if(m){++sets;matched+=got;}
            }
            if(m)origs+=n;else legacy+=n;
            finish_map();
        }else end_run();
    }
    for(i=1;i<=5;i++){
        GscEntityRef r;GscEntityExecutionCertificate c;
        reset(1);mutation=i;gentity_t*t=spawn_row(rows);ready();
        assert(G_Cod1EntityCapture(t,&r)&&!resolve(&r,&c));end_run();
    }
    printf("census %d %d %d %d %d %d %d %d %d %d %d\n",origs,sets,matched,legacy,pass,refused,retired,binds,links,early,5);
}
void counts(void){printf("calls %d %d %d %d\n",binds,links,early,recycles);}
