 R243StanceCall c;Value value;int i,accepted=0,ok=0;
 typedef char StanceArgumentCapacity[sizeof(c.q.codes)==MAX_PARAMS?1:-1];
 if(!r||!receiver||!args||argc<1||argc>MAX_PARAMS||receiver->kind!=V_ENTITY||!r->program->stance_selected||!r->stance_enabled)
  return rfail(r,line,"stance method requires Actor and at least one argument");
 if(write&&(r->program->stance_selected!=2||!r->stance_host.allowWrite))return rfail(r,line,"allowedStances setter unavailable");
 memset(&c,0,sizeof(c));
 /* Values are evaluated by the VM. Carry their ordered classification up
  * to the first bad parameter. The Actor owns the stores, even on failure. */
 for(i=0;i<(write?argc:1);i++){
  if(args[i].kind!=V_STRING||!memchr(args[i].str,0,sizeof(args[i].str))||
     !(c.q.codes[i]=(uint8_t)R243StanceBit(args[i].str)))break;
 }
 c.q.bit=c.q.codes[0];
 if(write)c.q.writeCount=(uint8_t)argc;
 else if(!c.q.bit)return rfail(r,line,"isStanceAllowed requires stand, crouch or prone");
