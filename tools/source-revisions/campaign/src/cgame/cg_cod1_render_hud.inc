/* CGAME render_test H showcase. No inventory/selection, clock, prediction or
 * live compass motion is changed. Handles come from the normal HUD registry. */
static void RTC_HudLayer(int slot,int log,const char *kind,const char *route,
                         qhandle_t handle,int active,const char *name) {
    if (log)
        CG_Printf("[render_test] stage=client zone=H page=-1 slot=%d kind=%s route=%s handle=%d accepted=%d name=%s\n",
                  slot,kind,route,handle,handle>0 && active,name && *name?name:"-");
}
const char *CG_RenderTestHudSample(int slot,int log) {
    static const int weapons[]={WP_NONE,WP_BAR,WP_BAR,WP_BAR,WP_GRENADE_PINEAPPLE,
                                WP_PANZERFAUST,WP_FG42,WP_SPRINGFIELD};
    static const char *const labels[]={"Compass","BAR","BAR / spread 255","BAR / blocked",
                                       "Frag grenade","Panzerfaust","FG42 / ADS","Springfield / ADS"};
    playerState_t ps;
    const cwDef_t *d;
    int index;
    if (!cg_renderTestActive || !cg.snap || slot<0 || slot>=8) return NULL;
    if (!CodHud_Init()) {
        RTC_HudLayer(slot,log,"hud","disabled",0,0,"hud");
        return "HUD unavailable";
    }
    if (!slot) {
        float size=CodHud_CompassSize();
        /* Fixed north, same native size. Center the viewport away from the
         * screen edge to expose the full alpha fringe on both backgrounds. */
        CodHud_CompassLayers(CodHud_Width()*.5f-80*size,240+80*size,size,90);
        RTC_HudLayer(slot,log,"image","compass-back",codHud.compassBack,size>0,"gfx/hud/hud@compassback.tga");
        RTC_HudLayer(slot,log,"image","compass-highlight",codHud.compassHighlight,size>0,"gfx/hud/hud@compasshighlight.tga");
        RTC_HudLayer(slot,log,"image","compass-face",codHud.compassFace,size>0,"gfx/hud/hud@compassface.tga");
        RTC_HudLayer(slot,log,"image","compass-arrow",codHud.compassArrow,size>0,"gfx/hud/hud@compass_arrow.tga");
        return labels[slot];
    }
    memset(&ps,0,sizeof(ps));
    ps.weapon=weapons[slot];
    ps.stats[STAT_HEALTH]=100;
    d=CW_PSDef(&ps);
    index=d?CW_Find(d->name):-1;
    if (index<0 || index>=CW_MAX_DEFS) {
        RTC_HudLayer(slot,log,"weapon","unavailable",0,0,va("wp_%d",ps.weapon));
        return "WeaponDef unavailable";
    }
    if (slot<6) {
        int drawn;
        if (slot==2) ps.aimSpreadScaleFloat=255;
        if (slot==3) ps.stats[STAT_COD1_EDGES]=C1FF14Pack(0,C1FF14_BLOCK);
        drawn=CodHud_Crosshair(&ps);
        if (slot==4 || *CW_String(d,"reticleCenter"))
            RTC_HudLayer(slot,log,"image","hip-center",codHud.hipCenter[index],
                         drawn&CODHUD_CENTER,CW_String(d,"reticleCenter"));
        if (slot!=4 || *CW_String(d,"reticleSide"))
            RTC_HudLayer(slot,log,"image","hip-side",codHud.hipSide[index],
                         drawn&CODHUD_SIDE,CW_String(d,"reticleSide"));
    } else {
        int kind=CG_Cod1ReticleKind(CW_String(d,"adsOverlayReticle"));
        qhandle_t mask=CodHud_RegisterMaterial(d,"adsOverlayShader");
        float alpha;
        int valid,lines;
        ps.stats[STAT_COD1_ADS]=1000;
        alpha=CG_Cod1ScopeAlpha(&ps);
        valid=alpha>0 && CW_Number(d,"adsOverlayWidth")>0 && CW_Number(d,"adsOverlayHeight")>0;
        lines=valid && (kind==COD1_RETICLE_FG42 || kind==COD1_RETICLE_SPRINGFIELD ||
                        kind==COD1_RETICLE_GEWEHR43);
        if (valid)
            CodHud_ScopeLayers(d,kind,mask,alpha,cgs.glconfig.vidWidth*.5f,cgs.glconfig.vidHeight*.5f);
        RTC_HudLayer(slot,log,"shader","ads-mask",mask,valid,CW_String(d,"adsOverlayShader"));
        RTC_HudLayer(slot,log,"shader","ads-line-v",codHud.scopeSoftLine,lines,"hudSoftLine");
        RTC_HudLayer(slot,log,"shader","ads-line-h",codHud.scopeSoftLineH,lines,"hudSoftLineH");
    }
    return labels[slot];
}
