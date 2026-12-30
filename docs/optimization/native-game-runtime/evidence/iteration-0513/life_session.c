#include "gsc_session.c"
#include <assert.h>
void LifeStorage(GscBoundMap**,GscProgram*,GscMapAnimationNamespaceSelection,GscActorLeafSelection);
int LifeCallback(GscBoundMap**,GscRuntime*,GscProgram*,GscMapAnimationNamespaceSelection);
void LifeInstalled(GscRuntime*,uint64_t);
static GscMapAnimationNamespaceSelection selection_for(GscSession*s){
    GscMapAnimationNamespaceSelection out={0};out.map_certificate=s->animation_namespace_map;
    for(unsigned i=0;i<s->map_animation_names.count;i++)out.catalogs[i]=s->animation_namespace_catalogs[i];
    return out;
}
void LifeCheck(GscSession*s,GscActorLeafSelection mask){
    assert(s->boundMap&&s->program&&!s->runtime&&!s->busy&&session_animation_namespace_private(s,s->boundMap,1));
    LifeStorage(&s->boundMap,s->program,selection_for(s),mask);
}
int LifeInstalling(GscSession*s){return s&&s->boundMap&&LifeCallback(&s->boundMap,s->runtime,s->program,selection_for(s));}
void LifeLive(GscSession*s,uint64_t definition){
    assert(!s->boundMap&&s->program&&s->runtime&&!s->busy);
    LifeInstalled(s->runtime,definition);
}
void LifeEmpty(GscSession*s,int program){
    assert(!s->boundMap&&!!s->program==!!program&&!s->runtime&&!s->busy);
}
