/* Stack-frame state is created only for a task that actually runs bytecode.
 * The bytecode is immutable after linking. No stack pointer or pointer into
 * its operands is kept across a scheduler return or child-script call. */
static void stack_task_free(Task *task) {
    if (task->stack) {
        GSC_RUNTIME_FREE(task->stack->values);
        GSC_RUNTIME_FREE(task->stack);
        task->stack = NULL;
    }
}

static int stack_push(GscRuntime *r, StackTask *s, const Value *v, int line) {
    if (s->count == s->capacity) {
        int capacity;
        Value *values;
        if (s->capacity > INT_MAX / 2)
            return rfail(r, line, "operand stack too large");
        capacity = s->capacity ? s->capacity * 2 : 8;
        if ((size_t)capacity > SIZE_MAX / sizeof(*values))
            return rfail(r, line, "operand stack too large");
        values = GSC_RUNTIME_CALLOC((size_t)capacity, sizeof(*values));
        if (!values) return rfail(r, line, "operand stack allocation failed");
        if (s->count) memcpy(values, s->values, s->count * sizeof(*values));
        GSC_RUNTIME_FREE(s->values);
        s->values = values;
        s->capacity = capacity;
    }
    s->values[s->count++] = *v;
    return 1;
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
        task->status = TASK_EVENT;
        if (r->precache_string_enabled) precache_string_wait_boundary(r, task);
        return 1;
    }
    if (!notify_internal(r, task->event) && r->r237_frame_buckets_enabled) return 0;
    task->event[0] = 0;
    return 1;
}

/* Reverse emission leaves argument zero nearest the receiver and function
 * reference. The callback ABI expects arguments in source parameter order. */
static int stack_call(GscRuntime *r, Task *task, Frame *f, StackFrame *frame,
    const Expr *e, const Instr *i) {
    StackTask *s = task->stack;
    Value argv[MAX_PARAMS], self = f->self, result = {0};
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
    for (n = 0; n < actuals; n++) argv[n] = s->values[first + actuals - 1 - n];
    if (method) self = s->values[first + actuals];
    if (dynamic && !function_target(r, &s->values[s->count - 1], argc, line, &target)) return 0;
    if (method && !(binding == GSC_RECEIVER_TARGET_ENTITY_NATIVE && !script &&
        actor_spawn_native_descriptor(descriptor) && self.kind != V_ENTITY) &&
        !state_receiver(r, &self, line)) return 0;
    if (script && !thread) {
        if (!push_frame(r, task, target, argv, argc, &self, line)) return 0;
        s->count = first;
        s->frames[task->depth - 1] = (StackFrame){r->stack_program.entry[target], first, line, e != NULL};
        return 1;
    }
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
    s->count = first;
    return !e || stack_push(r, s, &result, line);
}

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
    const Value *parent;
    if (!stack_has(r, s, frame, 2)) return 0;
    parent = &s->values[s->count - 2];
    if (parent->kind != V_UNDEFINED && parent->kind != V_ARRAY)
        return rfail(r, frame->line, "indexed write requires array containers");
    if (!array_key(r, &s->values[s->count - 1], frame->line, &key)) return 0;
    if (parent->kind == V_ARRAY) {
        if (!array_value_valid(r, parent->array)) return rfail(r, frame->line, "invalid array handle");
        if (!r->sparse_numeric_arrays_enabled && key.kind == V_NUMBER &&
            key.number > r->arrays[parent->array - 1].numeric_count)
            return rfail(r, frame->line, "sparse numeric array writes are unsupported");
        if (!array_read_key(r, parent->array, &key, frame->line, &next)) return 0;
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
        path.owner = s->values[pos++];
        if (!state_field_read(r, &path.owner, e->name, frame->line, &current)) return 0;
    } else if (!stack_leaf_value(r, f, root, frame->line, &current)) return 0;
    path.base = s->values[pos++];
    if (!results_same_value(&path.base, &current))
        return rfail(r, frame->line, "captured array root changed before write");
    for (k = 0; k < count; k++) {
        if (!array_key(r, &s->values[pos++], frame->line, &path.keys[k])) return 0;
        if (k + 1 < count) {
            Value next = {0};
            if (current.kind == V_ARRAY &&
                !array_read_key(r, current.array, &path.keys[k], frame->line, &next)) return 0;
            if (!results_same_value(&s->values[pos], &next))
                return rfail(r, frame->line, "captured array ancestor changed before write");
            current = next;
        }
        pos++;
    }
    result = s->values[pos];
    /* The captured lvalue itself is a borrow for this commit. Count its RHS
     * as a live alias; do not treat the old base/ancestors as extra owners. */
    s->values[first] = result;
    s->count = first + 1;
    if (!array_lvalue_commit(r, t, f, &path, &result, (detail & 256) != 0, frame->line)) return 0;
    if (t->status != TASK_DEAD) s->count = first;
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
    value = s->values[first];
    if (!count) {
        if (!field || !state_field_write(r, &s->values[first + 1], e->name, &value, frame->line)) return 0;
    } else {
        memset(&path, 0, sizeof(path));
        path.root = root;
        path.count = count;
        if (field) {
            path.owner = s->values[s->count - 1];
            if (!state_field_read(r, &path.owner, e->name, frame->line, &path.base)) return 0;
        } else if (!stack_leaf_value(r, f, root, frame->line, &path.base)) return 0;
        if (task->status == TASK_DEAD) return 1;
        for (k = 0; k < count; k++)
            if (!array_key(r, &s->values[first + count - k], frame->line, &path.keys[k])) return 0;
        s->count = first + 1; /* RHS remains a live value for alias counting. */
        if (!array_lvalue_commit(r, task, f, &path, &value, (detail & 256) != 0, frame->line)) return 0;
    }
    if (task->status != TASK_DEAD) s->count = first;
    return 1;
}

