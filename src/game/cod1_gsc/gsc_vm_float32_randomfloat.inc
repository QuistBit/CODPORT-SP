/* Copied selection is separate from all module arithmetic. Constructors do
 * not infer a Runtime profile from their Program. */
static int float32_randomfloat_matches(const GscRuntime *r) {
 const GscProgram *g;
 if(!r||!(g=r->program)||r->float32_randomfloat_enabled!=g->float32_randomfloat_selected)return 0;
 if(!g->float32_randomfloat_selected)return !g->float32_random_range_selected&&!r->float32_random_range_enabled;
 return !g->float_arithmetic_selected&&!r->float_arithmetic_enabled&&
  g->random_range_selected==g->float32_random_range_selected&&r->random_range_enabled==r->float32_random_range_enabled&&
  g->float32_random_range_selected==r->float32_random_range_enabled&&
  (!g->float32_random_range_selected||(g->float32_randomfloat_profile.precision_bits==53&&g->float32_randomfloat_profile.rounding==GSC_FLOAT_ROUND_NEAREST))&&
  gsc_float32_randomfloat_profile_valid(&g->float32_randomfloat_profile)&&
  gsc_float32_randomfloat_profile_valid(&r->float32_randomfloat_profile)&&
  r->float32_randomfloat_profile.precision_bits==g->float32_randomfloat_profile.precision_bits&&
  r->float32_randomfloat_profile.rounding==g->float32_randomfloat_profile.rounding;
}
int gsc_runtime_select_float32_randomfloat(GscRuntime *r,const GscModuleFloatArithmeticProfile *input) {
 GscModuleFloatArithmeticProfile copy;
 if(!r||!input||!r->program||!r->program->linked||!r->program->float32_randomfloat_selected||
    r->started||r->advancing||r->executing_task||r->task_count||r->error[0]||r->float32_randomfloat_enabled||
    r->float_arithmetic_enabled||r->random_range_enabled||!r->dynamic_randomfloat_enabled||!r->randomfloat_enabled||!r->randomfloat.draw||
    r->entity_prepare_busy||r->entity_certificate_busy||r->entity_sequence_busy||r->entity_inheritance_busy||r->entity_field_busy||r->entity_method_busy||
    !gsc_runtime_r243_controller_storage_separate(r,input,sizeof(*input)))return 0;
 copy=*input;
 if(!gsc_float32_randomfloat_profile_valid(&copy)||
    copy.precision_bits!=r->program->float32_randomfloat_profile.precision_bits||copy.rounding!=r->program->float32_randomfloat_profile.rounding)return 0;
 r->float32_randomfloat_profile=copy;r->float32_randomfloat_enabled=1;return 1;
}
