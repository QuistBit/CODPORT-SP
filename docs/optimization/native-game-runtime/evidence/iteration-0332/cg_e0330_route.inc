/* Private CGAME test observer. Only issue ordinary client button commands. */
static const struct {
    char action;
    const char *press;
    const char *release;
} e0330Buttons[] = {
    {'L', "+left\n", "-left\n"},
    {'R', "+right\n", "-right\n"},
    {'U', "+lookup\n", "-lookup\n"},
    {'D', "+lookdown\n", "-lookdown\n"},
    {'F', "+forward\n", "-forward\n"},
    {'B', "+back\n", "-back\n"},
    {'A', "+moveleft\n", "-moveleft\n"},
    {'S', "+moveright\n", "-moveright\n"},
    {'J', "+forward\n+gostand\n", "-gostand\n-forward\n"},
};

static void CG_E0330RouteSample(const char *event, unsigned sequence, int time) {
    const playerState_t *ps = &cg.snap->ps;
    unsigned index;
    const char *stance = (ps->pm_flags & PMF_COD1_PRONE) ? "prone" :
        ((ps->pm_flags & PMF_DUCKED) ? "crouch" : "stand");
    CG_Printf("[E0334 STANCE] %s seq=%u snap=%d mode=%s flags=%x ground=%d viewheight=%d\n",
        event, sequence, cg.snap->serverTime, stance, ps->pm_flags, ps->groundEntityNum, ps->viewheight);
    CG_Printf("[E0330 ROUTE] %s seq=%u time=%d snap=%d cmd=%d xyz=%.2f %.2f %.2f eye=%.2f %.2f %.2f pitch=%.3f yaw=%.3f\n",
        event, sequence, time, cg.snap->serverTime, ps->commandTime,
        ps->origin[0], ps->origin[1], ps->origin[2], cg.refdef.vieworg[0], cg.refdef.vieworg[1],
        cg.refdef.vieworg[2], ps->viewangles[PITCH], ps->viewangles[YAW]);
    for (index = 1; index <= 12; ++index) {
        const char *info = CG_ConfigString(CS_COD1_OBJECTIVES + index);
        CG_Printf("[E0330 OBJ] seq=%u index=%u state=%s org=%s\n",
            sequence, index, Info_ValueForKey(info, "state"), Info_ValueForKey(info, "org"));
    }
}

static void CG_E0330RouteFrame(int time, qboolean demoPlayback) {
    static unsigned sequence;
    static int held = -1;
    static int pressedAt;
    static int duration;
    static int nextPoll;
    char enabled[8], data[8], path[MAX_QPATH];
    fileHandle_t file;
    int length, received, button, msec;
    qboolean playable;

    trap_Cvar_VariableStringBuffer("cg_e0330Route", enabled, sizeof(enabled));
    playable = !strcmp(enabled, "1") && !demoPlayback && cg.snap &&
        !(cg.snap->snapFlags & SNAPFLAG_NOT_ACTIVE) && cg.snap->ps.pm_type == PM_NORMAL &&
        !(cg.snap->ps.pm_flags & PMF_FOLLOW) && !trap_Key_GetCatcher();
    if (held >= 0) {
        if (playable && time >= pressedAt && time - pressedAt < duration) return;
        trap_SendConsoleCommand(e0330Buttons[held].release);
        held = -1;
        if (playable) CG_E0330RouteSample("release", sequence, time);
        nextPoll = time + 150;
        return;
    }
    if (!playable || time < nextPoll) return;
    nextPoll = time + 100;
    Com_sprintf(path, sizeof(path), "e0330route/step%04u.bin", sequence + 1);
    length = trap_FS_FOpenFile(path, &file, FS_READ);
    if (!file) return;
    if (length != 5) {
        trap_FS_FCloseFile(file);
        CG_Printf("[E0330 ROUTE] refused malformed step %u\n", ++sequence);
        return;
    }
    received = trap_FS_ReadCount(data, length, file);
    trap_FS_FCloseFile(file);
    ++sequence;
    if (received != length || data[4] != '\n' ||
        data[1] < '0' || data[1] > '9' || data[2] < '0' || data[2] > '9' ||
        data[3] < '0' || data[3] > '9') {
        CG_Printf("[E0330 ROUTE] refused malformed step %u\n", sequence);
        return;
    }
    msec = 10 * (100 * (data[1] - '0') + 10 * (data[2] - '0') + data[3] - '0');
    if (data[0] == 'P' && msec == 0) {
        CG_E0330RouteSample("sample", sequence, time);
        return;
    }
    if (msec == 0) {
        const char *command = NULL;
        switch (data[0]) {
            case 'C': command = "gocrouch\n"; break;
            case 'N': command = "goprone\n"; break;
            case 'T': command = "gostand\n"; break;
        }
        if (command) {
            trap_SendConsoleCommand(command);
            CG_Printf("[E0334 STANCE] request seq=%u time=%d button=%c\n", sequence, time, data[0]);
            nextPoll = time + 250;
            return;
        }
    }
    for (button = 0; button < (int)(sizeof(e0330Buttons) / sizeof(e0330Buttons[0])); ++button) {
        if (data[0] == e0330Buttons[button].action && msec >= 20 && msec <= 3000) {
            pressedAt = time;
            duration = msec;
            held = button;
            trap_SendConsoleCommand(e0330Buttons[button].press);
            CG_Printf("[E0330 ROUTE] press seq=%u time=%d button=%c duration=%d\n",
                sequence, time, data[0], duration);
            return;
        }
    }
    CG_Printf("[E0330 ROUTE] refused unsupported step %u\n", sequence);
}
