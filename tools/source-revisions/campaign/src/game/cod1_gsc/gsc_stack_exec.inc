/* Stack-frame state is created only for a task that actually runs bytecode.
 * The bytecode is immutable after linking. No stack pointer or pointer into
 * its operands is kept across a scheduler return or child-script call. */
static void stack_truncate(StackTask *s, int count) {
    while (s->count > count)
        stack_value_clear(s->strings, &s->values[--s->count]);
}

static void stack_task_free(Task *task) {
    StackTask *s = task->stack;
    if (!s) return;
    stack_truncate(s, 0);
    GSC_RUNTIME_FREE(s->values);
    GSC_RUNTIME_FREE(s);
    task->stack = NULL;
}

static int stack_reserve(GscRuntime *r, StackTask *s, int line) {
    StackValue *values;
    int capacity;
    if (s->count < s->capacity) return 1;
    if (s->capacity > INT_MAX / 2) return rfail(r, line, "operand stack too large");
    capacity = s->capacity ? s->capacity * 2 : 8;
    if ((size_t)capacity > SIZE_MAX / sizeof(*values))
        return rfail(r, line, "operand stack too large");
    values = GSC_RUNTIME_CALLOC((size_t)capacity, sizeof(*values));
    if (!values) return rfail(r, line, "operand stack allocation failed");
    /* Transfer the live owners into the replacement buffer. */
    if (s->count) memcpy(values, s->values, s->count * sizeof(*values));
    GSC_RUNTIME_FREE(s->values);
    s->values = values;
    stack_owners_track(r, values, (size_t)capacity * sizeof(*values));
    s->capacity = capacity;
    return 1;
}

static int stack_push_cell(GscRuntime *r, StackTask *s, const StackValue *value, int line) {
    /* value can point into the old operand allocation during DUP. */
    StackValue borrowed = *value;
    if (!stack_reserve(r, s, line)) return 0;
    stack_value_copy(s->strings, &s->values[s->count++], &borrowed);
    return 1;
}

static int stack_push(GscRuntime *r, StackTask *s, const Value *value, int line) {
    if (!stack_reserve(r, s, line)) return 0;
    if (!stack_value_pack(s->strings, value, &s->values[s->count]))
        return rfail(r, line, "cannot store operand value");
    ++s->count;
    return 1;
}

static int stack_replace(GscRuntime *r, StackTask *s, int index, const Value *value, int line) {
    StackValue fresh;
    if (!stack_value_pack(s->strings, value, &fresh))
        return rfail(r, line, "cannot store operator result");
    stack_truncate(s, index);
    s->values[s->count++] = fresh;
    return 1;
}

/* The restored native, field and array routines still consume their original
 * Value ABI. Materialize only operands actually consumed by such a routine. */
static Value stack_host_value(const StackTask *s, int index) {
    Value value;
    stack_value_read(s->strings, &s->values[index], &value);
    return value;
}

static int stack_has(GscRuntime *r, const StackTask *s, const StackFrame *frame, int n) {
    return s->count - frame->base >= n || rfail(r, frame->line, "operand stack underflow");
}

static int stack_wait_value(GscRuntime *r, Task *task, const Value *v, int line) {
    int delay;
    if (v->kind != V_NUMBER || !(v->number >= 0))
        return rfail(r, line, "wait requires nonnegative seconds");
    if (r->r237_frame_buckets_enabled) {
        if (!r237_timed_wait(r, task, v, line)) return 0;
    } else if (r->frame_cadence_enabled && float_arithmetic_active(r)) {
        if (task->cadence_event_resume)
            return rfail(r, line, "selected cadence event-to-timed-wait queue base is held");
        if (!frame_cadence_wait_delay(r, v, line, &delay)) return 0;
        task->wake_ms = r->cadence_drain_ms + delay;
    } else {
        double ms = (double)v->number * 1000.0;
        if (ms > INT_MAX - r->now_ms) return rfail(r, line, "wait time overflow");
        delay = (int)floor(ms + 0.5);
        task->wake_ms = r->now_ms + (delay > 0 ? delay : 1);
    }
    task->status = TASK_SLEEP;
    if (r->precache_string_enabled) precache_string_wait_boundary(r, task);
    return 1;
}

