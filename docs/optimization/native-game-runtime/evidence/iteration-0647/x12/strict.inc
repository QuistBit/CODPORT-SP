        if (!xg) {
            G_Printf("[X12] program=absent\n");
        } else {
            const int countOK = xg->func_count > 0 && xg->func_count <= MAX_FUNCS;
            const int entryOK = countOK && xg->entry_fn >= 0 && xg->entry_fn < xg->func_count;
            const int m = entryOK ? xg->funcs[xg->entry_fn].module : -1;
            const int valid = m >= 0 && m < xg->module_count && gsc_program_identity(xg) != 0;
            G_Printf("[X12] entry=%s program=%llu started=%d linked=%d invalid=%d count=%d entryFn=%d mapDev=%d dev=%d mapActors=%d turret=%d selected=%d programToken=%llu runtimeToken=%llu\n",
                valid ? xg->modules[m] : "-", (unsigned long long)gsc_program_identity(xg),
                r->started, xg->linked, xg->invalid, xg->func_count, xg->entry_fn,
                xg->map_developer_selected, xg->developer.enabled, r->map_actor_animations_enabled,
                xg->turret_animations_selected, xg->function_admission_selected,
                (unsigned long long)xg->function_admission_token, (unsigned long long)r->function_admission_token);
            if (valid && r->started && !xg->function_admission_selected) {
                int k;
                for (k=0;k<3;++k) {
                    const uint32_t h = gsc_program_script_function_handle(xg,paths[k],"main");
                    const int f = h && h <= (uint32_t)xg->func_count ? (int)h-1 : -1;
                    const int gate = f < 0 ? -1 : function_admission_runtime_current(r,f,NULL,0);
                    G_Printf("[X12] root=%s handle=%u fn=%d gate=%d params=%d float=%u stance=%d\n",
                        paths[k], (unsigned)h, f, gate, f<0 ? -1 : xg->funcs[f].argc,
                        r->actor_float_mask, r->stance_enabled);
                }
            }
        }
