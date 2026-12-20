/* Included after the model resource and paired pose transport owners. */
typedef struct {
    vec3_t start, end;
    const unsigned char *priorities;
    unsigned priorityCount, mask, mode;
    float fraction;
    vec3_t normal;
    unsigned surfaceFlags, hitGroup;
    int bone, startsolid, allsolid;
} C1LocationVisit;

/* Both face distances use the same handedness. A grazing interval and
 * entry at the incumbent are rejected. A start already inside is eligible
 * even if the previous surface published a negative fraction. */
static int CD_LocationAdmitted(const float *start,const float *end,
    const float *low,const float *high,float incumbent) {
    float first=0,last=incumbent;
    unsigned face,axis;
    for (face=0;face<2;++face) {
        const float *edge=face ? high : low;
        double side=face ? -1.0 : 1.0;
        for (axis=0;axis<3;++axis) {
            double a=side*((double)start[axis]-edge[axis]);
            float b=(float)(side*((double)end[axis]-edge[axis]));
            double span=(double)b-a;
            if (b<0) {
                if (a<0)
                    return 0;
                if ((double)last * -span > a) {
                    last=(float)(a/-span);
                    if (!(first<last)) return 0;
                }
            } else if (a<0 && (double)first * span < -a) {
                first=(float)(-a/span);
                if (!(first<last)) return 0;
            }
        }
    }
    return 1;
}

static double CD_LocationDot(const float *a,const float *b) {
    return ((double)a[0]*b[0]+(double)a[2]*b[2])+(double)a[1]*b[1];
}

static int CD_LocationSurfaces(const svC1ModelCollision_t *mesh,
    unsigned firstBone,const float (*rows)[16],C1LocationVisit *query) {
    unsigned groupIndex;
    for (groupIndex=0;groupIndex<mesh->groupCount;++groupIndex) {
        const svC1CollisionGroup_t *group=mesh->groups+groupIndex;
        c1dlBonePose_t pose;
        vec3_t localStart,localEnd,delta;
        unsigned i,j;
        if (!(group->contents & query->mask) || !group->primitiveCount)
            continue;
        C1DL_BonePoseFromRow(rows[firstBone+group->bone],&pose);
        if (!CS_Finite(pose.origin) || !CS_Finite(pose.axis[0]) ||
            !CS_Finite(pose.axis[1]) || !CS_Finite(pose.axis[2]))
            return 0;
        C1DL_ToBone(&pose,query->start,localStart);
        C1DL_ToBone(&pose,query->end,localEnd);
        if (!CS_Finite(localStart) || !CS_Finite(localEnd))
            return 0;
        if (!CD_LocationAdmitted(localStart,localEnd,group->bounds.mins,group->bounds.maxs,query->fraction))
            continue;
        VectorSubtract(localEnd,localStart,delta);
        for (i=0;i<group->primitiveCount;++i) {
            const svC1CollisionPrimitive_t *primitive=mesh->primitives+group->firstPrimitive+i;
            const float *plane=primitive->row[0],*edge1=primitive->row[1],*edge2=primitive->row[2];
            double a=CD_LocationDot(localStart,plane)-plane[3];
            double b=CD_LocationDot(localEnd,plane)-plane[3];
            double denominator,fraction,contact,point[3],u,v;
            if (!(a>0 && b<0))
                continue;
            a=(float)a;
            b=(float)b;
            denominator=a-b;
            if (!denominator)
                continue;
            fraction=(a-0.125)/denominator;
            if (!(fraction<query->fraction))
                continue;
            contact=a/denominator;
            for (j=0;j<3;++j) point[j]=(double)localStart[j]+contact*delta[j];
            u=(float)((point[2]*edge1[2]+(float)point[1]*(double)edge1[1])+(float)point[0]*(double)edge1[0]-edge1[3]);
            v=((float)point[2]*(double)edge2[2]+(float)point[1]*(double)edge2[1])+
                (float)point[0]*(double)edge2[0]-edge2[3];
            if (u< -0.001f || u>1.001f || v< -0.001f || u+v>1.001f)
                continue;
            query->fraction=(float)fraction;
            query->bone=(int)(firstBone+group->bone);
            query->surfaceFlags=group->surfaceFlags;
            for (j=0;j<3;++j)
                query->normal[j]=(float)(((double)pose.axis[0][j]*plane[0]+
                    (double)pose.axis[2][j]*plane[2])+(double)pose.axis[1][j]*plane[1]);
        }
    }
    return 1;
}

