/* Native campaign. Pin the physical vehicle and its animation cursor at
 * the MODEL query. The two DObj reads resolve a name, then sample that
 * exact row in the same frame. Neither read advances the animation. */
#include "../bg_cod1_tag_pose.h"
#include "../bg_cod1_entity_link_math.h"

typedef struct {
    int active,time,frameNumber;
    GscTreeModel model;
    cod1PlaySpace_t space;
    uint64_t cursor,frame;
    float origin[3],angles[3];
} GscVehicleFxPin;

static int GscVehicleFxCurrent(const GscVehicleFxPin *pin,const GscTagFxQuery *q) {
    const GscVehicleRow *r;
    GscTreeModel live;
    if(!pin->active || !G_Cod1GscNativeCampaignActive() || !G_Cod1ScriptFrameEntered() ||
       level.time!=pin->time || level.framenum!=pin->frameNumber ||
       !G_Cod1EntitySameAllocation(&q->entity) ||
       !G_Cod1VehicleScriptTree(&q->entity,&live) ||
       memcmp(&live,&pin->model,sizeof(live)) || live.topology!=q->model_identity)return 0;
    r=GscVehicleFind(&q->entity);
    return r && !strcmp(q->model_name,r->model) && pin->cursor==r->treeCursor &&
        !memcmp(&pin->space,&r->treeSpace,sizeof(pin->space)) &&
        !memcmp(pin->origin,g_entities[q->entity.slot].r.currentOrigin,sizeof(pin->origin)) &&
        !memcmp(pin->angles,g_entities[q->entity.slot].r.currentAngles,sizeof(pin->angles));
}
static int GscVehicleFxQuery(GscVehicleFxPin *pin,GscTagFxQuery *q,int now) {
    const GscVehicleRow *r;
    const gentity_t *e;
    cod1ScriptTagResult_t row;
    int status;
    if(q->phase==GSC_TAG_FX_MODEL) {
        memset(pin,0,sizeof(*pin));
        if(!G_Cod1EntitySameAllocation(&q->entity))return 0;
        e=&g_entities[q->entity.slot];
        if(e->s.density==COD1_VEHICLE_NET_MARKER && G_Cod1GscNativeCampaignActive()) {
            if(!G_Cod1ScriptFrameEntered() ||
               !G_Cod1VehicleScriptTree(&q->entity,&pin->model))return 0;
            r=GscVehicleFind(&q->entity);
            if(!r || !r->model[0] || strlen(r->model)>=sizeof(q->model_name))return 0;
            pin->active=1;pin->time=level.time;pin->frameNumber=level.framenum;
            pin->cursor=r->treeCursor;pin->space=r->treeSpace;
            memcpy(pin->origin,e->r.currentOrigin,sizeof(pin->origin));
            memcpy(pin->angles,e->r.currentAngles,sizeof(pin->angles));
            q->model_identity=pin->model.topology;q->model_present=1;
            memset(q->model_name,0,sizeof(q->model_name));strcpy(q->model_name,r->model);
            return GscVehicleFxCurrent(pin,q);
        }
    }
    if(!pin->active)return G_Cod1EntityTagFxQuery(NULL,now,q,NULL,0);
    if(!GscVehicleFxCurrent(pin,q))return 0;
    status=G_Cod1VehicleScriptTag(&q->entity,&pin->model,q->tag,-1,&row);
    if(!GscVehicleFxCurrent(pin,q))return 0;
    if(status==-1)return 1; /* proved absent, preserve bone_index == -1 */
    if(status!=1 || !row.frame || row.index<0 || row.hasMatrix)return 0;
    pin->frame=row.frame;q->bone_index=row.index;
    return 1;
}
/* Failure text belongs to this immediate read. Do not retry the tag
 * or advance the vehicle clock to obtain a diagnostic. */
static const char *GscVehicleFxSampleError(const GscVehicleFxPin *pin,const GscTagFxQuery *q,
    cod1TagPose_t *pose) {
    cod1ScriptTagResult_t row;
    float world[12];
    if(!GscVehicleFxCurrent(pin,q) || !pin->frame || q->bone_index<0)return "vehicle binding";
    if(G_Cod1VehicleScriptTag(&q->entity,&pin->model,q->tag,q->bone_index,&row)!=1)
        return "vehicle bone sample";
    if(row.frame!=pin->frame || row.index!=q->bone_index || row.hasMatrix!=1)
        return "vehicle bone frame";
    if(!GscVehicleFxCurrent(pin,q))return "vehicle changed during sample";
    if(!C1EL_Parent(pin->origin,pin->angles,1,row.matrix,world))return "world transform";
    memcpy(pose->basis,world,sizeof(pose->basis));
    memcpy(pose->origin,world+9,sizeof(pose->origin));
    return CT_PoseValid(pose)?NULL:"world pose";
}
