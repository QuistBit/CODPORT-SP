/* Public Program / Runtime, actual Session boundary and GAME adapter.
 * The Actor dispatcher is replaced with a controlled lower endpoint. */
#include <stdarg.h>
#include "g_cod1_actor_teleport.h"
#include "gsc_session.c"

static GscSession *gscTestSession;
static uint64_t gscTestId, gscTestMapEpoch;
static int gscTestStopRequested, gscTestCompleted;
enum { GT_SINGLE_PLAYER = 2 };
static struct { int integer; } g_gametype = { GT_SINGLE_PLAYER };
static struct { int time, previousTime, framenum, spawning, restarted; } level;

static const GscEntityRef owner = {9, 3, 7};
static int mode, calls, positions, lower_retired;
static int sequence[6], writes[6];
static int expected_time = 17000;
static const char *why;

void G_Printf(const char *format, ...) {
    va_list args;
    va_start(args, format);
    vfprintf(stderr, format, args);
    va_end(args);
}

static uint64_t G_Cod1EntityMapEpoch(void) { return gscTestMapEpoch; }

static void require(int ok, const char *step) {
    if (!ok) {
        fprintf(stderr, "%s: %s\n", step, why ? why : "");
        exit(1);
    }
}

static int map_current(uint64_t epoch) {
    return epoch == owner.epoch && mode != 5;
}

static int actor_program_current(void *p, uint64_t epoch, uint64_t receipt) {
    return p == gscTestSession && epoch == owner.epoch && receipt == 17;
}

static int validate(void *u, const GscEntityRef *ref) {
    (void)u;
    return mode != 3 && !memcmp(ref, &owner, sizeof(owner));
}

static int lookup(void *u, const char *name, const char *key, GscEntityRef *ref, int *found,
                  char *error, size_t cap) {
    (void)u; (void)error; (void)cap;
    *found = !strcmp(name, "actor") && !strcmp(key, "targetname");
    if (*found)
        *ref = owner;
    return 1;
}

static int store_position(void *u, const GscEntityRef *ref, const float xyz[3], char *error, size_t cap) {
    (void)u; (void)error; (void)cap;
    require(validate(NULL, ref) && positions < 6, "unexpected origin write");
    writes[positions++] = (int)xyz[0];
    return 1;
}

static int fog(void *u, const GscFogEvent *event) { (void)u; (void)event; return 0; }

static const char *G_Cod1ActorGrenadeInvoke(const GscActorMethodRequest *request,
    GscActorMethodReply *reply, int (*current)(void *), void *context) {
    require(current(context) == 1, "GAME live transport");
    require(validate(NULL, &request->entity) == 1 && request->now_ms == expected_time &&
            request->runtime_identity != 0 && calls < 6, "GAME received physical time and receiver");
    sequence[calls++] = request->method;
    if (mode == 2) {
        ++level.framenum;
        lower_retired = current(context) == 0;
    } else if (mode == 4) {
        ((GscActorMethodRequest *)request)->method = GSC_ACTOR_GRENADE_PICKUP;
        lower_retired = current(context) == 0;
    }
    if (request->invalid_operands)
        return "invalid getter operands";
    reply->kind = GSC_ACTOR_METHOD_RESULT_VOID;
    if (request->method == GSC_ACTOR_GRENADE_CHECK) {
        if (!strcmp(request->operand.grenade.mode, "min time")) {
            require(request->operand.grenade.offset[0] == 1 && request->operand.grenade.offset[1] == 2 &&
                    request->operand.grenade.offset[2] == 3, "typed vector");
            reply->kind = GSC_ACTOR_METHOD_RESULT_VECTOR;
            reply->vector[0] = 60;
        } else {
            require(!strcmp(request->operand.grenade.mode, "mortar"), "mode forwarded unchanged");
            reply->kind = GSC_ACTOR_METHOD_RESULT_UNDEFINED;
        }
    }
    return NULL;
}
c1TeleportResult G_Cod1ActorTeleport(const GscEntityRef *ref,const float *destination,
    const float *angles,int now,int initializing,int (*current)(void *),void *context) {
    require(current(context)==1 && validate(NULL,ref)==1 && now==expected_time && !initializing,
            "typed teleport Game transport");
    require(destination[0]==3 && destination[1]==4 && destination[2]==5 && calls<6,
            "immutable teleport origin");
    sequence[calls++]=GSC_ACTOR_TELEPORT;
    if (angles) {
        require(angles[0]==6 && angles[1]==7 && angles[2]==8,"optional teleport angles");
        return C1_TELEPORT_ACCEPTED;
    }
    return C1_TELEPORT_REFUSED;
}
#include "gsc_host/g_cod1_actor_methods_game.inc"

