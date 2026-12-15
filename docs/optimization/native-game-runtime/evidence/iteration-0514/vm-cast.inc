 if(c->program->map_actor_animations_selected&&c->label.kind!=V_STRING){
  GscStringCastValue value;
  GscStringCastResult text;
  if(!entity_field_export(&c->label,&value)||GscStringCast(&value,&text,error,size)!=1)return 0;
  n=strlen(text.string);
  if(!out||n>=cap)return 0;
  memcpy(out,text.string,n+1);
  return actor_critical_context_current(token);
 }
