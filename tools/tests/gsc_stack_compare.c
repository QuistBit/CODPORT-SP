/* Public parser, linker, host callbacks and original frame scheduler, in both modes. */
#include "../../src/game/cod1_gsc/gsc_fixture.h"
#include "../../src/game/g_cod1_trigger_queue.h"
#include <stdio.h>
#include <stdarg.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#else
#include <time.h>
#endif

typedef struct {
    GscProgram *program;
    GscRuntime *vm;
    int output[16], count;
    char why[512];
} Trial;

/* Standalone GAME console for the real session and fixture objects. */
void G_Printf(const char *format, ...) {
    va_list args;
    va_start(args, format);
    vfprintf(stderr, format, args);
    va_end(args);
}

static const GscEntityRef owner = {1, 3, 7};
static const char sink[] = "report(v){ent=getent(\"probe\",\"targetname\");ent setorigin((v,0,0));}";

static void require(Trial *t, int ok, const char *what) {
    if (!ok) {
        fprintf(stderr, "%s: %s %s\n", what, t->why, t->vm ? gsc_runtime_error(t->vm) : "");
        exit(1);
    }
}

static int validate(void *u, const GscEntityRef *ref) {
    (void)u;
    return ref->epoch == owner.epoch && ref->slot == owner.slot && ref->generation == owner.generation;
}

static int fog(void *u, const GscFogEvent *value) {
    (void)u;
    (void)value;
    return 0; /* None of the test programs emits fog. */
}

static int lookup(void *u, const char *name, const char *key, GscEntityRef *ref, int *found, char *error,
                  size_t cap) {
    (void)u;
    (void)error;
    (void)cap;
    *found = !strcmp(name, "probe") && !strcmp(key, "targetname");
    if (*found)
        *ref = owner;
    return 1;
}

static int record(void *user, const GscEntityRef *ref, const float xyz[3], char *error, size_t cap) {
    Trial *t = user;
    (void)error;
    (void)cap;
    require(t, validate(NULL, ref) && t->count < 16, "unexpected host write");
    t->output[t->count++] = (int)xyz[0];
    return 1;
}

static void prepare_effects(Trial *t, const char *source, int stack, int cow,
                            GscFogCallback callback, void *context) {
    GscEntityHost entities = {t, lookup, record, validate};
    GscEntityAccessHost access = {0};
    GscEntityControlHost controls = {0};
    char module[5000];
    int n;
    memset(t, 0, sizeof(*t));
    controls.user = t;
    controls.setorigin = record;
    n = snprintf(module, sizeof(module), "%s\n%s", source, sink);
    require(t, n > 0 && (size_t)n < sizeof(module), "module size");
    t->program = gsc_program_create_with_names();
    require(t, t->program != NULL, "create program");
    if (cow)
        require(t, gsc_program_select_r238_array_value_cow(t->program), "enable array COW");
    require(t, gsc_program_select_endon(t->program), "enable endon");
    require(t, gsc_program_select_r237_frame_buckets(t->program), "enable time buckets");
    require(t, gsc_program_select_r243_thread_start(t->program), "enable child threads");
    require(t, gsc_module_compile(t->program, "probe", module, t->why, sizeof(t->why)), "parse");
    require(t, gsc_program_link_with_names(t->program, "probe", t->why, sizeof(t->why)), "link");
    t->vm = gsc_runtime_new_with_names(t->program, callback, context, &entities, &access, &controls, NULL, NULL,
                                       NULL, t->why, sizeof(t->why));
    require(t, t->vm != NULL, "create runtime");
    if (cow) {
        require(t, gsc_runtime_select_sparse_numeric_arrays(t->vm), "select sparse arrays");
        require(t, gsc_runtime_select_r238_array_value_cow(t->vm), "select array COW");
    }
    require(t, gsc_runtime_select_endon(t->vm), "select endon");
    require(t, gsc_runtime_select_r237_frame_buckets(t->vm), "select time buckets");
    require(t, gsc_runtime_select_r243_thread_start(t->vm), "select child threads");
    if (stack)
        require(t, gsc_runtime_select_stack_vm(t->vm, t->why, sizeof(t->why)), "select stack VM");
}

static void prepare_profile(Trial *t, const char *source, int stack, int cow) {
    prepare_effects(t, source, stack, cow, fog, NULL);
}

