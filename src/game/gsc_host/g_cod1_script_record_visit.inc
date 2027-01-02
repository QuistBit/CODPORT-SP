/* A normal or deathplant script_model. The existing entity visit owns the
 * update, including retirement after the first terminal pose. */
#include "../../qcommon/cod1_actor_scripted_record14.h"
static int RecordEdgeCurrent(const GscEntityRef *ref,const C1EntityLink *edge){
    if(!edge)return !ScriptMotionParent(ref);
    return EntityLinkSame(&edge->owner,ref) && EntityLinkCapable(ref) &&
        EntityLinkRecordModel(ref) && G_Cod1EntitySameAllocation(&edge->parent) &&
        !memcmp(edge,cod1EntityLinks+ref->slot,sizeof(*edge));
}
static int RecordFollow(const GscEntityRef *ref,const C1EntityLink *edge,uint64_t turn,
        const c1asr14Pose_t *pose,c1elFollow_t *out,float rebind[12]){
    float parent[12];
    int ok;
    if(cod1EntityLinkBusy || !turn)return 0;
    cod1EntityLinkBusy=1;cod1EntityLinkCancelled=0;
    ok=EntityLinkRecordFrame(ref,edge,turn,parent) &&
        EntityLinkRecordFrame(ref,edge,turn,rebind) &&
        G_Cod1LinkReadStamp(ref)==turn &&
        C1EL_FollowRecord(pose,edge->reference,parent,rebind,out);
    cod1EntityLinkBusy=0;cod1EntityLinkCancelled=0;
    return ok;
}
static int RecordCurrent(const GscEntityRef *ref,const GscTreeModel *tree,
        uint64_t turn,const GscScriptPlayback *play,uint64_t cursor,
        uint32_t clip,unsigned plant,const GscTreeModel *seal,int now,int frame,const C1EntityLink *edge) {
    return level.time==now && level.framenum==frame &&
        G_Cod1LinkReadStamp(ref)==turn && G_Cod1ScriptPlayback(ref,tree)==play &&
        !memcmp(tree,seal,sizeof(*seal)) && play->cursor==cursor &&
        play->clip==clip && play->deathPlant==plant && plant<=1 &&
        !play->pending && RecordEdgeCurrent(ref,edge) &&
        !scriptMotion[ref->slot][0].owner.epoch && !scriptMotion[ref->slot][1].owner.epoch;
}

/* A scripted death follows the sampled world root horizontally.
 * Project onto the local walkable plane and tilt in the model's yaw
 * frame. Always use the fresh sample so corrections never accumulate.
 * Allow one step up and one standing height down. A cliff or a steep
 * face is not support. Preserve the authored motion there. */
static int RecordDeathPlant(const GscEntityRef *ref,c1asr14Pose_t *pose){
    const double rad=3.14159265358979323846/180.0;
    cod1SpatialTraceQuery_t input={0},sent;
    trace_t hit={0};
    double yaw,x,y,z,n2;
    input.version=COD1_SPATIAL_VERSION;input.bytes=sizeof(input);
    input.passEntity[0]=(int)ref->slot;input.passEntity[1]=ENTITYNUM_NONE;
    input.contentsMask=COD1_SPATIAL_FLOOR_MASK;
    memcpy(input.start,pose->origin,sizeof(input.start));
    memcpy(input.end,pose->origin,sizeof(input.end));
    input.start[2]+=18.f;input.end[2]-=64.f;
    sent=input;
    if(trap_Cod1SpatialBoxTrace(&sent,&hit)!=COD1_SPATIAL_OK||memcmp(&input,&sent,sizeof(input))||
       !isfinite(hit.fraction)||hit.fraction<0||hit.fraction>1)return 0;
    if(hit.startsolid||hit.allsolid||hit.fraction==1)return 1;
    if(!isfinite(hit.endpos[2])||hit.endpos[2]<input.end[2]||hit.endpos[2]>input.start[2])return 0;
    yaw=pose->angles[1]*rad;
    x=cos(yaw)*hit.plane.normal[0]+sin(yaw)*hit.plane.normal[1];
    y=cos(yaw)*hit.plane.normal[1]-sin(yaw)*hit.plane.normal[0];
    z=hit.plane.normal[2];n2=x*x+y*y+z*z;
    if(!isfinite(n2)||n2<.99||n2>1.01)return 0;
    if(z<.7)return 1;
    pose->origin[2]=hit.endpos[2];
    pose->angles[0]+=(float)(atan2(x,z)/rad);
    pose->angles[2]+=(float)(atan2(-y,sqrt(x*x+z*z))/rad);
    return isfinite(pose->angles[0])&&isfinite(pose->angles[2]);
}

/* The ground query can invalidate the parent's pose. Keep the local
 * transform of the projected sample only for the same parent frame.
 * The clip's initial inverse remains the basis for the next sample. */
