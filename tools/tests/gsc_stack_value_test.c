/* Build against the actual private Value, host types and operand functions. */
#include <stdlib.h>
static int allocations, fail_at, held;
static void *atom_alloc(size_t n, size_t bytes) {
    void *p;
    if (++allocations == fail_at) return NULL;
    p=calloc(n,bytes);
    if (p) ++held;
    return p;
}
static void atom_free(void *p) {
    if (p) --held;
    free(p);
}
#define GSC_STACK_STRING_CALLOC atom_alloc
#define GSC_STACK_STRING_FREE atom_free
#include "../../src/game/cod1_gsc/gsc_fixture.c"

void G_Printf(const char *format, ...) { (void)format; }
#define CHECK(x) do { if (!(x)) { fprintf(stderr,"line %d: %s\n",__LINE__,#x); exit(1); } } while (0)

static GscRuntime test_runtime;

static void roundtrip(StackStrings *s, const Value *in) {
    StackTask operands={0};
    StackValue zero={0}, compact, duplicate={0};
    Value expanded;
    operands.strings=s;
    memset(&compact,0xcc,sizeof(compact));
    CHECK(stack_value_pack(s,in,&compact));
    CHECK(stack_value_pack(s,in,&duplicate));
    CHECK(!memcmp(&compact,&duplicate,sizeof(compact)));
    stack_value_clear(s,&duplicate);
    CHECK(stack_value_copy(s,&duplicate,&compact));
    CHECK(!memcmp(&compact,&duplicate,sizeof(compact)));
    CHECK(stack_value_copy(s,&compact,&compact));
    stack_value_clear(s,&compact);
    CHECK(!memcmp(&zero,&compact,sizeof(zero)));
    memset(&expanded,0xcc,sizeof(expanded));
    CHECK(stack_value_read(s,&duplicate,&expanded));
    CHECK(!memcmp(in,&expanded,sizeof(expanded)));
    /* Drive the live operand push, DUP across reallocation, restored host
     * argument boundary and unwind. No manually expanded test-only ABI. */
    CHECK(stack_push(&test_runtime,&operands,in,1));
    while (operands.count <= 8)
        CHECK(stack_push_cell(&test_runtime,&operands,&operands.values[0],1));
    expanded=stack_host_value(&operands,8);
    CHECK(!memcmp(in,&expanded,sizeof(expanded)));
    stack_truncate(&operands,0);
    GSC_RUNTIME_FREE(operands.values);
    stack_value_clear(s,&duplicate);
    CHECK(!s->live);
}

static void all_types(void) {
    StackStrings strings={0};
    uint32_t float_bits=0x7fc001a7u;
    int kind;
    for (kind=V_UNDEFINED;kind<=V_VEHICLE_NODE;++kind) {
        Value v={0};
        v.kind=kind;
        switch (kind) {
        case V_NUMBER:
            v.integer=1; v.integer_exact=1; v.integer_value=INT32_MIN;
            v.number=(float)v.integer_value; roundtrip(&strings,&v);
            v.integer_value=INT32_MAX; v.number=(float)v.integer_value; roundtrip(&strings,&v);
            v.integer_value=16777217; v.number=16777216.0f; roundtrip(&strings,&v);
            v.integer=0; v.integer_exact=0; v.integer_value=0; v.number=-0.0f; roundtrip(&strings,&v);
            memcpy(&v.number,&float_bits,4);
            break;
        case V_STRING: case V_LOCALIZED_STRING:
            roundtrip(&strings,&v);
            memset(v.str,0xf5,sizeof(v.str)-1);
            break;
        case V_VECTOR: v.vector[0]=12; v.vector[1]=-0.0f; memcpy(v.vector+2,&float_bits,4); break;
        case V_ENTITY: v.entity.epoch=UINT64_C(0xf123456789abcdef); v.entity.slot=901; v.entity.generation=UINT32_MAX; break;
        case V_NODE: v.node.epoch=UINT64_MAX; v.node.index=43; v.node.generation=40; break;
        case V_VEHICLE_NODE: v.vehicle_node.epoch=UINT64_MAX-1; v.vehicle_node.index=44; v.vehicle_node.generation=41; break;
        case V_HUDELEM: v.hud.epoch=UINT64_MAX-2; v.hud.owner=UINT64_MAX-3; v.hud.index=6; v.hud.generation=42; break;
        case V_FUNCTION: v.function.program=UINT64_MAX; v.function.runtime=UINT64_C(0x123456789abcdef0); v.function.module=13; v.function.function=81; break;
        case V_ARRAY: v.array=UINT32_MAX; v.object_token=UINT64_C(0xf123456789abcdef); break;
        case V_STRUCT: case V_ANIM: case V_ANIMATION: case V_ANIMATION_TREE: case V_NAMESPACED_ANIMATION:
            v.object=UINT32_MAX; v.object_token=UINT64_MAX; break;
        case V_UNDEFINED: case V_LEVEL: break;
        default: CHECK(0);
        }
        roundtrip(&strings,&v);
    }
    stack_strings_destroy(&strings);
    CHECK(held==0);
}

