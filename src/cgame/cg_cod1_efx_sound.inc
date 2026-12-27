/* Ordinary loaded one-shots for terminal Sound on a script world effect.
 * The alias resolver and mixer limits are shared with GAME's one-shot path.
 * No generated command, registry slot, file fallback or synthetic map name. */
#include "../game/bg_cod1_script_sound_packet.h"

typedef struct {
    sfxHandle_t handle;
    int channel;
    float probability,vmin,vmax,pmin,pmax,dmin,dmax;
} ceSoundVariant;
struct ceScriptSound_s {
    char map[128];
    unsigned count;
    int deviceOff;
    float total;
    ceSoundVariant variants[COD1_SS_VARIANTS];
};
typedef struct {
    const ceScriptLease *lease;
    const ceCached *candidate;
    int id;
    uint64_t scene;
    char map[128];
} ceSoundLoad;

static int ceSoundOwns(const ceSoundLoad *s) {
    return s && s->scene==ceScriptSceneGeneration &&
           ceScriptOwns(s->id,s->candidate->path,s->lease->generation,s->candidate->scriptTicket) &&
           !strcmp(s->map,cgs.mapname);
}
static int ceSoundCurrent(void *user) {
    ceSoundLoad *s=(ceSoundLoad *)user;
    return ceSoundOwns(s) && ceScriptCurrent(s->lease) && ceSoundOwns(s);
}
static int ceSoundList(void *user,char *out,size_t cap) {
    int count;
    if(!ceSoundCurrent(user))return -1;
    count=trap_Cod1FS_GetFileList("soundaliases",".csv",out,(int)cap);
    return count>=COD1_SS_TABLES?-1:count;
}
static int ceSoundRead(void *user,const char *path,char **out,size_t *size) {
    fileHandle_t file=0;
    int n,ok=0;
    char *bytes=NULL;
    if(!ceSoundCurrent(user))return 0;
    n=trap_FS_FOpenFile(path,&file,FS_READ);
    if(!file)return 0;
    if(ceSoundCurrent(user) && n>0 && n<=(int)COD1_SS_TABLE_BYTES) {
        bytes=(char *)calloc((size_t)n,1);
        if(bytes && ceSoundCurrent(user)) {
            trap_FS_Read(bytes,n,file);
            ok=ceSoundCurrent(user) && !memchr(bytes,0,(size_t)n);
        }
    }
    trap_FS_FCloseFile(file);
    if(!ok || !ceSoundCurrent(user)) { free(bytes);return 0; }
    *out=bytes;*size=(size_t)n;
    return 1;
}
static void ceSoundRelease(void *user,char *text) { (void)user;free(text); }
static int ceSoundExists(void *user,const char *path) {
    fileHandle_t file=0;
    int n;
    if(!ceSoundCurrent(user) || strlen(path)>=MAX_QPATH ||
       !Q_stricmpn(path,"sound/music/",12))return 0;
    n=trap_FS_FOpenFile(path,&file,FS_READ);
    if(!file)return 0;
    trap_FS_FCloseFile(file);
    return n>0 && ceSoundCurrent(user);
}
static int ceSoundResolve(ceCached *candidate,int id,const char *alias,const ceScriptLease *lease) {
    ceSoundLoad scope;
    Cod1SSFiles files={&scope,ceSoundCurrent,ceSoundList,ceSoundRead,ceSoundRelease,ceSoundExists};
    Cod1SSDiagnostic diag;
    Cod1SSPlan *plan;
    Cod1SSResourceStatus status;
    struct ceScriptSound_s *sound=NULL;
    unsigned i;
    int ok=0;
    if(!*cgs.mapname || strlen(cgs.mapname)>=sizeof(scope.map))return 0;
    scope.lease=lease;scope.candidate=candidate;scope.id=id;
    scope.scene=ceScriptSceneGeneration;
    strcpy(scope.map,cgs.mapname);
    plan=(Cod1SSPlan *)malloc(sizeof(*plan));
    if(!plan)return 0;
    status=Cod1ScriptSoundResolve(&files,alias,scope.map,plan,&diag);
    if(!ceSoundCurrent(&scope))goto done;
    if(status!=COD1_SS_RESOURCE_READY || !plan->count) {
        CG_Printf("CoD1 SCRIPT_FX_R115: sound alias refused %s in %s (status %d reason %d line %u)\n",
                  alias,candidate->path,(int)status,(int)diag.reason,diag.line);
        goto done;
    }
    sound=(struct ceScriptSound_s *)calloc(1,sizeof(*sound));
    if(!sound)goto done;
    strcpy(sound->map,scope.map);
    for(i=0;i<plan->count;++i) {
        const Cod1SSVariant *v=plan->variants+i;
        ceSoundVariant *row=sound->variants+i;
        /* World one-shot only. Never reinterpret streamed voices, captions,
         * master/slave mixes, entity-local channels or music as visual FX. */
        if(v->streamed || v->mix_mode || *v->subtitle ||
           (!Cod1SS_Equal(v->channel,"auto") && !Cod1SS_Equal(v->channel,"voice")) ||
           v->volume_max>C1S_GAIN_MAX/C1S_ALIAS_GAIN || v->pitch_min<0.25f || v->pitch_max>4 ||
           (v->dist_max!=0 && v->dist_max<v->dist_min) ||
           !CQ_Finite(sound->total+v->probability))goto done;
        row->channel=Cod1SS_Equal(v->channel,"voice")?CHAN_VOICE:CHAN_AUTO;
        row->probability=v->probability;
        row->vmin=v->volume_min;row->vmax=v->volume_max;
        row->pmin=v->pitch_min;row->pmax=v->pitch_max;
        row->dmin=v->dist_min;row->dmax=v->dist_max;
        sound->total+=row->probability;
    }
    if(!(sound->total>0))goto done;
    sound->count=plan->count;
    for(i=0;i<sound->count;++i) {
        if(!ceSoundCurrent(&scope))goto done;
        sound->variants[i].handle=trap_S_RegisterSound(plan->variants[i].path);
        if(!ceSoundCurrent(&scope))goto done;
        if(!sound->variants[i].handle) {
            char device[8]={0};
            /* The resolver has admitted every file, row and map. Only an
             * explicitly inactive device may suppress the whole audio
             * branch. Never accept a partially registered variant set. */
            if(i)goto done;
            trap_Cvar_VariableStringBuffer("s_cod1DeviceActive",device,sizeof(device));
            if(!ceSoundCurrent(&scope) || device[0]!='0' || device[1])goto done;
            CG_Printf("CoD1 SCRIPT_FX_R115: device inactive, silent alias %s in %s\n",
                      alias,candidate->path);
            if(!ceSoundCurrent(&scope))goto done;
            sound->deviceOff=1;
            break;
        }
    }
    candidate->sound=sound;sound=NULL;ok=1;
done:
    free(plan);free(sound);
    /* A cancelled load can be retried under the next scene. */
    return ceSoundOwns(&scope)?ok:-1;
}
static int ceEffectSoundBusy;
static int ceSoundReady(const ceCached *c) {
    return !c->sound || (!ceEffectSoundBusy && !strcmp(c->sound->map,cgs.mapname));
}
/* Keep the R194 alias draws on their own stream. Registering or rendering
 * a world sound must never change visual choices or shell ejection. */
