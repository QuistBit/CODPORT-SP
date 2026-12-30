/* Map hints use the same bounded VM string composition as HUD text.
 * The older single-key profile still owns descriptor 504. */
static int hud_text_compose(GscRuntime *,const Value *,int,int,char [1024]);
int gsc_program_select_hints(GscProgram *g){
    if(!g||g->invalid||g->linked||g->hints_selected||!g->names_syntax)return 0;
    g->hints_selected=1;
    return 1;
}
int gsc_runtime_select_hints(GscRuntime *r,const GscHintHost *host){
    if(!r||!host||!host->invoke||r->started||r->advancing||r->error[0]||
       r->hints.invoke||!r->program->hints_selected||!r->entities_enabled||
       !r->state_enabled||runtime_private_overlap(r,host,sizeof(*host)))return 0;
    r->hints=*host;
    return 1;
}
static int entity_hint_invoke(GscRuntime *r,const Value *receiver,const Value *args,int argc,int line){
    GscHintRequest request={0},borrowed;
    char error[384]={0};
    int ok=0,finished;
    if(!r->hints.invoke||!receiver||receiver->kind!=V_ENTITY||argc<1||argc>MAX_PARAMS||!args)
        return rfail(r,line,"setHintString requires a current entity and text");
    if(r->entity_method_busy||r->entity_field_busy||r->entity_inheritance_busy||
       r->entity_prepare_busy||r->entity_certificate_busy)
        return rfail(r,line,"setHintString callback reentered");
    r->entity_method_busy=1;
    request.owner=receiver->entity;request.now_ms=r->now_ms;
    finished=entity_method_finish(r,&request.owner,line);
    if(finished<0){ok=finished==-2;goto done;}
    request.clear=args[0].kind==V_STRING&&!args[0].str[0];
    if(!request.clear&&!hud_text_compose(r,args,argc,line,request.message))goto done;
    borrowed=request;
    finished=r->hints.invoke(r->hints.user,&borrowed,error,sizeof(error),player_native_current,r);
    error[sizeof(error)-1]=0;
    if(r->error[0])goto done;
    if(!entity_task_current(r)){ok=!r->error[0];goto done;}
    if(finished!=1||memcmp(&request,&borrowed,sizeof(request))){
        rfail(r,line,"setHintString refused: %s",error[0]?error:"expired owner or request");
        goto done;
    }
    finished=entity_method_finish(r,&request.owner,line);
    ok=finished==1||finished==-2;
done:
    r->entity_method_busy=0;
    return ok;
}
