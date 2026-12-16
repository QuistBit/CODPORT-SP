/* R237 current/exclusive: control script is synthetic. GAME provider sees
 * a real 199-node path and enforces physical time on all requests. */
#include "gsc_session.c"
#include "support.inc"
#include <limits.h>
void boot(void);
void reload(void);
void endMap(void);
void gameTime(int);
const GscVehicleNodeHost *G_Cod1VehicleNodeHost(void);
char ai[512],initScript[512];
void map_observe(void){}
static GscVehicleNodeHost real;
static int stamp,origin,logical,physical,queries,validations,fields;
static void checkTime(void*u,int now){
    GscSession *s=u;
    CHECK(s->busy&&s->view.logical_ms==logical&&s->view.last_host_ms==physical);
    CHECK(now==stamp);++calls;
}
static int fetch(void*u,const GscVehicleNodeQuery*q,GscVehicleNodeRef*out,size_t n,
        size_t*count,int*defined,char*e,size_t c,int(*current)(void*),void*p){
    int ok;checkTime(u,q->now_ms);++queries;
    ok=real.query(real.user,q,out,n,count,defined,e,c,current,p);
    if(ok){
        CHECK(*defined);
        if(queries==1)CHECK(*count==1&&out->index==104&&out->generation==1&&out->epoch);
        else if(queries==2){
            CHECK(*count==8);
            for(unsigned k=1;k<8;k++)CHECK(out[k].index>out[k-1].index);
        }else CHECK(queries==3&&!*count);
    }
    return ok;
}
static int confirm(void*u,const GscVehicleNodeRef*v,int now,int*alive,char*e,
        size_t c,int(*current)(void*),void*p){
    checkTime(u,now);++validations;return real.validate(real.user,v,now,alive,e,c,current,p);
}
static int inspect(void*u,const GscVehicleNodeRef*v,const char*k,int now,GscVehicleNodeField*out,
        char*e,size_t c,int(*current)(void*),void*p){
    int ok;checkTime(u,now);++fields;
    ok=real.read(real.user,v,k,now,out,e,c,current,p);
    if(ok)CHECK(out->kind==GSC_VEHICLE_VALUE_VECTOR);
    return ok;
}
static int controls(GscSession *);
static void trial(int zero,int selected,int shift){
    GscSession *s;int ok;uint64_t id,generation;GscPlayerNativeHost p={NULL,player};
    origin=zero?0:1150;scenario=selected+shift*2+zero*4;calls=queries=fields=validations=reads=releases=0;
    *error=0;map_live=validPlan=1;
    strcpy(source,"main(){wait .05;n=getvehiclenode(\"player plane\",\"targetname\");"
        "a=n.origin;arr=getvehiclenodearray(\"airplane\",\"targetname\");"
        "b=arr[7].angles;m=getvehiclenode(\"absent\",\"targetname\");if(isdefined(m)){v=0;bad=1/v;}"
        "level.a=a;level.b=b;wait .25;}");
    CHECK((s=make())!=NULL);
    GscVehicleNodeHost wrap={s,fetch,confirm,inspect};
    CHECK(gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
    CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
#if CANDIDATE
    if(selected)CHECK(gsc_session_select_game_vehicle_nodes(s,&wrap,error,sizeof(error)));
    else
#endif
    CHECK(gsc_session_select_vehicle_nodes(s,&wrap,error,sizeof(error)));
    CHECK(!gsc_session_select_vehicle_nodes(s,&wrap,error,sizeof(error)));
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
    printf("vm=%d origin=%d selected=%d shift=%d stamp=%d q=%d v=%d r=%d ok=%d %s\n",
        backend,origin,selected,shift,stamp,queries,validations,fields,ok,error);
    if(stamp==physical+shift){
        CHECK(ok&&queries==3&&validations>=18&&fields==2);
#if CANDIDATE
        if(selected&&!zero)CHECK(controls(s));
#endif
    }else CHECK(!ok&&queries==1&&!fields&&!validations&&strstr(error,"node query refused: host callback failed"));
    CHECK(reads==releases&&gsc_session_destroy(s,error,sizeof(error)));
}
#include "controls.inc"
int main(void){
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);
    boot();real=*G_Cod1VehicleNodeHost();
    for(backend=0;backend<2;backend++)
        for(int z=0;z<2;z++)for(int s=0;s<2;s++)for(int shift=0;shift<2;shift++)trial(z,s,shift);
    endMap();puts("PASS 16 Session clock comparisons");return 0;
}
