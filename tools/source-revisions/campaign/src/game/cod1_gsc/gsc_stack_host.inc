/* Operands arrive in formal argument order. Resolution was performed at link time;
 * native handlers retain the runtime checks and lifetime rules of GAME. */
static int stack_leaf_value(GscRuntime *r, Frame *f, int index, int line, Value *out) {
    const Expr *e = &r->program->expr[index];
    int k;
    memset(out, 0, sizeof(*out));
    if(e->kind==E_NUMBER) {
        if(r->scalar_switch_enabled&&e->integer){scalar_integer(out,e->integer_value);return 1;}
        out->kind=V_NUMBER;out->integer=e->integer;out->number=e->number;return 1;
    }
    if(e->kind==E_STRING || e->kind==E_LOCALIZED_STRING) {
        if(e->kind==E_LOCALIZED_STRING && !r->objectives_enabled)
            return rfail(r,line,"unsupported localized string runtime semantics");
        out->kind=e->kind==E_STRING ? V_STRING : V_LOCALIZED_STRING;
        str_copy(out->str,sizeof(out->str),e->name);
        return 1;
    }
    if(e->kind==E_VAR) {
        if(r->flow_enabled&&literal_name(e->name)) {
            if(!strcmp(e->name,"undefined")){out->kind=V_UNDEFINED;return 1;}
            out->kind=V_NUMBER;out->integer=1;
            out->number=(float)!strcmp(e->name,"true");return 1;
        }
        if(r->state_enabled&&!strcmp(e->name,"self")){*out=f->self;return 1;}
        if(r->state_enabled&&!strcmp(e->name,"level")){out->kind=V_LEVEL;return 1;}
        if(r->anim_data_enabled&&!strcmp(e->name,"anim"))return anim_data_read(r,line,out);
        if(game_array_selected(r,e->name))return game_array_read(r,line,out);
        k=frame_local_find55(f,e->name,1);
        if(k>=0){
            return frame_local_read(r,f,k,out);
        }
        /* Missing local lookup creates an undefined (type 0) value in the
         * candidate VM. This is observable through isdefined. */
        out->kind=V_UNDEFINED;return 1;
    }
    switch (e->kind) {
    case E_EMPTY_ARRAY: return r->arrays_enabled ? array_new(r,line,out) : rfail(r,line,"array mode unavailable");
    case E_FUNC_REF: return function_reference(r,e,line,out);
    case E_ANIM_REF: return r->program->animation_namespace_selected ?
        animation_namespace_reference_value(r,e,index,line,out) : animation_reference_value(r,e,index,line,out);
    case E_ANIMTREE_VALUE:
        if (r->program->animation_namespace_selected) return animation_namespace_reference_value(r,e,index,line,out);
        break;
    }
    return rfail(r,line,"unsupported stack VM leaf %d",e->kind);
}

