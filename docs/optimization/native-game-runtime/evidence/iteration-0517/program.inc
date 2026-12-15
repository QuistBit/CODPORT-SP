int gsc_program_select_map_turret_commands(GscProgram*g){
    if(!g||!g->function_program_token||!gsc_program_select_r232_turrets(g))return 0;
    g->map_turret_commands=1;
    return 1;
}