static void prepare(Trial *t, const char *source, int stack) {
    prepare_profile(t, source, stack, 0);
}

static void frame(Trial *t, int now) {
    uint64_t generation;
    require(t, gsc_r237_frame_begin(t->vm, now, &generation), "begin frame");
    require(t, gsc_r237_run_current_bucket(t->vm, generation), "service current time");
    require(t, gsc_r237_advance_exclusive(t->vm, generation), "advance to exclusive time");
}

static void finish(Trial *t) {
    require(t, !gsc_active_threads(t->vm), "unexpected live threads");
    gsc_runtime_free(t->vm);
    gsc_program_free(t->program);
}

static void expect(Trial *t, int index, int value) {
    if (index >= t->count || t->output[index] != value) {
        fprintf(stderr, "output[%d] expected %d, count %d, value %d\n", index, value, t->count,
                index < t->count ? t->output[index] : -1);
        exit(1);
    }
}

static void relay(int stack, int equal) {
    Trial t;
    char source[512];
    /* D33: two live locals, suspended nested GSC call, then return into caller. */
    snprintf(source, sizeof(source),
             "main(){report(10+relay(\"payload\",\"%s\"));}"
             "relay(a,b){level waittill(\"probe\");return a==b;}",
             equal ? "payload" : "other");
    prepare(&t, source, stack);
    require(&t, gsc_start(t.vm), "start D33");
    require(&t, t.count == 0 && gsc_active_threads(t.vm) == 1, "D33 suspended");
    require(&t, gsc_notify(t.vm, "probe"), "deliver D33 notify");
    require(&t, t.count == 0, "notify must enqueue");
    frame(&t, 1);
    expect(&t, 0, 10 + equal);
    require(&t, t.count == 1, "single return effect");
    finish(&t);
}

static void order_profile(int stack, int expected_call_order) {
    Trial t;
    prepare(&t,
            "main(){level.order=0;receiver() setorigin(argument());report(level.order);}"
            "receiver(){level.order=level.order*10+1;return getent(\"probe\",\"targetname\");}"
            "argument(){level.order=level.order*10+2;return (9,0,0);}",
            stack);
    require(&t, gsc_start(t.vm), "run native method");
    expect(&t, 0, 9);
    /* ENGINE 457447 emits args before receiver (457453). */
    expect(&t, 1, expected_call_order);
    require(&t, t.count == 2, "method called once");
    finish(&t);

    prepare(
        &t,
        "main(){level.order=0;e=getent(word(1,\"probe\"),word(2,\"targetname\"));e setorigin((8,0,0));report(level.order);}"
        "word(i,text){level.order=level.order*10+i;return text;}",
        stack);
    require(&t, gsc_start(t.vm), "run native global");
    expect(&t, 0, 8);
    expect(&t, 1, expected_call_order);
    finish(&t);
}

/* Standalone Results is a separate, unchanged source profile. */
static void order(int stack) {
    order_profile(stack, stack ? 21 : 12);
}

static int map_current(uint64_t id) {
    return id == 1;
}
static int trial_current(void *context) {
    return ((Trial *)context)->vm != NULL;
}

