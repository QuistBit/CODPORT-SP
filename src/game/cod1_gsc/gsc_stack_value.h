#ifndef GSC_STACK_VALUE_H
#define GSC_STACK_VALUE_H

/* Private execution types. Include after Value and FunctionIdentity. */
typedef struct {
    int kind;
    uint32_t reserved;
    union {
        struct { float number; int integer, integer_exact; int32_t integer_value; } number;
        struct { uint64_t token; uint32_t id; } reference;
        uint32_t string;
        float vector[3];
        GscEntityRef entity;
        GscNodeRef node;
        GscVehicleNodeRef vehicle_node;
        GscHudElemRef hud;
        FunctionIdentity function;
    } u;
} StackValue;

typedef struct {
    uint64_t refs;
    uint32_t hash, next;
    char text[sizeof(((Value *)0)->str)];
} StackStringAtom;

/* IDs are 1-based slot numbers. next belongs to the hash chain while live,
 * then to the free list. Both arrays grow only at the same high-water mark. */
typedef struct {
    StackStringAtom *atoms;
    uint32_t *buckets;
    uint32_t capacity, used, live, free_id;
} StackStrings;

static int stack_value_pack(StackStrings *, const Value *, StackValue *);
static int stack_value_read(const StackStrings *, const StackValue *, Value *);
static void stack_value_clear(StackStrings *, StackValue *);
static int stack_value_copy(StackStrings *, StackValue *, const StackValue *);
static void stack_strings_destroy(StackStrings *);
static int stack_strings_private(const StackStrings *, const void *, size_t);

#endif