static float ceSoundUnit(void) {
    ceScriptSoundRandom=ceScriptSoundRandom*1664525u+1013904223u;
    return (ceScriptSoundRandom>>8)*(1.0f/16777216.0f);
}
static void ceSoundDispatch(const ceCached *c,vec3_t origin) {
    const struct ceScriptSound_s *sound=c->sound;
    const ceSoundVariant *v;
    unsigned i,pick=0;
    float gain,pitch,draw;
    if(!sound || sound->deviceOff)return;
    draw=ceSoundUnit()*sound->total;
    for(i=0;i<sound->count;i++) {
        if(sound->variants[i].probability>0)pick=i;
        draw-=sound->variants[i].probability;
        if(draw<0)break;
    }
    v=sound->variants+pick;
    gain=C1S_ALIAS_GAIN*(v->vmin+(v->vmax-v->vmin)*ceSoundUnit());
    pitch=v->pmin+(v->pmax-v->pmin)*ceSoundUnit();
    /* The visual tree has committed. This callback may clear the cache,
     * so keep no accesses to the cached definition after the mixer call. */
    ceEffectSoundBusy=1;
    trap_Cod1StartAliasSound(origin,ENTITYNUM_WORLD,v->channel,v->handle,gain,pitch,v->dmin,v->dmax);
    ceEffectSoundBusy=0;
}