typedef struct {Trial *trial;uint64_t frame;int notes,waves;} TriggerTrial;
static int trigger_current(void *u){return ((TriggerTrial*)u)->trial->vm!=NULL;}
static int trigger_live(void *u,const GscEntityRef *ref){(void)u;return validate(NULL,ref);}
static int trigger_notify(void *u,const C1TQRecord *record){
    TriggerTrial *c=u;GscEventValue value={0};int woken=-1;
    value.kind=GSC_EVENT_ENTITY;value.entity=record->source;++c->notes;
    return gsc_notify_entity_with_payload(c->trial->vm,&record->receiver,"trigger",&value,1,&woken)&&woken>=0;
}
static int trigger_run_current(void *u){
    TriggerTrial *c=u;++c->waves;
    return gsc_r237_frame_phase_slice(c->trial->vm,c->frame,0,NULL);
}
static void trigger_activations(int stack){
    Trial t;C1TQ queue={0};TriggerTrial c={&t,0,0,0};
    GscMapExecutionCertificate map={1,map_current};
    C1TQHost host={&c,trigger_current,trigger_live,trigger_notify,trigger_run_current,NULL};
    prepare(&t,
        "main(){ent=getent(\"probe\",\"targetname\");level thread cancelled();"
        "ent waittill(\"trigger\",a);report(a==ent);"
        "ent waittill(\"trigger\",b);report(b==ent);level notify(\"done\");}"
        "cancelled(){level endon(\"done\");level waittill(\"never\");report(99);}",stack);
    require(&t,gsc_start_with_map(t.vm,&map,trial_current,&t),"start trigger waiters");
    require(&t,C1TQ_Bind(&queue,owner.epoch,1),"bind trigger queue");
    require(&t,C1TQ_Offer(&queue,&owner,&owner,&host)&&C1TQ_Offer(&queue,&owner,&owner,&host),"capture duplicate activations");
    require(&t,t.count==0,"activation must not execute a waiter at offer");
    require(&t,gsc_r237_frame_begin(t.vm,50,&c.frame),"open trigger frame");
    require(&t,C1TQ_Drain(&queue,c.frame,&host)==1,"drain native trigger waves");
    expect(&t,0,1);expect(&t,1,1);
    require(&t,c.notes==2&&c.waves==2&&t.count==2&&!gsc_active_threads(t.vm),"two rearmed waits and endon cancellation");
    require(&t,C1TQ_Drain(&queue,c.frame,&host)==1&&c.notes==2&&c.waves==2,"completed trigger phase cannot replay");
    require(&t,gsc_r237_advance_exclusive(t.vm,c.frame),"finish trigger frame");
    printf("%s native trigger queue: real VM rearm and endon passed\n",stack?"stack":"control");
    finish(&t);
}

static void events(int stack) {
    Trial t;
    prepare(&t,
            "main(){level.progress=0;level thread child();report(level.progress);"
            "level notify(\"wake\",7);level notify(\"stop\");level notify(\"release\",4);}"
            "child(){level thread cancelled();level.progress=3;"
            "level waittill(\"release\",x);report(x);wait 0.05;report(5);}"
            "cancelled(){level endon(\"stop\");level waittill(\"wake\",x);report(x);}",
            stack);
    GscMapExecutionCertificate map = {1, map_current};
    require(&t, gsc_start_with_map(t.vm, &map, trial_current, &t), "start nested event test");
    expect(&t, 0, 3);
    frame(&t, 50);
    expect(&t, 1, 4);
    require(&t, t.count == 2, "wait ending exactly at frame boundary");
    frame(&t, 51);
    expect(&t, 2, 5);
    require(&t, t.count == 3, "woken then cancelled thread must not run");
    finish(&t);
}

/* The animation producer delivers to the owning entity, then services the
 * current bucket before advancing the next partial animation step. */
static void animation_events(int stack) {
    Trial t;
    GscEventValue note = {0};
    uint64_t generation;
    int awakened = 0;
    prepare(&t,
            "main(){ent=getent(\"probe\",\"targetname\");ent waittill(\"runanim\",note);"
            "report(note==\"footstep\");ent waittill(\"animdone\",note);report(note==\"end\");}",
            stack);
    require(&t, gsc_start(t.vm), "start note consumer");
    require(&t, gsc_r237_frame_begin(t.vm, 50, &generation), "open animation frame");
    note.kind = GSC_EVENT_STRING;
    strcpy(note.string, "footstep");
    require(&t,
            gsc_notify_entity_with_payload(t.vm, &owner, "runanim", &note, 1, &awakened) &&
                awakened == 1 && t.count == 0,
            "queue runanim");
    require(&t, gsc_r237_run_current_bucket(t.vm, generation), "service between animation steps");
    expect(&t, 0, 1);
    strcpy(note.string, "end");
    require(&t,
            gsc_notify_entity_with_payload(t.vm, &owner, "animdone", &note, 1, &awakened) &&
                awakened == 1 && t.count == 1,
            "queue animdone in same frame");
    require(&t, gsc_r237_run_current_bucket(t.vm, generation), "service following note");
    expect(&t, 1, 1);
    require(&t, gsc_r237_advance_exclusive(t.vm, generation), "finish animation frame");
    finish(&t);
}

/* One notification, two independently suspended frames and two names
 * bound to the same cell. A missing third actual overwrites the old value. */
