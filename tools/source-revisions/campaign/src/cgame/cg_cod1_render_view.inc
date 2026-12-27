/* First-person DObj inspection on the local F showcase only.
 * A fixed pose uses the same authored XAnim leaves, timing and native
 * submission as gameplay. Shot effects use an isolated playback clock. */
void CG_RenderTestViewPose(cgRenderTestView_t *sample,int elapsed) {
    static const int actions[]={CN_IDLE,CN_FIRE,CN_RELOAD,CN_ADS_FIRE,
                                CN_RECHAMBER,CN_EMPTY_IDLE,CN_RAISE,CN_DROP};
    static const char *const fields[]={"idleAnim","fireAnim","reloadAnim","adsFireAnim",
                                      "rechamberAnim","emptyIdleAnim","raiseAnim","dropAnim"};
    const cwDef_t *def;
    const cgCod1NativeDefinition *clips;
    const char *route="view-definition",*clip="";
    int index,action,duration=0,alias=0,accepted=0;
    cwViewProfile profile;
    cod1NativeAnimState_t state;
    cod1NativeViewTags_t tags;
    refEntity_t gun;
    char model[CW_VIEW_PATH],setting[16];
    if (!cg_renderTestActive || !cg.snap || !sample || sample->slot<0 ||
        sample->slot>=8 || !*sample->name || elapsed<0) return;
    if (sample->noted && !sample->handle) return;
    action=actions[sample->slot];
    index=CW_Find(sample->name);
    def=CW_Get(index);
    if (!def) goto report;
    route="view-profile";
    if (!CW_ViewProfile(def,&profile)) goto report;
    clip=CW_String(def,fields[sample->slot]);
    if (!*clip) { clip=CW_String(def,"idleAnim"); alias=1; }
    route="view-xanim";
    if (!CG_Cod1NativeLoadDefinition(index,def)) goto report;
    clips=cg_cod1NativeDef+index;
    if (!sample->handle) {
        trap_Cvar_VariableStringBuffer("r_cod1NativeXModel",setting,sizeof(setting));
        route="view-mode";
        if (atoi(setting)<3) goto report;
        route="view-register";
        if (!CW_ViewResourceName(model,sizeof(model),"cod1native2/",def->name,0)) goto report;
        sample->handle=trap_R_RegisterModel(model);
        if (!sample->handle) goto report;
    }
    memset(&state,0,sizeof(state));
    state.version=COD1_NATIVE_STATE_VERSION; state.size=sizeof(state);
    state.flags=COD1_NATIVE_DRAW_VIEW;
    state.weight[action]=1;
    duration=CG_Cod1NativeDuration(def,clips,action);
    if (duration>0)
        state.time[action]=CG_Cod1NativeClamp((clips->loop[action]?elapsed%duration:elapsed)/(float)duration);
    else state.time[action]=(action==CN_IDLE || action==CN_EMPTY_IDLE)?1:0;
    if (CW_Number(def,"aimDownSight")) {
        int overlay=action==CN_ADS_FIRE?CN_ADS_UP:CN_ADS_DOWN;
        state.weight[overlay]=state.time[overlay]=1;
    }
    memset(&gun,0,sizeof(gun)); gun.hModel=sample->handle;
    VectorCopy(cg.refdef.vieworg,gun.origin); VectorCopy(gun.origin,gun.oldorigin);
    VectorCopy(gun.origin,gun.lightingOrigin); AxisCopy(cg.refdef.viewaxis,gun.axis);
    gun.renderfx=RF_DEPTHHACK|RF_FIRST_PERSON|RF_MINLIGHT|RF_LIGHTING_ORIGIN;
    memset(&tags,0,sizeof(tags)); tags.flashIndex=tags.brassIndex=-1;
    accepted=trap_R_AddCod1NativeView(&gun,&state,&tags)!=0;
    route=accepted?(alias?"view-idle-alias":"view-native2"):"view-submit";
    if (accepted && (action==CN_FIRE || action==CN_ADS_FIRE)) {
        const char *path=CW_String(def,"viewFlashEffect");
        if (*path) {
            int active;
            if (!sample->muzzle) {
                sample->muzzle=CG_Cod1EfxRegisterMuzzle(path);
                if (!sample->muzzle) sample->muzzle=-1;
            }
            active=CG_RenderTestSampleMuzzle(sample->muzzle,&gun,tags.flashIndex>=0?&tags.flash:NULL,elapsed);
            if (!sample->noted || sample->accepted!=accepted)
                CG_Printf("[render_test] stage=view-muzzle slot=%d effect=%d tag=%d age=%d active=%d name=%s\n",
                          sample->slot,sample->muzzle,tags.flashIndex,elapsed,active,path);
        }
    }
report:
    if (!sample->noted || sample->accepted!=accepted) {
        CG_Printf("[render_test] stage=client zone=F page=-1 slot=%d kind=viewweapon route=%s handle=%d accepted=%d name=%s\n",
                  sample->slot,route,sample->handle,accepted,def?def->name:sample->name);
        if (accepted)
            CG_Printf("[render_test] stage=view-pose slot=%d leaf=%d age=%d duration=%d fraction=%.6f flash=%d brass=%d clip=%s\n",
                      sample->slot,action,elapsed,duration,state.time[action],tags.flashIndex,tags.brassIndex,clip);
        sample->accepted=accepted;
        sample->noted=1;
    }
}
