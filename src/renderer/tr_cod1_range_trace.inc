cvar_t *r_renderTestTrace;
static cvar_t *r_renderTestSerial;
typedef struct {
    int handle,lod,material,serial;
    unsigned stamp;
    const char *reason;
} rtReport_t;
static rtReport_t r_renderReports[MAX_GENTITIES];

void R_RenderTestInit(void) {
    r_renderTestTrace=ri.Cvar_Get("rt_trace","0",CVAR_TEMP);
    r_renderTestSerial=ri.Cvar_Get("rt_serial","0",CVAR_TEMP);
    memset(r_renderReports,0,sizeof(r_renderReports));
}
void R_RenderTestSurface(int owner,int handle,int lod,int material,const char *reason) {
    rtReport_t *last;
    const char *shader;
    if (owner<=0 || owner>=MAX_GENTITIES || tr.viewParms.isPortal ||
        !r_renderTestTrace || !r_renderTestTrace->integer) return;
    last=r_renderReports+owner;
    if (last->reason && last->handle==handle && last->lod==lod && last->material==material &&
        !strcmp(last->reason,reason) && last->serial==r_renderTestSerial->integer &&
        (unsigned)tr.refdef.time-last->stamp<1000u) return;
    last->reason=reason; last->handle=handle; last->lod=lod; last->material=material;
    last->serial=r_renderTestSerial->integer; last->stamp=(unsigned)tr.refdef.time;
    shader=material>=0 && material<tr.numShaders && tr.shaders[material] ?
           tr.shaders[material]->name:"-";
    ri.Printf(PRINT_ALL,"[render_test] stage=renderer ent=%d tick=%d handle=%d lod=%d material=%d route=%s shader=%s\n",
              owner,tr.refdef.time,handle,lod,material,reason,shader);
}
void R_RenderTestModel(const trRefEntity_t *ent,int lod,int material,const char *reason) {
    R_RenderTestSurface(ent->e.entityNum,ent->e.hModel,lod,material,reason);
}
