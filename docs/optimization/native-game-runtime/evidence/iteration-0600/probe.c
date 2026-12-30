/* Actual GAME script spawn, pose setters, ordinary pickup and link frame.
 * Engine resource and world callbacks are controlled component replies. */
#include "g_cod1_entity_host.c"
#include <assert.h>
#include <stdio.h>
#include <stdarg.h>
#include <math.h>
#include <fcntl.h>
#include <io.h>
#include "table.inc"
#include "read.inc"
void enable_map(int flag);
void reset_items(void);
int registered(gentity_t *);
void dllEntry(int (QDECL *)(int,...));
void G_InitGentity(gentity_t*);
static int links,unlinks,traces,gets,sets,loads,queries,validations,notify,count;
static int fault,changed,indexes,grant,notifyReuse;
static char resource[256],error[256],input[128];
static vec3_t pos;
static gentity_t replacement;
static void replace_body(gentity_t *e){
    assert(!changed++);
    memset(e,0,sizeof(*e));G_InitGentity(e);e->health=734;replacement=*e;
}
static int QDECL engine(int cmd,...){
    int rc=0;va_list ap;
    va_start(ap,cmd);
    switch(cmd){
    case G_COD1_RESOURCE_MODEL_PRECACHE:{
        const cod1ModelPrecache_t *q=va_arg(ap,const cod1ModelPrecache_t*);
        assert(q->version==COD1_PRECACHE_VERSION&&q->bytes==sizeof(*q));
        assert(q->name[0]&&memchr(q->name,0,sizeof(q->name)));
        loads++;
        if(fault==1)break;
        if(fault==2)level.time++;
        if(fault==3)input[0]='?';
        if(fault==4)pos[0]+=1;
        rc=27;break;}
    case G_COD1_MODEL_RESOURCE_REFERENCE:{
        const cod1ModelResourceReference_t *q=va_arg(ap,const cod1ModelResourceReference_t*);
        cod1ModelResourceReference_t *r=va_arg(ap,cod1ModelResourceReference_t*);
        assert(q->version==COD1_MODEL_RESOURCE_REFERENCE_VERSION&&q->bytes==sizeof(*q));
        assert(q->slot==27);
        *r=*q;
        if(q->operation==COD1_MODEL_RESOURCE_QUERY){
            queries++;r->scene=33;r->serverId=1;
            if(fault==5)r->scene=0;
        }else{
            assert(q->operation==COD1_MODEL_RESOURCE_VALIDATE&&q->scene==33);
            validations++;
            if(fault==6)r->scene++;
        }
        rc=1;break;}
    case G_GET_CONFIGSTRING:{
        int at=va_arg(ap,int);char *out=va_arg(ap,char*);int max=va_arg(ap,int);
        assert(at>CS_MODELS&&at<CS_MODELS+MAX_MODELS&&max>=256);
        gets++;strcpy(out,at==CS_MODELS+1?resource:"");break;}
    case G_SET_CONFIGSTRING:{
        int at=va_arg(ap,int);const char*path=va_arg(ap,const char*);
        assert(at==CS_MODELS+1&&strlen(path)<sizeof(resource)&&!sets++);
        strcpy(resource,path);if(fault==7)resource[1]='?';break;}
    case G_LINKENTITY:{
        gentity_t *e=va_arg(ap,gentity_t*);
        links++;assert(e&&e->inuse);
        e->r.linked=qtrue;e->r.linkcount++;
        if(fault==8)replace_body(e);
        if(fault==9)e->s.modelindex2++;
        if(fault==10)level.restarted=1;
        break;}
    case G_UNLINKENTITY:{
        gentity_t *e=va_arg(ap,gentity_t*);
        e->r.linked=qfalse;unlinks++;break;}
    case G_LOCATE_GAME_DATA:
    case G_MILLISECONDS:
    case G_CVAR_UPDATE:
    case G_CVAR_VARIABLE_INTEGER_VALUE:break;
    case G_PRINT:break;
    case G_ERROR:fprintf(stderr,"GAME %s\n",va_arg(ap,const char*));abort();
    default:fprintf(stderr,"unexpected engine call %d\n",cmd);abort();
    }
    va_end(ap);return rc;
}
static struct {int itemIndex[WP_NUM_WEAPONS];uintptr_t itemRow[WP_NUM_WEAPONS];} gscMapItems;
static int GscMapItemCurrent(void *p){(void)p;return fault!=11&&level.time==5000;}
static int GscMapItemConstructionCurrent(void *p){return GscMapItemCurrent(p);}
#include "interaction.inc"
#if CANDIDATE
#include "register.inc"
#endif
static int floor_reply(void *u,int slot,const float *s,const float *mi,const float *ma,float *out,int *ground){
    ++traces;memcpy(out,s,12);out[2]-=123;*ground=ENTITYNUM_WORLD;return 1;
}
static int registration(void *u,int cap,cod1WeaponRegistrationReceipt_t *out,char *err,size_t n,
        int (*current)(void *),void *context){abort();return 0;}