static int stack_event_values(GscRuntime *r, Task *task, Frame *f, int descriptor,
    const Value *receiver, const Value *args, const int *outputs, int argc, int line) {
    if (r->event_payloads_enabled)
        return run_payload_event(r, task, f, descriptor, receiver, args, outputs, argc, line);
    if (receiver) return run_entity_event(r, task, descriptor, receiver, args, line);
    if (!event_string(r, args[0], task->event, sizeof(task->event), line)) return 0;
    if (descriptor == ENTITY_EVENT_WAITTILL) {
        task->event_scope = EVENT_LEVEL;
        memset(&task->event_owner, 0, sizeof(task->event_owner));
        event_wait_commit(r,task);
        if (r->precache_string_enabled) precache_string_wait_boundary(r, task);
        return 1;
    }
    if (!notify_internal(r, task->event) && r->r237_frame_buckets_enabled) return 0;
    task->event[0] = 0;
    return 1;
}

/* Reverse emission leaves argument zero nearest the receiver and function
 * reference. The callback ABI expects arguments in source parameter order. */
/* Arity is bounded by the linked call descriptor (MAX_PARAMS). Keep a
 * re-entrant native view on the calling C stack, sized by consumed inputs. */
#if defined(_MSC_VER)
#include <malloc.h>
#define STACK_HOST_ARGS(name, count) Value *name = _alloca(sizeof(Value) * (size_t)((count) ? (count) : 1))
#elif defined(__STDC_NO_VLA__)
#define STACK_HOST_ARGS(name, count) Value name[MAX_PARAMS]
#else
#define STACK_HOST_ARGS(name, count) Value name[(count) ? (count) : 1]
#endif

