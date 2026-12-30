enum { ENTITY_LINK_METHOD=13001,ENTITY_UNLINK_METHOD=13002,ENTITY_PLAYER_LINK_METHOD=13003,
       ENTITY_ENABLE_LINK_METHOD=13004 };
static int entity_link_method(int d){
#ifdef GSC_ENTITY_CAMPAIGN_LINKS
 if(d==ENTITY_PLAYER_LINK_METHOD||d==ENTITY_ENABLE_LINK_METHOD)return 1;
#endif
 return d==ENTITY_LINK_METHOD||d==ENTITY_UNLINK_METHOD;
}
static int entity_link_descriptor(const GscProgram*g,const char*n){
 if(!g->entity_links_selected)return -1;
#ifdef GSC_ENTITY_CAMPAIGN_LINKS
 if(callable_name_equal(g,n,"enablelinkto"))return ENTITY_ENABLE_LINK_METHOD;
 if(callable_name_equal(g,n,"playerlinkto"))return ENTITY_PLAYER_LINK_METHOD;
#endif
 return callable_name_equal(g,n,"linkto")?ENTITY_LINK_METHOD:callable_name_equal(g,n,"unlink")?ENTITY_UNLINK_METHOD:-1;
}
