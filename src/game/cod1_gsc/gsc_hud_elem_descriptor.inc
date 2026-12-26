/* R200 HUD objects have a separate receiver namespace and service. */
#define HUDELEM_TARGET_BASE 12000
static int hud_elem_global(const GscProgram *g,const char *name){
    return g->hud_elements_selected&&callable_name_equal(g,name,"newHudElem");
}
static int hud_elem_method(const GscProgram *g,const char *name){
    if(!g->hud_elements_selected)return 0;
    return callable_name_equal(g,name,"setClock")?GSC_HUDELEM_SET_CLOCK:
        callable_name_equal(g,name,"destroy")?GSC_HUDELEM_DESTROY:
        callable_name_equal(g,name,"setShader")?GSC_HUDELEM_SET_SHADER:
        callable_name_equal(g,name,"setText")?GSC_HUDELEM_SET_TEXT:
        callable_name_equal(g,name,"fadeOverTime")?GSC_HUDELEM_FADE:
        callable_name_equal(g,name,"setTimer")?GSC_HUDELEM_TIMER:
        callable_name_equal(g,name,"setTimerUp")?GSC_HUDELEM_TIMER_UP:
        callable_name_equal(g,name,"setTenthsTimer")?GSC_HUDELEM_TENTHS:
        callable_name_equal(g,name,"setTenthsTimerUp")?GSC_HUDELEM_TENTHS_UP:
        callable_name_equal(g,name,"moveOverTime")?GSC_HUDELEM_MOVE:0;
}
static int hud_elem_arity(int method){
    if(method==GSC_HUDELEM_SET_CLOCK)return 5;
    if(method==GSC_HUDELEM_DESTROY)return 0;
    if(method==GSC_HUDELEM_SET_SHADER)return 3;
    return method>=GSC_HUDELEM_SET_TEXT&&method<=GSC_HUDELEM_MOVE?1:-1;
}
static int hud_elem_argc_valid(int method,int argc){
    /* 1A600 reads only operand zero. 1A080 checks the actual count. */
    /* GAME 19FA0 takes either the name alone or both dimensions. */
    if(method==GSC_HUDELEM_SET_SHADER)return argc==1||argc==3;
    return method==GSC_HUDELEM_MOVE?argc>=1:argc>=0&&argc==hud_elem_arity(method);
}
static int hud_elem_field(const char *name){
    return !strcmp(name,"label")?GSC_HUDELEM_FIELD_LABEL:
        !strcmp(name,"x")?GSC_HUDELEM_FIELD_X:!strcmp(name,"y")?GSC_HUDELEM_FIELD_Y:
        !strcmp(name,"alpha")?GSC_HUDELEM_FIELD_ALPHA:!strcmp(name,"fontScale")?GSC_HUDELEM_FIELD_FONT_SCALE:!strcmp(name,"sort")?GSC_HUDELEM_FIELD_SORT:
        !strcmp(name,"alignX")?GSC_HUDELEM_FIELD_ALIGN_X:!strcmp(name,"alignY")?GSC_HUDELEM_FIELD_ALIGN_Y:0;
}
