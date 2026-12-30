/* Calls GAME entry points inside the harness, not a VM memory overlay. */
#define G_Cod1DirectFogVisibility TestFog
#include "g_cod1_entity_host.c"
#include <assert.h>
#include <stdio.h>
#include <stdarg.h>
#include "g_cod1_actor_look.h"
#include <fcntl.h>
#include <io.h>
extern void dllEntry(int (QDECL *)(int,...));
extern void birth(gentity_t *);
extern void enable_map(int);

extern void origin_init(gentity_t*);
extern int start_geometry(void*,int,int);
extern int test_geometry(const float*,const float*,const void*,int);
extern void model_box(int,float*,float*);
extern void release_geometry(void);
static int native=1,mutation,links,boxes,capsules,leases,denials,attempts;
static int which,quit_on;
static GscEntityRef point,trigger;
static gentity_t*t,*o;
static GscSpatialNativeRequest held;
static char inline_name[16];
static void disrupt(int site);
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
        gentity_t*e=va_arg(ap,gentity_t*);const char*name=va_arg(ap,const char*);
        assert(e==t&&name==t->model&&name[0]=='*');
        t->s.modelindex=atoi(name+1);t->r.bmodel=qtrue;
        model_box(t->s.modelindex,t->r.mins,t->r.maxs);break;}
    case G_LINKENTITY:{
        gentity_t*e=va_arg(ap,gentity_t*);++links;
        for(int i=0;i<3;i++){
            e->r.absmin[i]=(e->r.currentOrigin[i]+e->r.mins[i])-1;
            e->r.absmax[i]=(e->r.currentOrigin[i]+e->r.maxs[i])+1;
        }
        e->r.linked=qtrue;break;}
    case G_ENTITY_CONTACT:case G_ENTITY_CONTACTCAPSULE:{
        const float*low=va_arg(ap,const float*);
        const float*high=va_arg(ap,const float*);
        const gentity_t*entity=va_arg(ap,const gentity_t*);
        assert(entity==t);
        if(op==G_ENTITY_CONTACT){
            assert(!memcmp(low,high,12)&&!memcmp(low,o->r.currentOrigin,12));++boxes;
        }else ++capsules;
        rc=test_geometry(low,high,entity,op==G_ENTITY_CONTACTCAPSULE);
        assert(rc==0||rc==1);
        if(quit_on==2&&mutation==12)rc=2;
        if(quit_on==2&&mutation==13)((float*)low)[2]+=2;
        disrupt(2);break;}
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

