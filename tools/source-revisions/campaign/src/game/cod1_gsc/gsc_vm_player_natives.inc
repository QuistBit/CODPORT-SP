/* Included after entity_method_finish. No engine pointers or usercmd values
 * cross this boundary. Every request/result is staged and checked. */
int gsc_program_select_player_natives(GscProgram *g) {
    if(!g||g->invalid||g->linked||g->player_natives_selected||!g->names_syntax)return 0;
    g->player_natives_selected=1;return 1;
}
int gsc_program_select_player_normal_health(GscProgram *g) {
    if(!g||g->invalid||g->linked||!g->player_natives_selected||g->player_normal_health_selected)return 0;
    g->player_normal_health_selected=1;return 1;
}
int gsc_program_select_player_viewmodel(GscProgram *g) {
    if(!g||g->invalid||g->linked||!g->player_natives_selected||g->player_viewmodel_selected)return 0;
    g->player_viewmodel_selected=1;return 1;
}
int gsc_program_select_player_max_ammo(GscProgram *g) {
    if(!g||g->invalid||g->linked||!g->player_natives_selected||g->player_max_ammo_selected)return 0;
    g->player_max_ammo_selected=1;return 1;
}
int gsc_program_select_player_stance_permissions(GscProgram *g) {
    if(!g||g->invalid||g->linked||!g->player_natives_selected||g->player_stance_permissions_selected)return 0;
    g->player_stance_permissions_selected=1;return 1;
}
int gsc_runtime_select_player_natives(GscRuntime *r,const GscPlayerNativeHost *host) {
    if(!r||!host||!host->invoke||r->started||r->advancing||r->error[0]||
       !r->program->player_natives_selected||r->player_natives_enabled||
       !r->entities_enabled||!r->state_enabled||!r->results_enabled||
       runtime_private_overlap(r,host,sizeof(*host)))return 0;
    r->player_natives=*host;r->player_natives_enabled=1;return 1;
}
static int player_native_current(void *context) {
    GscRuntime *r=context;
    return r&&!r->error[0]&&entity_task_current(r);
}
/* GetEye uses the shared spatial host. Bind its synchronous read to
 * the executing VM task, even if a callback replaces it with a live one. */
uint64_t GscVMMapEyeTask(const GscRuntime*r,const void*session,int logical,
 int(*current)(void*),void*ctx){
 const Task*t;
 if(!r||current!=player_native_current||ctx!=r||!r->entity_method_busy||r->error[0]||
    !r->spatial_natives_enabled||r->spatial_natives.user!=session||!r->map_actor_look_enabled||
    r->now_ms!=logical||!(t=r->executing_task)||t->context_retired||t->status==TASK_DEAD||
    t->depth<=0||t->depth>MAX_FRAMES)return 0;
 return t->serial;
}
/* The physical entity may survive conversion to a body. The caller
 * must still hold the original actor, both at entry and as current self. */
