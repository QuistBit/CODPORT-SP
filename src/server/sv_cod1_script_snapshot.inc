/* Include after the script playback API in sv_world.c. A snapshot only
 * borrows the client view after the GAME frame has fully transferred it.
 * Do not change the source entity, pose cache, tree clock or note cursor. */
#include "../game/bg_cod1_script_pose.h"

int SV_Cod1CommittedScriptTick(void);

static int CDS_PacketParts(const cod1DObjInstance_t *model,int now,c1spx14Pose_t *packet) {
    unsigned i;
    packet->epoch = model->key.epoch;
    packet->lease = model->key.lease;
    packet->generation = model->key.generation;
    packet->tick = now;
    packet->parts = model->topology.modelCount;
    if (!packet->parts || packet->parts > C1SPX14_PARTS ||
        model->topology.unmeldedRootInputMask) return 0;
    for (i = 0; i < packet->parts; ++i) {
        const c1dtModel_t *part = model->topology.models + i;
        const char *path = cod1DObjResources[model->resources[i].slot].path;
        if (!CD_ModelPath(path) || strlen(path + 7) >= sizeof(packet->model[i]) ||
            !CD_String(part->tagName, sizeof(packet->tag[i])) ||
            (part->tagName[0] && strncmp(part->tagName, "tag_", 4))) return 0;
        /* CD_ScriptParts registered all attachments before the DObj
         * was built. Walk its accepted order, not the input slot list. */
        if (!i) strcpy(packet->model[i], path + 7);
        else {
            unsigned index;
            for (index = 1; index < MAX_MODELS; ++index) {
                const char *config = sv.configstrings[CS_MODELS + index];
                if (config && *config && !Q_stricmp(config, path)) break;
            }
            if (index >= MAX_MODELS) return 0;
            packet->slot[i] = index;
        }
        strcpy(packet->tag[i], part->tagName);
    }
    return 1;
}

static int CDS_SnapshotPacket(const cod1DObjInstance_t *model, const cdTree_t *tree,
                              int now, c1spx14Pose_t *packet) {
    const cdAssets_t *a = tree->assets;
    const cdPlayback_t *play = tree->playback;
    c1ast14Node_t active[C1SPX14_NODES];
    unsigned count, i, leaves = 0;
    if (!a || !play || !play->cursor || play->pending || !tree->definition ||
        tree->nodes < 2 || tree->nodes > C1SPX14_NODES ||
        a->epoch != model->key.epoch || a->space.definition != tree->definition ||
        a->space.nodes != tree->nodes || a->space.index != play->space.index ||
        a->space.runtime != play->space.runtime || a->space.program != play->space.program ||
        a->space.catalog != play->space.catalog ||
        ((!play->stepped || play->time != now) &&
         (play->startTime != now || (play->prepared && play->prepareTime == now)))) return 0;
    if (!CDS_ActiveNodes(NULL, tree, active, &count) || !CDS_PacketParts(model,now,packet)) return 0;
    if (count < 2 && (count != 1 || !model->entity ||
                      model->entity->s.density != COD1_VEHICLE_NET_MARKER)) return 0;
    packet->count = count;
    packet->node[0].currentWeight = 1;
    for (i = 1; i < count; ++i) {
        const c1ast14Node_t *src = active + i;
        c1spx14Node_t *dst = packet->node + i;
        dst->ordinal = src->ordinal;
        dst->parent = src->parent;
        dst->currentWeight = src->currentWeight;
        dst->phase = src->phase;
        if (src->leaf >= 0) {
            const cod1PlayRow_t *row;
            if (src->ordinal >= tree->nodes) return 0;
            row = a->layout.row + src->ordinal;
            if (!row->name[0] ||
                !CD_String(row->name, sizeof(row->name))) return 0;
            strcpy(dst->clip, row->name);
            ++leaves;
        }
    }
    return leaves != 0 || count == 1;
}

int SV_Cod1CopyScriptPose(const sharedEntity_t *ent, entityState_t *copy, int now) {
    const cdTreeSlot_t *slot;
    const cod1DObjInstance_t *model;
    const cdTree_t *tree;
    const char *path;
    c1spx14Pose_t packet = {0};
    if (!ent || !copy || &ent->s == copy || now < 0 ||
        (!C1SPX14_Shape(copy) && !C1SPX14_Vehicle(copy)) ||
        !ent->r.linked || ent->r.bmodel ||
        (ent->r.svFlags & (SVF_NOCLIENT|SVF_BOT|SVF_CASTAI)) ||
        memcmp(copy, &ent->s, sizeof(*copy)) || copy->number >= sv.num_entities ||
        SV_Cod1CommittedScriptTick() != now || cod1DObjBuildBusy || cdPlayBusy) return 0;
    slot = cdTrees + copy->number;
    if (copy->density == COD1_VEHICLE_NET_MARKER) {
        model=cod1DObjInstances[copy->number];
        /* A vehicle can own a live goal tree before its first attachment,
         * or keep the same tree after its last attachment was removed. */
        if (!model || (model->topology.modelCount==1 ? !slot->owner : !model->vehicleComposition)) return 0;
        /* The frame has closed. Use the committed tick above, never the
         * script-only work token or a client view queued for transfer. */
        if (slot->queued || !model->serial || model->entity!=ent ||
            model->key.slot!=(unsigned)copy->number ||
            CDS_VehiclePlacement(&model->key,model->serial,slot->revision)!=model ||
            slot->client.tree!=slot->owner || slot->client.model!=slot->server.model ||
            slot->client.bank!=slot->server.bank) return -1;
        tree=slot->owner;
        if (tree && (!slot->revision || !CS_KeyEqual(&tree->key,&model->key))) return -1;
        if (tree && tree->playback) {
            if (!CDS_SnapshotPacket(model,tree,now,&packet)) return -1;
            if (packet.parts==1 && packet.count==1) return 0;
        } else {
            if (model->topology.modelCount==1) return 0;
            if (!CDS_PacketParts(model,now,&packet)) return -1;
            packet.count=1;
            packet.node[0].currentWeight=1;
        }
        return C1SPX14_Write(copy,&packet) ? 1 : -1;
    }
    if (!C1SM_ScriptHull(ent)) return 0;
    model = slot->client.model;
    tree = slot->client.tree;
    if (slot->queued || slot->script != ent || !slot->revision ||
        slot->scriptIndex != copy->modelindex || !tree || !model ||
        slot->owner != tree || slot->server.tree != tree || slot->server.model != model ||
        slot->server.bank != slot->client.bank || model->entity != ent ||
        cod1DObjInstances[copy->number] != model || cod1SpatialActors[copy->number].active ||
        !model->serial || !CD_Associated(model) || !CS_KeyValid(&model->key) ||
        !CS_KeyEqual(&tree->key, &model->key) || !CS_KeyEqual(&slot->scriptKey, &model->key) ||
        model->key.epoch != cdScriptEpoch || model->key.epoch != cod1DObjEpoch ||
        !CD_QueryResourcesValid(model)) return 0;
    path = sv.configstrings[CS_MODELS + copy->modelindex];
    if (!path || Q_stricmp(path, cod1DObjResources[model->resources[0].slot].path)) return 0;
    if (!CDS_SnapshotPacket(model, tree, now, &packet)) return 0;
    return C1SPX14_Write(copy, &packet) ? 1 : -1;
}
