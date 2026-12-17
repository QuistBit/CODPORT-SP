/* Actual GAME script spawn, pose setters, ordinary pickup and link frame.
 * Engine resource and world callbacks are controlled component replies. */
/* Additional item contact cases. E0581 controlled tag, frame and visit inputs. */
#define G_Cod1LinkReadStamp NamedStamp
#define G_Cod1ScriptFrameEntered NamedFrame
#define trap_Cod1DObjScriptTag NamedTag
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
#include "g_cod1_contact_world.h"
int G_Cod1MapTouchOwned(const GscEntityRef*,uint64_t,int,const GscEntityRef*,int(*)(void*),void*);
int touchTrial=1;
void AreaForItems(gentity_t*);
int contactIdle(void);
static cod1ActorLease_t bearer;
static GscEntityRef target,binding;
static gentity_t *other;
static int frameOk,requests,matrices,desired;
static uint64_t stamp;
int NamedFrame(void){return frameOk&&!level.spawning&&!level.restarted&&level.time==5000;}
uint64_t NamedStamp(const GscEntityRef*r){
    return !frameOk&&r&&EntityLinkSame(r,&target)&&G_Cod1EntitySameAllocation(r)?stamp:0;
}
int NamedTag(const cod1ScriptTagRequest_t*q,cod1ScriptTagResult_t*out){
    static const float identity[12]={1,0,0,0,1,0,0,0,1,0,0,0};
    assert(q->version==COD1_SCRIPT_TAG_API&&q->bytes==sizeof(*q));
    assert(q->model.modelIndex==7&&!strcmp(q->model.path,"fixture"));
    assert(q->model.expected==8&&q->model.topology==40&&q->model.gameTime==5000);
    assert(!memcmp(&q->model.key,&scriptModelThreads[binding.slot].tree.key,sizeof(q->model.key)));
    assert(!strcmp(q->name,"tag_origin"));
    memset(out,0,sizeof(*out));
    out->version=q->version;out->bytes=sizeof(*out);
    out->topology=40;out->revision=8;out->frame=47;
    out->index=desired;
    if(q->expectedIndex<0){
        assert(frameOk&&q->expectedIndex==-1);requests++;
    }else{
        assert(q->expectedIndex==desired&&!frameOk&&stamp);matrices++;
        out->hasMatrix=1;memcpy(out->matrix,identity,sizeof(identity));
    }
    return COD1_DOBJ_OK;
}
static void named_parent(gentity_t*g){
    ScriptModelThreadOwner*r=scriptModelThreads+binding.slot;
    memset(r,0,sizeof(*r));
    g->classname="script_model";g->s.eType=ET_GENERAL;g->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
    ScriptModelThreadBorn(&binding);
    assert(ScriptModelThreadCurrent(&binding,binding.generation));
    g->s.modelindex=7;g->model="fixture";
    assert(ScriptTreeBeginLease(&binding,r));
    r->tree.revision=8;r->tree.topology=40;
    assert(G_Cod1ScriptTreeCurrent(&binding,&r->tree));
}
static int scenario,order,disrupt,sent,applied,full,masks,narrow,side,answered,heartbeat;
static int barrier,acceptedPairs,blockedPairs,retiredPairs;
static void fault_at(int step);
static void box(gentity_t*e){
    for(int j=0;j<3;j++){
        e->r.absmin[j]=e->r.currentOrigin[j]+e->r.mins[j]-1;
        e->r.absmax[j]=e->r.currentOrigin[j]+e->r.maxs[j]+1;
    }
}
static int areaItems(const vec3_t low,const vec3_t high,int*slots,int cap,unsigned mask){
    int n=0;
    assert(cap==MAX_GENTITIES&&low&&high&&slots);
    for(int k=0;k<level.num_entities;k++){
        int i=order?level.num_entities-k-1:k;
        gentity_t*e=g_entities+i;
        unsigned bits=(unsigned)e->r.contents;
        if(!e->r.linked)continue;
        if(i==(int)bearer.entity.slot)bits=cod1Actors->nativeData.entity.nativeContents;
        if(mask&&!(mask&bits))continue;
        int j;
        for(j=0;j<3;j++)if(e->r.absmin[j]>high[j]||e->r.absmax[j]<low[j])break;
        if(j==3)slots[n++]=i;
    }
    return n;
}
static int QDECL engine(int cmd,...){
    int rc=0;va_list ap;
    va_start(ap,cmd);
    switch(cmd){
    case G_SET_BRUSH_MODEL:{
        gentity_t*t=va_arg(ap,gentity_t*);
        const char*name=va_arg(ap,const char*);
        assert(other&&t==other&&!strcmp(name,"*17")&&level.spawning);
        t->r.bmodel=qtrue;t->s.modelindex=17;t->r.contents=-1;
        VectorSet(t->r.mins,-512,-512,-512);
        VectorSet(t->r.maxs,512,512,512);
        break;}
    case G_ENTITIES_IN_BOX:{
        const float*low=va_arg(ap,const float*);
        const float*high=va_arg(ap,const float*);
        int*slots=va_arg(ap,int*);
        int cap=va_arg(ap,int);
        assert(!full++);
        rc=areaItems(low,high,slots,cap,0);
        if(disrupt==5){--rc;++applied;}
        if(disrupt==6){slots[0]=slots[1];++applied;}
        fault_at(1);
        break;}
    case G_COD1_SPATIAL_AREA:{
        const cod1SpatialAreaQuery_t*q=va_arg(ap,const cod1SpatialAreaQuery_t*);
        int*slots=va_arg(ap,int*);
        int cap=va_arg(ap,int);
        int*n=va_arg(ap,int*);
        assert(q->contentsMask==(masks?0x800000u:0x40000u<<(side-1))&&full==1&&masks<2);
        *n=areaItems(q->mins,q->maxs,slots,cap,q->contentsMask);
        assert(!*n);
        if(disrupt==7&&!masks){*n=1;slots[0]=target.slot;++applied;}
        if(disrupt==8&&masks){*n=1;slots[0]=target.slot;++applied;}
        ++masks;rc=COD1_SPATIAL_OK;
        fault_at(masks==1?2:5);
        break;}
    case G_ENTITY_CONTACTCAPSULE:{
        const float*lo=va_arg(ap,const float*);
        const float*hi=va_arg(ap,const float*);
        const gentity_t*e=va_arg(ap,const gentity_t*);
        assert(!narrow++&&other&&e==other&&e->r.bmodel);
        for(int j=0;j<3;j++)assert(lo[j]<hi[j]);
        fault_at(3);
        rc=scenario==1;
        break;}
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
        e->r.linked=qtrue;e->r.linkcount++;box(e);
        if(fault==8)replace_body(e);
        if(fault==9)e->s.modelindex2++;
        if(fault==10)level.restarted=1;
        break;}
    case G_UNLINKENTITY:{
        gentity_t *e=va_arg(ap,gentity_t*);
        e->r.linked=qfalse;unlinks++;unlink_reply(e);break;}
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
static int when[]={-1,0,0,0,0,-1,-1,-1,-1,1,1,1,1,2,2,2,2,3,3,4,4,5,5,5,0,1,1,5,0};
static void fault_at(int step){
    if(!disrupt||disrupt-29!=step)return;
    gentity_t*e=g_entities+target.slot;
    Cod1LiveItem*r=cod1LiveItems.rows+target.slot;
    C1EntityLink*l=cod1EntityLinks+target.slot;
    ++applied;
    switch(disrupt){
        case 29:cod1LinkTags[target.slot].index=-1;break;
        case 30:cod1LinkTags[target.slot].name[0]='X';break;
        case 31:++scriptModelThreads[binding.slot].tree.revision;break;
        case 32:++cod1LinkTags[target.slot].model.topology;break;
        case 33:++cod1LinkTags[target.slot].index;break;
        case 34:++scriptModelThreads[binding.slot].tree.revision;
            cod1LinkTags[target.slot].model=scriptModelThreads[binding.slot].tree;break;
        case 2:r->consumed=1;break;
        case 3:e->r.contents=CONTENTS_TRIGGER;break;
        case 4:e->use=NULL;break;
        case 9:case 18:case 20:case 23:replace_body(e);break;
        case 10:++r->serial;break;
        case 11:e->r.absmax[2]+=1;break;
        case 12:e->s.modelindex2++;break;
        case 13:++cod1EntityGeneration[binding.slot];break;
        case 14:cod1EntityLinkHeads[binding.slot]=0;break;
        case 15:++l->owner.generation;break;
        case 16:l->next=target.slot+1;break;
        case 17:l->local[9]+=1;break;
        case 19:++cod1LiveItems.serial;break;
        case 21:++r->cap;break;
        case 22:++cod1EntityGeneration[target.slot];break;
        case 24:e->tagParent=g_entities+binding.slot;break;
        case 25:l->named=1;break;
        case 26:cod1LiveItemGuard.active=1;break;
        case 27:e->s.eType=ET_GENERAL;break;
        case 28:++r->itemRow;break;
        default:abort();
    }
}
static int current_item(void*ctx){
    assert(ctx==&bearer);++heartbeat;
    return G_Cod1ActorLeaseCurrent(&bearer);
}
static int send_item(void*ctx,const GscEntityRef*brush,int(*check)(void*),void*c){
    assert(ctx==&bearer&&other&&brush->slot==(unsigned)other->s.number);
    assert(G_Cod1MapTouchOwned(&bearer.entity,bearer.serial,level.time,brush,check,c));
    assert(check(c)&&!sent++);
    fault_at(4);answered=check(c);
    return answered;
}
static void cover(int which,int arg,int attach,int scene,int t,int reverse,int f){
    gentity_t*e,*a,*parent=NULL;
    GscEntityRef actor;
    GscEntityLinkRequest q={0};
    int value;
    vec3_t at={-5.5f,67,180},rot={-20,13,22};
    reset();
    scenario=scene;order=reverse;disrupt=f;side=t;other=NULL;
    applied=sent=full=masks=narrow=heartbeat=answered=0;
    memset(&target,0,sizeof(target));memset(&binding,0,sizeof(binding));memset(&bearer,0,sizeof(bearer));
    assert(request(which,arg,&target));
    e=g_entities+target.slot;
    assert(registered(e)&&ScriptItemBody(&target));
    assert(EntitySetOrigin(NULL,&target,at,error,sizeof(error))&&EntitySetAngles(NULL,&target,rot,error,sizeof(error)));
    if(attach){
        parent=G_Spawn();assert(parent&&G_Cod1EntityCapture(parent,&binding));
        frameOk=1;stamp=0;
        named_parent(parent);
        G_SetOrigin(parent,at);G_SetAngle(parent,rot);
        strcpy(q.tag,"tag_origin");
        q.child=target;q.parent=binding;q.now_ms=level.time;q.operation=GSC_ENTITY_LINK_ATTACH;q.explicit_offsets=1;
        assert(EntityLinkInvoke(NULL,&q,error,sizeof(error),GscMapItemCurrent,NULL));
        assert(ScriptItemAttached(&target));
        frameOk=0;stamp=99;
        if(attach>=2){
            G_RunItem(e);
            assert(ScriptItemBody(&target)&&e->s.pos.trType==TR_INTERPOLATE);
            if(attach==3){
                q.operation=GSC_ENTITY_UNLINK;
                assert(EntityLinkInvoke(NULL,&q,error,sizeof(error),GscMapItemCurrent,NULL));
                assert(!ScriptItemAttached(&target)&&e->s.pos.trType==TR_STATIONARY);
            }
        }
    }
    a=G_Spawn();assert(a&&G_Cod1EntityCapture(a,&actor));
    a->r.svFlags=SVF_NOCLIENT;
    VectorCopy(at,a->r.currentOrigin);
    assert(G_Cod1ActorReserve(&actor,&bearer,NULL,0));
    assert(G_Cod1ActorInitializeNativeData(&bearer,0,0,NULL,0));
    assert(!bearer.actorIndex&&cod1Actors->nativeDataInitialized);
    VectorSet(a->r.mins,-15,-15,0);VectorSet(a->r.maxs,15,15,72);
    a->r.linked=qtrue;cod1Actors->spatial.linked=1;
    box(a);box(e);
    if(scene){other=G_Spawn();assert(other);}
    AreaForItems(other);
    gentity_t original=*e;
    C1EntityLink edge=cod1EntityLinks[target.slot];
    Cod1LiveItem owner=cod1LiveItems.rows[target.slot];
    int calls=links+unlinks+loads+queries+validations+notify+traces+gets+sets;
    fault_at(0);
    value=G_Cod1MapActorContacts(&bearer,t,current_item,&bearer,send_item);
    assert(contactIdle());
    assert(calls==links+unlinks+loads+queries+validations+notify+traces+gets+sets);
    if(!disrupt){
        assert(!memcmp(e,&original,sizeof(original))&&!memcmp(&edge,cod1EntityLinks+target.slot,sizeof(edge)));
        assert(!memcmp(&owner,cod1LiveItems.rows+target.slot,sizeof(owner))&&ScriptItemBody(&target));
#if PREVIOUS
        assert(!value&&!sent&&!full&&!masks&&!narrow&&!heartbeat);++blockedPairs;
#else
        if(value!=1+(scene==1))printf("refusal at class=%d arg=%d attach=%d scene=%d team=%d full=%d masks=%d narrow=%d sent=%d reads=%d\n",which,arg,attach,scene,t,full,masks,narrow,sent,heartbeat);
        assert(value==1+(scene==1)&&full==1&&masks==2&&sent==(scene==1)&&narrow==!!scene&&heartbeat>=3);++acceptedPairs;
#endif
    }else{
        if(applied!=1||value)printf("fault %d applied %d value %d full %d masks %d sent %d reads %d\n",disrupt,applied,value,full,masks,sent,heartbeat);
        assert(applied==1&&!value);
        if(changed)assert(changed==1&&!memcmp(&replacement,e,sizeof(replacement)));
        if(f==26)cod1LiveItemGuard.active=0;
        printf("denial %d order %d boxes %d areas %d capsule %d sent %d current %d reuse %d\n",f,reverse,full,masks,narrow,sent,answered,changed);
        ++retiredPairs;
    }
    ++barrier;
}

int main(void){
    cwTableHost_t reader={&readcount,registry_current,registry_list,registry_read};
    _set_error_mode(_OUT_TO_STDERR);
    setvbuf(stdout,NULL,_IONBF,0);dllEntry(engine);
    assert(_setmode(_fileno(stdin),_O_BINARY)!=-1);
    assert(CW_LoadOriginalTable(&reader)==48&&readcount==48);
    for(int k=0;k<2;k++){
        desired=k?13:0;
        for(int attach=1;attach<=2;attach++)for(int scenario=0;scenario<3;scenario++)
          for(int rev=0;rev<2;++rev)cover(4,1+k,attach,scenario,1+(k+rev)%3,rev,0);
        for(int f=29;f<=34;f++)cover(4,1+k,2,1,k+1,k,f);
    }
    assert(requests==36&&matrices==24&&acceptedPairs==24&&retiredPairs==12);
    printf("PASS named=%d pose=%d accepted=%d denied=%d\n",requests,matrices,acceptedPairs,retiredPairs);
    return 0;
}
