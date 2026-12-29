
/* Synchronous private profiler only. Restrict the bracket to the same
 * generic stage and complete main-view spans. GL state is never changed. */
static void C1Draw_SplitFinish(void){qglFinish();}
static void C1Draw_SplitPre(int count,const glIndex_t *indices,int stage,const char *pass){
    unsigned state=(unsigned)glState.glStateBits;
    if(state!=0x10000165u&&state!=0x100u)return;
    if(state==0x100u&&(count!=2220||tess.numVertexes!=412))return;
    if(stage!=0||!tess.shader||indices!=tess.indexes||count!=tess.numIndexes||
       backEnd.projection2D||backEnd.viewParms.isPortal||backEnd.viewParms.frameSceneNum!=1||
       !qglFinish||strcmp(pass,"generic")||
       (r_primitives->integer?r_primitives->integer:(qglLockArraysEXT?2:1))!=2)return;
    C1Draw_SplitBegin(state,tess.shader->index,tess.shader->name,glState.currenttextures[0],
                      backEnd.refdef.time,tess.numVertexes,count,C1Draw_SplitFinish);
}

/* The measured function has returned. Close its existing scope before
 * looking up cached texture names or copying strings. Never query GL. */
static void C1Draw_Record(int count, const glIndex_t *indices, int stage, const char *pass) {
    C1DrawInfo *out = C1Draw_End();
    int unit, i;
    if (!out) return;
    out->viewTime = backEnd.refdef.time;
    out->scene = backEnd.viewParms.frameSceneNum;
    out->hud = backEnd.projection2D;
    out->portal = !out->hud && backEnd.viewParms.isPortal;
    out->stage = stage;
    out->shader = tess.shader ? tess.shader->index : -1;
    out->passes = tess.numPasses;
    out->state = (unsigned)glState.glStateBits;
    out->fog = tess.fogNum;
    out->vertices = tess.numVertexes;
    out->batchIndexes = tess.numIndexes;
    out->indexes = count;
    out->subset = (indices != tess.indexes || count != tess.numIndexes);
    out->primitives = r_primitives->integer ? r_primitives->integer : (qglLockArraysEXT ? 2 : 1);
    Q_strncpyz(out->pass, pass, sizeof(out->pass));
    if (tess.shader)
        Q_strncpyz(out->material, tess.shader->name, sizeof(out->material));
    /* Context only. Tessellation may merge entities. Actual contributing
     * actor parts are tracked separately by captured surface, after flush. */
    if (!out->hud && backEnd.currentEntity && backEnd.currentEntity->e.reType == RT_MODEL) {
        i = backEnd.currentEntity->e.hModel;
        if (i > 0 && i < tr.numModels && i < MAX_MOD_KNOWN && tr.models[i]) {
            out->hModel = i;
            Q_strncpyz(out->model, tr.models[i]->name, sizeof(out->model));
        }
    }
    for (unit = 0; unit < 2 && unit < NUM_TEXTURE_BUNDLES; ++unit) {
        int tex = glState.currenttextures[unit];
        out->tex[unit] = tex;
        if (tex <= 0) continue;
        for (i = 0; i < tr.numImages && i < MAX_DRAWIMAGES; ++i) {
            const image_t *image = tr.images[i];
            if (image && image->texnum == (GLuint)tex) {
                Q_strncpyz(out->image[unit], image->imgName, sizeof(out->image[unit]));
                break;
            }
        }
    }
}
