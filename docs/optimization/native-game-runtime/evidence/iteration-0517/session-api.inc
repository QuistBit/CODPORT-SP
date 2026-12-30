int gsc_session_select_map_turret_commands(GscSession*,const GscTurretHost*,char*,size_t);
int gsc_session_map_turret_take(GscSession*,const GscTurretRequest*,const GscTurretReply*,const char*,size_t,int(*)(void*),void*);
