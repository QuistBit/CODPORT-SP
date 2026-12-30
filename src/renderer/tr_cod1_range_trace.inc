cvar_t *r_renderTestTrace;
static cvar_t *r_renderTestSerial;
/* Front-end observations only. A collision in this small table can repeat
 * a message. It must not hide another allocation or a second material. */
typedef struct {
    int owner,handle,lod,serial,revision;
    unsigned stamp;
    const char *reason;
    char levels[48];
    vec3_t origin,forward,up;
    unsigned seen[MAX_SHADERS / 32 + 1]; /* extra key for no surface */
} rtReport_t;
static rtReport_t r_renderReports[64];

void R_RenderTestInit(void) {
    r_renderTestTrace=ri.Cvar_Get("rt_trace","0",CVAR_TEMP);
    r_renderTestSerial=ri.Cvar_Get("rt_serial","0",CVAR_TEMP);
    memset(r_renderReports,0,sizeof(r_renderReports));
}
void R_RenderTestSurface(const trRefEntity_t *ent,int owner,int lod,const char *levels,
                         int material,const char *reason) {
    rtReport_t *last;
    const shader_t *shader;
    unsigned key,bit;
    if (!ent || owner<=0 || owner>=MAX_GENTITIES || tr.viewParms.isPortal ||
        !r_renderTestTrace || !r_renderTestTrace->integer || r_renderTestSerial->integer<=0) return;
    if (!levels) levels="-";
    last=r_renderReports+(owner&63);
    if (!last->reason || last->owner!=owner || last->handle!=ent->e.hModel || last->lod!=lod ||
        last->serial!=r_renderTestSerial->integer || last->revision!=r_renderTestSerial->modificationCount ||
        strcmp(last->reason,reason) || strcmp(last->levels,levels) ||
        /* After GAME publishes a new placement, the first interpolated
         * view can still be in flight. Record the settled pose as well. */
        (((tr.refdef.rdflags & RDF_COD1_RANGE_CLOCK) || r_renderTestTrace->integer==2) &&
         (!VectorCompare(last->origin,ent->e.origin) ||
          !VectorCompare(last->forward,ent->e.axis[0]) || !VectorCompare(last->up,ent->e.axis[2]))) ||
        (unsigned)tr.refdef.time-last->stamp>=1000u) {
        memset(last->seen,0,sizeof(last->seen));
        last->owner=owner; last->reason=reason; last->handle=ent->e.hModel; last->lod=lod;
        last->serial=r_renderTestSerial->integer; last->revision=r_renderTestSerial->modificationCount;
        last->stamp=(unsigned)tr.refdef.time;
        Q_strncpyz(last->levels,levels,sizeof(last->levels));
        VectorCopy(ent->e.origin,last->origin);
        VectorCopy(ent->e.axis[0],last->forward);
        VectorCopy(ent->e.axis[2],last->up);
    }
    key=(unsigned)material<MAX_SHADERS?(unsigned)material:MAX_SHADERS;
    bit=1u<<(key&31);
    if (last->seen[key>>5]&bit) return;
    last->seen[key>>5]|=bit;
    shader=key<MAX_SHADERS && material<tr.numShaders?tr.shaders[key]:NULL;
    ri.Printf(PRINT_ALL,"[render_test] stage=renderer ent=%d tick=%d handle=%d lod=%d material=%d route=%s shader=%s "
              "serial=%d levels=%s default=%d xyz=%.3f,%.3f,%.3f forward=%.4f,%.4f,%.4f up=%.4f,%.4f,%.4f\n",
              owner,tr.refdef.time,last->handle,lod,material,reason,shader?shader->name:"-",
              last->serial,levels,shader?(shader==tr.defaultShader || shader->defaultShader):-1,
              ent->e.origin[0],ent->e.origin[1],ent->e.origin[2],
              ent->e.axis[0][0],ent->e.axis[0][1],ent->e.axis[0][2],
              ent->e.axis[2][0],ent->e.axis[2][1],ent->e.axis[2][2]);
}
void R_RenderTestModel(const trRefEntity_t *ent,int lod,int material,const char *reason) {
    R_RenderTestSurface(ent,ent->e.entityNum,lod,NULL,material,reason);
}
