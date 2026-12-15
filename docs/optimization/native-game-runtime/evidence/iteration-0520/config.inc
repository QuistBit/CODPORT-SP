    }else if(op==G_SET_CONFIGSTRING||op==G_GET_CONFIGSTRING){
        int i=va_arg(ap,int);char*v=va_arg(ap,char*);
        int size=op==G_GET_CONFIGSTRING?va_arg(ap,int):0;
        config_op(op,i,v,size);
    }else if(op==G_COD1_MODEL_RESOURCE_REFERENCE||op==G_COD1_RESOURCE_MODEL_PRECACHE){
        const void*request=va_arg(ap,const void*);
        void*out=op==G_COD1_MODEL_RESOURCE_REFERENCE?va_arg(ap,void*):NULL;
        result=model_op(op,request,out);
    }else if(op==G_PRINT){
        if(observing)plannedWarn++;
    }else{fprintf(stderr,"unexpected op %d\n",op);abort();}
