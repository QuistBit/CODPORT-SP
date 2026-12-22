/* v1 contains identity only. v2 supplies a sampled GAME pose for a
 * one-shot world effect. Both share the tag dictionary and replay cursor,
 * independently of the ordinary world FX sequence. */
#include "../game/bg_cod1_tag_pose.h"
static struct {
    uint64_t epoch,map_epoch,sequence;
    char tokens[COD1_TAG_FX_SLOTS][COD1_TAG_FX_TOKEN_CAPACITY];
    int have_time,last_time;
} cgCod1TagFx;
static int cgCod1TagFxBusy,cgCod1TagFxCancelled;

static void CFT_Reset(qboolean full) {
    if(full)memset(&cgCod1TagFx,0,sizeof(cgCod1TagFx));
    /* A soft visual/clock reset retains scene replay and entry identities. */
    else {cgCod1TagFx.have_time=0;cgCod1TagFx.last_time=0;}
}
static int CFT_Admit(const cod1TagFx_t *event) {
    int index;
    if(!CT_Validate(event) || event->epoch!=cgCod1ScriptFx.epoch || cg.time<0 ||
       (cgCod1TagFx.epoch==event->epoch && event->sequence<=cgCod1TagFx.sequence))return 0;
    if(cgCod1TagFx.epoch==event->epoch &&
       (event->map_epoch!=cgCod1TagFx.map_epoch ||
        (cgCod1TagFx.have_time && cg.time<cgCod1TagFx.last_time)))return 0;
    index=(int)event->dictionary_slot;
    if(cgCod1TagFx.epoch==event->epoch && cgCod1TagFx.tokens[index][0] &&
       strcmp(cgCod1TagFx.tokens[index],event->token))return 0;
    /* The transport token keeps raw case/spelling. A slot cannot be rebound
     * within the scene, even while its actor or model is unsupported. */
    if(cgCod1TagFx.epoch!=event->epoch) {
        CFT_Reset(qtrue);cgCod1TagFx.epoch=event->epoch;
        cgCod1TagFx.map_epoch=event->map_epoch;
    }
    strcpy(cgCod1TagFx.tokens[index],event->token);
    cgCod1TagFx.sequence=event->sequence;cgCod1TagFx.have_time=1;
    cgCod1TagFx.last_time=cg.time;return 1;
}
typedef struct {
    cod1ScriptFxClientLease_t resource;
    const cod1TagFx_t *event;
} CFT_PlayLease;

static int CFT_Current(void *user) {
    CFT_PlayLease *pin=(CFT_PlayLease *)user;
    const cod1TagFx_t *event=pin->event;
    return cgCod1TagFxBusy && !cgCod1TagFxCancelled && CFS_Current(&pin->resource) &&
        cgCod1TagFx.epoch==event->epoch && cgCod1TagFx.map_epoch==event->map_epoch &&
        cgCod1TagFx.have_time && cgCod1TagFx.last_time==cg.time &&
        cgCod1TagFx.sequence==event->sequence &&
        !strcmp(cgCod1TagFx.tokens[event->dictionary_slot],event->token);
}
static int CFT_Play(const cod1TagFx_t *event,const cod1TagPose_t *pose,
    const cod1ScriptFxClientLease_t *lease) {
    cod1ScriptFxResource_t resource;
    CFT_PlayLease pin;
    int index=(event->token[0]-'0')*10+event->token[1]-'0';
    int id;
    pin.event=event;pin.resource=*lease;
    if(!CFT_Current(&pin) || !CFS_ReadResource(index,&resource,&pin.resource) ||
       !CFT_Current(&pin))return 0;
    id=CFS_Acquire(&resource);
    if(!id || !CFT_Current(&pin))return 0;
    pin.resource=CFS_Lease(index);
    return CFT_Current(&pin) && CG_Cod1EfxScriptPlayBasis(id,pose->origin,
        pose->basis,CFT_Current,&pin);
}
void CG_Cod1TagFxCommand(void) {
    /* One extra byte detects an overlong token after trap_Argv truncation. */
    char copied[COD1_TAG_POSE_ARGC][COD1_TAG_FX_HEX_CAPACITY+1];
    const char *arguments[COD1_TAG_POSE_ARGC];
    cod1ScriptFxClientLease_t lease;
    cod1TagFx_t event;
    cod1TagPose_t pose;
    int i,count;
    if(!cgCod1ScriptFx.epoch)return;
    if(cgCod1TagFxBusy){cgCod1TagFxCancelled=1;return;}
    cgCod1TagFxBusy=1;cgCod1TagFxCancelled=0;
    CFS_SynchronizeGeneration();
    lease=CFS_Lease(0);count=trap_Argc();
    if(cgCod1TagFxCancelled || !CFS_Current(&lease) ||
       (count!=COD1_TAG_FX_ARGC && count!=COD1_TAG_POSE_ARGC))goto leave;
    for(i=0;i<count;++i) {
        memset(copied[i],0,sizeof(copied[i]));
        trap_Argv(i,copied[i],sizeof(copied[i]));
        if(cgCod1TagFxCancelled || !CFS_Current(&lease) || !memchr(copied[i],0,sizeof(copied[i])))goto leave;
        arguments[i]=copied[i];
    }
    if(count==COD1_TAG_POSE_ARGC) {
        if(!CT_DecodePose(count,arguments,&event,&pose))goto leave;
    } else if(!CT_DecodeCommand(count,arguments,&event))goto leave;
    if(cgCod1TagFxCancelled || !CFS_Current(&lease) || !CFT_Admit(&event))goto leave;
    /* Consume once before resource/renderer callbacks, including disabled
     * or unavailable visuals. Never invent a pose for v1. */
    if(count==COD1_TAG_POSE_ARGC)(void)CFT_Play(&event,&pose,&lease);
leave:
    cgCod1TagFxBusy=0;
}
