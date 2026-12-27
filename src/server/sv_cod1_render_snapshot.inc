/* Observe the frame actually accepted by netchan. The delta need not
 * contain a changed record for a static entity. It still belongs to this
 * logical snapshot. CGAME logs its independently decoded copy. */
static void SV_RenderTestSnapshot(const clientSnapshot_t *frame,int sequence) {
    static int serial,lastServer;
    static unsigned stamp;
    int i,now=Cvar_VariableIntegerValue("rt_serial");
    if (lastServer==sv.serverId && serial==now && (unsigned)svs.time-stamp<1000u) return;
    stamp=(unsigned)svs.time; serial=now; lastServer=sv.serverId;
    for (i=0;i<frame->num_entities;i++) {
        const entityState_t *s=svs.snapshotEntities+(frame->first_entity+i)%svs.numSnapshotEntities;
        if (s->number<MAX_CLIENTS || s->number>=ENTITYNUM_MAX_NORMAL) continue;
        Com_Printf("[render_test] stage=snapshot seq=%d tick=%d ent=%d type=%d model=%d item=%d dropped=%d density=%d visible=%d\n",
                   sequence,svs.time,s->number,s->eType,
                   s->eType==ET_ITEM?s->modelindex2:s->modelindex,
                   s->eType==ET_ITEM?s->modelindex:0,s->eType==ET_ITEM && s->otherEntityNum2!=0,
                   s->density,!(s->eFlags&EF_NODRAW));
    }
}