static int stack_call(GscRuntime *r, Task *task, Frame *f, StackFrame *frame,
    const Expr *e, const Instr *i) {
    StackTask *s = task->stack;
    Value self = f->self;
    int line = frame->line, argc, actuals, binding, descriptor, event, target;
    int method, dynamic, thread, script, n, first;
    if (e) {
        method = e->kind == E_METHOD_CALL ||
                 ((e->kind == E_THREAD_CALL || e->kind == E_DYNAMIC_CALL) && e->b >= 0);
        dynamic = e->kind == E_DYNAMIC_CALL ||
                  (e->kind == E_THREAD_CALL && e->op == GSC_THREAD_EXPR_COMPUTED);
        thread = e->kind == E_THREAD_CALL;
        argc = e->kind == E_ISDEFINED ? 1 : e->argc;
        binding = e->receiver_binding_kind;
        descriptor = e->receiver_native_target;
        event = e->receiver_event_target;
        target = method ? e->receiver_script_target : e->target;
        script = dynamic || thread || e->kind == E_SCOPED_CALL ||
                 e->call_binding == GSC_EXPR_TARGET_LOCAL_SCRIPT ||
                 (method && (binding == GSC_RECEIVER_TARGET_LOCAL_SCRIPT ||
                             binding == GSC_RECEIVER_TARGET_QUALIFIED_SCRIPT));
    } else {
        dynamic = i->kind == I_DYNAMIC_CALL || i->kind == I_DYNAMIC_THREAD;
        thread = i->kind == I_THREAD || i->kind == I_METHOD_THREAD || i->kind == I_DYNAMIC_THREAD;
        method = i->kind == I_METHOD || i->kind == I_METHOD_THREAD || (dynamic && i->receiver >= 0);
        argc = i->argc;
        binding = i->receiver_binding_kind;
        descriptor = i->receiver_native_target;
        event = i->receiver_event_target;
        target = method ? i->receiver_script_target : i->target;
        script = thread || dynamic || (method ?
            binding == GSC_RECEIVER_TARGET_LOCAL_SCRIPT || binding == GSC_RECEIVER_TARGET_QUALIFIED_SCRIPT :
            target >= 0);
    }
    actuals = method && !script && binding == GSC_RECEIVER_TARGET_ENTITY_EVENT &&
              event == ENTITY_EVENT_WAITTILL ? 1 : argc;
    if (argc < 0 || argc > MAX_PARAMS || !stack_has(r, s, frame, actuals + method + dynamic))
        return rfail(r, line, "invalid stack call operands");
    first = s->count - actuals - method - dynamic;
    if (method) self = stack_host_value(s, first + actuals);
    if (dynamic) {
        Value function = stack_host_value(s, s->count - 1);
        if (!function_target(r, &function, argc, line, &target)) return 0;
    }
    if (method && !(binding == GSC_RECEIVER_TARGET_ENTITY_NATIVE && !script &&
        actor_spawn_native_descriptor(descriptor) && self.kind != V_ENTITY) &&
        !state_receiver(r, &self, line)) return 0;
    /* Successful validation of the requested receiver can also retire
     * an enclosing self. Never dispatch through a cancelled continuation. */
    if (task->status == TASK_DEAD) return 1;
    if (script && !thread) {
        const StackValue *top_arg = actuals ? &s->values[first] : NULL;
        if (!push_frame_cells(r, task, target, top_arg, argc, &self, line)) return 0;
        stack_truncate(s, first);
        s->frames[task->depth - 1] = (StackFrame){r->stack_program.entry[target], first, line, e != NULL};
        return 1;
    }
    STACK_HOST_ARGS(argv, actuals);
    Value result = {0};
    for (n = 0; n < actuals; ++n)
        stack_value_read(s->strings, &s->values[first + actuals - 1 - n], &argv[n]);
    if (thread) {
        if (e) {
            if (!r->r243_thread_start_enabled) return rfail(r, line, "thread expression needs inline start");
            if (!r243_spawn_initial(r, target, argv, argc, &self, line, &result)) return 0;
        } else if (!spawn(r, target, argv, argc, &self, line)) return 0;
    } else if (!method) {
        if (e) {
            if (!stack_global_value(r, e, argv, argc, line, &result)) return 0;
        } else if (!invoke_builtin_statement(r, -1 - target, argv, argc, line)) return 0;
    } else if (binding == GSC_RECEIVER_TARGET_ENTITY_EVENT && i) {
        if (!stack_event_values(r, task, f, event, &self, argv, i->args, argc, line)) return 0;
    } else if (binding == GSC_RECEIVER_TARGET_HUDELEM_NATIVE) {
        if (!hud_method_invoke(r, &self, descriptor, argv, argc, line)) return 0;
    } else if (binding == GSC_RECEIVER_TARGET_ENTITY_NATIVE) {
        if (!stack_method_values(r, &self, descriptor, argv, argc, line, e != NULL, &result)) return 0;
    } else return rfail(r, line, "unknown linked method binding");
    if (task->status == TASK_DEAD) return 1;
    stack_truncate(s, first);
    if (e && !stack_push(r, s, &result, line)) return 0;
    /* Publish the result into an owned operand before reentering a host
     * validator. An import or inline child can retire an enclosing self
     * distinct from both its receiver and the root certificate. */
    return task->status != TASK_READY || refresh_state_context(r, task);
}

static int stack_deliver_event(GscRuntime *r, Task *task, Frame *frame,
                               const Instr *i, int actuals, int argc, int wait, int line) {
    StackTask *s = task->stack;
    STACK_HOST_ARGS(args, actuals);
    int n;
    for (n = 0; n < actuals; ++n)
        stack_value_read(s->strings, &s->values[s->count - n - 1], &args[n]);
    stack_truncate(s, s->count - actuals);
    return stack_event_values(r, task, frame, wait ? ENTITY_EVENT_WAITTILL : ENTITY_EVENT_NOTIFY,
                              NULL, args, i->args, argc, line);
}
#undef STACK_HOST_ARGS

