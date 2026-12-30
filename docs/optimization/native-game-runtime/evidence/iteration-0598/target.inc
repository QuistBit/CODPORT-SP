/* GAME entity fields 6 and 7 share a type-4 setter.  Select the pair
 * through the common runtime field host, including non-Actor entities.
 * Older control-only callers still have their original read capability. */
static const char *EntityTargetName(const char *field) {
    if (!field || (*field != 't' && *field != 'T')) return NULL;
    if (!Q_stricmp(field, "target")) return "target";
    if (!Q_stricmp(field, "targetname")) return "targetname";
    return NULL;
}

static int EntityRuntimeFieldClassify(void *user, const GscEntityRef *ref,
    const char *name, char *error, size_t size) {
    if (!EntityTargetName(name)) return ActorScriptClassify(user, ref, name, error, size);
    if (!EntityValidate(NULL, ref)) {
        EntityError(error, size, "target field requires a live entity");
        return -1;
    }
    return GSC_ENTITY_FIELD_VALUE;
}

static int EntityTargetStorage(const void *p, size_t n) {
    return ActorOverlap(p, n, g_entities, sizeof(*g_entities) * MAX_GENTITIES) ||
           ActorOverlap(p, n, cod1EntityNativeStatic, sizeof(cod1EntityNativeStatic));
}

static int EntityRuntimeFieldRead(void *user, const GscEntityRef *ref, const char *name,
    GscStringCastValue *out, char *error, size_t size) {
    const char *field = EntityTargetName(name);
    GscStringCastValue value = {0};
    int found;
    if (!field) return ActorTrainingRead(user, ref, name, out, error, size);
    if (!ref || !out || !ActorArguments(ref, sizeof(*ref), out, sizeof(*out), error, size) ||
        ActorOverlap(ref, sizeof(*ref), out, sizeof(*out)) ||
        EntityTargetStorage(out, sizeof(*out)) || EntityTargetStorage(error, size))
        return 0;
    if (!EntityGetString(NULL, ref, field, value.string, sizeof(value.string), &found, error, size))
        return 0;
    value.type = found ? 1 : 0;
    *out = value;
    return 1;
}

static int EntityRuntimeFieldWrite(void *user, const GscEntityRef *ref, const char *name,
    const GscStringCastValue *value, char *error, size_t size) {
    const char *field = EntityTargetName(name);
    GscEntityRef owner;
    GscStringCastResult text;
    cod1NativeStaticText_t copy, *cell;
    cod1EntityNativeStaticRecord_t *row;
    gentity_t *entity;
    int target;
    if (!field) return ActorTrainingWrite(user, ref, name, value, error, size);
    if (!ref || !value || !ActorArguments(ref, sizeof(*ref), value, sizeof(*value), error, size) ||
        EntityTargetStorage(error, size) || !EntityValidate(NULL, ref)) return 0;
    /* A vehicle can publish a replacement script identity.  Validate it
     * first, then store and retire the string by physical allocation. */
    owner = *ref;
    owner.generation = cod1EntityGeneration[ref->slot];
    if (!G_Cod1EntitySameAllocation(&owner) || level.spawning || level.restarted) return 0;
    row = &cod1EntityNativeStatic[owner.slot];
    if (row->owner.epoch && !ActorRefEqual(&row->owner, &owner)) return 0;
    if (GscStringCast(value, &text, error, size) != 1 ||
        !NativeStaticTextCapture(text.string, &copy)) return 0;

    /* No dispatch from validation through publication.  Replace one cell,
     * retain its sibling and BSP extras and never create source authority.
     * Live static snapshots already read these two cells from the entity. */
    target = !strcmp(field, "target");
    entity = &g_entities[owner.slot];
    cell = target ? &row->stored.target : &row->stored.targetname;
    row->owner = owner;
    row->stored.entity = owner;
    row->everChanged = 1;
    *cell = copy;
    if (target) entity->target = cell->text;
    else entity->targetname = cell->text;
    return 1;
}

const GscEntityFieldHost *G_Cod1ActorTrainingFieldHost(void) {
    static const GscEntityFieldHost host = {
        NULL, EntityRuntimeFieldClassify, EntityRuntimeFieldRead, EntityRuntimeFieldWrite,
        ActorScriptReadReference
    };
    return &host;
}