static int stack_global_value(GscRuntime *r, const Expr *e, const Value *args, int argc,
                              int line, Value *out) {
    memset(out,0,sizeof(*out));
    if (e->kind == E_ISDEFINED) return invoke_builtin_expression(r,e->target,args,argc,line,out);
    switch (e->call_binding) {
    case GSC_EXPR_TARGET_BULLET_TRACE_NATIVE:
        return bullet_trace_call(r,args,argc,line,out);
    case GSC_EXPR_TARGET_VEHICLE_SPAWN_NATIVE:
        return vehicle_spawn_call(r,args,argc,line,out);
    case GSC_EXPR_TARGET_TURRET_PRECACHE_NATIVE:
        return resource_precache_call(r,args,argc,line,out,0);
    case GSC_EXPR_TARGET_VEHICLE_PRECACHE_NATIVE:
        return resource_precache_call(r,args,argc,line,out,1);
    case GSC_EXPR_TARGET_TURRET_SPAWN_NATIVE:
        return turret_spawn_call(r,args,argc,line,out);
    case GSC_EXPR_TARGET_AI_ARRAY_NATIVE:
        return ai_array_call(r,args,argc,line,out);
    case GSC_EXPR_TARGET_MODEL_PART_NATIVE:
        return model_part_call(r,args,argc,line,out);
    case GSC_EXPR_TARGET_WEAPON_CLASSNAME_NATIVE:
        return weapon_classname_call(r,args,argc,line,out);
    case GSC_EXPR_TARGET_WEAPON_MODEL_NATIVE:
        return weapon_model_call(r,args,argc,line,out);
    case GSC_EXPR_TARGET_STRUCT_NATIVE:
        return struct_call(r,args,argc,line,out);
    case GSC_EXPR_TARGET_NODE_QUERY_NATIVE:
        return node_query_call(r,e->target,args,argc,line,out);
    case GSC_EXPR_TARGET_VECTOR_MATH_NATIVE:
        return vector_math_call(r,e->target,args,argc,line,out);
    case GSC_EXPR_TARGET_ENTITY_QUERY_NATIVE:
        return entity_query_call(r,e->target,args,argc,line,out);
    case GSC_EXPR_TARGET_KEYBINDING_NATIVE:
        return keybinding_call(r,e->target,args,argc,line,out);
    case GSC_EXPR_TARGET_RANDOMINT_NATIVE:
        return randomint_call(r,e->target,args,argc,line,out);
    case GSC_EXPR_TARGET_SPAWNER_ARRAY_NATIVE:
        return spawner_array_call(r,e->target,args,argc,line,out);
    case GSC_EXPR_TARGET_TAG_FX_NATIVE:
        return tag_fx_call(r,e->target,args,argc,line,out);
    case GSC_EXPR_TARGET_SAVE_GAME_NATIVE:
        return save_game_call(r,e->target,args,argc,line,out);
    case GSC_EXPR_TARGET_PRECACHE_ITEM_NATIVE:
        return precache_item_call(r,e->target,args,argc,line,out);
    case GSC_EXPR_TARGET_AMBIENT_NATIVE:
        return ambient_call(r,e->target,args,argc,line,out);
    case GSC_EXPR_TARGET_DEBUG_LINE_NATIVE:
        return debug_line_call(r,e->target,args,argc,line,out);
    case GSC_EXPR_TARGET_DEBUG_TEXT_NATIVE:
        return debug_text_call(r,e->target,args,argc,line,out);
    case GSC_EXPR_TARGET_SHELLSHOCK_NATIVE:
        return shellshock_call(r,e->target,args,argc,line,out);
    case GSC_EXPR_TARGET_CVAR_NATIVE:
        return cvar_call(r,e->target,args,argc,line,out);
    case GSC_EXPR_TARGET_FX_NATIVE:
        return fx_call(r,e->target,args,argc,line,out);
    case GSC_EXPR_TARGET_QUAKE_NATIVE:
        return quake_statement(r,e->target,args,argc,line);
    case GSC_EXPR_TARGET_BLAST_NATIVE:
        return blast_statement(r,e->target,args,argc,line);
    case GSC_EXPR_TARGET_MISSION_NATIVE:
        return mission_statement(r,e->target,args,argc,line);
    case GSC_EXPR_TARGET_CONSOLE_NATIVE:
        return console_statement(r,e->target,args,argc,line);
    case GSC_EXPR_TARGET_OBJECTIVE_NATIVE:
        return objective_statement(r,e->target,args,argc,line);
    case GSC_EXPR_TARGET_RESOURCE_NATIVE:
        return resource_statement(r,e->target,args,argc,line);
    case GSC_EXPR_TARGET_BUILTIN:
        return invoke_builtin_expression(r,e->target,args,argc,line,out);
    case GSC_EXPR_TARGET_R232_RANDOM_RANGE:
        return random_range_call(r,args,argc,line,out);
    case GSC_EXPR_TARGET_HUDELEM_NATIVE:
        return hud_create(r,argc,line,out);
    case GSC_EXPR_TARGET_HUD_NATIVE:
        return hud_statement(r,e->target,NULL,args,argc,line);
    case GSC_EXPR_TARGET_ANIMATION_LENGTH_NATIVE:
        return animation_length_call(r,args,argc,e->float_arithmetic,line,out);
    case GSC_EXPR_TARGET_START_ORIGIN_NATIVE:
        return start_origin_selected_call(r,args,argc,line,e->target,out);
    case GSC_EXPR_TARGET_RANDOMFLOAT_NATIVE:
        return randomfloat_call_selected(r,e->target,args,argc,e->float_arithmetic,line,out);
    case GSC_EXPR_TARGET_NATIVE_QUERY:
        return native_query_call(r,e->target,args,argc,line,out);
    case R243_EXPR_TARGET_MOVE_DELTA:
        return move_delta_call(r,args,argc,line,out);
    case GSC_EXPR_TARGET_ENTITY_NATIVE:
        switch (e->target) {
        case ENTITY_GLOBAL_SPAWN: return bridge_spawn(r,args,argc,argc==3 ? e->args[2] : -1,line,out);
        case ENTITY_GLOBAL_GETENTARRAY: return array_getentarray(r,args,argc,line,out);
        case ENTITY_GLOBAL_ISAI: return actor_presence_expression(r,args,argc,line,out);
        case ENTITY_GLOBAL_ISALIVE: case ENTITY_GLOBAL_ISSENTIENT:
            return predicate_expression(r,e->target,args,argc,line,out);
        default: return bridge_getent(r,args,argc,line,out);
        }
    default: return rfail(r,line,"unknown bound GSC function %s (%d)",e->name,e->call_binding);
    }
}