static void lifetimes(void) {
    StackStrings s={0};
    StackValue a={0}, b={0}, c={0}, zero={0};
    Value v={0}, expanded;
    uint32_t collision_id, recycled;
    int allocations_before;
    v.kind=V_STRING; strcpy(v.str,"costarring"); CHECK(stack_value_pack(&s,&v,&a));
    v.kind=V_LOCALIZED_STRING; CHECK(stack_value_pack(&s,&v,&b));
    CHECK(a.u.string==b.u.string && a.kind!=b.kind && s.live==1 && s.atoms[a.u.string-1].refs==2);
    strcpy(v.str,"liquid"); CHECK(stack_value_pack(&s,&v,&c)); collision_id=c.u.string;
    CHECK(a.u.string!=c.u.string && s.atoms[a.u.string-1].hash==s.atoms[c.u.string-1].hash);
    allocations_before=allocations;
    CHECK(stack_value_copy(&s,&a,&b)); CHECK(s.atoms[b.u.string-1].refs==2);
    CHECK(stack_value_copy(&s,&c,&b)); CHECK(s.live==1 && s.free_id==collision_id);
    CHECK(stack_value_copy(&s,&b,&b)); CHECK(s.atoms[b.u.string-1].refs==3);
    stack_value_clear(&s,&b); stack_value_clear(&s,&b);
    CHECK(stack_value_read(&s,&a,&expanded) && !strcmp(expanded.str,"costarring"));
    stack_value_clear(&s,&c); recycled=a.u.string; stack_value_clear(&s,&a);
    CHECK(allocations==allocations_before);
    CHECK(!s.live && !s.atoms[recycled-1].text[0] && !s.atoms[collision_id-1].text[0]);
    strcpy(v.str,"new"); CHECK(stack_value_pack(&s,&v,&a) && a.u.string==recycled);
    CHECK(stack_strings_private(&s,(char *)s.atoms+s.capacity*sizeof(*s.atoms)-1,1));
    CHECK(stack_strings_private(&s,s.buckets,s.capacity*sizeof(*s.buckets)));
    CHECK(stack_strings_private(&s,&s.live,1) && !stack_strings_private(&s,&a,sizeof(a)));
    CHECK(!stack_strings_private(&s,s.buckets,0));
    stack_value_clear(&s,&a);
    memset(v.str,'x',sizeof(v.str)); CHECK(!stack_value_pack(&s,&v,&a));
    CHECK(!memcmp(&a,&zero,sizeof(a)) && !s.live);
    v.kind=-1; CHECK(!stack_value_pack(&s,&v,&a) && !memcmp(&a,&zero,sizeof(a)));
    stack_strings_destroy(&s); stack_strings_destroy(&s); CHECK(!held);
}

