static int player_method_arguments(const GscProgram*g,int d,int n){
 int k=player_method_kind(d);
 if(g->map_player_methods_selected&&(k==GSC_PLAYER_SET_NORMAL_HEALTH||k==GSC_PLAYER_GET_NORMAL_HEALTH))
    return n>=player_method_arity(d)&&n<=MAX_PARAMS;
 return n==player_method_arity(d);
}
