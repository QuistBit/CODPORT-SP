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
static void deletion(int which,int arg,int attach){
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
    req.entity=target;req.now_ms=3150;svc.context=&target;
    svc.current=provider_current;svc.notify_death=provider_death;*error=0;
    live_req=&req;live_svc=&svc;
    if(interfere==44)req.entity.generation++;
    if(interfere==45)req.entity.epoch++;
    if(interfere==46)e->r.linked=qfalse;
    if(interfere==47)e->neverFree=qtrue;
    if(interfere==48)cod1EntityLinks[target.slot].parent.generation++;
    if(interfere==49)cod1LiveItems.rows[target.slot].consumed=1;
    if(interfere==50)cod1LiveItems.rows[target.slot].immediate=0;
    if(interfere==51)level.spawning=1;
    if(interfere==52)g_entities[binding.slot].tagParent=e;
    armed=1;
    int accepted=h->invoke(h->user,&req,&svc,error,sizeof(error));
    armed=0;
    printf("delete c=%d arg=%d kind=%d tr=%d wp=%d fault=%d rc=%d checks=%d death=%d unlink=%d linked=%d alive=%d same=%d attached=%d item=%d retired=%d exact=%d changed=%d\n",
       which,arg,attach,tr,wp,interfere,accepted,checks,deaths,txCount,e->r.linked,e->inuse,G_Cod1EntitySameAllocation(&target),ScriptItemAttached(&target),
       G_Cod1ItemLifecycleOwns(&target),cod1DeleteAttempts[target.slot].retired,G_Cod1EntityDeleteRetiredIdentity(&target,NULL),changed);
    if(interfere){
        int committed=interfere==42||interfere==43;
        if(changed)assert(!memcmp(e,&replacement,sizeof(*e))&&!G_Cod1EntitySameAllocation(&target));
        if(interfere==30)cod1EntityLinkBusy=0;
        if(interfere==31)cod1LiveItemGuard.active=0;
        assert(accepted==(interfere==43));
        if(!accepted)assert(strstr(error,"R204 delete"));
        if(interfere>=44)assert(!deaths&&!txCount&&!checks);
        if(!committed){assert(e->inuse);invalid++;}
        else{assert(!G_Cod1ItemLifecycleOwns(&target)&&cod1DeleteAttempts[target.slot].retired);finalized++;}
        stale+=changed;
        return;
    }
    total++;
    assert(deaths==1&&txCount==1&&!e->r.linked&&!ScriptItemAttached(&target));
    assert(!EntityLinkOwner(&target)&&!EntityDeleteEligible(&target));
    if(attach>=4){
        assert(cod1EntityLinkHeads[binding.slot]==left.slot+1);
        assert(cod1EntityLinks[left.slot].next==right.slot+1&&!cod1EntityLinks[right.slot].next);
        assert(EntityLinkOwner(&left)&&EntityLinkOwner(&right));
        assert(EntityLinkSame(&cod1EntityLinks[right.slot].parent,&binding)&&EntityLinkSame(&cod1EntityLinks[left.slot].parent,&binding));
    }else if(attach)assert(!cod1EntityLinkHeads[binding.slot]);
    if(attach)assert(G_Cod1EntitySameAllocation(&binding)&&G_Cod1ScriptTreeCurrent(&binding,&scriptModelThreads[binding.slot].tree));
#if PRIOR
    assert(!accepted&&checks==2&&strstr(error,"R204 delete"));
    assert(G_Cod1EntitySameAllocation(&target)&&e->inuse&&G_Cod1ItemLifecycleOwns(&target));
    assert(!cod1DeleteAttempts[target.slot].retired&&!G_Cod1EntityDeleteRetiredIdentity(&target,NULL));
    assert(!LiveItemBodyFields(&target));
    /* Only the stopped control fixture restores the single link bit to
     * re-evaluate the former admission, then restores the observed body. */
    gentity_t observed=*e;
    e->r.linked=qtrue;assert(EntityDeleteEligible(&target)&&ScriptItemBody(&target));*e=observed;
#else
    assert(accepted&&checks==5&&!*error&&!e->inuse&&!G_Cod1ItemLifecycleOwns(&target));
    assert(cod1DeleteAttempts[target.slot].retired&&G_Cod1EntityDeleteRetiredIdentity(&target,NULL));
    assert(!strcmp(e->classname,"freed")&&e->freetime==level.time);
#endif
    assert(!h->invoke(h->user,&req,&svc,error,sizeof(error))&&deaths==1&&txCount==1);
    G_InitGentity(e);e->health=734;replacement=*e;
    assert(!h->invoke(h->user,&req,&svc,error,sizeof(error))&&deaths==1&&txCount==1);
    assert(!G_Cod1EntitySameAllocation(&target)&&!memcmp(&replacement,e,sizeof(*e)));
}
int main(void){
    int classes[]={4,6,7,8,9,13,14,16,17,18,19,20,27,28,29,30,31,33,35,38,39,40,41,42,43,46};
    cwTableHost_t reader={&readcount,registry_current,registry_list,registry_read};
    _set_error_mode(_OUT_TO_STDERR);
    setvbuf(stdout,NULL,_IONBF,0);dllEntry(engine);
    assert(_setmode(_fileno(stdin),_O_BINARY)!=-1);
    assert(CW_LoadOriginalTable(&reader)==48&&readcount==48);
    for(int k=0;k<26;k++)for(int a=0;a<3;a++){
        desired=(k+a)%2?13:0;
        ++combinations;
        for(int p=0;p<6;p++)deletion(classes[k],a,p);
    }
    assert(combinations==78&&total==468&&weapon37==18);
#if !PRIOR
    for(interfere=1;interfere<=52;++interfere)deletion(14,1,2);
    assert(invalid==50&&finalized==2&&stale==6);
#endif
    printf("PASS deletion variants=%d cases=%d faults=%d committed=%d reused=%d\n",combinations,total,invalid,finalized,stale);
    return 0;
}
