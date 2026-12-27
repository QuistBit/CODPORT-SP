/* A catalog brush is addressed only in the CM world that owns it. This
 * exercises ET_MOVER and its actual submodel, without starting map scripts
 * or enabling a gameplay trigger in a diagnostic session. */
static int RT_BspBrushSource(const RT_Row *row) {
    size_t n=strlen(rtBsp.map);
    int index;
    const char *type;
    if (strcmp(row->kind,"inline") || (row->zone!=0 && row->zone!=1) ||
        strcmp(row->mode,row->zone?"script_brushmodel":"inline") ||
        strncmp(row->name,rtBsp.map,n) || row->name[n]!='#') return 0;
    index=G_RenderBspIndex(row->name+n+1);
    if (!index || rtBsp.brush[index].source<=0) return 0;
    type=rtBsp.brush[index].classname;
    if (!strcmp(type,"script_brushmodel")) return index;
    if (row->zone==0 && (!strcmp(type,"func_door_rotating") || !strcmp(type,"trigger_use"))) return index;
    return 0;
}

static int RT_BspBrush(RT_Object *o,int model,vec3_t center,vec3_t view,int *distance) {
    RT_BspPose *p=rtBsp.brush+model;
    int j;
    float t=.001f*rt.now;
    vec3_t angles,basis[3],mid,half;
    gentity_t *e=G_Spawn();
    if (!e || !G_Cod1EntityCapture(e,&o->owner)) return 0;
    o->active=1;
    Com_sprintf(o->model,sizeof(o->model),"*%d",model);
    e->model=o->model;
    e->classname=p->classname;
    e->s.eType=ET_MOVER;
    e->s.groundEntityNum=ENTITYNUM_NONE;
    e->r.svFlags=SVF_USE_CURRENT_ORIGIN;
    e->moverState=MOVER_POS1;
    VectorCopy(p->origin,o->origin);
    VectorCopy(p->angles,angles);
    if (o->spec.zone==1) {
        /* Sample the same deterministic motion as the range's mover demo. */
        o->origin[0]+=90*sinf(t);
        angles[YAW]+=25*t;
    }
    G_SetOrigin(e,o->origin);
    G_SetAngle(e,angles);
    trap_SetBrushModel(e,e->model);
    if (!G_Cod1EntitySameAllocation(&o->owner) || e->s.modelindex!=model || !e->r.bmodel) return 0;
    e->r.contents=0;
    trap_LinkEntity(e);
    if (!G_Cod1EntitySameAllocation(&o->owner) || !e->r.linked || e->s.solid!=SOLID_BMODEL ||
        !e->r.bmodel || e->s.modelindex!=model) return 0;
    AnglesToAxis(angles,basis);
    VectorCopy(o->origin,center);
    for (j=0;j<3;j++) {
        float a=e->r.mins[j],b=e->r.maxs[j];
        if (!(a>=-1000000 && a<=b && b<=1000000)) return 0;
        mid[j]=.5f*(a+b);
        half[j]=.5f*(b-a);
        VectorMA(center,mid[j],basis[j],center);
    }
    /* The brush pivot need not be at its geometric midpoint. Start normal
     * to the thinner dimension, with enough room for the bounding sphere. */
    VectorSet(view,half[2]<half[0] && half[2]<half[1]?55.0f:5.0f,angles[YAW]+(half[1]<half[0]?90.0f:0.0f),0);
    *distance=(int)(2.5f*VectorLength(half))+16;
    if (*distance<64) *distance=64;
    if (*distance>2800) *distance=2800;
    G_Printf("[render_test] stage=game zone=%c page=%d slot=%d ent=%d type=%d model=%d class=%s "
             "source=%d pose=%s xyz=%.3f,%.3f,%.3f forward=%.4f,%.4f,%.4f angles=%.2f,%.2f,%.2f "
             "time=%d visible=1 linked=1 name=%s\n",
             'A'+o->spec.zone,o->spec.page,o->spec.slot,e->s.number,e->s.eType,e->s.modelindex,
             p->classname,p->source,o->spec.zone?"move":"source",
             o->origin[0],o->origin[1],o->origin[2],basis[0][0],basis[0][1],basis[0][2],
             angles[0],angles[1],angles[2],rt.now,e->model);
    return 1;
}

static int RT_BspBrushEye(RT_Object *o,const vec3_t center,int distance,int automatic,
                          vec3_t angles,vec3_t eye) {
    static const float offsets[]={0,180,90,-90,45,-45,135,-135};
    vec3_t forward;
    int i,n=automatic?8:1;
    float yaw=angles[YAW];
    for (i=0;i<n;i++) {
        trace_t trace;
        if (!G_Cod1EntitySameAllocation(&o->owner)) return -1;
        angles[YAW]=yaw+offsets[i];
        AngleVectors(angles,forward,NULL,NULL);
        VectorMA(center,-(float)distance,forward,eye);
        trap_Trace(&trace,center,NULL,NULL,eye,o->owner.slot,MASK_SOLID);
        if (!G_Cod1EntitySameAllocation(&o->owner)) return -1;
        if (trace.fraction==1 && !trace.startsolid && !trace.allsolid) return 1;
    }
    angles[YAW]=yaw;
    AngleVectors(angles,forward,NULL,NULL);
    VectorMA(center,-(float)distance,forward,eye);
    return 0;
}
