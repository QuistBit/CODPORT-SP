/* Actual GAME creation and deletion of script items. Controlled map and
 * provider services. Each case starts with a new entity map and allocation. */
#define main saved_item_tests
static void unlink_reply(void*);
#include "fixture.c"
#undef main
static int deaths,checks,interfere,armed,total,invalid,weapon37,combinations,finalized,stale;
static GscDeleteTransactionRequest *live_req;
static GscDeleteTransactionServices *live_svc;
static int txCount;
static void replace_target(gentity_t *e){
    replace_body(e);assert(e->health==734);
}
static void unlink_reply(void *p){
    gentity_t*e=p;
    if(!armed||e!=g_entities+target.slot)return;
    ++txCount;
    assert(deaths==1&&!e->r.linked&&e->inuse&&G_Cod1EntitySameAllocation(&target));
    assert(!ScriptItemAttached(&target)&&e->s.pos.trType==TR_STATIONARY&&e->s.apos.trType==TR_STATIONARY);
    assert(!EntityDeleteEligible(&target));
    assert(LiveItemOriginalOwner(&target,cod1LiveItems.rows+target.slot,0));
    switch(interfere){
        case 11:e->r.linked=qtrue;break;
        case 12:e->s.modelindex++;break;
        case 13:replace_target(e);break;
        case 14:cod1LiveItems.rows[target.slot].serial++;break;
        case 15:e->s.pos.trType=TR_INTERPOLATE;break;
        case 16:level.time++;break;
        case 17:level.restarted=qtrue;break;
        case 18:live_req->now_ms++;break;
        case 19:live_svc->notify_death=NULL;break;
        case 20:cod1EntityLinks[target.slot].owner=target;break;
        case 21:g_entities[binding.slot].tagParent=e;break;
        case 22:scriptModelThreads[binding.slot].tree.revision++;break;
        case 23:cod1EntityLinkHeads[binding.slot]=target.slot+1;break;
        case 24:e->r.contents=0;break;
        case 25:e->s.apos.trBase[0]++;break;
        case 26:cod1LiveItems.services.script_register=NULL;break;
        case 27:cod1LiveItems.serial++;break;
        case 28:cod1LiveItems.rows[target.slot].consumed=1;break;
        case 29:cod1LiveItems.rows[target.slot].ground++;break;
        case 30:cod1EntityLinkBusy=1;break;
        case 31:cod1LiveItemGuard.active=1;break;
    }
}
static int provider_current(void *p){
    gentity_t*e=g_entities+target.slot;
    assert(p==&target);checks++;
    if(checks<=2){
        if(!interfere)assert(e->inuse&&e->r.linked&&EntityDeleteEligible(&target));
        if(checks==1){
            if(interfere==1)return 0;
            if(interfere==2)cod1LiveItems.rows[target.slot].serial++;
            if(interfere==3)replace_target(e);
        }else if(interfere==4)return 0;
    }else if(checks==3||checks==4){
        assert(e->inuse&&!e->r.linked&&!EntityDeleteEligible(&target)&&!ScriptItemAttached(&target));
        if(interfere==32+checks-3)return 0;
        if(interfere==34+checks-3)replace_target(e);
        if(interfere==36+checks-3)cod1LiveItems.rows[target.slot].serial++;
        if(interfere==38+checks-3)e->r.currentOrigin[1]++;
        if(interfere==40+checks-3){
            assert(!G_Cod1EntityFree(&target));
        }
    }else{
        assert(checks==5&&G_Cod1EntityDeleteRetiredIdentity(&target,NULL));
        assert(!G_Cod1ItemLifecycleOwns(&target)&&cod1DeleteAttempts[target.slot].retired);
        if(interfere==42)return 0;
        if(interfere==43)replace_target(e);
    }
    return 1;
}
static int provider_death(void *p,char *why,size_t cap){
    gentity_t*e=g_entities+target.slot;
    assert(p==&target&&!deaths++&&ScriptItemBody(&target));
    if(why&&cap)*why=0;
    switch(interfere){
        case 5:return 0;
        case 6:replace_target(e);break;
        case 7:e->s.apos.trBase[0]++;break;
        case 8:cod1LiveItems.rows[target.slot].serial++;break;
        case 9:cod1EntityLinks[target.slot].local[0]++;break;
        case 10:cod1LinkTags[target.slot].index++;break;
    }
    return 1;
}
static GscEntityRef sibling(void){
    gentity_t*e=G_Spawn();GscEntityRef ref;GscEntityLinkRequest q={0};
    assert(e&&G_Cod1EntityCapture(e,&ref));
    e->classname="script_origin";e->s.eType=ET_GENERAL;
    G_Cod1EntityLinkOriginBorn(&ref);
    q.child=ref;q.parent=binding;q.now_ms=level.time;q.operation=GSC_ENTITY_LINK_ATTACH;q.explicit_offsets=1;
    assert(EntityLinkInvoke(NULL,&q,error,sizeof(error),GscMapItemCurrent,NULL));
    return ref;
}
static void setup_item(int which,int arg,int attach){
    GscDeleteTransactionRequest req={0};GscDeleteTransactionServices svc={0};
    const GscDeleteTransactionHost*h=G_Cod1EntityDeleteTransactionHost();
    gentity_t*e,*parent=NULL;
    GscEntityLinkRequest q={0};
    vec3_t at={-5.5f,67,180},rot={-20,13,22};
    GscEntityRef left={0},right={0};
    assert(!armed);
    reset();
    txCount=0;
    deaths=checks=0;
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
        if(attach>=4)right=sibling();
        if(attach!=5)strcpy(q.tag,"tag_origin");
        q.child=target;q.parent=binding;q.now_ms=level.time;q.operation=GSC_ENTITY_LINK_ATTACH;q.explicit_offsets=1;
        assert(EntityLinkInvoke(NULL,&q,error,sizeof(error),GscMapItemCurrent,NULL));
        assert(ScriptItemAttached(&target));
        if(attach>=4)left=sibling();
        frameOk=0;stamp=99;
        if(attach>=2&&attach!=5){
            G_RunItem(e);
            assert(ScriptItemBody(&target)&&e->s.pos.trType==TR_INTERPOLATE);
            if(attach==3){
                q.operation=GSC_ENTITY_UNLINK;
                assert(EntityLinkInvoke(NULL,&q,error,sizeof(error),GscMapItemCurrent,NULL));
                assert(!ScriptItemAttached(&target)&&e->s.pos.trType==TR_STATIONARY);
            }
        }
    }
    assert(EntityDeleteEligible(&target));
    int live=e->r.linked,tr=e->s.pos.trType,wp=cod1LiveItems.rows[target.slot].wp;
    assert(live&&e->s.eType==ET_ITEM);
    if(which==14){assert(wp==37);weapon37++;}
    if(attach>=4){
        assert(cod1EntityLinkHeads[binding.slot]==left.slot+1);
        assert(cod1EntityLinks[left.slot].next==target.slot+1&&cod1EntityLinks[target.slot].next==right.slot+1);
    }
}