static int RecordRebindPlant(const GscEntityRef *ref,const C1EntityLink *edge,uint64_t turn,
        const float rebind[12],const c1asr14Pose_t *pose,float local[12]){
    float parent[12];
    int ok;
    if(cod1EntityLinkBusy || !turn)return 0;
    cod1EntityLinkBusy=1;cod1EntityLinkCancelled=0;
    ok=EntityLinkRecordFrame(ref,edge,turn,parent) &&
        G_Cod1LinkReadStamp(ref)==turn && !memcmp(parent,rebind,sizeof(parent)) &&
        C1EL_Bind(parent,0,pose->origin,pose->angles,local,NULL);
    cod1EntityLinkBusy=0;cod1EntityLinkCancelled=0;
    return ok;
}

/* The script scheduler may start a clip on the same tick its previous
 * moveto/rotateto reach the endpoint. The entity visit has not consumed
 * those commands yet. Check both axes before delivering either event.
 * The ordinary mover owns the endpoints and both completion callbacks. */
static int RecordFinishMotion(gentity_t *entity,const GscEntityRef *ref,
        const GscTreeModel *tree,const GscScriptPlayback *play){
    const ScriptMotionAxis *axes=scriptMotion[ref->slot];
    GscScriptPlayback before;
    c1asr14Record_t record;
    int i,result;
    if(!axes[0].owner.epoch&&!axes[1].owner.epoch)return 1;
    if(ScriptMotionParent(ref)||!play->recordLive||play->pending||!play->clip||play->deathPlant>1||
       !play->space.definition||!tree->topology||G_Cod1ScriptPlayback(ref,tree)!=play)return -1;
    memcpy(&record,play->record,sizeof(record));
    if(record.firstUpdate||record.clip!=play->clip||!C1ASR14_Record(&record))return -1;
    for(i=0;i<2;++i){
        const ScriptMotionAxis *axis=axes+i;
        const trajectory_t *tr=i?&entity->s.apos:&entity->s.pos;
        if(!axis->owner.epoch)continue;
        if(!EntityLinkSame(ref,&axis->owner)||axis->phaseCount<1||axis->phaseCount>3||
           axis->phase!=axis->phaseCount-1||memcmp(tr,&axis->trajectory,sizeof(*tr))||
           tr->trTime<0||tr->trDuration<=0||(int64_t)tr->trTime+tr->trDuration>level.time)return -1;
    }
    memcpy(&before,play,sizeof(before));
    result=G_Cod1ScriptMotionFrame(entity);
    if(result==2)return 2;
    if(result!=1||!G_Cod1EntitySameAllocation(ref)||G_Cod1ScriptPlayback(ref,tree)!=play||
       memcmp(&before,play,sizeof(before))||axes[0].owner.epoch||axes[1].owner.epoch)return -1;
    return 1;
}

/* Return 0 for no record, 1 for published, 2 for a retired allocation,
 * -1 for loss of authority.
 * Do not substitute an ordinary transform for a failed sample. */