int GscVMMapEyeSelf(const GscRuntime*r,const void*session,const GscSpatialNativeRequest*q,
 uint64_t task,uint64_t serial,int(*current)(void*),void*ctx){
 const Task*t;
 if(!q||!task||!serial||q->kind!=GSC_SPATIAL_GET_EYE||
    GscVMMapEyeTask(r,session,q->now_ms,current,ctx)!=task)return 0;
 t=r->executing_task;
 return t->certificate.current&&t->certificate.serial==serial&&!t->returned_body.serial&&
    state_ref_equal(&t->certificate.owner,&q->receiver)&&t->initial_self.kind==V_ENTITY&&
    state_ref_equal(&t->initial_self.entity,&q->receiver)&&t->frames[t->depth-1].self.kind==V_ENTITY&&
    state_ref_equal(&t->frames[t->depth-1].self.entity,&q->receiver);
}
int gsc_program_select_map_player_methods(GscProgram*g){
 if(!g||!g->player_normal_health_selected||!g->player_natives_selected||
    g->invalid||g->linked||g->map_player_methods_selected)return 0;
 g->map_player_methods_selected=1;return 1;
}
/* Check the actual borrowed VM request without entering another callback. */
uint64_t GscVMMapPlayerOwner(const GscRuntime*r,const void*session,const GscPlayerNativeRequest*q,
 int(*cur)(void*),void*ctx){
 const Task*t;
 if(!r||!q||cur!=player_native_current||ctx!=r||!r->program||
    !r->program->map_player_methods_selected||!r->entity_method_busy||r->error[0]||
    !r->player_natives_enabled||r->player_natives.user!=session||r->player_borrowed!=q||
    r->now_ms!=q->now_ms||!(t=r->executing_task)||t->depth<=0||t->depth>MAX_FRAMES)return 0;
 /* The first root without a resource prelude has serial zero.
  * Reserve zero for failure in the Session key only. */
 if(t->context_retired||t->status==TASK_DEAD||t->serial==UINT64_MAX)return 0;
 return t->serial+1;
}
/* Called by the map Session while the exact pending request still
 * belongs to its issuing task. Share the VM's item operation sequence. */