static int CD_ConsumeLocationPose(const cod1DObjInstance_t *object,
    const float (*rows)[16],unsigned bones,void *context) {
    C1LocationVisit *query=context;
    const c1dlBoneSphere_t *spheres[C1DT_MAX_MODELS];
    c1dlBoxTrace_t boxes;
    unsigned i;
    for (i=0;i<object->topology.modelCount;++i) {
        const c1dtModel_t *model=object->topology.models+i;
        const svC1ModelCollision_t *mesh=cod1DObjResources[object->resources[i].slot].collision;
        if (!mesh || mesh->boneCount!=model->boneCount)
            return 0;
        if (query->mode==COD1_LOCATION_BOX) {
            if (!mesh->boxesValid)
                return 0;
            spheres[i]=mesh->spheres;
        } else {
            if (!(mesh->contents & query->mask))
                continue;
            if (!mesh->surfacesValid)
                return 0;
            if (!CD_LocationSurfaces(mesh,model->firstBone,rows,query))
                return 0;
        }
    }
    if (query->mode==COD1_LOCATION_SURFACE)
        return isfinite(query->fraction) && CS_Finite(query->normal);
    if (!C1DL_DObjRayFromRows(&object->topology,rows,spheres,bones,
        query->priorities,query->priorityCount,query->start,query->end,
        query->fraction<0 ? 0 : query->fraction,&boxes))
        return 0;
    if (boxes.fraction<query->fraction ||
        (query->fraction>=0 && boxes.fraction==query->fraction && boxes.boneIndex>=0)) {
        query->fraction=boxes.fraction;
        query->bone=boxes.boneIndex;
        query->hitGroup=boxes.classification;
        VectorCopy(boxes.normal,query->normal);
    }
    query->startsolid=boxes.startsolid;
    query->allsolid=boxes.allsolid;
    return 1;
}

static int CD_LocationSurfaceAdmission(const cod1DObjInstance_t *object,uint32_t mask) {
    unsigned i;
    int available=0;
    for (i=0;i<object->topology.modelCount;++i) {
        const svC1ModelCollision_t *mesh=cod1DObjResources[object->resources[i].slot].collision;
        if (!mesh)
            return -1;
        if (!(mesh->contents & mask))
            continue;
        if (!mesh->surfacesValid)
            return -1;
        available=1;
    }
    return available;
}