static int RecordVisitOwned(gentity_t *entity) {
    GscEntityRef ref;
    ScriptModelThreadOwner *r;
    GscScriptPlayback *p;
    GscTreeModel seal;
    C1EntityLink snapshot;
    const C1EntityLink *edge=NULL;
    c1elFollow_t followed;
    float rebind[12];
    c1asr14Record_t record,prior;
    c1asr14Pose_t pose;
    cod1PlayRequest_t in={0};
    cod1PlayResult_t out={0};
    cod1PlaySample_t sample;
    uint64_t turn;
    unsigned plant;
    int result,end=0,now=level.time,frame=level.framenum;
    r=scriptModelThreads+entity->s.number;
    p=&r->playback;
    if (entity->tagParent || entity->tagName || !G_Cod1EntityCapture(entity,&ref) || ref.slot!=(unsigned)entity->s.number ||
        !(turn=G_Cod1LinkReadStamp(&ref)))return -1;
    if (ScriptMotionParent(&ref)) {
        snapshot=cod1EntityLinks[ref.slot];
        edge=&snapshot;
    }
    seal=r->tree;plant=p->deathPlant;
    result=RecordFinishMotion(entity,&ref,&r->tree,p);
    if(result!=1)return result;
    if (!RecordCurrent(&ref,&r->tree,turn,p,p->cursor,p->clip,plant,&seal,now,frame,edge))return -1;
    memcpy(&record,p->record,sizeof(record));
    if (record.clip!=p->clip || record.firstUpdate>1 || !C1ASR14_Record(&record))return -1;
    if (record.clip && p->space.definition) {
        if (!seal.topology)return -1;
        in.version=COD1_PLAYBACK_VERSION;in.bytes=sizeof(in);
        in.key=seal.key;in.topology=seal.topology;in.revision=seal.revision;
        in.space=p->space;in.cursor=p->cursor;in.operation=COD1_PLAY_SAMPLE;
        in.clip=p->clip;in.gameTime=now;
        if (trap_Cod1DObjPlayback(&in,NULL,&out,NULL)!=COD1_DOBJ_OK ||
            out.version!=in.version || out.bytes!=sizeof(out) || !out.frame ||
            out.cursor!=in.cursor || out.resume || out.count ||
            !RecordCurrent(&ref,&r->tree,turn,p,in.cursor,in.clip,plant,&seal,now,frame,edge) ||
            memcmp(&in.space,&p->space,sizeof(in.space)) ||
            !p->recordLive || memcmp(&record,p->record,sizeof(record)))return -1;
        memcpy(&sample,out.record,sizeof(sample));
        /* UpdatePose consumes part of the position and angle correction.
         * Callbacks must still see the original, unpublished record. */
        prior=record;
        /* Script models retain their allocation's angle correction rate
         * across clips. Other script tree owners keep the GAME default. */
        if (sample.clip!=record.clip || sample.present!=!!p->cursor ||
            !C1ASR14_UpdatePose(&record,sample.q,sample.translation,r->kind==1?r->angleLerpRate:540.f,&pose))return -1;
        if (edge) {
            if (!RecordFollow(&ref,edge,turn,&pose,&followed,rebind) ||
                !RecordCurrent(&ref,&r->tree,turn,p,in.cursor,in.clip,plant,&seal,now,frame,edge) ||
                !p->recordLive || memcmp(&prior,p->record,sizeof(prior)) ||
                memcmp(&in.space,&p->space,sizeof(in.space)))return -1;
            pose=followed.pose;
        }
        if (plant && (!RecordDeathPlant(&ref,&pose) ||
            (edge && (!RecordEdgeCurrent(&ref,edge) ||
                !RecordRebindPlant(&ref,edge,turn,rebind,&pose,followed.local))) ||
            !RecordCurrent(&ref,&r->tree,turn,p,in.cursor,in.clip,plant,&seal,now,frame,edge) ||
            !p->recordLive || memcmp(&prior,p->record,sizeof(prior)) ||
            memcmp(&in.space,&p->space,sizeof(in.space))))return -1;
        if (record.firstUpdate)
            end=C1ASR14_Finished(sample.present,sample.phase,sample.oldPhase,sample.cycle,sample.oldCycle);
        if (end<0)return -1;
        record.firstUpdate=1;
        if (end) {
            uint64_t work=out.frame;
            in.operation=COD1_PLAY_STOP;
            if (trap_Cod1DObjPlayback(&in,NULL,&out,NULL)!=COD1_DOBJ_OK ||
                out.version!=in.version || out.bytes!=sizeof(out) || out.frame!=work ||
                out.cursor<=in.cursor || !RecordCurrent(&ref,&r->tree,turn,p,in.cursor,in.clip,plant,&seal,now,frame,edge) ||
                !p->recordLive || memcmp(&prior,p->record,sizeof(prior)) ||
                memcmp(&in.space,&p->space,sizeof(in.space)))return -1;
            p->cursor=out.cursor;
            record.clip=p->clip=0;
            plant=p->deathPlant=0;
            if (!in.cursor && !G_Cod1ScriptPlayingSet(&ref,&r->tree))return -1;
        }
        memcpy(p->record,&record,sizeof(record));
    } else {
        if (record.clip) {
            /* The selector has explicitly detached the tree. A missing
             * asset, model or runtime slot alone cannot authorize this. */
            cod1PlaySpace_t empty={0};
            if (p->cursor || memcmp(&empty,&p->space,sizeof(empty)))return -1;
            p->clip=0;
        } else if (!record.firstUpdate)return -1;
        memcpy(pose.origin,entity->r.currentOrigin,sizeof(pose.origin));
        memcpy(pose.angles,entity->r.currentAngles,sizeof(pose.angles));
        plant=p->deathPlant=p->recordLive=0;
        memset(p->record,0,sizeof(p->record));
    }
    {
        uint64_t cursor=p->cursor;
        uint32_t clip=p->clip,live=p->recordLive;
        G_SetOrigin(entity,pose.origin);
        G_SetAngle(entity,pose.angles);
        trap_LinkEntity(entity);
        if (!RecordCurrent(&ref,&r->tree,turn,p,cursor,clip,plant,&seal,now,frame,edge) ||
            live!=p->recordLive || (live && memcmp(&record,p->record,sizeof(record))) ||
            memcmp(pose.origin,entity->r.currentOrigin,12) ||
            memcmp(pose.angles,entity->r.currentAngles,12))return -1;
        if (live) {
            if (edge)memcpy(cod1EntityLinks[ref.slot].local,followed.local,sizeof(followed.local));
            entity->s.pos.trType=entity->s.apos.trType=TR_INTERPOLATE;
        } else if (edge) {
            /* GAME 26720 publishes the stationary pose first, then 45670
             * owns the ordinary interpolated update in this same visit. */
            return G_Cod1EntityLinkRunEntity(entity)?1:-1;
        }
    }
    return 1;
}

int G_Cod1ScriptRecordVisit(gentity_t *entity) {
    int result;
    if (recordVisiting)return -1;
    if (!entity || (unsigned)entity->s.number>=MAX_GENTITIES)return -1;
    if (!scriptModelThreads[entity->s.number].playback.recordLive)return 0;
    recordVisiting=1;
    result=RecordVisitOwned(entity);
    recordVisiting=0;
    return result;
}
