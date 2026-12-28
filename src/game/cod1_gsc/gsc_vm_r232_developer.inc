/* A lexical result belongs to the current Results invocation. The VM never
 * stores it in a runtime, a task, a continuation, or an external lease. */
typedef int (*GscActivationReader)(const GscMapExecutionCertificate *,int *);
/* EVAL_LOCAL is the original admission for plain VM operands. EVAL_RUN
 * is granted only by the actual Session + GAME read and a successful full
 * guard. EVAL_RESUME is a one-step handoff which cannot authorize an
 * operand until its new captures have been scanned. Zero always means
 * start again. All of these travel in automatic variables only. */
enum { EVAL_LOCAL=1, EVAL_RUN=2, EVAL_RESUME=4 };
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP && defined(COD1_GSC_EVAL_SCOPE) && COD1_GSC_EVAL_SCOPE
#define GSC_EVAL_RUN_ENABLED 1
#else
#define GSC_EVAL_RUN_ENABLED 0
#endif
#if GSC_EVAL_RUN_ENABLED && defined(COD1_VERIFY_EVAL_SCOPE) && COD1_VERIFY_EVAL_SCOPE
#define GSC_EVAL_VERIFY 1
#else
#define GSC_EVAL_VERIFY 0
#endif
static int eval_run(int read){
    return GSC_EVAL_RUN_ENABLED && read==EVAL_RUN;
}
static int developer_runtime_read(GscRuntime *r,GscActivationReader open,int *native) {
    GscDeveloperScriptSelection copy;const GscProgram *program;uint64_t identity;int now,ok;
    if(!r||!r->program)return 0;
    if(!r->program->developer_selected)return 1;
    if(r->entity_prepare_busy||r->entity_certificate_busy)return rfail(r,0,"developer setting certificate reentered");
    program=r->program;
    if(program->developer_value_only&&!r->developer_admitted)return rfail(r,0,"developer setting needs runtime admission");
    copy=program->developer_value_only?r->developer_admission:program->developer;identity=r->array_token;now=r->now_ms;
    r->entity_certificate_busy=1;
    ok=open?open(&copy.certificate,native):copy.certificate.current(copy.certificate.receipt);
    r->entity_certificate_busy=0;
    if(r->error[0])return 0;
    if(ok!=1||r->program!=program||r->array_token!=identity||r->now_ms!=now||
       !program->developer_selected||memcmp(program->developer_value_only?&r->developer_admission:&program->developer,&copy,sizeof(copy)))
        return rfail(r,0,"developer_script setting certificate retired or changed");
    return 1;
}
static int developer_runtime_current(GscRuntime *r) {
    return developer_runtime_read(r,NULL,NULL);
}

int gsc_runtime_admit_developer_script(GscRuntime*r,const GscDeveloperScriptSelection*input){
 GscDeveloperScriptSelection copy;const GscProgram*p;uint64_t identity;int now,ok;
 if(!r||!input||r->error[0]||r->started||r->entity_prepare_busy||r->entity_certificate_busy||
    !r->program||!r->program->developer_value_only||r->developer_admitted||
    runtime_private_overlap(r,input,sizeof(*input)))return 0;
 copy=*input;p=r->program;identity=r->array_token;now=r->now_ms;
 if(copy.enabled!=p->developer.enabled||!copy.certificate.receipt||!copy.certificate.current)return 0;
 r->entity_certificate_busy=1;ok=copy.certificate.current(copy.certificate.receipt);r->entity_certificate_busy=0;
 if(ok!=1||r->error[0]||r->started||r->program!=p||r->array_token!=identity||r->now_ms!=now||r->developer_admitted||memcmp(input,&copy,sizeof(copy)))return 0;
 r->developer_admission=copy;r->developer_admitted=1;return 1;
}