static int stack_collect_if_needed(GscRuntime *r, Task *t) {
    if (t != r->array_dispatch_root ||
        ((r->array_count < GSC_ARRAY_CONTAINER_CAPACITY * 3 / 4 || r->array_count < r->array_next_scan) &&
         (r->array_entry_count < GSC_ARRAY_ENTRY_CAPACITY * 3 / 4 || r->array_entry_count < r->array_next_entry_scan)))
        return 1;
    if (!array_collect_at_boundary(r, t)) return 0;
    r->array_next_scan = r->array_count + GSC_ARRAY_CONTAINER_CAPACITY / 32;
    if (r->array_next_scan >= GSC_ARRAY_CONTAINER_CAPACITY)
        r->array_next_scan = GSC_ARRAY_CONTAINER_CAPACITY - 1;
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
    if (!s) {
        if (task->depth != 1) return rfail(r, 0, "missing suspended stack frames");
        s = GSC_RUNTIME_CALLOC(1, sizeof(*s));
        if (!s) return rfail(r, 0, "bytecode task allocation failed");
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
        case SB_ATOM:
            memset(&out, 0, sizeof(out));
            if (!stack_leaf_value(r, f, arg, line, &out)) return 0;
            if (task->status == TASK_READY && !stack_push(r, s, &out, line)) return 0;
            break;
        case SB_DUP:
            if (!stack_has(r, s, frame, 1)) return 0;
            out = s->values[s->count - 1];
            if (!stack_push(r, s, &out, line)) return 0;
            break;
        case SB_ONE:
            memset(&out, 0, sizeof(out));
            out.kind = V_NUMBER;
            out.integer = 1;
            out.number = 1;
            if (!stack_push(r, s, &out, line)) return 0;
            break;
        case SB_UNARY: case SB_FIELD: {
            const Expr *e = &g->expr[arg];
            const Value *v;
            if (!stack_has(r, s, frame, 1)) return 0;
            v = s->values + s->count - 1;
            memset(&out, 0, sizeof(out));
            if (op == SB_FIELD) {
                if (!(v->kind == V_ARRAY || string_size_field(v, e->name) ?
                      array_field_read(r, v, e->name, line, &out) :
                      state_field_read(r, v, e->name, line, &out))) return 0;
            } else if (!stack_unary(r, e, v, line, &out)) return 0;
            if (task->status == TASK_READY) s->values[s->count - 1] = out;
            break;
        }
        case SB_BINARY: case SB_INDEX: case SB_MUTATE: {
            const Value *left, *right;
            if (!stack_has(r, s, frame, 2)) return 0;
            left = &s->values[s->count - 2];
            right = left + 1;
            memset(&out, 0, sizeof(out));
            if (op == SB_BINARY) {
                if (!results_binary56(r, &g->expr[arg], left, right, line, &out)) return 0;
            } else if (op == SB_INDEX) {
                if (!array_index_read(r, right, left, line, &out)) return 0;
            } else if (!results_mutation(r, arg, (int)code->words[frame->pc++], left, right, line, &out)) return 0;
            if (task->status == TASK_READY) {
                s->count--;
                s->values[s->count - 1] = out;
            }
            break;
        }
        case SB_VECTOR:
            if (!stack_has(r, s, frame, 3)) return 0;
            memset(&out, 0, sizeof(out));
            out.kind = V_VECTOR;
            for (n = 0; n < 3; n++) {
                const Value *v = &s->values[s->count - 1 - n];
                if (v->kind != V_NUMBER || !isfinite(v->number)) return rfail(r, line, "vector component must be a finite number");
                out.vector[n] = v->number;
            }
            s->count -= 2;
            s->values[s->count - 1] = out;
            break;
        case SB_SET:
            if (!stack_has(r, s, frame, 1) ||
                !assignment(r, f, g->code[arg].name, s->values[s->count - 1], line)) return 0;
            if (task->status == TASK_READY) s->count--;
            break;
        case SB_STORE: {
            const Expr *dest = &g->expr[arg];
            int field = dest->kind == E_FIELD;
            if (!stack_has(r, s, frame, field + 1)) return 0;
            if (field) {
                Value *owner = &s->values[s->count - 2];
                if (!state_field_write(r, owner, dest->name, owner + 1, line)) return 0;
            } else if (!assignment(r, f, dest->name, s->values[s->count - 1], line)) return 0;
            if (task->status == TASK_READY) s->count -= field + 1;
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
            frame->pc = arg;
            break;
        case SB_SWITCH:
            if (!stack_has(r, s, frame, 1) ||
                !stack_choose_case(r, &code->words[frame->pc], &s->values[--s->count], line, &frame->pc)) return 0;
            break;
        case SB_AND: case SB_OR: case SB_JZ:
            if (!stack_has(r, s, frame, 1) ||
                !results_condition(r, &s->values[s->count - 1], line, &truth_value)) return 0;
            if (op == SB_JZ) {
                s->count--;
                if (!truth_value) frame->pc = arg;
            } else if ((op == SB_AND && !truth_value) || (op == SB_OR && truth_value)) {
                memset(&out, 0, sizeof(out));
                out.kind = V_NUMBER;
                out.integer = 1;
                out.number = (float)truth_value;
                s->values[s->count - 1] = out;
                frame->pc = arg;
            }
            break;
        case SB_CALL_EXPR:
            if (!stack_call(r, task, f, frame, &g->expr[arg], NULL)) return 0;
            break;
        case SB_CALL_STMT:
            if (!stack_call(r, task, f, frame, NULL, &g->code[arg])) return 0;
            break;
        case SB_WAIT:
            if (!stack_has(r, s, frame, 1)) return 0;
            out = s->values[--s->count];
            if (!stack_wait_value(r, task, &out, line)) return 0;
            break;
        case SB_EVENT: {
            const Instr *i = &g->code[arg];
            Value args[MAX_PARAMS];
            int argc = i->argc > 0 ? i->argc : 1;
            int wait = i->kind == I_WAITER;
            int actuals = wait ? 1 : argc;
            if (!stack_has(r, s, frame, actuals)) return 0;
            for (n = 0; n < actuals; n++) args[n] = s->values[s->count - n - 1];
            s->count -= actuals;
            if (!stack_event_values(r, task, f, wait ? ENTITY_EVENT_WAITTILL : ENTITY_EVENT_NOTIFY,
                                   NULL, args, i->args, argc, line)) return 0;
            break;
        }
        case SB_RETURN: {
            int deliver = frame->wants_result;
            memset(&out, 0, sizeof(out));
            if (arg) {
                if (!stack_has(r, s, frame, 1)) return 0;
                out = s->values[s->count - 1];
            }
            if (s->count != frame->base + (arg != 0)) return rfail(r, line, "unbalanced return stack");
            if (!r243_pop_normal_frame(r, task, line)) return 0;
            if (task->status == TASK_DEAD) break;
            s->count = frame->base;
            if (!task->depth) {
                if (task->initial_thread_result && !task->context_retired) *task->initial_thread_result = out;
                task->status = TASK_DEAD;
            } else if (deliver && !stack_push(r, s, &out, line)) return 0;
            break;
        }
        default:
            return rfail(r, line, "unknown internal opcode %d", op);
        }
    }
    return 1;
}