static int other_acquire(void *u,const GscEntityRef *p,const cod1WeaponRegistrationReceipt_t *r,
        int32_t amount,int32_t *a,char *err,size_t n,int (*current)(void *),void *context){abort();return 0;}
static int pickup_notify(void *u,const GscEntityRef *i,const GscEntityRef *p,char *err,size_t n){
    assert(!notify++&&G_Cod1EntitySameAllocation(i)&&G_Cod1EntitySameAllocation(p));
    assert(!g_entities[i->slot].r.linked&&!g_entities[i->slot].r.contents);
    if(notifyReuse)replace_body(g_entities+i->slot);
    return 1;
}
static void reset(void){
    cod1AmmoRegistryReceipt_t registry;
    cod1ItemLifecycleServices_t service={0};
    ActorPoolReset();NativeStaticMapReset();EntityLinksReset();G_Cod1ItemLifecycleReset();
    memset(g_entities,0,sizeof(g_entities));memset(g_clients,0,sizeof(g_clients));
    memset(&level,0,sizeof(level));memset(&gscMapItems,0,sizeof(gscMapItems));reset_items();
    memset(cod1EntityGeneration,0,sizeof(cod1EntityGeneration));
    ++cod1EntityEpoch;cod1EntityActive=cod1EntityReady=1;
    level.maxclients=1;level.clients=g_clients;level.gentities=g_entities;level.num_entities=MAX_CLIENTS;
    g_gametype.integer=GT_SINGLE_PLAYER;level.framenum=100;level.time=5000;level.previousTime=4950;
    enable_map(1);
    links=unlinks=traces=gets=sets=loads=queries=validations=notify=0;
    fault=changed=grant=notifyReuse=0;resource[0]=error[0]=0;
    VectorClear(pos);memset(input,0,sizeof(input));
    assert(CAR_Build(&registry)&&CAR_Current(&registry));
    service.current=GscMapItemCurrent;service.interaction_item=GscMapItemInteraction;
    service.floor_trace=floor_reply;service.read_registration=registration;
    service.acquire=other_acquire;service.pickup_notify=pickup_notify;
#if CANDIDATE
    service.script_register=GscMapItemRegister;service.script_acquire=G_Cod1ScriptItemAcquire;
#endif
    assert(G_Cod1ItemLifecycleSelect(&registry,&service,error,sizeof(error)));
}

