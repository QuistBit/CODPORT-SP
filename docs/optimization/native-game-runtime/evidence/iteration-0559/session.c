/* Test-only adapter. Supply the composed selection bits around one call
 * inside an active, otherwise small Actor Session. Keep the actual Session,
 * runtime, busy state, clock and dispatch guards. No product edits here. */
#include "gsc_session.c"
#include <assert.h>
static GscSession *subject;
static GscEntityFieldHost plain,old,fresh,saved;
static GscMapExecutionCertificate cert,backup;
static int enabled[6],denials,mixedGets,putsCount,classes;
static void attach(GscSession*s){
    assert(s==subject&&s->busy&&!s->abort_requested&&s->actor_bootstrap_enabled&&s->view.state==GSC_SESSION_RUNNING);
    backup=s->root_map;s->root_map=cert;
    saved=s->grenade_item_fields;s->grenade_item_fields=fresh;
    enabled[0]=s->map_actor_program_enabled;s->map_actor_program_enabled=1;
    enabled[1]=s->actor_program_enabled;s->actor_program_enabled=1;
    enabled[2]=s->root_map_enabled;s->root_map_enabled=1;
    enabled[3]=s->grenade_items_enabled;s->grenade_items_enabled=1;
    enabled[4]=s->composed_map_items_enabled;s->composed_map_items_enabled=1;
}
static void detach(GscSession*s){
    s->root_map=backup;s->grenade_item_fields=saved;
    s->map_actor_program_enabled=enabled[0];s->actor_program_enabled=enabled[1];
    s->root_map_enabled=enabled[2];s->grenade_items_enabled=enabled[3];s->composed_map_items_enabled=enabled[4];
}
static int mix_classify(void*u,const GscEntityRef*r,const char*k,char*e,size_t n){
    if(!session_map_item_count(k))return plain.classify(u,r,k,e,n);
    GscSession*s=subject;attach(s);
    s->grenade_item_fields=old;
    assert(session_map_item_actor_classify(s,r,k,NULL,0)==-1);++denials;
    s->grenade_item_fields=fresh;
    int a=session_map_item_actor_classify(s,r,k,e,n);++classes;detach(s);return a;
}
static int mix_read(void*u,const GscEntityRef*r,const char*k,GscStringCastValue*v,char*e,size_t n){
    if(!session_map_item_count(k))return plain.read(u,r,k,v,e,n);
    GscSession*s=subject;attach(s);int a=session_map_item_actor_read(s,r,k,v,e,n);++mixedGets;detach(s);return a;
}
static int mix_write(void*u,const GscEntityRef*r,const char*k,const GscStringCastValue*v,char*e,size_t n){
    if(!session_map_item_count(k))return plain.write(u,r,k,v,e,n);
    GscSession*s=subject;attach(s);int a=session_map_item_actor_write(s,r,k,v,e,n);++putsCount;detach(s);return a;
}
void switch_mixed(GscSession*s,GscSessionActorBootstrapHost*a,const GscEntityFieldHost*x,const GscEntityFieldHost*y){
    subject=s;cert=a->map_certificate;old=*x;fresh=*y;plain=a->fields;denials=mixedGets=putsCount=classes=0;
    a->fields.classify=mix_classify;a->fields.read=mix_read;a->fields.write=mix_write;
}
GscEntityFieldHost open_mixed(void){
    GscSession*s=subject;
    assert(!s->busy&&s->view.state==GSC_SESSION_RUNNING);
    assert(denials==classes&&classes>=3&&mixedGets==2&&putsCount==1);
    s->busy=1;attach(s);
    GscEntityFieldHost h={s,session_map_item_actor_classify,session_map_item_actor_read,session_map_item_actor_write,session_map_item_actor_read_reference};
    return h;
}
void close_mixed(int vm){
    GscSession*s=subject;detach(s);s->busy=0;
    printf("mixed %d previous=%d classified=%d reads=%d writes=%d\n",vm,denials,classes,mixedGets,putsCount);
}
void disturb_mixed(int mode){
    GscSession*s=subject;
    s->composed_map_items_enabled=mode!=1;
    s->abort_requested=mode==2;
    s->grenade_items_enabled=mode!=3;
    s->root_map_enabled=mode!=4;
    s->busy=mode!=5;
    s->map_actor_program_enabled=mode!=6;
}
