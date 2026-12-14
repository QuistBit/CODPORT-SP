/* Only on an already failed preflight. Restrict the diagnostic to unknown
 * entity method names in this linked range. The first failure remains exact. */
static void receiver_missing_names(const GscProgram*g,int start,int end,char*error,size_t size){
    const char*names[10];int count=0,n,j;size_t used;
    if(!error||!size||!memchr(error,0,size))return;
    used=strlen(error);
    for(n=start;n<end&&count<10;n++){
        const Instr*i=g->code+n;
        if(i->kind!=I_METHOD||i->module[0]||i->receiver_script_target!=-1||
           i->receiver_binding_kind==GSC_RECEIVER_TARGET_HUDELEM_NATIVE||
           entity_method_descriptor(g,i->name)>=0||entity_event_descriptor(g,i->name)>=0)continue;
        for(j=0;j<count;j++)if(callable_name_equal(g,names[j],i->name))break;
        if(j!=count)continue;
        names[count++]=i->name;
        if(count>1){
            int wrote=snprintf(error+used,size-used,"%s%s@%d",count==2?" other_unbound=":",",i->name,i->line);
            if(wrote<0||(size_t)wrote>=size-used){error[used]=0;return;}
            used+=(size_t)wrote;
        }
    }
}