static void failed_growth(void) {
    StackStrings s={0}, before;
    StackValue cells[17]={0}, zero={0};
    Value v={0}, readback;
    uint32_t ids[16];
    int i, fail;
    v.kind=V_STRING;
    for (fail=1;fail<=2;++fail) {
        fail_at=allocations+fail;
        CHECK(!stack_value_pack(&s,&v,&cells[0]) && !memcmp(cells,&zero,sizeof(zero)));
        CHECK(!held && !s.capacity && !s.used && !s.live && !s.atoms && !s.buckets);
    }
    fail_at=0;
    for (i=0;i<16;++i) {
        snprintf(v.str,sizeof(v.str),"dynamic-%d",i);
        CHECK(stack_value_pack(&s,&v,cells+i)); ids[i]=cells[i].u.string;
    }
    before=s;
    strcpy(v.str,"cross-capacity");
    for (fail=1;fail<=2;++fail) {
        fail_at=allocations+fail;
        CHECK(!stack_value_pack(&s,&v,cells+16) && !memcmp(cells+16,&zero,sizeof(zero)));
        CHECK(!memcmp(&s,&before,sizeof(s)) && held==2);
    }
    fail_at=0;
    CHECK(stack_value_pack(&s,&v,cells+16) && s.live==17 && s.capacity==32 && held==2);
    for (i=0;i<16;++i) {
        snprintf(v.str,sizeof(v.str),"dynamic-%d",i);
        CHECK(cells[i].u.string==ids[i] && stack_value_read(&s,cells+i,&readback) && !strcmp(v.str,readback.str));
    }
    for (i=0;i<=16;++i) stack_value_clear(&s,cells+i);
    for (i=0;i<1000;++i) {
        snprintf(v.str,sizeof(v.str),"temporary-%d",i);
        CHECK(stack_value_pack(&s,&v,cells)); stack_value_clear(&s,cells);
    }
    CHECK(!s.live && s.used==17 && s.capacity==32);
    stack_strings_destroy(&s); CHECK(!held);
}

static void independent_pools_and_overlap(void) {
    StackStrings one={0}, two={0};
    Value v={0}, readback;
    StackValue first={0}, second={0};
    union { StackValue dst; struct { uint64_t padding; StackValue src; } offset; } memory={0};
    v.kind=V_STRING;
    strcpy(v.str,"first map"); CHECK(stack_value_pack(&one,&v,&first));
    strcpy(v.str,"second map"); CHECK(stack_value_pack(&two,&v,&second));
    CHECK(first.u.string==second.u.string);
    CHECK(!stack_strings_private(&one,two.atoms,sizeof(*two.atoms)));
    stack_value_clear(&one,&first); stack_strings_destroy(&one);
    CHECK(stack_value_read(&two,&second,&readback) && !strcmp(readback.str,"second map"));
    stack_value_clear(&two,&second); stack_strings_destroy(&two);
    memset(&v,0,sizeof(v)); v.kind=V_NUMBER; v.number=0.5f;
    CHECK(stack_value_pack(NULL,&v,&memory.offset.src));
    CHECK(stack_value_copy(NULL,&memory.dst,&memory.offset.src));
    CHECK(stack_value_read(NULL,&memory.dst,&readback) && !memcmp(&v,&readback,sizeof(v)));
    CHECK(!held);
}

static void failed_operator_replacement(void) {
    StackStrings strings={0};
    StackTask stack={0};
    Value arg={0}, result={0}, restored;
    int i;
    stack.strings=&strings;
    arg.kind=V_STRING;
    for (i=0;i<16;++i) {
        snprintf(arg.str,sizeof(arg.str),"operand-%d",i);
        CHECK(stack_push(&test_runtime,&stack,&arg,11));
    }
    result.kind=V_LOCALIZED_STRING; strcpy(result.str,"interned return value");
    fail_at=allocations+2;
    CHECK(!stack_replace(&test_runtime,&stack,3,&result,12));
    CHECK(stack.count==16 && strings.live==16);
    restored=stack_host_value(&stack,15);
    CHECK(restored.kind==V_STRING && !strcmp(restored.str,"operand-15"));
    fail_at=0;
    CHECK(stack_replace(&test_runtime,&stack,3,&result,12));
    restored=stack_host_value(&stack,3);
    CHECK(stack.count==4 && strings.live==4 && restored.kind==result.kind &&
          !strcmp(result.str,restored.str));
    stack_truncate(&stack,0); GSC_RUNTIME_FREE(stack.values);
    stack_strings_destroy(&strings); CHECK(!held);
}

#include "gsc_stack_literal_checks.inc"

int main(void) {
    all_types(); lifetimes(); failed_growth(); independent_pools_and_overlap();
    failed_operator_replacement();
    bound_literals(); unresolved_literals();
    printf("Value=%zu StackValue=%zu kinds=%d exact-int=3 float-bits=2 "
           "grow-failures=4 failed-op-restored=1 transient-atoms=1000 "
           "bound-ops=40 compile-retry=1 objective-refusal=1 raw-preserved=2 live-allocations=%d\n",
           sizeof(Value),sizeof(StackValue),V_VEHICLE_NODE+1,held);
    CHECK(sizeof(StackValue)==32 && sizeof(StackValue)<sizeof(Value));
    return 0;
}