static int stack_method_values(GscRuntime *r, const Value *self, int id, const Value *args,
                               int argc, int line, int wants_value, Value *out) {
    Value ignored;
    if (!out) out = &ignored;
    memset(out,0,sizeof(*out));
    if (R243ActorFloatMask(id)) return r243_actor_float_call(r,self,id,argc,line,out);
    if (id == R243_STANCE_METHOD) return r243_stance_call(r,self,args,argc,line,out);
    if (id == R243_ANIMTIME_METHOD) return r243_animtime_call(r,self,args,argc,line,out);
    if (actor_method_kind(id)) {
        if (wants_value && !entity_method_has_result(id))
            return rfail(r,line,"Actor grenade method has no result");
        return actor_method_vm_invoke(r,self,id,args,argc,line,out);
    }
    if (actor_look_kind(id)) return actor_look_invoke(r,self,id,args,argc,line,out);
    if (turret_method_kind(id)) return turret_invoke(r,self,id,args,argc,line,out);
    if (attachment_query_kind(id)) return attachment_query_invoke(r,self,id,args,argc,line,out);
    if (spatial_method_kind(id)) return spatial_native_invoke(r,self,id,args,argc,line,out);
    if (entity_coordinate(id)) return entity_coordinate_invoke(r,self,id,args,argc,line,out);
    if (entity_operation(id)) return entity_operation_invoke(r,self,id,args,argc,line,out);
    if (vehicle_method_read(id)) return vehicle_read_invoke(r,self,id,args,argc,line,out);
    if (player_method_kind(id)) return player_native_invoke(r,self,id,args,argc,line,out);
    if (id == ENTITY_METHOD_ISCRITICAL) return actor_critical_invoke(r,self,id,args,argc,line,out);
    if (id == ENTITY_METHOD_GETNUMBER) return native_entity_number(r,self,argc,line,out);
    if (actor_spawn_native_descriptor(id)) return actor_spawn_expression(r,id,self,args,argc,line,out);
    if (wants_value) return rfail(r,line,"unknown value-returning GSC method %d",id);

    if (actor_animation_kind(id)) return actor_animation_invoke(r,self,id,args,argc,line);
    if (entity_normal_method(id)) return entity_tree_invoke(r,self,id,args,argc,line);
    if (turret_animation_kind(id)) return turret_animation_invoke(r,self,id,args,argc,line);
    if (entity_link_method(id)) return entity_link_invoke(r,self,id,args,argc,line);
    if (vehicle_method_kind(id)) return vehicle_method_invoke(r,self,id,args,argc,line);
    if (entity_callback_method(id))
        return entity_method_invoke(r,self,id,args,argc,line);
    switch (id) {
    case ENTITY_METHOD_SCRIPTED_START: return r243_scripted_start_invoke(r,self,args,argc,line);
    case ENTITY_METHOD_SCRIPT_STATE: return r243_script_state_invoke(r,self,args,argc,line);
    case ENTITY_METHOD_SCRIPTED_PREFIX: return r243_scripted_prefix_invoke(r,self,args,argc,line);
    case COD1_ALLOWED_STANCES_METHOD: return cod1_stance_invoke(r,self,args,argc,line,NULL,1);
    case ENTITY_METHOD_ACTOR_DROP: return actor_drop_invoke(r,self,args,argc,line);
    case ENTITY_METHOD_DO_DAMAGE: return entity_damage_invoke(r,self,args,argc,line);
    case ENTITY_METHOD_MAP_HINT: return entity_hint_invoke(r,self,args,argc,line);
    case 504: return entity_method_invoke(r,self,id,args,argc,line);
    case 503: case COD1_SET_GOAL_POS_METHOD: case COD1_SET_GOAL_ENTITY_METHOD:
        return actor_goal_invoke(r,id,self,args,argc,line);
    case 502: case COD1_ROTATE_VELOCITY: case COD1_MOVE_GRAVITY: case COD1_LAUNCH:
    case COD1_ROTATE_ROLL: case COD1_ROTATE_TO: case COD1_MOVE_TO:
    case COD1_ROTATE_PITCH: case COD1_MOVE_X: case COD1_MOVE_Y: case COD1_MOVE_Z:
        return yaw_motion_invoke(r,id,self,args,argc,line);
    case GSC_USE_BY_METHOD: return entity_use_by_invoke(r,self,args,argc,line);
    case GSC_MAKE_FAKE_AI_METHOD: case GSC_LOCK_LIGHT_VIS_METHOD: case GSC_UNLOCK_LIGHT_VIS_METHOD:
    case 501: case GSC_CONNECTPATHS_METHOD: case GSC_DISCONNECTPATHS_METHOD:
    case GSC_SOLID_METHOD: case GSC_GRENADE_TOUCH_METHOD: case GSC_GRENADE_BOUNCE_METHOD:
        return entity_collision_invoke(r,id,self,argc,line);
    case ENTITY_METHOD_SETMODEL: return bridge_setmodel(r,self,args,argc,line);
    case ENTITY_METHOD_HIDE: case ENTITY_METHOD_SHOW: return bridge_setvisible(r,self,id,argc,line);
    case ENTITY_METHOD_SETORIGIN: return bridge_setorigin(r,self,args,argc,line);
    default: return rfail(r,line,"unknown bound GSC method %d",id);
    }
}