static int passed,refused,linked,precise,ordinary,legacy;
static void check_link(const GscEntityRef *i){
    GscEntityLinkRequest q={0};
    gentity_t *parent,*child;
    vec3_t at={123,-14,8},rot={0,0,0};
    int n;
    parent=G_Spawn();assert(parent&&G_Cod1EntityCapture(parent,&q.parent));
    parent->classname="script_origin";parent->s.eType=ET_GENERAL;
    G_SetOrigin(parent,at);G_SetAngle(parent,rot);trap_LinkEntity(parent);
    G_Cod1EntityLinkOriginBorn(&q.parent);
    child=g_entities+i->slot;
    q.child=*i;q.now_ms=level.time;q.operation=GSC_ENTITY_LINK_ATTACH;q.explicit_offsets=1;
    q.origin[0]=4;
    assert(EntityLinkInvoke(NULL,&q,error,sizeof(error),GscMapItemCurrent,NULL));
    n=links;
    G_RunItem(child);
    assert(links==n+1&&!traces&&child->s.pos.trType==TR_INTERPOLATE);
    assert(child->r.currentOrigin[0]==127&&child->r.currentOrigin[1]==-14&&child->r.currentOrigin[2]==8);
    at[1]=200;G_SetOrigin(parent,at);
    G_RunItem(child);
    assert(links==n+2&&child->r.currentOrigin[1]==200&&child->r.currentAngles[0]==0);
    if(linked%2){
        q.operation=GSC_ENTITY_UNLINK;
        assert(EntityLinkInvoke(NULL,&q,error,sizeof(error),GscMapItemCurrent,NULL));
    }
    G_FreeEntity(parent);
    assert(!G_Cod1EntitySameAllocation(&q.parent));
    assert(!cod1EntityLinks[i->slot].parent.epoch&&child->s.pos.trType==TR_STATIONARY);
    assert(child->r.currentOrigin[1]==200&&child->s.apos.trType==TR_STATIONARY&&LiveItemBody(i));
    linked++;
}
static int request(int c,int arg,GscEntityRef *result){
    const char *name=CW_String(CW_Get(c-1),"radiantName");
    assert(*name&&strlen(name)<64);strcpy(input,name);
    if(arg==1)VectorSet(pos,224,-64,2304);
    if(arg==2)VectorSet(pos,-48,96,226);
    if(!arg)return EntitySpawn(NULL,input,pos,result,error,sizeof(error));
    return EntitySpawnWithFlags(NULL,input,pos,arg==2,result,error,sizeof(error));
}
static int first_stable;
static void sample(int c,int arg){
    GscEntityRef i={0};gentity_t *e;
    vec3_t at={-5.5f,67,180},rot={-20,13,22};
    int ok;
    reset();
    ok=request(c,arg,&i);
    if(!ok){
        printf("refused %d %d %d %d %s\n",c,arg,loads,links,error);
        assert(!i.epoch&&!i.generation&&!i.slot);
        refused++;return;
    }
    assert(G_Cod1EntitySameAllocation(&i)&&LiveItemBody(&i));
    e=g_entities+i.slot;
    assert(e->r.linked&&e->s.eType==ET_ITEM&&e->item&&links==1);
    assert(e->s.modelindex==e->item-bg_itemlist&&e->s.modelindex2==1);
    assert(e->r.contents==(CONTENTS_TRIGGER|CONTENTS_ITEM)&&e->touch&&e->use&&!e->think&&!e->nextthink);
    assert(loads==1&&queries==1&&validations==1&&sets==1&&e->classname&&!strcmp(input,e->classname));
    assert(e->r.mins[0]==-1&&e->r.mins[1]==-1&&e->r.mins[2]==-1);
    assert(e->r.maxs[0]==1&&e->r.maxs[1]==1&&e->r.maxs[2]==1);
    printf("birth %d %d %d %d %d %d %d %d %d %.9g %.9g %.9g %.9g %.9g %.9g\n",
        c,arg,cod1LiveItems.rows[i.slot].descriptor.index,e->spawnflags,traces,links,
        e->s.groundEntityNum==ENTITYNUM_NONE?2047:e->s.groundEntityNum==ENTITYNUM_WORLD?2046:e->s.groundEntityNum,
        e->s.modelindex,e->s.modelindex2,e->r.currentOrigin[0],e->r.currentOrigin[1],e->r.currentOrigin[2],
        e->r.currentAngles[0],e->r.currentAngles[1],e->r.currentAngles[2]);
    passed++;
#if CANDIDATE
    assert(cod1LiveItems.rows[i.slot].immediate&&registered(e));
    assert(CW_WeaponRoot(e->item->giTag)+1==cod1LiveItems.rows[i.slot].descriptor.index);
    assert(!traces&&!memcmp(e->r.currentOrigin,pos,12));
    assert(e->s.groundEntityNum==(arg==2?0:ENTITYNUM_NONE));
    assert(e->r.currentAngles[2]==(arg==2?0:90));
    if(cod1LiveItems.rows[i.slot].ordinary){ordinary++;if(!first_stable)first_stable=c;}
    assert(EntitySetOrigin(NULL,&i,at,error,sizeof(error)));
    assert(EntitySetAngles(NULL,&i,rot,error,sizeof(error)));
    assert(!memcmp(e->r.currentOrigin,at,12)&&!memcmp(e->r.currentAngles,rot,12));
    assert(!memcmp(e->s.origin,at,12)&&!memcmp(e->s.angles,rot,12)&&links==3);
    check_link(&i);
    assert(EntityDeleteEligible(&i));
    G_FreeEntity(e);assert(!G_Cod1EntitySameAllocation(&i));
    G_InitGentity(e);e->health=734;replacement=*e;
    assert(!EntitySetOrigin(NULL,&i,at,error,sizeof(error))&&!EntitySetAngles(NULL,&i,rot,error,sizeof(error)));
    assert(!EntityDeleteEligible(&i)&&!memcmp(e,&replacement,sizeof(*e)));
    precise++;
#endif
}

