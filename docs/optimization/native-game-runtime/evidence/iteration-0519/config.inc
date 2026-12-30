    }else if(op==G_SET_CONFIGSTRING||op==G_GET_CONFIGSTRING){
        int i=va_arg(ap,int);char*v=va_arg(ap,char*);
        int size=op==G_GET_CONFIGSTRING?va_arg(ap,int):0;
        config_op(op,i,v,size);
    }else if(op==G_PRINT){
        if(observing)plannedWarn++;
    }else{fprintf(stderr,"unexpected op %d\n",op);abort();}
