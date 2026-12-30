/* CGAME 30022261 takes the accepted next snapshot, not an interpolation
 * or predicted state. The original rescans registered views after commands.
 * An empty request is inert. A changed selection replaces the paired model
 * while retaining clocks, events, aliases and the active definition. */
static qboolean CG_Cod1ApplyViewNames(snapshot_t *snap,snapshot_t *previous,unsigned levelId){
    int i,wire=snap->ps.cod1ViewHands,slot=Cod1ViewMapSlot(wire);
    int count=CW_Count();
    unsigned revision=CW_RegistryRevision();
    const char *text,*leaf;
    char name[MAX_QPATH];
    if(!slot)return Cod1ViewHandsName(wire)!=NULL;
    text=CG_ConfigString(CS_MODELS+slot);
    if(!text||!*text)return qtrue;
    if(!Cod1ViewMapLeaf(text)||strlen(text)>=sizeof(name)||count<0||count>CW_MAX_DEFS)return qfalse;
    strcpy(name,text);leaf=name+7;
    for(i=0;i<count;i++){
        cgCod1ViewAssets *v=&cg_cod1Views[i];
        const cwDef_t *def;
        cwViewProfile profile;
        cgCod1ViewHandle next;
        qhandle_t old=v->model;
        const char *prefix=Cod1ViewMapSlot(v->hands)?v->prefix:"xmodel/";
        if(!old||(!memcmp(prefix,name,7)&&!strcmp(v->profile.hands,leaf)))continue;
        def=CW_Get(i);
        if(!def||!*CW_String(def,"gunModel"))continue;
        profile=v->profile;
        if(!CW_ViewSelectHands(&profile,leaf)||!CG_Cod1ViewResource(def,&profile,&next))return qfalse;
        if(cg_cod1ViewChanging!=1||cg_cod1ViewLevel!=levelId||CW_RegistryRevision()!=revision||
           previous!=cg.snap||snap!=cg.nextSnap||snap->ps.cod1ViewHands!=wire||v->model!=old||
           !(text=CG_ConfigString(CS_MODELS+slot))||strcmp(text,name))return qfalse;
        v->profile.selectedHands=1;
        strcpy(v->profile.hands,profile.hands);
        memcpy(v->prefix,name,7);v->hands=wire;
        CG_Cod1UseViewHandle(v,&next);
        if(v->port&&v->port->weaponModel[W_FP_MODEL]==old)
            v->port->weaponModel[W_FP_MODEL]=v->model;
        if(cg_cod1ActiveRoot==i)cg_cod1ViewModel=v->model;
    }
    return qtrue;
}
qboolean CG_Cod1NextView(snapshot_t *snap,snapshot_t *previous){
    qboolean ok;
    unsigned stamp=cg_cod1ViewLevel;
    if(!snap||snap!=cg.nextSnap||!previous||previous!=cg.snap)return qfalse;
    if(cg_cod1ViewChanging){cg_cod1ViewChanging=-1;return qfalse;}
    if(!snap->ps.cod1ViewHands)return qtrue;
    cg_cod1ViewChanging=1;
    ok=CG_Cod1ApplyViewNames(snap,previous,stamp);
    if(stamp!=cg_cod1ViewLevel)return qfalse;
    if(cg_cod1ViewChanging!=1)ok=qfalse;
    cg_cod1ViewChanging=0;
    return ok;
}