static gentity_t*allocate(int slot,const char*name){
    gentity_t*e=g_entities+slot;
    if(slot>=level.num_entities)level.num_entities=slot+1;
    e->s.number=slot;e->inuse=qtrue;G_Cod1EntityBorn(e);e->classname=(char*)name;
    return e;
}
static void setup(int id,const float*center,int order){
    float found[3];char err[280]={0};
    reset(1);quit_on=0;which=0;mutation=0;
    t=allocate(order?169:145,"trigger_damage");
    sprintf(inline_name,"*%d",id);t->model=inline_name;t->targetname="sample";
    birth(t);assert(G_Cod1EntityCapture(t,&trigger));ready();
    const GscEntityOriginMethodHost*position=G_Cod1OriginMethodHost();
    assert(position->read(position->user,&trigger,found,err,sizeof(err)));
    if(memcmp(found,center,12))fprintf(stderr,"model=%d saw (%g,%g,%g) expected (%g,%g,%g)\n",id,found[0],found[1],found[2],center[0],center[1],center[2]);
    assert(!memcmp(center,found,12));
    o=allocate(order?145:169,"script_origin");VectorCopy(found,o->s.origin);
    origin_init(o);assert(G_Cod1EntityCapture(o,&point));ScriptModelThreadBorn(&point);
    o->targetname="probe";
    assert(EntityLinkOwner(&point)&&EntityLinkCapable(&point));
}
static int current(void*u);
static int invoke(GscSpatialNativeRequest*r,GscSpatialNativeResult*out){
    char err[256]={0};
    const GscSpatialNativeHost*host=G_Cod1ActorSpatialNativeHost();
    return host->invoke(host->user,r,out,err,sizeof(err),current,NULL);
}
static void disrupt(int site){
    if(quit_on!=site)return;
    switch(mutation){
    case 1:++cod1EntityGeneration[point.slot];break;
    case 2:++cod1EntityGeneration[trigger.slot];break;
    case 3:++level.time;break;
    case 4:++t->s.modelindex;break;
    case 5:t->r.linked=0;break;
    case 6:o->r.currentOrigin[1]+=2;break;
    case 7:held.other.epoch++;break;
    case 8:t->r.currentAngles[1]+=90;break;
    case 9:cod1EntityReady=0;break;
    case 10:level.restarted=1;break;
    case 11:{
        GscSpatialNativeResult nested={0};
        quit_on=0;assert(!invoke(&held,&nested));break;}
    case 14:cod1EntityEpoch++;break;
    case 15:o->r.mins[0]=-1;break;
    case 16:memset(cod1EntityLinks+point.slot,0,sizeof(cod1EntityLinks[0]));break;
    case 17:enable_map(0);break;
    case 18:o->r.svFlags|=SVF_CAPSULE;break;
    case 19:t->client=g_clients;break;
    case 20:o->r.linked=qfalse;break;
    case 21:t->r.mins[0]=NAN;break;
    }
}
static int current(void*u){
    int ph=(++which==1?1:3);++leases;disrupt(ph);return mutation!=22||ph!=quit_on;
}
static int inspect(int order){
    GscSpatialNativeResult out,before;
    memset(&out,0x71,sizeof(out));before=out;which=0;
    held=(GscSpatialNativeRequest){order?trigger:point,order?point:trigger,GSC_SPATIAL_IS_TOUCHING,0};
    if(quit_on==4)disrupt(4);
    int ok=invoke(&held,&out);++attempts;
    if(!ok){assert(!memcmp(&out,&before,sizeof(out)));++denials;return -1;}
    assert(out.kind==GSC_SPATIAL_RESULT_INT);return out.value;
}
static void reposition(const float p[3]){
    char err[256]={0};
    assert(EntitySetOrigin(NULL,&point,p,err,sizeof(err)));
}
static void guards(int model,const float*center){
    for(int stage=1;stage<=4;stage++)for(int k=1;k<=22;k++){
        if((k==12||k==13)&&stage!=2)continue;
        if(k==22&&stage>3)continue;
        if(k==22&&stage==2)continue;
        if(stage==4&&(k==3||k==8||k==11))continue;
        setup(model,center,k&1);mutation=k;quit_on=stage;
        int rc=inspect(stage&1);
        if(stage==4&&k==6){assert(rc==0||rc==1);G_Cod1EntityMapEnd();continue;}
        if(rc!=-1)fprintf(stderr,"unprotected phase=%d change=%d return=%d\n",stage,k,rc);
        assert(rc==-1&&!cod1SpatialNativeBusy);
        G_Cod1EntityMapEnd();
    }
    printf("guards %d\n",denials);
}
static void player_check(int model,const float*center){
    setup(model,center,0);
    gentity_t*e=allocate(0,"player");
    memset(g_clients,0,sizeof(g_clients));e->client=g_clients;
    e->r.linked=qtrue;g_clients[0].pers.connected=CON_CONNECTED;
    VectorCopy(center,e->client->ps.origin);
    VectorSet(e->r.mins,-15,-15,-24);VectorSet(e->r.maxs,15,15,48);
    GscEntityRef ref;assert(G_Cod1EntityCapture(e,&ref));
    GscSpatialNativeRequest r={ref,trigger,GSC_SPATIAL_IS_TOUCHING,0};
    GscSpatialNativeResult v={0};
    assert(!invoke(&r,&v)); /* old capability: trigger_damage is not trigger_multiple */
    t->classname="trigger_multiple";t->touch=G_Cod1TriggerMultipleTouch;
    assert(invoke(&r,&v)&&v.kind==GSC_SPATIAL_RESULT_INT&&v.value==1);
    r.receiver=trigger;r.other=ref;assert(invoke(&r,&v)&&v.value==1);
    e->client->ps.origin[0]+=1000;assert(invoke(&r,&v)&&!v.value);
    e->r.mins[0]=-12;assert(!invoke(&r,&v));
    assert(capsules==3);G_Cod1EntityMapEnd();
}
const GscEntityCollectionHost* collection(void){return G_Cod1EntityCollectionHost();}
const GscThreadEntityAuthorityHost* authority(void){return G_Cod1ScriptThreadAuthorityHost();}
const GscSpatialNativeHost* spatial(void){return G_Cod1ActorSpatialNativeHost();}
const GscEntityHost* entity(void){return G_Cod1EntityHost();}
const GscEntityAccessHost* accessors(void){return G_Cod1EntityAccessHost();}
int validate(const GscEntityRef*r){return EntityValidate(NULL,r);}
void put_time(int now){level.previousTime=level.time;level.time=now;}
void sessions(void);
static void exact_read(FILE*f,void*p,size_t n){assert(fread(p,1,n,f)==n);}
void exercise(void){
    int last=-1,seen=0,mismatches=0,inside=0,points=0,runs=0;
    void*blob=NULL;
    FILE*f=fopen("contacts.bin","rb");assert(f);
    assert(_setmode(_fileno(stdin),_O_BINARY)>=0);
    while(1){
        int header[4];float center[3];
        size_t got=fread(header,1,sizeof(header),f);
        if(!got&&feof(f))break;
        assert(got==sizeof(header));
        int map=header[0],model=header[1],extra=header[2],count=header[3];
        assert(extra==0||extra==2);
        exact_read(f,center,sizeof(center));
        if(map!=last){
            int info[2];release_geometry();free(blob);
            exact_read(stdin,info,sizeof(info));
            assert(info[0]==map&&info[1]>272&&info[1]<256*1024*1024);
            blob=malloc(info[1]);assert(blob);exact_read(stdin,blob,info[1]);
            int total=start_geometry(blob,info[1],offsetof(gentity_t,client));
            assert(total>model);printf("map %d %d\n",map,total);last=map;
        }
        setup(model,center,seen&1);
        int before=boxes;
        for(int i=0;i<count;i++){
            float pos[3];int expected,kind;
            exact_read(f,pos,12);exact_read(f,&expected,4);exact_read(f,&kind,4);
            reposition(pos);++points;inside+=expected;
            for(int order=0;order<2;order++){
                int rc=inspect(order);
                if(rc!=expected){
                    if(mismatches<4)printf("mismatch m=%d i=%d n=%d kind=%d exp=%d got=%d\n",map,model,i,kind,expected,rc);
                    ++mismatches;
                }
            }
        }
        assert(boxes-before==count*2);
        G_Cod1EntityMapEnd();
        if(!seen){guards(model,center);player_check(model,center);}
        if(!seen||extra){
            setup(model,center,0);sessions();++runs;G_Cod1EntityMapEnd();
        }
        ++seen;
    }
    release_geometry();free(blob);fclose(f);
    printf("geometry %d %d %d %d %d %d %d %d %d %d %d\n",seen,points,inside,mismatches,runs,attempts,denials,links,boxes,capsules,leases);
    assert(seen==100&&points==16371&&inside==13951&&mismatches==0);
}
