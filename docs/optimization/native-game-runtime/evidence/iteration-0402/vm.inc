    if (request.method == GSC_ACTOR_MAGIC_MANUAL) {
        request.invalid_operands=(argc!=2 && argc!=3) || !args ||
            args[0].kind!=V_VECTOR || args[1].kind!=V_VECTOR ||
            (argc==3 && args[2].kind!=V_NUMBER);
        if(!request.invalid_operands){
            memcpy(request.operand.manual.origin,args[0].vector,sizeof(request.operand.manual.origin));
            memcpy(request.operand.manual.motion,args[1].vector,sizeof(request.operand.manual.motion));
            request.operand.manual.has_time=argc==3;
            if(argc==3 && !scalar_float(runtime,args+2,line,&request.operand.manual.seconds))goto retired;
        }
    } else
