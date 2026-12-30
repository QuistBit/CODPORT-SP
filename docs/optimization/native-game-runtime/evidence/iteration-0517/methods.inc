/* Commands that have a synchronous map owner. Event-producing services
 * with their own VM scope keep their separate selection. */
static int map_turret_command(int kind){
    return kind==GSC_TURRET_SET_MODE||kind==GSC_TURRET_SET_TARGET_ENTITY||kind==GSC_TURRET_CLEAR_TARGET||
        kind==GSC_TURRET_USE||kind==GSC_TURRET_GET||kind==GSC_TURRET_STOP_USE;
}