static void run(int backend, int control) {
    static const char good[] =
        "main(){t=getent(\"actor\",\"targetname\");"
        "v=t checkGrenadeThrow((1,2,3),\"min time\");if(isdefined(v))t setorigin(v);"
        "wait 0.05;t pickupGrenade(bump(t));t throwGrenade(bump(t));"
        "if(t teleport((3,4,5),(6,7,8),bump(t))!=1)t setorigin((101,0,0));"
        "if(t teleport((3,4,5))!=0)t setorigin((102,0,0));"
        "u=t checkGrenadeThrow((0,0,0),\"mortar\");if(!isdefined(u))t setorigin((70,0,0));}"
        "bump(t){t setorigin((9,0,0));return 23;}";
    static const char invalid[] =
        "main(){t=getent(\"actor\",\"targetname\"); v=t checkGrenadeThrow(4,\"min time\");}";
    GscEntityHost entities = {NULL, lookup, store_position, validate};
    GscEntityAccessHost access = {0};
    GscEntityControlHost controls = {0};
    GscActorMethodHost game, session;
    GscMapExecutionCertificate map = {owner.epoch, map_current};
    char error[512] = {0};
    GscSession *s = calloc(1, sizeof(*s));
    GscProgram *program = gsc_program_create_with_names();
    GscRuntime *runtime;
    int success;

    why = error;
    require(s && program, "allocate Session/Program");
    mode = calls = positions = lower_retired = 0;
    expected_time = level.time = level.previousTime = 17000;
    level.framenum = 31;
    gscTestSession = s;
    gscTestId = 29;
    gscTestMapEpoch = owner.epoch;
    s->view.state = GSC_SESSION_EMPTY;
    s->actor_program_enabled = 1;
    s->actor_program.epoch = owner.epoch;
    s->actor_program.receipt = 17;
    s->actor_program.user = s;
    s->actor_program.current = actor_program_current;
    game = (GscActorMethodHost){s, GscActorMethodGameInvoke};
    require(gsc_session_select_actor_method(s, &game, &map, error, sizeof(error)), "select Session");
    controls.setorigin = store_position;
    require(gsc_program_select_actor_method(program), "select Program");
    require(gsc_module_compile(program, "probe", control == 1 ? invalid : good, error, sizeof(error)), "compile GSC");
    require(gsc_program_link_with_names(program, "probe", error, sizeof(error)), "link GSC");
    runtime = gsc_runtime_new_with_names(program, fog, NULL, &entities, &access, &controls,
                                        NULL, NULL, NULL, error, sizeof(error));
    require(runtime != NULL, "create Runtime");
    why = gsc_runtime_error(runtime);
    session = (GscActorMethodHost){s, session_actor_method_invoke};
    require(gsc_runtime_select_actor_method(runtime, &session), "select Runtime");
    if (backend)
        require(gsc_runtime_select_stack_vm(runtime, error, sizeof(error)), "select stack");
    s->runtime = runtime;
    s->view.session_id = gscTestId;
    s->view.state = GSC_SESSION_RUNNING;
    s->view.origin_host_ms = s->view.last_host_ms = level.time;
    s->view.logical_ms = 0;
    s->actor_bootstrap_enabled = 1;
    s->actor_bootstrap.map_certificate.receipt = s->actor_program.receipt;
    s->busy = 1;
    mode = control;
    success = gsc_start(runtime);
    s->busy = 0;

    if (!control) {
        require(success && calls == 1 && sequence[0] == GSC_ACTOR_GRENADE_CHECK &&
                positions == 1 && writes[0] == 60, "first vector result");
        s->view.last_host_ms = expected_time = level.time = 17050;
        s->view.logical_ms = 50;
        level.previousTime = 17000;
        ++level.framenum;
        s->busy = 1;
        require(gsc_advance(runtime, 50), "advance through wait");
        s->busy = 0;
        require(calls == 6 && sequence[1] == GSC_ACTOR_GRENADE_PICKUP &&
                sequence[2] == GSC_ACTOR_GRENADE_THROW && sequence[3] == GSC_ACTOR_TELEPORT &&
                sequence[4] == GSC_ACTOR_TELEPORT && sequence[5] == GSC_ACTOR_GRENADE_CHECK &&
                positions == 5 && writes[1] == 9 && writes[2] == 9 && writes[3] == 9 && writes[4] == 70,
                "void operands evaluated, undefined result retained");
    } else {
        require(!success && positions == 0, "failure never publishes to script");
        require(calls == ((mode == 3 || mode == 5) ? 0 : 1), "expected provider cardinality");
        if (mode == 1)
            require(strstr(why, "invalid getter operands") != NULL, "parameter error from Actor layer");
        if (mode == 2 || mode == 4)
            require(lower_retired, "in-callback fence");
    }
    printf("ACTOR_METHOD_TRANSPORT backend=%d case=%d calls=%d writes=%d retired=%d\n",
           backend, mode, calls, positions, lower_retired);
    gsc_runtime_free(runtime);
    gsc_program_free(program);
    free(s);
    gscTestSession = NULL;
}

int main(void) {
    int backend, control;
    for (backend = 0; backend < 2; ++backend)
        for (control = 0; control <= 5; ++control)
            run(backend, control);
    puts("PASS Actor native typed transport cases=12");
    return 0;
}
