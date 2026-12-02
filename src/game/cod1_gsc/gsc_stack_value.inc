/* One runtime interner for operand and local cells. Full host identities stay
 * inline, so restoring an entity/function never consults a mutable registry. */
#ifndef GSC_STACK_STRING_CALLOC
#define GSC_STACK_STRING_CALLOC GSC_RUNTIME_CALLOC
#endif
#ifndef GSC_STACK_STRING_FREE
#define GSC_STACK_STRING_FREE GSC_RUNTIME_FREE
#endif

static int stack_strings_grow(StackStrings *pool) {
    StackStringAtom *atoms;
    uint32_t *buckets, i, capacity;
    if (pool->capacity > UINT32_MAX/2) return 0;
    capacity = pool->capacity ? 2*pool->capacity : 16;
    if (capacity > SIZE_MAX/sizeof(*atoms) || capacity > SIZE_MAX/sizeof(*buckets)) return 0;
    atoms = (StackStringAtom *)GSC_STACK_STRING_CALLOC(capacity, sizeof(*atoms));
    if (!atoms) return 0;
    buckets = (uint32_t *)GSC_STACK_STRING_CALLOC(capacity, sizeof(*buckets));
    if (!buckets) { GSC_STACK_STRING_FREE(atoms); return 0; }
    if (pool->used) memcpy(atoms, pool->atoms, pool->used*sizeof(*atoms));
    for (i=0; i<pool->used; ++i) {
        if (atoms[i].refs) {
            uint32_t bucket = atoms[i].hash & (capacity-1);
            atoms[i].next = buckets[bucket];
            buckets[bucket] = i+1;
        }
    }
    GSC_STACK_STRING_FREE(pool->atoms);
    GSC_STACK_STRING_FREE(pool->buckets);
    pool->atoms = atoms;
    pool->buckets = buckets;
    pool->capacity = capacity;
    return 1;
}

/* The compiler populates a fresh pool before any operand or local exists.
 * A repeated code literal already has its runtime-lifetime reference. */
static uint32_t stack_string_intern(StackStrings *pool, const char *text, size_t length,
                                    int retain_existing) {
    uint32_t hash = 2166136261u, id, bucket;
    StackStringAtom *atom;
    size_t i;
    for (i=0; i<length; ++i) hash = (hash ^ (unsigned char)text[i]) * 16777619u;
    if (pool->capacity) {
        for (id=pool->buckets[hash & (pool->capacity-1)]; id; id=atom->next) {
            atom = &pool->atoms[id-1];
            if (atom->hash == hash && !memcmp(atom->text, text, length+1)) {
                if (retain_existing) ++atom->refs;
                return id;
            }
        }
    }
    if (pool->free_id) {
        id = pool->free_id;
        pool->free_id = pool->atoms[id-1].next;
    } else {
        if (pool->used == pool->capacity && !stack_strings_grow(pool)) return 0;
        id = ++pool->used;
    }
    bucket = hash & (pool->capacity-1);
    atom = &pool->atoms[id-1];
    memcpy(atom->text, text, length+1);
    atom->refs = 1;
    atom->hash = hash;
    atom->next = pool->buckets[bucket];
    pool->buckets[bucket] = id;
    ++pool->live;
    return id;
}

static const StackStringAtom *stack_string_atom(const StackStrings *pool, uint32_t id) {
    if (!pool || !id || id > pool->used || !pool->atoms[id-1].refs) return NULL;
    return &pool->atoms[id-1];
}

static void stack_string_release(StackStrings *pool, uint32_t id) {
    uint32_t *link;
    StackStringAtom *atom;
    if (!stack_string_atom(pool, id)) return;
    atom = &pool->atoms[id-1];
    if (--atom->refs) return;
    link = &pool->buckets[atom->hash & (pool->capacity-1)];
    while (*link != id) link = &pool->atoms[*link-1].next;
    *link = atom->next;
    memset(atom, 0, sizeof(*atom));
    atom->next = pool->free_id;
    pool->free_id = id;
    --pool->live;
}

static void stack_strings_destroy(StackStrings *pool) {
    if (!pool) return;
    GSC_STACK_STRING_FREE(pool->atoms);
    GSC_STACK_STRING_FREE(pool->buckets);
    memset(pool, 0, sizeof(*pool));
}

static int stack_string_overlap(const void *a, size_t bytes, const void *b, size_t owned) {
    uintptr_t x = (uintptr_t)a, y = (uintptr_t)b;
    if (!a || !b || !bytes || !owned) return 0;
    if (bytes-1 > UINTPTR_MAX-x) return 1;
    return x >= y ? x-y < owned : y-x < bytes;
}

