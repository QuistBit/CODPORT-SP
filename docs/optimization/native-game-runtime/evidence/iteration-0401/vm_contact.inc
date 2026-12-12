    if(request.method==GSC_ACTOR_GET_GROUND_TYPE || request.method==GSC_ACTOR_GET_HIT_TYPE){
        const char *word;
        if(reply.kind!=GSC_ACTOR_METHOD_RESULT_CONTACT)return rfail(runtime,line,"Actor contact type expected");
        switch(reply.integer){
        case GSC_CONTACT_NONE:word="none";break;
        case GSC_CONTACT_WORLD:word="world";break;
        case GSC_CONTACT_OBSTACLE:word="obstacle";break;
        default:return rfail(runtime,line,"Invalid Actor contact type");
        }
        if(out){memset(out,0,sizeof(*out));out->kind=V_STRING;memcpy(out->str,word,strlen(word)+1);}
        return 1;
    }
    if(request.method==GSC_ACTOR_GET_HIT_YAW){
        if(reply.kind!=GSC_ACTOR_METHOD_RESULT_YAW || !isfinite(reply.yaw) || reply.yaw<0 || reply.yaw>360)
            return rfail(runtime,line,"Invalid Actor contact yaw");
        if(out){memset(out,0,sizeof(*out));out->kind=V_NUMBER;out->number=reply.yaw;}
        return 1;
    }
    if(request.method==GSC_ACTOR_IS_DEFLECTED){
        if(reply.kind!=GSC_ACTOR_METHOD_RESULT_INTEGER || (unsigned)reply.integer>255)
            return rfail(runtime,line,"Invalid Actor deflection");
        if(out)scalar_integer(out,reply.integer);
        return 1;
    }
