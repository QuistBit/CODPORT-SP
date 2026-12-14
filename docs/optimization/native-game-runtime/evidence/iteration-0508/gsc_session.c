#include "cod1_gsc/gsc_session.c"
int verify_func(GscRuntime*,GscActorCallable,const char*);
int current_handle(GscSession*s,GscActorCallable value,const char*name){
    return s && s->runtime && verify_func(s->runtime,value,name);
}
