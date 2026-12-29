/* Optional read-only FX/HUD diagnostic. Sample the selected texture while
 * the stage owns its GL unit. Do not select, bind, re-upload or change it.
 * r_cod1ImageTrace separately reports the CPU pixels at upload. */
#define COD1_FX_TRACE_LIMIT 256
typedef struct {
    const shaderStage_t *stage;
    int unit,texture,kind;
    int lo,hi;
    byte rgb[3];
} cod1FxTraceKey_t;

static cvar_t *cod1FxTrace;
static int cod1FxTraceCount;
static cod1FxTraceKey_t cod1FxSeen[COD1_FX_TRACE_LIMIT];

/* Called on renderer registration, never from a draw on the SMP thread. */
void R_Cod1FxTraceInit(void) {
    cod1FxTrace=ri.Cvar_Get?ri.Cvar_Get("r_cod1FxTrace","0",0):NULL;
    cod1FxTraceCount=0;
}

static qboolean Cod1FxTraceName(const char *name) {
    static const char *const prefixes[]={
        "gfx/effects/","gfx/impact/","gfx/hud/","gfx/reticle/",
        "ui/assets/reticle","hud","hint","smoke","cod1/grenade_feedback/"
    };
    int i;
    for(i=0;i<(int)(sizeof(prefixes)/sizeof(prefixes[0]));i++)
        if(!Q_stricmpn(name,prefixes[i],(int)strlen(prefixes[i])))return qtrue;
    return qfalse;
}

static void Cod1FxVertexAlpha(int *low,int *high) {
    int i,lo=255,hi=0;
    for(i=0;i<tess.numVertexes;i++) {
        int a=tess.svars.colors[i][3];
        if(a<lo)lo=a;
        if(a>hi)hi=a;
    }
    *low=lo;
    *high=hi;
}

static void Cod1FxTraceDraw(const shaderStage_t *stage,int stageIndex,int unit) {
    const refEntity_t *entity=backEnd.currentEntity?&backEnd.currentEntity->e:NULL;
    const textureBundle_t *bundle;
    const image_t *image;
    cod1FxTraceKey_t *key;
    int kind,texture,i,n,frame=0,lo=255,hi=0;
    const int varying=cod1FxTrace && cod1FxTrace->integer==2;
    GLint binding=0,alphaBits=-1,format=0,src=0,dst=0,func=0,env=0;
    GLint wrapS=0,wrapT=0,minFilter=0,magFilter=0;
    GLfloat ref=0;
    GLboolean writeDepth=0;
    if(!stage || !tess.shader || tess.numIndexes<=0 || tess.numVertexes<=0 ||
       tess.numVertexes>SHADER_MAX_VERTEXES || unit<0 || unit>=NUM_TEXTURE_BUNDLES ||
       glState.currenttmu!=unit || cod1FxTraceCount>=COD1_FX_TRACE_LIMIT)return;
    kind=backEnd.projection2D?-1:(entity?(int)entity->reType:-2);
    if(kind!=RT_POLY && kind!=RT_SPRITE &&
       !(kind==-1 && tess.shader==tr.defaultShader) &&
       !Cod1FxTraceName(tess.shader->name))return;
    if(!ri.Printf || !qglIsEnabled || !qglGetIntegerv || !qglGetBooleanv ||
       !qglGetFloatv || !qglGetTexParameteriv ||
       !qglGetTexEnviv)return;
    /* Mode 2 distinguishes a later particle using a shader already seen
     * during pregame. Keep the existing per-registration log bound.
     * Sampled vertex colour cannot establish emitter identity. */
    if(varying)Cod1FxVertexAlpha(&lo,&hi);
    texture=glState.currenttextures[unit];
    for(i=0;i<cod1FxTraceCount;i++) {
        key=&cod1FxSeen[i];
        if(key->stage==stage && key->unit==unit && key->texture==texture && key->kind==kind &&
           (!varying || (key->lo==lo && key->hi==hi &&
             !memcmp(key->rgb,tess.svars.colors[0],sizeof(key->rgb)))))return;
    }
    key=&cod1FxSeen[cod1FxTraceCount++];
    key->stage=stage;key->unit=unit;key->texture=texture;key->kind=kind;
    bundle=&stage->bundle[unit];
    n=bundle->numImageAnimations;
    for(i=0;i<n && i<MAX_IMAGE_ANIMATIONS;i++)
        if(bundle->image[i] && bundle->image[i]->texnum==(GLuint)texture){frame=i;break;}
    image=bundle->image[frame];
    if(!varying)Cod1FxVertexAlpha(&lo,&hi);
    key->lo=lo;key->hi=hi;
    for(i=0;i<3;i++)key->rgb[i]=tess.svars.colors[0][i];
    qglGetIntegerv(GL_TEXTURE_BINDING_2D,&binding);
    /* A missing texture-level query leaves alphaBits unknown. Retain the
     * independent sampler, binding and blend measurements. */
    if(qglGetTexLevelParameteriv) {
        qglGetTexLevelParameteriv(GL_TEXTURE_2D,0,GL_TEXTURE_ALPHA_SIZE,&alphaBits);
        qglGetTexLevelParameteriv(GL_TEXTURE_2D,0,GL_TEXTURE_INTERNAL_FORMAT,&format);
    }
    qglGetTexParameteriv(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,&wrapS);
    qglGetTexParameteriv(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,&wrapT);
    qglGetTexParameteriv(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,&minFilter);
    qglGetTexParameteriv(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,&magFilter);
    qglGetTexEnviv(GL_TEXTURE_ENV,GL_TEXTURE_ENV_MODE,&env);
    qglGetIntegerv(GL_BLEND_SRC,&src);
    qglGetIntegerv(GL_BLEND_DST,&dst);
    qglGetIntegerv(GL_ALPHA_TEST_FUNC,&func);
    qglGetFloatv(GL_ALPHA_TEST_REF,&ref);
    qglGetBooleanv(GL_DEPTH_WRITEMASK,&writeDepth);
    ri.Printf(PRINT_ALL,
        "CoD1 FX draw: shader=%s index=%d default=%d stage=%d unit=%d kind=%d handle=%d "
        "image=%s frame=%d name/cache/gl=%u/%d/%d tex2D=%d format=0x%x alphaBits=%d "
        "wrap=0x%x,0x%x filter=0x%x,0x%x env=0x%x gen=%d,%d "
        "rgb=%d,%d,%d vertexAlpha=%d..%d bits=0x%lx/0x%lx blend=%d,0x%x,0x%x "
        "alphaTest=%d,0x%x,%.4f depth=%d,%d\n",
        tess.shader->name,tess.shader->index,tess.shader==tr.defaultShader||tess.shader->defaultShader,
        stageIndex,unit,kind,entity?entity->customShader:0,
        image?image->imgName:"(none)",frame,image?image->texnum:0,texture,binding,
        qglIsEnabled(GL_TEXTURE_2D),format,alphaBits,wrapS,wrapT,minFilter,magFilter,env,
        stage->rgbGen,stage->alphaGen,tess.svars.colors[0][0],tess.svars.colors[0][1],
        tess.svars.colors[0][2],lo,hi,(unsigned long)stage->stateBits,glState.glStateBits,
        qglIsEnabled(GL_BLEND),src,dst,qglIsEnabled(GL_ALPHA_TEST),func,ref,
        qglIsEnabled(GL_DEPTH_TEST),writeDepth);
}

#define COD1_FX_TRACE_DRAW(stage,index,unit) \
    do { if(cod1FxTrace && cod1FxTrace->integer>0) Cod1FxTraceDraw(stage,index,unit); } while(0)