static int CS_LocationTarget(int slot,const float *start,const float *end,uint32_t mask,
    const unsigned char *priorities,unsigned priorityCount,trace_t *best,cod1LocationPart_t *part) {
    const cod1SpatialActorState_t *state=cod1SpatialActors+slot;
    const cod1DObjInstance_t *object=CD_PoseObject(&state->key);
    cod1SpatialActorState_t before;
    C1LocationVisit query={0};
    c1mBounds_t bounds;
    vec3_t axis[3],modelStart,modelEnd;
    svCod1DObjFrameWork_t frame;
    sharedEntity_t *entities;
    uint64_t topologyMutation;
    unsigned i;
    int linkCount,entitySize,entityCount,visited;
    if (!object)
        return COD1_SPATIAL_STALE;
    memcpy(&before,state,sizeof(before));
    linkCount=before.entity->r.linkcount;
    query.mode=before.flags&0x10 ? COD1_LOCATION_SURFACE : COD1_LOCATION_BOX;
    if (query.mode==COD1_LOCATION_SURFACE) {
        int surfaces=CD_LocationSurfaceAdmission(object,mask);
        if (surfaces<=0)
            return surfaces==0 ? COD1_SPATIAL_OK : COD1_SPATIAL_UNAVAILABLE;
        if (!C1DT_FirstModelBounds(&object->topology,&bounds))
            return COD1_SPATIAL_UNAVAILABLE;
    } else {
        static const c1mBounds_t actorBounds={{-64,-64,-32},{64,64,72}};
        bounds=actorBounds;
    }
    for (i=0;i<3;++i) {
        bounds.mins[i]+=before.origin[i];
        bounds.maxs[i]+=before.origin[i];
    }
    if (!CS_Bounds(bounds.mins,bounds.maxs))
        return COD1_SPATIAL_INVALID;
    if (!CD_LocationAdmitted(start,end,bounds.mins,bounds.maxs,best->fraction))
        return COD1_SPATIAL_OK;
    AnglesToAxis(before.angles,axis);
    VectorSubtract(start,before.origin,modelStart);
    VectorSubtract(end,before.origin,modelEnd);
    for (i=0;i<3;++i) {
        query.start[i]=(float)CD_LocationDot(modelStart,axis[i]);
        query.end[i]=(float)CD_LocationDot(modelEnd,axis[i]);
    }
    if (!CS_Finite(query.start) || !CS_Finite(query.end))
        return COD1_SPATIAL_INVALID;
    query.fraction=best->fraction;
    query.mask=mask;
    query.priorities=priorities;
    query.priorityCount=priorityCount;
    query.bone=-1;
    frame=SV_Cod1DObjFrameWorkCurrent();
    if (!frame.generation || svCod1LocationVisitFrame==frame.generation)
        return COD1_SPATIAL_UNAVAILABLE;
    entities=sv.gentities;
    entitySize=sv.gentitySize;
    entityCount=sv.num_entities;
    topologyMutation=cod1DObjMutation;
    svCod1LocationVisitFrame=frame.generation;
    svCod1LocationMutated=0;
    visited=CD_VisitCollisionPose(&before.key,before.topologySerial,CD_ConsumeLocationPose,&query);
    svCod1LocationVisitFrame=0;
    if (svCod1LocationMutated || entities!=sv.gentities || entitySize!=sv.gentitySize ||
        entityCount!=sv.num_entities || cod1DObjMutation!=topologyMutation)
        return COD1_SPATIAL_STALE;
    if (!visited)
        return COD1_SPATIAL_UNAVAILABLE;
    if (memcmp(state,&before,sizeof(before)) || before.entity->r.linkcount!=linkCount)
        return COD1_SPATIAL_STALE;
    if (query.fraction<best->fraction && query.bone>=0) {
        const c1dtBone_t *bone=object->topology.bones+query.bone;
        trace_t result=*best;
        result.fraction=query.fraction;
        result.entityNum=slot;
        result.contents=(int)before.contents;
        result.surfaceFlags=(int)query.surfaceFlags;
        result.startsolid|=query.startsolid;
        for (i=0;i<3;++i) {
            result.endpos[i]=(float)((double)start[i]+(double)result.fraction*((double)end[i]-start[i]));
            result.plane.normal[i]=(float)(((double)axis[0][i]*query.normal[0]+
                (double)axis[2][i]*query.normal[2])+(double)axis[1][i]*query.normal[1]);
        }
        result.plane.dist=(float)CD_LocationDot(result.endpos,result.plane.normal);
        result.plane.type=PlaneTypeForNormal(result.plane.normal);
        result.plane.signbits=0;
        for (i=0;i<3;++i) if (result.plane.normal[i]<0) result.plane.signbits|=1u<<i;
        memset(result.plane.pad,0,sizeof(result.plane.pad));
        if (!CS_Finite(result.endpos) || !CS_Finite(result.plane.normal) || !isfinite(result.plane.dist))
            return COD1_SPATIAL_INVALID;
        part->actor=before.key;
        part->topology=before.topologySerial;
        part->kind=query.mode;
        part->model=bone->modelIndex;
        part->bone=bone->localBone;
        part->hitGroup=query.hitGroup;
        *best=result;
    } else {
        best->startsolid|=query.startsolid;
        best->allsolid|=query.allsolid;
    }
    return COD1_SPATIAL_OK;
}
