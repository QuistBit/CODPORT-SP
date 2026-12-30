/* Script creation after map startup. GAME 30F90 -> 414D0 compares the
 * actual classname in table order. An internal key or an inventory enum
 * is not a class. A port interaction must refer to the same definition. */
static int ScriptItemService(void) {
    return cod1LiveItems.selected && cod1LiveItems.epoch==cod1EntityEpoch &&
        cod1LiveItems.services.script_register && cod1LiveItems.services.script_acquire;
}
static int ScriptItemClass(const char *name,Cod1LiveItem *out,char *error,size_t size) {
    cod1ItemDescriptor_t d;
    const cod1AmmoRegistryWeapon_t *binding;
    int i,wp;
    if(!name||!name[0]||!out||!ScriptItemService()||!LiveItemMap()||
        !CAR_Current(&cod1LiveItems.registry))return 0;
    for(i=0;i<cod1LiveItems.registry.weaponCount;++i) {
        const cwDef_t *def=CW_Get(i);
        if(!def)return 0;
        if(!strcmp(CW_String(def,"radiantName"),name))break;
    }
    /* A miss can still refer to a registered static class. Once a row
     * matches, a failed binding must never adopt the next matching row. */
    if(i==cod1LiveItems.registry.weaponCount)return -1;
    binding=&cod1LiveItems.registry.weapons[i+1];
    if(binding->cwIndex!=i||!CI_Descriptor(i+1,&d)||!d.dynamic||d.type!=1||
       d.weapon_index!=i||strcmp(d.classname,name)||!d.model_present[0]||!d.models[0][0]) {
        LiveItemError(error,size,"script class lost its original descriptor or world model");
        return 0;
    }
    for(wp=1;wp<WP_NUM_WEAPONS;++wp)if(CW_WeaponRoot(wp)==i)break;
    if(wp==WP_NUM_WEAPONS) {
        LiveItemError(error,size,"script class has no matching interaction slot");
        return 0;
    }
    memset(out,0,sizeof(*out));
    out->descriptor=d;out->cap=i+1;out->wp=wp;out->immediate=1;
    out->ordinary=!binding->pickup.clipOnly;
    out->count=out->ordinary?0:(d.quantity>0?d.quantity:1);
    return 1;
}
static int ScriptItemBody(const GscEntityRef *ref) {
    const gentity_t *e;
    if(!G_Cod1ItemLifecycleOwns(ref)||!cod1LiveItems.rows[ref->slot].immediate||
        !ScriptItemService()||!LiveItemBody(ref))return 0;
    e=g_entities+ref->slot;
    return !e->tagParent&&!e->tagName&&!e->teamchain&&!e->teammaster&&
        !(e->flags&FL_TEAMSLAVE)&&!e->cod1DroppedAmmo;
}
