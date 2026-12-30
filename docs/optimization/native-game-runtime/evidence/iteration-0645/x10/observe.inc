/* Diagnostic block for runtime_start_configured_main immediately after started=1.
 * Keep out of shipping code. No spawning, host queries or writes to VM caches. */
{
    const GscProgram *xg = r->program;
    const char *const paths[] = {"animscripts/run", "animscripts/stop", "animscripts/walk"};
    int ready = xg && xg->linked && xg->function_admission_selected &&
        xg->function_admission_token && xg->function_admission_token == r->function_admission_token &&
        xg->func_count > 0 && xg->func_count <= MAX_FUNCS &&
        xg->entry_fn >= 0 && xg->entry_fn < xg->func_count;
    if (!ready) {
        G_Printf("[X10] unavailable\n");
    } else {
        unsigned char edges[MAX_FUNCS];
        int xi;
        G_Printf("[X10] entry=%s token=%u:%u dev=%d/%d float=%u stance=%d\n",
            xg->modules[xg->funcs[xg->entry_fn].module],
            (unsigned)(xg->function_admission_token >> 32), (unsigned)xg->function_admission_token,
            xg->developer_selected, xg->developer.enabled, r->actor_float_mask, r->stance_enabled);
        for (xi = 0; xi < 3; ++xi) {
            int m = find_module(xg, paths[xi]);
            int f = m < 0 ? -1 : find_func(xg, m, "main");
            int j, total = 0, missing = 0, first = -1;
            char why[384] = {0};
            if (f < 0) {
                G_Printf("[X10] root=%s module=%d lookup=0\n", paths[xi], m);
                continue;
            }
            if (!function_admission_collect(xg, f, NULL, edges, why, sizeof(why))) {
                G_Printf("[X10] root=%s fn=%d link=%d mask=%d static=0 why=%.300s\n",
                    paths[xi], f, xg->funcs[f].admission, r->function_admission[f], why);
                continue;
            }
            for (j = 0; j < xg->func_count; ++j) {
                if (!edges[j]) continue;
                ++total;
                if (r->function_admission[j]) continue;
                ++missing;
                if (first < 0) first = j;
            }
            G_Printf("[X10] root=%s fn=%d link=1 mask=%d static=1 count=%d missing=%d first=%s::%s cache=%d\n",
                paths[xi], f, r->function_admission[f], total, missing,
                first < 0 ? "-" : xg->modules[xg->funcs[first].module],
                first < 0 ? "-" : xg->funcs[first].name, r->verified_function_closure[f]);
        }
    }
}
