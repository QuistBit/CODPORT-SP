/* Normal script_model, including a bound model. The existing entity visit owns the
 * update, including retirement after the first terminal pose. */
#include "../../qcommon/cod1_actor_scripted_record14.h"
static int recordVisiting;
static int RecordEdgeCurrent(const GscEntityRef *ref,const C1EntityLink *edge){
    if(!edge)return !ScriptMotionParent(ref);
    return EntityLinkSame(&edge->owner,ref) && EntityLinkCapable(ref) &&
        EntityLinkDynamicModel(ref) && G_Cod1EntitySameAllocation(&edge->parent) &&
        !memcmp(edge,cod1EntityLinks+ref->slot,sizeof(*edge));
}
static int RecordFollow(const GscEntityRef *ref,const C1EntityLink *edge,uint64_t turn,
        const c1asr14Pose_t *pose,c1elFollow_t *out){
    float parent[12],rebind[12];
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
        uint32_t clip,const GscTreeModel *seal,int now,int frame,const C1EntityLink *edge) {
    return level.time==now && level.framenum==frame &&
        G_Cod1LinkReadStamp(ref)==turn && G_Cod1ScriptPlayback(ref,tree)==play &&
        !memcmp(tree,seal,sizeof(*seal)) && play->cursor==cursor &&
        play->clip==clip && !play->pending && RecordEdgeCurrent(ref,edge) &&
        !scriptMotion[ref->slot][0].owner.epoch && !scriptMotion[ref->slot][1].owner.epoch;
}

/* Return 0 for no record, 1 for published, -1 for loss of authority.
 * Do not substitute an ordinary transform for a failed sample. */
static int RecordVisitOwned(gentity_t *entity) {
    GscEntityRef ref;
    ScriptModelThreadOwner *r;
    GscScriptPlayback *p;
    GscTreeModel seal;
    C1EntityLink snapshot;
    const C1EntityLink *edge=NULL;
    c1elFollow_t followed;
    c1asr14Record_t record,prior;
    c1asr14Pose_t pose;
    cod1PlayRequest_t in={0};
    cod1PlayResult_t out={0};
    cod1PlaySample_t sample;
    uint64_t turn;
    int end=0,now=level.time,frame=level.framenum;
    r=scriptModelThreads+entity->s.number;
    p=&r->playback;
    if (entity->tagParent || entity->tagName || !G_Cod1EntityCapture(entity,&ref) || ref.slot!=(unsigned)entity->s.number ||
        !(turn=G_Cod1LinkReadStamp(&ref)))return -1;
    if (ScriptMotionParent(&ref)) {
        snapshot=cod1EntityLinks[ref.slot];
        edge=&snapshot;
    }
    seal=r->tree;
    if (!RecordCurrent(&ref,&r->tree,turn,p,p->cursor,p->clip,&seal,now,frame,edge))return -1;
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
            !RecordCurrent(&ref,&r->tree,turn,p,in.cursor,in.clip,&seal,now,frame,edge) ||
            memcmp(&in.space,&p->space,sizeof(in.space)) ||
            !p->recordLive || memcmp(&record,p->record,sizeof(record)))return -1;
        memcpy(&sample,out.record,sizeof(sample));
        /* UpdatePose consumes part of the position and angle correction.
         * Callbacks must still see the original, unpublished record. */
        prior=record;
        /* GAME 45F87 writes 540 for a fresh normal entity. Actor has
         * a separate writer and cannot enter through this owner. */
        if (sample.clip!=record.clip || sample.present!=!!p->cursor ||
            !C1ASR14_UpdatePose(&record,sample.q,sample.translation,540.f,&pose))return -1;
        if (edge) {
            if (!RecordFollow(&ref,edge,turn,&pose,&followed) ||
                !RecordCurrent(&ref,&r->tree,turn,p,in.cursor,in.clip,&seal,now,frame,edge) ||
                !p->recordLive || memcmp(&prior,p->record,sizeof(prior)) ||
                memcmp(&in.space,&p->space,sizeof(in.space)))return -1;
            pose=followed.pose;
        }
        if (record.firstUpdate)
            end=C1ASR14_Finished(sample.present,sample.phase,sample.oldPhase,sample.cycle,sample.oldCycle);
        if (end<0)return -1;
        record.firstUpdate=1;
        if (end) {
            uint64_t work=out.frame;
            in.operation=COD1_PLAY_STOP;
            if (trap_Cod1DObjPlayback(&in,NULL,&out,NULL)!=COD1_DOBJ_OK ||
                out.version!=in.version || out.bytes!=sizeof(out) || out.frame!=work ||
                out.cursor<=in.cursor || !RecordCurrent(&ref,&r->tree,turn,p,in.cursor,in.clip,&seal,now,frame,edge) ||
                !p->recordLive || memcmp(&prior,p->record,sizeof(prior)) ||
                memcmp(&in.space,&p->space,sizeof(in.space)))return -1;
            p->cursor=out.cursor;
            record.clip=p->clip=0;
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
        p->recordLive=0;
        memset(p->record,0,sizeof(p->record));
    }
    {
        uint64_t cursor=p->cursor;
        uint32_t clip=p->clip,live=p->recordLive;
        G_SetOrigin(entity,pose.origin);
        G_SetAngle(entity,pose.angles);
        trap_LinkEntity(entity);
        if (!RecordCurrent(&ref,&r->tree,turn,p,cursor,clip,&seal,now,frame,edge) ||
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