static int stack_unary(GscRuntime *r, const Expr *e, const Value *arg, int line, Value *out) {
    if (e->kind == E_CAST) {
        if (e->float_arithmetic == 2) return r232_source_float_cast(r, e->op, arg, line, out);
        if (e->float_arithmetic == 1) return float_arithmetic_cast(r, e->op, arg, line, out);
        return scalar_cast(r, e->op, arg, line, out);
    }
    {
        Value undefined = {0};
        return results_operator(r, e, *arg, undefined, line, out);
    }
}

static int stack_choose_case(GscRuntime *r, const uint32_t *table, const Value *value, int line, int *pc) {
    int32_t integer = 0;
    int n, count = (int)table[1];
    if (value->kind == V_NUMBER && value->integer) {
        if (!scalar_get_integer(r, value, line, &integer)) return 0;
        if (integer < -8257536 || integer > 8388607) return rfail(r, line, "switch integer outside native key range");
    } else if (value->kind != V_STRING) return rfail(r, line, "switch selector requires integer or ordinary string");
    *pc = (int)table[0];
    for (n = 0; n < count; n++) {
        const CaseNode *label = &r->program->cases[table[2 + n * 2]];
        if ((value->kind == V_NUMBER && label->kind == GSC_CASE_INTEGER && label->integer == integer) ||
            (value->kind == V_STRING && label->kind == GSC_CASE_STRING && !strcmp(label->string, value->str))) {
            *pc = (int)table[3 + n * 2];
            break;
        }
    }
    return 1;
}


/* Preserve the root, every evaluated key, and the intermediate child on the
 * operand stack, including while the RHS calls a script which suspends. */
static int stack_path_key(GscRuntime *r, StackTask *s, StackFrame *frame) {
    ArrayKey key;
    Value next = {0};
    Value key_value;
    const StackValue *parent;
    if (!stack_has(r, s, frame, 2)) return 0;
    parent = &s->values[s->count - 2];
    if (parent->kind != V_UNDEFINED && parent->kind != V_ARRAY)
        return rfail(r, frame->line, "indexed write requires array containers");
    key_value = stack_host_value(s, s->count - 1);
    if (!array_key(r, &key_value, frame->line, &key)) return 0;
    if (parent->kind == V_ARRAY) {
        if (!array_value_valid(r, parent->u.reference.id)) return rfail(r, frame->line, "invalid array handle");
        if (!r->sparse_numeric_arrays_enabled && key.kind == V_NUMBER &&
            key.number > r->arrays[parent->u.reference.id - 1].numeric_count)
            return rfail(r, frame->line, "sparse numeric array writes are unsupported");
        if (!array_read_key(r, parent->u.reference.id, &key, frame->line, &next)) return 0;
    } else if (!r->sparse_numeric_arrays_enabled && key.kind == V_NUMBER && key.number != 0)
        return rfail(r, frame->line, "sparse numeric array writes are unsupported");
    return stack_push(r, s, &next, frame->line);
}

