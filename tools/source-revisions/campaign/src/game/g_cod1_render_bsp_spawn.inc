#include "g_cod1_render_bsp.h"

RT_BspState rtBsp;

int G_RenderBspStart(int restart) {
    char owner[MAX_QPATH],map[MAX_QPATH],script[MAX_QPATH];
    memset(&rtBsp,0,sizeof(rtBsp));
    trap_Cvar_VariableStringBuffer("sv_rtMap",owner,sizeof(owner));
    if (!*owner) return 1;
    trap_Cvar_VariableStringBuffer("mapname",map,sizeof(map));
    trap_Cvar_VariableStringBuffer("g_cod1GscTestScript",script,sizeof(script));
    rtBsp.models=trap_Cvar_VariableIntegerValue("sv_rtCount");
    if (restart || g_gametype.integer!=GT_SINGLE_PLAYER || strcmp(owner,map) ||
        trap_Cvar_VariableIntegerValue("dedicated") || trap_Cvar_VariableIntegerValue("savegame_loading") ||
        trap_Cvar_VariableIntegerValue("rt_batch")!=1 || trap_Cvar_VariableIntegerValue("rt_exit")!=1 ||
        trap_Cvar_VariableIntegerValue("rt_trace")!=1 || trap_Cvar_VariableIntegerValue("rt_static") ||
        trap_Cvar_VariableIntegerValue("g_cod1GscGraphStartup") ||
        trap_Cvar_VariableIntegerValue("g_cod1GscBspConstruct") || *script ||
        rtBsp.models<1 || rtBsp.models>MAX_INLINE_MODELS || strlen(map)>48) return 0;
    Com_sprintf(rtBsp.map,sizeof(rtBsp.map),"maps/%s.bsp",map);
    rtBsp.active=1;
    return 1;
}

static int RT_BspReadPose(RT_BspPose *p,const char *classname) {
    int i;
    char extra;
    if (p->source || strlen(classname)>=sizeof(p->classname)) return 0;
    p->source=rtBsp.records;
    Q_strncpyz(p->classname,classname,sizeof(p->classname));
    for (i=0;i<level.numSpawnVars;i++) {
        const char *key=level.spawnVars[i][0],*value=level.spawnVars[i][1];
        if (!Q_stricmp(key,"angle")) {
            VectorClear(p->angles);
            if (sscanf(value,"%f %c",&p->angles[YAW],&extra)!=1) return 0;
        } else if (!Q_stricmp(key,"origin") || !Q_stricmp(key,"angles")) {
            float *v=!Q_stricmp(key,"origin")?p->origin:p->angles;
            if (v==p->origin) p->hasOrigin=1;
            if (sscanf(value,"%f %f %f %c",&v[0],&v[1],&v[2],&extra)!=3) return 0;
        }
    }
    for (i=0;i<3;i++) if (!(p->origin[i]>=-1000000 && p->origin[i]<=1000000 &&
                            p->angles[i]>=-360000 && p->angles[i]<=360000)) return 0;
    return 1;
}

int G_RenderBspIndex(const char *model) {
    int value=0;
    if (!model || model[0]!='*' || model[1]<'1' || model[1]>'9') return 0;
    while (*++model) {
        if (*model<'0' || *model>'9') return 0;
        value=10*value+(*model-'0');
        if (value>=rtBsp.models || value>=MAX_INLINE_MODELS) return 0;
    }
    return value;
}

/* Index the original records, but instantiate only the real spawn point.
 * No mission-controlled actors, triggers, movers or scripts are started. */
static int RT_BspRecord(void) {
    char *classname,*model;
    int index;
    ++rtBsp.records;
    G_SpawnString("classname","",&classname);
    if (!Q_stricmp(classname,"info_player_start"))
        return RT_BspReadPose(&rtBsp.start,classname)?1:-1;
    G_SpawnString("model","",&model);
    index=G_RenderBspIndex(model);
    if (index && !RT_BspReadPose(&rtBsp.brush[index],classname))
        rtBsp.brush[index].source=-1; /* ambiguous or malformed source */
    return 0;
}