static int stack_strings_private(const StackStrings *pool, const void *p, size_t bytes) {
    return pool && (stack_string_overlap(p,bytes,pool,sizeof(*pool)) ||
                    stack_string_overlap(p,bytes,pool->atoms,pool->capacity*sizeof(*pool->atoms)) ||
                    stack_string_overlap(p,bytes,pool->buckets,pool->capacity*sizeof(*pool->buckets)));
}

static int stack_value_pack(StackStrings *pool, const Value *in, StackValue *fresh) {
    if (!fresh) return 0;
    memset(fresh, 0, sizeof(*fresh));
    if (!in) return 0;
    switch (in->kind) {
    case V_UNDEFINED: case V_LEVEL: break;
    case V_NUMBER:
        memcpy(&fresh->u.number.number, &in->number, sizeof(in->number));
        fresh->u.number.integer = in->integer;
        fresh->u.number.integer_exact = in->integer_exact;
        fresh->u.number.integer_value = in->integer_value;
        break;
    case V_STRING: case V_LOCALIZED_STRING: {
        const char *end = (const char *)memchr(in->str, 0, sizeof(in->str));
        if (!pool || !end) return 0;
        fresh->u.string = stack_string_intern(pool, in->str, (size_t)(end-in->str), 1);
        if (!fresh->u.string) return 0;
        break;
    }
    case V_VECTOR: memcpy(fresh->u.vector, in->vector, sizeof(in->vector)); break;
    case V_ENTITY: fresh->u.entity = in->entity; break;
    case V_NODE: fresh->u.node = in->node; break;
    case V_VEHICLE_NODE: fresh->u.vehicle_node = in->vehicle_node; break;
    case V_HUDELEM: fresh->u.hud = in->hud; break;
    case V_FUNCTION: fresh->u.function = in->function; break;
    case V_ARRAY: case V_STRUCT: case V_ANIM: case V_ANIMATION:
    case V_ANIMATION_TREE: case V_NAMESPACED_ANIMATION:
        fresh->u.reference.id = in->kind == V_ARRAY ? in->array : in->object;
        fresh->u.reference.token = in->object_token;
        break;
    default: return 0;
    }
    fresh->kind = in->kind;
    return 1;
}

static int stack_value_read(const StackStrings *pool, const StackValue *cell, Value *out) {
    if (!out) return 0;
    memset(out, 0, sizeof(*out));
    if (!cell) return 0;
    switch (cell->kind) {
    case V_UNDEFINED: case V_LEVEL: break;
    case V_NUMBER:
        memcpy(&out->number, &cell->u.number.number, sizeof(out->number));
        out->integer = cell->u.number.integer;
        out->integer_exact = cell->u.number.integer_exact;
        out->integer_value = cell->u.number.integer_value;
        break;
    case V_STRING: case V_LOCALIZED_STRING: {
        const StackStringAtom *atom = stack_string_atom(pool, cell->u.string);
        if (!atom) return 0;
        memcpy(out->str, atom->text, sizeof(out->str));
        break;
    }
    case V_VECTOR: memcpy(out->vector, cell->u.vector, sizeof(out->vector)); break;
    case V_ENTITY: out->entity = cell->u.entity; break;
    case V_NODE: out->node = cell->u.node; break;
    case V_VEHICLE_NODE: out->vehicle_node = cell->u.vehicle_node; break;
    case V_HUDELEM: out->hud = cell->u.hud; break;
    case V_FUNCTION: out->function = cell->u.function; break;
    case V_ARRAY: case V_STRUCT: case V_ANIM: case V_ANIMATION:
    case V_ANIMATION_TREE: case V_NAMESPACED_ANIMATION:
        if (cell->kind == V_ARRAY) out->array = cell->u.reference.id;
        else out->object = cell->u.reference.id;
        out->object_token = cell->u.reference.token;
        break;
    default: return 0;
    }
    out->kind = cell->kind;
    return 1;
}

static void stack_value_clear(StackStrings *pool, StackValue *cell) {
    if (!cell) return;
    if (cell->kind == V_STRING || cell->kind == V_LOCALIZED_STRING)
        stack_string_release(pool, cell->u.string);
    memset(cell, 0, sizeof(*cell));
}

static int stack_value_copy(StackStrings *pool, StackValue *dst, const StackValue *src) {
    StackValue copy;
    if (!dst || !src) return 0;
    if (dst == src) return 1;
    memcpy(&copy, src, sizeof(copy));
    if (copy.kind == V_STRING || copy.kind == V_LOCALIZED_STRING) {
        if (!stack_string_atom(pool, copy.u.string)) return 0;
        /* Addressable owned cells on either supported ABI cannot saturate refs. */
        ++pool->atoms[copy.u.string-1].refs;
    }
    stack_value_clear(pool, dst);
    memcpy(dst, &copy, sizeof(copy));
    return 1;
}