uint64_t GscVMMapPlayerItem(GscRuntime*r,const void*s,const GscPlayerNativeRequest*q,
                             int(*cur)(void*),void*ctx){
    if(!GscVMMapPlayerOwner(r,s,q,cur,ctx)||q->kind!=GSC_PLAYER_SET_SLOT_WEAPON||
       !r->precache_item_enabled||!r->next_precache_item_operation||
       r->next_precache_item_operation==UINT64_MAX)return 0;
    return r->next_precache_item_operation++;
}
static int player_native_invoke(GscRuntime *r,const Value *receiver,int descriptor,
                                 const Value *args,int argc,int line,Value *out) {
    GscPlayerNativeRequest request,original_request;
    GscPlayerNativeResult result;
    Value staged;
    GscEntityRef owner;
    char error[384];
    int kind=player_method_kind(descriptor),finished,ok,expected;
    if(!r->player_natives_enabled||!kind||!receiver||receiver->kind!=V_ENTITY||
       !player_method_arguments(r->program,descriptor,argc)||(argc&&!args))
        return rfail(r,line,"player native capability, receiver or arity unavailable");
    if(r->entity_method_busy||r->entity_field_busy||r->entity_inheritance_busy||
       r->entity_prepare_busy||r->entity_certificate_busy)
        return rfail(r,line,"player native callback reentered");
    memset(&request,0,sizeof(request));memset(&result,0,sizeof(result));
    memset(&staged,0,sizeof(staged));owner=receiver->entity;
    request.player=owner;request.kind=kind;request.now_ms=r->now_ms;
    if(kind>=GSC_PLAYER_ALLOW_STAND&&kind<=GSC_PLAYER_ALLOW_LEAN_RIGHT){
        if(!r->program->player_stance_permissions_selected||
           !scalar_get_integer(r,&args[0],line,&request.value))return 0;
    }
    if(kind==GSC_PLAYER_SET_AUTO_PICKUP){
        if(!r->program->map_player_methods_selected||!scalar_get_integer(r,&args[0],line,&request.value))return 0;
    }
    if(kind==GSC_PLAYER_SET_SLOT_WEAPON){
        /* GAME 16460 reads the slot first, then the weapon. Only the
         * slot is canonicalized here. Keep the requested definition. */
        static const char *const slots[]={"","primary","primaryb","pistol","grenade","smokegrenade"};
        char name[sizeof(args[0].str)];
        if(args[0].kind!=V_STRING||!memchr(args[0].str,0,sizeof(name)))
            return rfail(r,line,"setWeaponSlotWeapon needs a slot name");
        memcpy(name,args[0].str,sizeof(name));local_identifier_case(name);
        for(int i=GSC_SLOT_PRIMARY;i<=GSC_SLOT_SMOKE;i++)
            if(!strcmp(slots[i],name)){request.weapon_slot=i;break;}
        if(!request.weapon_slot)return rfail(r,line,"unknown weapon slot '%s'",name);
        if(args[1].kind!=V_STRING||!memchr(args[1].str,0,sizeof(args[1].str))||!args[1].str[0])
            return rfail(r,line,"setWeaponSlotWeapon needs a weapon or none");
        memcpy(request.weapon,args[1].str,sizeof(request.weapon));
    }
    if(kind==GSC_PLAYER_SET_REVERB){
        /* GAME 16150 consumes optional seconds before wet level. */
        request.number=0.5f;
        if(argc==3&&!scalar_float(r,args+2,line,&request.reverb_seconds))return 0;
        if(argc>=2&&!scalar_float(r,args+1,line,&request.number))return 0;
        if(args[0].kind!=V_STRING||!memchr(args[0].str,0,sizeof(args[0].str)))
            return rfail(r,line,"setReverb requires a room name");
        memcpy(request.reverb_room,args[0].str,sizeof(request.reverb_room));
    }
    if(kind==GSC_PLAYER_VIEW_KICK){
        unsigned i;
        if(!r->program->map_player_methods_selected||!scalar_get_integer(r,&args[0],line,&request.value))return 0;
        if(args[1].kind!=V_VECTOR)return rfail(r,line,"viewKick requires a source position");
        memcpy(request.source_bits,args[1].vector,sizeof(request.source_bits));
        for(i=0;i<3;i++)if((request.source_bits[i]&0x7f800000u)==0x7f800000u)
            return rfail(r,line,"viewKick requires a finite source position");
    }
    if(kind==GSC_PLAYER_SET_ANGLES||kind==GSC_PLAYER_SET_VELOCITY){
        uint32_t *bits=kind==GSC_PLAYER_SET_ANGLES?request.angles_bits:request.velocity_bits;
        const char *name=kind==GSC_PLAYER_SET_ANGLES?"setPlayerAngles":"setVelocity";
        unsigned i;
        if(args[0].kind!=V_VECTOR)return rfail(r,line,"%s requires a vector",name);
        memcpy(bits,args[0].vector,sizeof(request.angles_bits));
        for(i=0;i<3;i++)if((bits[i]&0x7f800000u)==0x7f800000u)
            return rfail(r,line,"%s requires finite coordinates",name);
    }
    if(kind==GSC_PLAYER_GET_SLOT_WEAPON||kind==GSC_PLAYER_HAS_WEAPON||kind==GSC_PLAYER_GIVE_WEAPON||
       kind==GSC_PLAYER_TAKE_WEAPON||kind==GSC_PLAYER_SWITCH_TO_WEAPON||
       kind==GSC_PLAYER_SET_AMMO_CLIP||kind==GSC_PLAYER_SET_AMMO_STOCK||
       kind==GSC_PLAYER_GET_FRACTION_MAX_AMMO||kind==GSC_PLAYER_GIVE_MAX_AMMO){
        if(args[0].kind!=V_STRING||!memchr(args[0].str,0,sizeof(args[0].str))||
           (!args[0].str[0]&&!(r->program->map_player_methods_selected&&kind==GSC_PLAYER_GIVE_MAX_AMMO)))
            return rfail(r,line,"player inventory name missing or invalid");
        memcpy(request.weapon,args[0].str,sizeof(request.weapon));
    }
    if(kind==GSC_PLAYER_SET_AMMO_CLIP||kind==GSC_PLAYER_SET_AMMO_STOCK||
       kind==GSC_PLAYER_FREEZE_CONTROLS){
        int index=kind==GSC_PLAYER_FREEZE_CONTROLS?0:1;
        if(!scalar_get_integer(r,&args[index],line,&request.value))return 0;
        if(request.value<0||(kind==GSC_PLAYER_FREEZE_CONTROLS&&request.value>1))
            return rfail(r,line,"player native integer is outside its supported range");
    }
    if(kind==GSC_PLAYER_SHELLSHOCK){
        if(args[0].kind!=V_STRING||!memchr(args[0].str,0,sizeof(args[0].str)))
            return rfail(r,line,"shellshock requires a registered effect name");
        memcpy(request.weapon,args[0].str,sizeof(request.weapon));
        if(!scalar_float(r,args+1,line,&request.number))return 0;
    }
    if(kind==GSC_PLAYER_SET_VIEWMODEL) {
        if(!r->program->player_viewmodel_selected||args[0].kind!=V_STRING||
           !memchr(args[0].str,0,sizeof(args[0].str)))return rfail(r,line,"setViewmodel requires selected capability and plain model string");
        memcpy(request.weapon,args[0].str,sizeof(request.weapon));
    }
    if(kind==GSC_PLAYER_SET_NORMAL_HEALTH||kind==GSC_PLAYER_GET_NORMAL_HEALTH) {
        if(!r->program->player_normal_health_selected)return rfail(r,line,"normal health capability unavailable");
        if(kind==GSC_PLAYER_SET_NORMAL_HEALTH) {
            if(!scalar_float(r,args,line,&request.number))return 0;
            if(request.number<=0.0f)return rfail(r,line,"setnormalhealth requires a finite positive number");
        }
    }
    r->entity_method_busy=1;finished=entity_method_finish(r,&owner,line);
    if(finished<0){r->entity_method_busy=0;return finished==-2;}
    memcpy(&original_request,&request,sizeof(request));
    error[0]=0;
    if(r->program->map_player_methods_selected)r->player_borrowed=&request;
    ok=r->player_natives.invoke(r->player_natives.user,&request,&result,
        error,sizeof(error),player_native_current,r);
    r->player_borrowed=NULL;
    error[sizeof(error)-1]=0;
    if(r->error[0]){r->entity_method_busy=0;return 0;}
    if(!entity_task_current(r)){r->entity_method_busy=0;return !r->error[0];}
    if(ok!=1){r->entity_method_busy=0;return rfail(r,line,"player native refused: %s",error[0]?error:"host callback failed");}
    finished=entity_method_finish(r,&owner,line);r->entity_method_busy=0;
    if(finished<0)return finished==-2;
    if(memcmp(&request,&original_request,sizeof(request)))return rfail(r,line,"player native mutated its borrowed request");
    expected=player_method_result(descriptor);
    if(result.kind!=expected)return rfail(r,line,"player native returned the wrong result kind");
    if(expected==GSC_PLAYER_RESULT_INT){
        if(result.value!=0&&result.value!=1)return rfail(r,line,"player predicate returned a non-boolean result");
        scalar_integer(&staged,result.value);
    }else if(expected==GSC_PLAYER_RESULT_FLOAT){
        if(!isfinite(result.number)||(kind!=GSC_PLAYER_GET_NORMAL_HEALTH&&(result.number<0.0f||result.number>1.0f)))
            return rfail(r,line,"player ammo fraction returned an invalid finite ratio");
        staged.kind=V_NUMBER;staged.number=result.number;staged.integer=0;
    }else if(expected==GSC_PLAYER_RESULT_STRING){
        if(!memchr(result.text,0,sizeof(result.text))||!result.text[0])
            return rfail(r,line,"player native returned an invalid weapon string");
        if(kind==GSC_PLAYER_GET_STANCE&&strcmp(result.text,"stand")&&strcmp(result.text,"crouch")&&strcmp(result.text,"prone"))
            return rfail(r,line,"player stance host returned an unsupported stance");
        staged.kind=V_STRING;memcpy(staged.str,result.text,sizeof(staged.str));
    }
    if(out)*out=staged;
    return 1;
}