static void repeated_payload_slots(int stack) {
    Trial t;
    GscEventValue payload[2] = {{0}};
    GscMapExecutionCertificate map = {1, map_current};
    int awakened = 0;
    prepare(&t,
            "main(){level thread waiter(10);level thread waiter(20);}"
            "waiter(n){v=1;missing=42;level waittill(\"wire\",v,v,missing);"
            "report(n+(v==\"second\")+isdefined(missing)*4);}", stack);
    require(&t, gsc_start_with_map(t.vm, &map, trial_current, &t), "start duplicate wait slots");
    payload[0].kind = payload[1].kind = GSC_EVENT_STRING;
    strcpy(payload[0].string, "first-host-only");
    strcpy(payload[1].string, "second");
    require(&t, gsc_notify_with_payload(t.vm, "wire", payload, 2, &awakened) &&
                awakened == 2 && t.count == 0, "deliver duplicate wait slots");
    memset(payload, 0, sizeof(payload));
    frame(&t, 1);
    require(&t, t.count == 2 && ((t.output[0] == 11 && t.output[1] == 21) ||
                                 (t.output[0] == 21 && t.output[1] == 11)),
            "each resumed frame kept the second payload");
    finish(&t);
}

static void path_case(int stack) {
    Trial t;
    prepare(&t,
            "main(){a[0][0]=3;a[0][0]+=delay(4);report(a[0][0]);level.b[0]=delay(9);report(level.b[0]);}"
            "delay(x){wait .05;return x;}",
            stack);
    require(&t, gsc_start(t.vm), "start arrays");
    frame(&t, 51);
    expect(&t, 0, 7);
    frame(&t, 101);
    expect(&t, 1, 9);
    finish(&t);
}

static void steps(int stack) {
    Trial t;
    prepare(
        &t,
        "main(){d=1;for(i=0;i<5;i++){if(i==1)continue;switch(i){case 2: d+=5;break; case 3: d+=3; default: d+=1;}}report(d);"
        "x=0;if(0 && change())x=1;if(1 || change())x+=2;report(x);}"
        "change(){report(40);return 1;}",
        stack);
    require(&t, gsc_start(t.vm), "start jumps");
    expect(&t, 0, 12);
    expect(&t, 1, 2);
    finish(&t);
}

static void event_evaluation(int stack) {
    GscMapExecutionCertificate map = {1, map_current};
    Trial t;
    prepare(
        &t,
        "main(){level.order=0;level thread settle();level notify(markName(),mark(2),mark(3));report(level.order);}"
        "mark(n){level.order=level.order*10+n;return n;}"
        "markName(){level.order=level.order*10+1;return \"go\";}"
        "settle(){level waittill(\"go\",a,b); report(a*10+b);}",
        stack);
    require(&t, gsc_start_with_map(t.vm, &map, trial_current, &t), "start notify operand order");
    frame(&t, 1);
    expect(&t, 0, stack ? 321 : 123);
    expect(&t, 1, 23);
    finish(&t);
}
static void cancel_nested(int stack) {
    GscMapExecutionCertificate map = {1, map_current};
    Trial t;
    prepare(&t,
            "main(){level thread outer();report(2);level thread another();report(4);}"
            "outer(){level endon(\"kill\");level thread killparent();report(99);}"
            "killparent(){level notify(\"kill\");report(1);}"
            "another(){level endon(\"itself\");level notify(\"itself\");report(98);}",
            stack);
    require(&t, gsc_start_with_map(t.vm, &map, trial_current, &t), "start nested self/parent endon");
    expect(&t, 0, 1);
    expect(&t, 1, 2);
    expect(&t, 2, 4);
    require(&t, t.count == 3, "cancelled code ran");
    finish(&t);
}
static void stopped_error(int stack) {
    Trial t;
    prepare(&t, "main(){report(1);n=given(0);report(2);}given(x){wait .001;return 3/x;}", stack);
    require(&t, gsc_start(t.vm), "start error fixture");
    expect(&t, 0, 1);
    {
        uint64_t gen;
        require(&t, gsc_r237_frame_begin(t.vm, 2, &gen), "begin error frame");
        require(&t, gsc_r237_run_current_bucket(t.vm, gen), "service error bucket");
        require(&t, !gsc_r237_advance_exclusive(t.vm, gen), "expected error");
        require(&t, strstr(gsc_runtime_error(t.vm), "zero") != NULL, "division check");
        require(&t, t.count == 1, "side effect after error");
    }
    gsc_runtime_free(t.vm);
    gsc_program_free(t.program);
}
static void vector_order_profile(int stack, int expected_order) {
    Trial t;
    prepare(
        &t,
        "main(){level.order=0;v=(mark(1),mark(2),mark(3));report(v[0]*100+v[1]*10+v[2]);report(level.order);}"
        "mark(n){level.order=level.order*10+n;return n;}",
        stack);
    require(&t, gsc_start(t.vm), "start vector order");
    expect(&t, 0, 123);
    expect(&t, 1, expected_order);
    finish(&t);
}
static void vector_order(int stack) {
    vector_order_profile(stack, stack ? 321 : 123);
}
static void index_order(int stack) {
    Trial t;
    prepare(&t,
            "main(){level.order=0;v=container()[key()];report(v);report(level.order);}"
            "container(){level.order=level.order*10+1;return (3,4,5);}"
            "key(){level.order=level.order*10+2;return 1;}",
            stack);
    require(&t, gsc_start(t.vm), "start indexed read order");
    expect(&t, 0, 4);
    expect(&t, 1, stack ? 21 : 12);
    finish(&t);
}