#if CANDIDATE
static void failures(void){
    int cases=0;
    for(int k=1;k<=11;k++){
        GscEntityRef out={0};out.slot=717;
        reset();fault=k;
        assert(!request(first_stable,0,&out));
        assert(out.slot==717&&!out.epoch&&!out.generation);
        if(k==8)assert(changed==1&&!memcmp(&g_entities[MAX_CLIENTS],&replacement,sizeof(replacement)));
        else assert(!g_entities[MAX_CLIENTS].inuse);
        cases++;
    }
    for(int k=0;k<8;++k){
        GscEntityRef out={0};out.slot=717;int flags=0;
        reset();
        strcpy(input,CW_String(CW_Get(first_stable-1),"radiantName"));
        switch(k){
        case 0:input[0]='?';break;
        case 1:strcpy(input,"class_without_registry_binding");break;
        case 2:flags=2;break;
        case 3:pos[2]=NAN;break;
        case 4:level.spawning=1;break;
        case 5:cod1LiveItems.registry.registryRevision++;break;
        case 6:level.restarted=1;break;
        case 7:cod1LiveItems.epoch++;break;
        }
        assert(!EntitySpawnWithFlags(NULL,input,pos,flags,&out,error,sizeof(error)));
        assert(out.slot==717&&!out.epoch&&!out.generation&&!links&&!g_entities[MAX_CLIENTS].inuse);
        cases++;
    }
    for(int k=0;k<6;k++){
        GscEntityRef i={0};gentity_t *e;gentity_t before;
        float offset[3]={5,6,7};
        reset();assert(request(first_stable,0,&i));e=g_entities+i.slot;
        switch(k){
        case 0:i.epoch++;break;
        case 1:i.generation++;break;
        case 2:offset[2]=NAN;break;
        case 3:e->s.modelindex2++;break;
        case 4:resource[0]='?';break;
        case 5:cod1LiveItems.registry.registryRevision++;break;
        }
        before=*e;
        assert(!EntitySetOrigin(NULL,&i,offset,error,sizeof(error)));
        assert(!EntitySetAngles(NULL,&i,offset,error,sizeof(error)));
        assert(!memcmp(e,&before,sizeof(before))&&links==1);
        cases++;
    }
    printf("guards=%d\n",cases);
}
static void exchange(int reuse){
    GscEntityRef i={0},p={0};int32_t accepted=-1;
    gentity_t *ent,*player;int wp;
    reset();
    player=&g_entities[0];G_InitGentity(player);player->client=g_clients;
    player->client->pers.connected=CON_CONNECTED;
    player->client->sess.sessionTeam=TEAM_FREE;
    player->health=player->client->ps.stats[STAT_HEALTH]=100;
    player->client->pers.autoActivate=PICKUP_FORCE;
    assert(G_Cod1EntityCapture(player,&p)&&PlayerNativePlayer(&p));
    assert(request(first_stable,0,&i));ent=g_entities+i.slot;wp=ent->item->giTag;
    assert(cod1LiveItems.rows[i.slot].ordinary&&!COM_BitCheck(player->client->ps.weapons,wp));
    assert(!G_Cod1ItemLifecyclePickup(&i,&p,0,&accepted,error,sizeof(error)));
    assert(accepted==-1&&!notify&&G_Cod1EntitySameAllocation(&i));
    error[0]=0;notifyReuse=reuse;
    if(!G_Cod1ItemLifecyclePickup(&i,&p,1,&accepted,error,sizeof(error))||accepted!=1){
        fprintf(stderr,"pickup error=%s accepted=%d index=%d\n",error,(int)accepted,first_stable);
        abort();
    }
    assert(COM_BitCheck(player->client->ps.weapons,wp));
    assert(notify==1&&!G_Cod1EntitySameAllocation(&i));
    if(reuse)assert(changed==1&&!memcmp(ent,&replacement,sizeof(*ent)));
    else assert(!ent->inuse);
    accepted=-1;
    assert(!G_Cod1ItemLifecyclePickup(&i,&p,1,&accepted,error,sizeof(error)));
    assert(accepted==-1&&notify==1);
    printf("acquire=1 notify=%d reuse=%d retired=1\n",notify,reuse);
}
#endif
int main(void){
    cwTableHost_t reader={&readcount,registry_current,registry_list,registry_read};
    _set_error_mode(_OUT_TO_STDERR);
    setvbuf(stdout,NULL,_IONBF,0);dllEntry(engine);
    assert(_setmode(_fileno(stdin),_O_BINARY)!=-1);
    assert(CW_LoadOriginalTable(&reader)==48&&readcount==48);
    for(int i=1;i<=48;i++){
        assert(CW_Find(tableNames[i])==i-1);
        if(*CW_String(CW_Get(i-1),"radiantName"))
            for(int j=0;j<3;j++)sample(i,j);
    }
    assert(passed+refused==84);
#if CANDIDATE
    assert(first_stable&&ordinary==63&&precise==78&&linked==78);
    failures();exchange(0);exchange(1);
#endif
    printf("PASS immediate=%d refused=%d precise=%d links=%d ordinary=%d\n",passed,refused,precise,linked,ordinary);
    return 0;
}
