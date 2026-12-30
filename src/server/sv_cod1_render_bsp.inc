/* Only sprtmap can arm this fresh, private SP profile. Never infer a
 * diagnostic from a map name, an ordinary spmap or a user-set cvar. */
static cvar_t *sv_rtMap;

static void SV_RenderBspBind(const char *map,const char *crc) {
    Cvar_Set("sv_rtMap",map);
    Cvar_Set("sv_rtCrc",crc);
    Cvar_Set("sv_rtCount","0");
    Cvar_Set("rt_bspView","");
}

int SV_RenderBspActive(void) {
    return sv_rtMap && *sv_rtMap->string && sv_mapname &&
           !Q_stricmp(sv_rtMap->string,sv_mapname->string);
}

/* Refuse save reads before FS search or copying a checkpoint to the
 * working slot. A normal spmap still clears a preceding BSP binding. */
static int SV_RenderBatchBlocksLoad(void) {
    if (!com_sv_running || !com_sv_running->integer) return 0;
    if (SV_RenderBspActive()) return 1;
    if (sv_mapname && !Q_stricmp(sv_mapname->string,"actor_benchmark") &&
        sv_gametype && sv_gametype->integer==GT_SINGLE_PLAYER &&
        Cvar_VariableIntegerValue("ab_exit")==1) return 1;
    return sv_mapname && !Q_stricmp(sv_mapname->string,"render_test") &&
           sv_gametype && sv_gametype->integer==GT_SINGLE_PLAYER &&
           Cvar_VariableIntegerValue("rt_batch")==1 && Cvar_VariableIntegerValue("rt_exit")==1;
}

static int SV_RenderBspAdmit(const char *name,const char *crc) {
    const char *home=Cvar_VariableString("fs_homepath");
    const char *allowed="abcdefghijklmnopqrstuvwxyz0123456789_";
    char path[MAX_OSPATH],expected[128],actual[128],bsp[MAX_QPATH];
    FILE *marker;
    size_t n;
    if (Cmd_Argc()!=3 || !*name || strlen(name)>48 || strspn(name,allowed)!=strlen(name) ||
        !strcmp(name,"render_test") || !strcmp(name,"actor_benchmark") || strlen(crc)!=8 || strspn(crc,"0123456789abcdef")!=8 ||
        com_dedicated->integer || com_sv_running->integer || svs.initialized ||
        Cvar_VariableIntegerValue("com_buildScript") || Cvar_VariableIntegerValue("savegame_loading") ||
        Cvar_VariableIntegerValue("rt_batch")!=1 || Cvar_VariableIntegerValue("rt_exit")!=1 ||
        Cvar_VariableIntegerValue("rt_trace")!=1 || Cvar_VariableIntegerValue("rt_static") ||
        !*home || !Q_stricmp(home,Cvar_VariableString("fs_basepath")) ||
        !Q_stricmp(home,Cvar_VariableString("fs_cdpath")) ||
        strlen(home)+sizeof("/main/render_test.bspcase")>sizeof(path)) return 0;

    /* The marker must exist in this exact new home, never in the base
     * directory or an archive lower in the filesystem search order. */
    Com_sprintf(bsp,sizeof(bsp),"maps/%s.bsp",name);
    if (FS_FileIsInPAK(bsp,NULL)!=1) return 0;
    Com_sprintf(path,sizeof(path),"%s/main/render_test.bspcase",home);
    Com_sprintf(expected,sizeof(expected),"#render_test_bsp_v1\n%s %s\n",bsp,crc);
    marker=fopen(path,"rb");
    if (!marker) return 0;
    n=fread(actual,1,sizeof(actual),marker);
    if (ferror(marker)) n=0;
    fclose(marker);
    return n==strlen(expected) && !memcmp(actual,expected,n);
}