static void plain_store_order(int stack) {
    Trial t;
    prepare(&t,
            "main(){level.order=0;ent=getent(\"probe\",\"targetname\");"
            "receiver().grid[mark(2,0)][mark(3,0)]=mark(4,8);report(ent.grid[0][0]);report(level.order);"
            "level.order=0;receiver().plain=mark(4,9);report(ent.plain);report(level.order);}"
            "receiver(){level.order=level.order*10+1;return getent(\"probe\",\"targetname\");}"
            "mark(n,v){level.order=level.order*10+n;wait .001;return v;}",
            stack);
    require(&t, gsc_start(t.vm), "start plain store order");
    frame(&t, 5);
    expect(&t, 0, 8);
    expect(&t, 1, stack ? 4321 : 1234);
    expect(&t, 2, 9);
    expect(&t, 3, stack ? 41 : 14);
    finish(&t);
}

static double seconds(void) {
#ifdef _WIN32
    LARGE_INTEGER value, hz;
    QueryPerformanceFrequency(&hz);
    QueryPerformanceCounter(&value);
    return (double)value.QuadPart / hz.QuadPart;
#else
    struct timespec value;
    clock_gettime(CLOCK_MONOTONIC, &value);
    return (double)value.tv_sec + value.tv_nsec * 1e-9;
#endif
}

static void bench(int stack) {
    const int steps = 240;
    const char *source =
        "main(){acc=0;for(t=0;t<240;t++){for(i=0;i<32;i++){acc=acc+term(i);}wait .001;}report(acc);}"
        "term(i){if(i<16)return i;return 31-i;}";
    double samples[240], elapsed;
    int i, j;
    Trial t;
    prepare(&t, source, stack);
    require(&t, gsc_start(t.vm), "start benchmark");
    for (i = 0; i < steps; i++) {
        elapsed = seconds();
        frame(&t, i + 2);
        samples[i] = (seconds() - elapsed) * 1000;
    }
    expect(&t, 0, steps * 240);
    finish(&t);
    for (i = 1; i < steps; i++) {
        elapsed = samples[i];
        for (j = i; j > 0 && samples[j - 1] > elapsed; j--)
            samples[j] = samples[j - 1];
        samples[j] = elapsed;
    }
    printf("%s fixture scheduler samples=%d median_ms=%.4f p95_ms=%.4f max_ms=%.4f\n",
           stack ? "stack" : "control", steps, samples[steps / 2], samples[227], samples[steps - 1]);
}

#include "gsc_stack_roots.inc"

int main(int argc, char **argv) {
    int stack;
    if (argc != 2 || (strcmp(argv[1], "control") && strcmp(argv[1], "stack")))
        return 2;
    stack = !strcmp(argv[1], "stack");
    relay(stack, 0);
    relay(stack, 1);
    order(stack);
    index_order(stack);
    plain_store_order(stack);
    vector_order(stack);
    events(stack);
    trigger_activations(stack);
    repeated_payload_slots(stack);
    animation_events(stack);
    event_evaluation(stack);
    cancel_nested(stack);
    stopped_error(stack);
    path_case(stack);
    stack_operand_roots(stack);
    steps(stack);
    printf("%s semantics passed\n", argv[1]);
    bench(stack);
    return 0;
}
