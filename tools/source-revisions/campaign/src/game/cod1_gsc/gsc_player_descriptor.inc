/* Explicit R198 player methods. Native IDs are private to this adapter. */
#define ENTITY_METHOD_PLAYER_BASE 100
static int player_method_kind(int descriptor) {
    int kind=descriptor-ENTITY_METHOD_PLAYER_BASE;
    return kind>=GSC_PLAYER_GET_CURRENT_WEAPON&&kind<=GSC_PLAYER_SET_SLOT_WEAPON?kind:0;
}
static int player_method_descriptor(const GscProgram *g,const char *name) {
    static const char *const names[]={"getcurrentweapon","hasweapon","giveweapon",
        "takeweapon","takeallweapons","switchtoweapon","setweaponammoclip",
        "setweaponammostock","attackbuttonpressed","usebuttonpressed",
        "reloadbuttonpressed","meleebuttonpressed","freezecontrols"};
    int i;
    if(!g->player_natives_selected)return -1;
    if(g->player_stance_permissions_selected){
        if(callable_name_equal(g,name,"allowstand"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_ALLOW_STAND;
        if(callable_name_equal(g,name,"allowcrouch"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_ALLOW_CROUCH;
        if(callable_name_equal(g,name,"allowprone"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_ALLOW_PRONE;
    }
    if(g->map_player_methods_selected){
        if(callable_name_equal(g,name,"setweaponslotweapon"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_SET_SLOT_WEAPON;
        if(callable_name_equal(g,name,"setreverb"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_SET_REVERB;
        if(callable_name_equal(g,name,"viewkick"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_VIEW_KICK;
        if(callable_name_equal(g,name,"setautopickup"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_SET_AUTO_PICKUP;
        if(callable_name_equal(g,name,"setvelocity"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_SET_VELOCITY;
        if(g->player_stance_permissions_selected){
            if(callable_name_equal(g,name,"allowleanleft"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_ALLOW_LEAN_LEFT;
            if(callable_name_equal(g,name,"allowleanright"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_ALLOW_LEAN_RIGHT;
        }
    }
    if(callable_name_equal(g,name,"setplayerangles"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_SET_ANGLES;
    if(callable_name_equal(g,name,"getweaponslotweapon"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_GET_SLOT_WEAPON;
    if((g->training_opening_selected||g->map_player_methods_selected)&&g->shellshock_mode){
        if(callable_name_equal(g,name,"shellshock"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_SHELLSHOCK;
        if(callable_name_equal(g,name,"stopshellshock"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_STOP_SHELLSHOCK;
    }
    if(g->player_max_ammo_selected&&callable_name_equal(g,name,"givemaxammo"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_GIVE_MAX_AMMO;
    if(g->player_viewmodel_selected&&callable_name_equal(g,name,"setviewmodel"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_SET_VIEWMODEL;
    if(g->player_normal_health_selected) {
        if(callable_name_equal(g,name,"setnormalhealth"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_SET_NORMAL_HEALTH;
        if(callable_name_equal(g,name,"getnormalhealth"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_GET_NORMAL_HEALTH;
    }
    if((g->training_opening_selected||g->map_player_methods_selected)&&callable_name_equal(g,name,"getstance"))return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_GET_STANCE;
    if((g->grenade_items_selected||g->carbine_items_selected)&&callable_name_equal(g,name,"getfractionmaxammo"))
        return ENTITY_METHOD_PLAYER_BASE+GSC_PLAYER_GET_FRACTION_MAX_AMMO;
    for(i=0;i<(int)(sizeof(names)/sizeof(names[0]));i++)
        if(callable_name_equal(g,name,names[i]))return ENTITY_METHOD_PLAYER_BASE+i+1;
    return -1;
}
static int player_method_arity(int descriptor) {
    int kind=player_method_kind(descriptor);
    if(kind>=GSC_PLAYER_ALLOW_STAND&&kind<=GSC_PLAYER_SET_AUTO_PICKUP)return 1;
    if(kind==GSC_PLAYER_SET_ANGLES||kind==GSC_PLAYER_GET_SLOT_WEAPON||kind==GSC_PLAYER_SET_NORMAL_HEALTH||kind==GSC_PLAYER_SET_VIEWMODEL||kind==GSC_PLAYER_GIVE_MAX_AMMO)return 1;
    if(kind==GSC_PLAYER_SET_SLOT_WEAPON||kind==GSC_PLAYER_SET_AMMO_CLIP||kind==GSC_PLAYER_SET_AMMO_STOCK||
       kind==GSC_PLAYER_SHELLSHOCK||kind==GSC_PLAYER_VIEW_KICK)return 2;
    if(kind==GSC_PLAYER_HAS_WEAPON||kind==GSC_PLAYER_GIVE_WEAPON||
       kind==GSC_PLAYER_TAKE_WEAPON||kind==GSC_PLAYER_SWITCH_TO_WEAPON||
       kind==GSC_PLAYER_FREEZE_CONTROLS||kind==GSC_PLAYER_GET_FRACTION_MAX_AMMO)return 1;
    return 0;
}
static int player_method_arguments(const GscProgram*g,int d,int n){
 int k=player_method_kind(d);
 if(k==GSC_PLAYER_SET_REVERB)return g->map_player_methods_selected&&n>=1&&n<=3;
 if(k==GSC_PLAYER_SET_SLOT_WEAPON)return g->map_player_methods_selected&&n>=2&&n<=MAX_PARAMS;
 if(g->map_player_methods_selected&&((k>=GSC_PLAYER_ALLOW_LEAN_LEFT&&k<=GSC_PLAYER_SET_AUTO_PICKUP)||
    k==GSC_PLAYER_SET_NORMAL_HEALTH||k==GSC_PLAYER_GET_NORMAL_HEALTH||k==GSC_PLAYER_GIVE_MAX_AMMO||k==GSC_PLAYER_SET_VIEWMODEL||k==GSC_PLAYER_GET_STANCE))
    return n>=player_method_arity(d)&&n<=MAX_PARAMS;
 return n==player_method_arity(d);
}
static int player_method_result(int descriptor) {
    int kind=player_method_kind(descriptor);
    if(kind==GSC_PLAYER_GET_SLOT_WEAPON||kind==GSC_PLAYER_GET_CURRENT_WEAPON||kind==GSC_PLAYER_GET_STANCE)return GSC_PLAYER_RESULT_STRING;
    if(kind==GSC_PLAYER_GET_FRACTION_MAX_AMMO||kind==GSC_PLAYER_GET_NORMAL_HEALTH)return GSC_PLAYER_RESULT_FLOAT;
    if(kind==GSC_PLAYER_HAS_WEAPON||
       (kind>=GSC_PLAYER_ATTACK_PRESSED&&kind<=GSC_PLAYER_MELEE_PRESSED))return GSC_PLAYER_RESULT_INT;
    return GSC_PLAYER_RESULT_VOID;
}