static int stack_store_path(GscRuntime *r, Task *t, Frame *f, StackFrame *frame,
    int root, unsigned detail) {
    ArrayLvalue path;
    StackTask *s = t->stack;
    const Expr *e = &r->program->expr[root];
    int field = e->kind == E_FIELD, count = (int)(detail & 255), first, pos, k;
    Value current = {0}, result;
    if (count < 1 || count > 48 || !stack_has(r, s, frame, field + 2 + 2 * count))
        return rfail(r, frame->line, "invalid indexed assignment stack");
    first = s->count - field - 2 - count * 2;
    pos = first;
    memset(&path, 0, sizeof(path));
    path.root = root;
    path.count = count;
    if (field) {
        path.owner = stack_host_value(s, pos++);
        if (!state_field_read(r, &path.owner, e->name, frame->line, &current)) return 0;
    } else if (!stack_leaf_value(r, f, root, frame->line, &current)) return 0;
    path.base = stack_host_value(s, pos++);
    if (!results_same_value(&path.base, &current))
        return rfail(r, frame->line, "captured array root changed before write");
    for (k = 0; k < count; k++) {
        Value key = stack_host_value(s, pos++);
        if (!array_key(r, &key, frame->line, &path.keys[k])) return 0;
        if (k + 1 < count) {
            Value next = {0};
            if (current.kind == V_ARRAY &&
                !array_read_key(r, current.array, &path.keys[k], frame->line, &next)) return 0;
            Value captured = stack_host_value(s, pos);
            if (!results_same_value(&captured, &next))
                return rfail(r, frame->line, "captured array ancestor changed before write");
            current = next;
        }
        pos++;
    }
    result = stack_host_value(s, pos);
    /* The captured lvalue itself is a borrow for this commit. Count its RHS
     * as a live alias; do not treat the old base/ancestors as extra owners. */
    stack_value_copy(s->strings, &s->values[first], &s->values[pos]);
    stack_truncate(s, first + 1);
    if (!array_lvalue_commit(r, t, f, &path, &result, (detail & 256) != 0, frame->line)) return 0;
    if (t->status != TASK_DEAD) stack_truncate(s, first);
    return 1;
}

/* Ordinary assignment evaluates its RHS, then the destination's outer key,
 * inner keys, and field owner (ENGINE 4584E5/4584F1, 456806/456816).
 * Resolve the live destination after the final operand has returned. */
static int stack_put(GscRuntime *r, Task *task, Frame *f, StackFrame *frame,
    int root, unsigned detail) {
    StackTask *s = task->stack;
    const Expr *e = &r->program->expr[root];
    int field = e->kind == E_FIELD;
    int count = (int)(detail & 255), first, k;
    ArrayLvalue path;
    Value value;
    if (count > 48 || !stack_has(r, s, frame, 1 + count + field))
        return rfail(r, frame->line, "invalid assignment operands");
    first = s->count - 1 - count - field;
    value = stack_host_value(s, first);
    if (!count) {
        Value owner;
        if (!field) return rfail(r, frame->line, "missing field assignment receiver");
        owner = stack_host_value(s, first + 1);
        if (!state_field_write(r, &owner, e->name, &value, frame->line)) return 0;
    } else {
        memset(&path, 0, sizeof(path));
        path.root = root;
        path.count = count;
        if (field) {
            path.owner = stack_host_value(s, s->count - 1);
            if (!state_field_read(r, &path.owner, e->name, frame->line, &path.base)) return 0;
        } else if (!stack_leaf_value(r, f, root, frame->line, &path.base)) return 0;
        if (task->status == TASK_DEAD) return 1;
        for (k = 0; k < count; k++) {
            Value key = stack_host_value(s, first + count - k);
            if (!array_key(r, &key, frame->line, &path.keys[k])) return 0;
        }
        stack_truncate(s, first + 1); /* RHS remains a live value for alias counting. */
        if (!array_lvalue_commit(r, task, f, &path, &value, (detail & 256) != 0, frame->line)) return 0;
    }
    if (task->status != TASK_DEAD) stack_truncate(s, first);
    return 1;
}

static int stack_collect_if_needed(GscRuntime *r, Task *t) {
    if ((t != r->array_dispatch_root && t != r->array_dispatch_child) ||
        ((r->array_count < array_container_scan_threshold(r) || r->array_count < r->array_next_scan) &&
         (r->array_entry_count < GSC_ARRAY_ENTRY_CAPACITY * 3 / 4 || r->array_entry_count < r->array_next_entry_scan)))
        return 1;
    if (!array_collect_at_boundary(r, t)) return 0;
    r->array_next_scan = r->array_count + GSC_ARRAY_CONTAINER_CAPACITY / 32;
    if (r->array_next_scan >= array_container_limit(r))
        r->array_next_scan = array_container_limit(r) - 1;
    r->array_next_entry_scan = r->array_entry_count + GSC_ARRAY_CONTAINER_CAPACITY;
    if (r->array_next_entry_scan >= GSC_ARRAY_ENTRY_CAPACITY - GSC_ARRAY_CONTAINER_CAPACITY)
        r->array_next_entry_scan = GSC_ARRAY_ENTRY_CAPACITY - GSC_ARRAY_CONTAINER_CAPACITY;
    return 1;
}

