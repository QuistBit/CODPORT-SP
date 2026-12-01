/* These tests observe ownership through script results. Allocation pressure
 * exceeds the actual bounded arena, so a passing run must collect. Creating
 * unreachable arrays first forces the surviving handle to change on compaction. */
static void stack_operand_roots(int stack) {
    Trial t = {0};
    GscMapExecutionCertificate map = {1, map_current};
    char source[1100];
    int n = snprintf(source, sizeof(source),
        "main(){for(i=0;i<%d;i++){trash=[];}trash=0;level thread churn();"
        "report(readAfter(pause(),makeArray()));}"
        "makeArray(){a=[];a[0]=917;return a;}"
        "pause(){level waittill(\"release\");return 1;}"
        "readAfter(value,a){return a[0]+value;}"
        "churn(){wait .001;for(i=0;i<%d;i++){trash=[];}level notify(\"release\");}",
        GSC_ARRAY_CONTAINER_CAPACITY / 4, GSC_ARRAY_CONTAINER_CAPACITY + 1);
    require(&t, n > 0 && (size_t)n < sizeof(source), "GC source fits");
    prepare_profile(&t, source, stack, 1);
    require(&t, gsc_start_with_map(t.vm, &map, trial_current, &t), "suspend sole expression root");
    require(&t, t.count == 0 && gsc_active_threads(t.vm) == 2, "caller and allocation thread suspended");
    frame(&t, 2);
    expect(&t, 0, 918);
    require(&t, t.count == 1, "compacted expression returned once");
    finish(&t);

    /* Rightmost argument already owns the original array. The callee drops
     * the field so its formal and the caller's operand are the only aliases. */
    prepare_profile(&t,
        "main(){level.source[0]=17;report(pair(change(level.source),level.source));}"
        "change(a){level.source=0;wait .001;a[0]=88;return a[0];}"
        "pair(changed,original){return original[0]*100+changed;}", stack, 1);
    require(&t, gsc_start(t.vm), "suspend two array owners");
    require(&t, t.count == 0 && gsc_active_threads(t.vm) == 1, "callee suspended before mutation");
    frame(&t, 2);
    expect(&t, 0, 1788);
    require(&t, t.count == 1, "one COW result");
    finish(&t);

    /* The field is cleared before the nested wait. The suspended formal
     * and caller operand are then the only two roots of this nested array.
     * Churn forces handle remapping before COW detaches the waking formal. */
    n=snprintf(source,sizeof(source),
        "main(){for(i=0;i<%d;i++){trash=[];}trash=0;level.a[0][0]=31;"
        "level thread churn();report(pair(change(level.a),level.a));}"
        "change(a){level.a=0;hold();a[0][0]=42;return a[0][0];}"
        "hold(){level waittill(\"resume\");}pair(changed,prior){return prior[0][0]*100+changed;}"
        "churn(){wait .001;for(i=0;i<%d;i++){trash=[];}level notify(\"resume\");}",
        GSC_ARRAY_CONTAINER_CAPACITY/4,GSC_ARRAY_CONTAINER_CAPACITY+1);
    require(&t,n>0&&(size_t)n<sizeof(source),"nested GC and COW source fits");
    prepare_profile(&t,source,stack,1);
    require(&t,gsc_start_with_map(t.vm,&map,trial_current,&t),"suspend nested local and operand aliases");
    require(&t,t.count==0&&gsc_active_threads(t.vm)==2,"two tasks before forced GC");
    frame(&t,2);
    expect(&t,0,3142);
    require(&t,t.count==1,"nested wait resumed once after arena compaction");
    finish(&t);
}
