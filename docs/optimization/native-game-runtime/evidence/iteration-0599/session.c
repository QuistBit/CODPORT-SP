/* Synthetic wait and name query, complete production VM and R237 Session. */
#include "gsc_session.c"
#include "support.inc"
#include <limits.h>
void boot(void);
void endMap(void);
void gameTime(int);
const GscWeaponClassnameHost *G_Cod1WeaponClassnameHost(void);
char ai[512],initScript[512];
void map_observe(void){}
extern char tag[128],answer[128];
static GscWeaponClassnameHost real;
static int stamp,origin,logical,physical,accepted;
static int fetch(void *u,const char *name,int now,GscWeaponClassnameResult *out,
    char *e,size_t c,int (*current)(void *),void *p) {
    GscSession *s=u;
    GscWeaponClassnameResult prior;
    CHECK(s->busy&&s->view.logical_ms==logical&&s->view.last_host_ms==physical);
    CHECK(now==stamp && !strcmp(name,tag));
    ++calls;
    memcpy(&prior,out,sizeof(prior));
    int ok=real.query(real.user,name,now,out,e,c,current,p);
    if(ok){
        CHECK(out->defined==1&&!strcmp(out->classname,answer));
        ++accepted;
    }else CHECK(!memcmp(&prior,out,sizeof(prior)));
    return ok;
}
#include "controls.inc"
static void trial(int zero,int selected,int shift){
    GscSession *s;int ok;uint64_t id,generation;GscPlayerNativeHost p={NULL,player};
    origin=zero?0:1150;scenario=selected+shift*2+zero*4;calls=accepted=reads=releases=0;
    *error=0;map_live=validPlan=1;
    CHECK(snprintf(source,sizeof(source),
        "main(){wait .05;n=getWeaponClassname(\"%s\");if(n!=\"%s\"){z=0;bad=1/z;}level.result=n;wait .25;}",tag,answer)>0);
    CHECK((s=make())!=NULL);
    GscWeaponClassnameHost wrap={s,fetch};
    CHECK(gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
    CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
#if CANDIDATE
    if(selected)CHECK(gsc_session_select_game_weapon_classname(s,&wrap,error,sizeof(error)));
    else
#endif
    CHECK(gsc_session_select_weapon_classname(s,&wrap,error,sizeof(error)));
    CHECK(!gsc_session_select_weapon_classname(s,&wrap,error,sizeof(error)));
    *error=0;
    CHECK(gsc_session_prepare_program(s,"maps/session_probe.gsc",1,&id,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(s,id,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
    gameTime(origin);CHECK(gsc_session_start(s,id,origin,error,sizeof(error)));CHECK(!calls);
    for(int k=1;k<=2;k++){
        GscR237FrameView v;
        logical=k*50;physical=origin+logical;
        stamp=CANDIDATE&&selected?physical:logical;
        gameTime(physical+shift);
        CHECK(gsc_session_r237_frame_begin(s,id,physical,&generation,error,sizeof(error)));
        CHECK(gsc_session_r237_frame_view(s,id,&v)&&v.host_now_ms==logical&&v.vm_bucket_ms==logical-50);
        ok=gsc_session_r237_run_current_bucket(s,id,generation,error,sizeof(error));
        if(!ok)break;
        CHECK(gsc_session_r237_advance_exclusive(s,id,generation,error,sizeof(error)));
        if(k==1)CHECK(!calls);
    }
    printf("vm=%d origin=%d selected=%d shift=%d logical=%d bucket=%d stamp=%d calls=%d accepted=%d ok=%d %s\n",
        backend,origin,selected,shift,logical,logical-50,stamp,calls,accepted,ok,ok?"read":error);
    CHECK(logical==100&&calls==1);
    if(stamp==physical+shift){
        CHECK(ok&&accepted==1);
#if CANDIDATE
        if(selected&&!zero)CHECK(controls(s));
#endif
    }else CHECK(!ok&&!accepted&&strstr(error,"weapon classname refused: weapon classname requires stable loaded CW/current map/clock and owned strings"));
    CHECK(reads==releases&&gsc_session_destroy(s,error,sizeof(error)));
}
int main(void){
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);
    boot();real=*G_Cod1WeaponClassnameHost();
    for(backend=0;backend<2;backend++)
        for(int z=0;z<2;z++)for(int s=0;s<2;s++)for(int shift=0;shift<2;shift++)trial(z,s,shift);
    endMap();puts("PASS 16 Session clock comparisons");return 0;
}