static int run_task_stack(GscRuntime *r, Task *task, int *budget) {
    const StackProgram *code = &r->stack_program;
    const GscProgram *g = r->program;
    StackTask *s = task->stack;
    if (!task->depth || task->status != TASK_READY) return 1;
    array_task_dirty(r,task);
    if (!s) {
        if (task->depth != 1) return rfail(r, 0, "missing suspended stack frames");
        s = GSC_RUNTIME_CALLOC(1, sizeof(*s));
        if (!s) return rfail(r, 0, "bytecode task allocation failed");
        stack_owners_track(r, s, sizeof(*s));
        s->strings = &r->stack_strings;
        task->stack = s;
        s->frames[0].pc = code->entry[task->frames[0].fn];
    }
    while (task->status == TASK_READY && task->depth) {
        StackFrame *frame = &s->frames[task->depth - 1];
        Frame *f = &task->frames[task->depth - 1];
        int arg, op, n, truth_value, line = frame->line;
        uint32_t word;
        Value out;
        if (!flow_budget(r, budget, line)) return 0;
        if ((unsigned)frame->pc >= (unsigned)code->count) return rfail(r, line, "invalid stack instruction address");
        word = code->words[frame->pc++];
        op = SB_OP(word);
        arg = (int)SB_ARG(word);
        switch (op) {
        case SB_STMT:
            f->pc = arg + 1;
            frame->line = g->code[arg].line;
            if (!stack_collect_if_needed(r, task)) return 0;
            break;
        case SB_ATOM: {
            const Expr *atom = &g->expr[arg];
            if (atom->kind == E_NUMBER) {
                StackValue number = {0};
                number.kind = V_NUMBER;
                number.u.number.integer = atom->integer;
                number.u.number.number = atom->number;
                if (r->scalar_switch_enabled && atom->integer) {
                    number.u.number.integer_exact = 1;
                    number.u.number.integer_value = atom->integer_value;
                    number.u.number.number = (float)atom->integer_value;
                }
                if (!stack_push_cell(r, s, &number, line)) return 0;
            } else {
                if (!stack_leaf_value(r, f, arg, line, &out)) return 0;
                if (task->status == TASK_READY && !stack_push(r, s, &out, line)) return 0;
            }
            break;
        }
        case SB_STRING: case SB_ISTRING: {
            StackValue literal = {0};
            if (op == SB_ISTRING && !r->objectives_enabled)
                return rfail(r, line, "unsupported localized string runtime semantics");
            literal.kind = op == SB_STRING ? V_STRING : V_LOCALIZED_STRING;
            literal.u.string = (uint32_t)arg;
            if (!stack_push_cell(r, s, &literal, line)) return 0;
            break;
        }
        case SB_LOCAL: {
            int slot = stack_local_slot(f, arg);
            StackValue undefined = {0};
            if (!stack_push_cell(r, s, slot < 0 ? &undefined : &f->compact->values[slot], line))
                return 0;
            break;
        }
        case SB_SET_LOCAL:
            if (!stack_has(r, s, frame, 1) ||
                !stack_assign_cell(r, f, arg, &s->values[s->count - 1], line)) return 0;
            if (task->status == TASK_READY) stack_truncate(s, s->count - 1);
            break;
        case SB_DUP:
            if (!stack_has(r, s, frame, 1) ||
                !stack_push_cell(r, s, &s->values[s->count - 1], line)) return 0;
            break;
        case SB_ONE: {
            StackValue one = {0};
            one.kind = V_NUMBER;
            one.u.number.integer = 1;
            one.u.number.number = 1;
            if (!stack_push_cell(r, s, &one, line)) return 0;
            break;
        }
        case SB_UNARY: case SB_FIELD: {
            const Expr *e = &g->expr[arg];
            Value value;
            if (!stack_has(r, s, frame, 1)) return 0;
            value = stack_host_value(s, s->count - 1);
            memset(&out, 0, sizeof(out));
            if (op == SB_FIELD) {
                if (!(value.kind == V_ARRAY || string_size_field(&value, e->name) ?
                      array_field_read(r, &value, e->name, line, &out) :
                      state_expression_field(r, &value, e, line, &out))) return 0;
            } else if (!stack_unary(r, e, &value, line, &out)) return 0;
            if (task->status == TASK_READY && !stack_replace(r, s, s->count - 1, &out, line))
                return 0;
            break;
        }
        case SB_BINARY: case SB_INDEX: case SB_MUTATE: {
            Value left, right;
            if (!stack_has(r, s, frame, 2)) return 0;
            left = stack_host_value(s, s->count - 2);
            right = stack_host_value(s, s->count - 1);
            memset(&out, 0, sizeof(out));
            if (op == SB_BINARY) {
                if (!results_binary56(r, &g->expr[arg], &left, &right, line, &out)) return 0;
            } else if (op == SB_INDEX) {
                if (!array_index_read(r, &right, &left, line, &out)) return 0;
            } else if (!results_mutation(r, arg, (int)code->words[frame->pc++], &left, &right, line, &out)) return 0;
            if (task->status == TASK_READY && !stack_replace(r, s, s->count - 2, &out, line))
                return 0;
            break;
        }
        case SB_VECTOR: {
            StackValue vector = {0};
            if (!stack_has(r, s, frame, 3)) return 0;
            vector.kind = V_VECTOR;
            for (n = 0; n < 3; n++) {
                const StackValue *v = &s->values[s->count - 1 - n];
                if (v->kind != V_NUMBER || !isfinite(v->u.number.number))
                    return rfail(r, line, "vector component must be a finite number");
                vector.u.vector[n] = v->u.number.number;
            }
            /* Three plain numeric operands have no external owners. */
            s->count -= 2;
            s->values[s->count - 1] = vector;
            break;
        }
        case SB_SET:
            if (!stack_has(r, s, frame, 1) ||
                !assignment(r, f, g->code[arg].name, stack_host_value(s, s->count - 1), line)) return 0;
            if (task->status == TASK_READY) stack_truncate(s, s->count - 1);
            break;
        case SB_STORE: {
            const Expr *dest = &g->expr[arg];
            int field = dest->kind == E_FIELD;
            Value value;
            if (!stack_has(r, s, frame, field + 1)) return 0;
            value = stack_host_value(s, s->count - 1);
            if (field) {
                Value owner = stack_host_value(s, s->count - 2);
                if (!state_field_write(r, &owner, dest->name, &value, line)) return 0;
            } else if (!assignment(r, f, dest->name, value, line)) return 0;
            if (task->status == TASK_READY) stack_truncate(s, s->count - field - 1);
            break;
        }
        case SB_PUT:
            if (!stack_put(r, task, f, frame, arg, code->words[frame->pc++])) return 0;
            break;
        case SB_PATH_KEY:
            if (!stack_path_key(r, s, frame)) return 0;
            break;
        case SB_STORE_PATH:
            if (!stack_store_path(r, task, f, frame, arg, code->words[frame->pc++])) return 0;
            break;
        case SB_JUMP:
            if(arg<frame->pc&&!flow_map_edge(r,budget,line))return 0;
            frame->pc = arg;
            break;
        case SB_SWITCH:
            if (!stack_has(r, s, frame, 1)) return 0;
            out = stack_host_value(s, s->count - 1);
            stack_truncate(s, s->count - 1);
            if (!stack_choose_case(r, &code->words[frame->pc], &out, line, &frame->pc)) return 0;
            break;
        case SB_AND: case SB_OR: case SB_JZ: {
            const StackValue *condition;
            if (!stack_has(r, s, frame, 1)) return 0;
            condition = &s->values[s->count - 1];
            if (condition->kind == V_NUMBER) truth_value = condition->u.number.number != 0;
            else {
                out = stack_host_value(s, s->count - 1);
                if (!results_condition(r, &out, line, &truth_value)) return 0;
            }
            if (op == SB_JZ) {
                stack_truncate(s, s->count - 1);
                if (!truth_value) frame->pc = arg;
            } else if ((op == SB_AND && !truth_value) || (op == SB_OR && truth_value)) {
                StackValue boolean = {0};
                boolean.kind = V_NUMBER;
                boolean.u.number.integer = 1;
                boolean.u.number.number = (float)truth_value;
                stack_value_copy(s->strings, &s->values[s->count - 1], &boolean);
                frame->pc = arg;
            }
            break;
        }
        case SB_CALL_EXPR:
            if (!stack_call(r, task, f, frame, &g->expr[arg], NULL)) return 0;
            break;
        case SB_CALL_STMT:
            if (!stack_call(r, task, f, frame, NULL, &g->code[arg])) return 0;
            break;
        case SB_WAIT:
            if (!stack_has(r, s, frame, 1)) return 0;
            out = stack_host_value(s, s->count - 1);
            stack_truncate(s, s->count - 1);
            if (!stack_wait_value(r, task, &out, line)) return 0;
            break;
        case SB_EVENT: {
            const Instr *i = &g->code[arg];
            int argc = i->argc > 0 ? i->argc : 1;
            int wait = i->kind == I_WAITER;
            int actuals = wait ? 1 : argc;
            if (argc > MAX_PARAMS) return rfail(r, line, "invalid event argument count");
            if (!stack_has(r, s, frame, actuals)) return 0;
            if (!stack_deliver_event(r, task, f, i, actuals, argc, wait, line)) return 0;
            break;
        }
        case SB_RETURN: {
            int base = frame->base, deliver = frame->wants_result;
            if (s->count != base + (arg != 0)) return rfail(r, line, "unbalanced return stack");
            /* A pop erases the callee's self. Check its ownership while all
             * callers and the returned operand are still present. */
            if (!refresh_state_context(r, task)) return 0;
            if (task->status == TASK_DEAD) break;
            if (arg) {
                int consumed = task->depth == 1 ? task->initial_thread_result != NULL : deliver;
                if (!stack_value_read(s->strings, &s->values[base], &out))
                    return rfail(r, line, "invalid returned operand");
                if (!script_return_value_valid(r, &out, consumed, line)) return 0;
            }
            /* The return value is already at the caller's next operand slot.
             * Keep it rooted there through the genuine postinit callback. */
            if (!r243_pop_normal_frame(r, task, line)) return 0;
            if (task->status == TASK_DEAD) break;
            if (!task->depth) {
                if (task->initial_thread_result && !task->context_retired) {
                    if (!arg) memset(task->initial_thread_result, 0, sizeof(*task->initial_thread_result));
                    else if (!stack_value_read(s->strings, &s->values[base], task->initial_thread_result))
                        return rfail(r, line, "invalid inline thread result");
                }
                stack_truncate(s, base);
                task->status = TASK_DEAD;
            } else if (!deliver) {
                stack_truncate(s, base);
            } else if (!arg) {
                StackValue undefined = {0};
                if (!stack_push_cell(r, s, &undefined, line)) return 0;
            }
            break;
        }
        default:
            return rfail(r, line, "unknown internal opcode %d", op);
        }
    }
    /* Every local and operand writer is finished, including the final
     * wait arguments. Event delivery and a foreign array store both
     * invalidate this proof before publishing their new values. */
    if(task->status==TASK_SLEEP||task->status==TASK_EVENT)array_task_suspend(r,task);
    return 1;
}
