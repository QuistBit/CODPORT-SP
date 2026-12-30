/* Emit only after netchan accepted the actual packet. Sequence denotes
 * that packet, including unchanged entities restored by delta decoding. */
#include "../game/bg_cod1_script_trace.h"
static void SV_ScriptSnapshotTrace(const clientSnapshot_t *frame, int sequence, int bytes) {
    static c1stObservation_t seen[MAX_GENTITIES];
    static int prevServer, prevSerial, peak, interval;
    static unsigned stamp;
    int i, serial=Cvar_VariableIntegerValue("rt_serial"), now=svs.time;
    if (serial<=0) return;
    if (prevServer!=sv.serverId || prevSerial!=serial) {
        memset(seen,0,sizeof(seen));
        prevServer=sv.serverId;
        prevSerial=serial;
        interval=peak=-1;
    }
    if (frame->num_entities>peak || interval<0 || (unsigned)now-stamp>=1000u) {
        if (frame->num_entities>peak) peak=frame->num_entities;
        stamp=(unsigned)now;
        interval=now;
        Com_Printf("[script_render] stage=packet serial=%d tick=%d seq=%d entities=%d peak=%d bytes=%d\n",
                   serial,now,sequence,frame->num_entities,peak,bytes);
    }
    for (i=0;i<frame->num_entities;++i) {
        const entityState_t *s=svs.snapshotEntities+(frame->first_entity+i)%svs.numSnapshotEntities;
        const char *route="plain", *path;
        c1spx14Pose_t packet;
        const c1spx14Pose_t *pose=NULL;
        c1stObservation_t *row;
        int clusters;
        if (!C1ST_Script(s) || s->number>=sv.num_entities) continue;
        row=seen+s->number;
        clusters=sv.svEntities[s->number].numClusters;
        if (C1SPX14_Marked(s)) {
            if (C1SPX14_Read(s,now,&packet)) {
                pose=&packet;
                route="pose";
            } else route="invalid-pose";
        }
        if (!C1ST_Change(row,serial,now,s,route,clusters,0,pose)) continue;
        path=s->modelindex>0 && s->modelindex<MAX_MODELS?sv.configstrings[CS_MODELS+s->modelindex]:NULL;
        Com_Printf("[script_render] stage=snapshot serial=%d tick=%d seq=%d ent=%d index=%d clusters=%d "
                   "model=%d path=%s density=%d hidden=%d route=%s epoch=%u.%u gen=%u parts=%d nodes=%d lease=%u.%u "
                   "clip=%s xyz=%.3f,%.3f,%.3f angles=%.3f,%.3f,%.3f\n",
                   serial,now,sequence,s->number,i,clusters,row->model,path&&*path?path:"-",s->density,row->hidden,
                   route,(unsigned)(row->epoch>>32),(unsigned)row->epoch,row->generation,row->parts,row->nodes,
                   (unsigned)(row->lease>>32),(unsigned)row->lease,
                   C1ST_Clip(pose),s->pos.trBase[0],s->pos.trBase[1],s->pos.trBase[2],
                   s->apos.trBase[0],s->apos.trBase[1],s->apos.trBase[2]);
    }
}
