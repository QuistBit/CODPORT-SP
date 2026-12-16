#if CANDIDATE
/* Isolated calls after an actual successful VM dispatch. Deliver canaries
 * to all three bindings and alter only the test Session or mock callback. */
static int fault,checks,sent;
static void change(GscSession*s,int(*cur)(void*),void*p){
    ++sent;
    switch(fault){
    case 1:s->abort_requested=1;break;
    case 2:s->view.session_id++;break;
    case 3:s->view.logical_ms--;break;
    case 4:s->view.last_host_ms--;break;
    case 5:s->view.origin_host_ms++;break;
    case 6:s->vehicle_nodes.user=NULL;break;
    case 7:s->vehicle_node_host_time=0;break;
    case 8:s->vehicle_nodes.read=NULL;break;
    case 9:s->runtime=NULL;break;
    case 10:s->busy=0;break;
    case 11:s->view.session_id++;CHECK(!cur(p));s->view.session_id--;break;
    }
}
static int decline(void*p){++checks;return fault!=12||checks!=2;}
static int qx(void*u,const GscVehicleNodeQuery*q,GscVehicleNodeRef*out,size_t n,
        size_t*count,int*defined,char*e,size_t c,int(*cur)(void*),void*p){
    CHECK(q->now_ms==physical&&n==2);
    *count=fault==13?3:1;*defined=fault==14?0:1;*out=(GscVehicleNodeRef){25,104,1};
    if(fault==15)((GscVehicleNodeQuery*)q)->now_ms++;
    change(u,cur,p);return fault==16?2:1;
}
static int vx(void*u,const GscVehicleNodeRef*v,int now,int*alive,char*e,
        size_t c,int(*cur)(void*),void*p){
    CHECK(now==physical);*alive=fault==13?2:1;
    if(fault==14)((GscVehicleNodeRef*)v)->epoch++;
    if(fault==15)((GscVehicleNodeRef*)v)->generation++;
    change(u,cur,p);return fault==16?0:1;
}
static int rx(void*u,const GscVehicleNodeRef*v,const char*k,int now,GscVehicleNodeField*out,
        char*e,size_t c,int(*cur)(void*),void*p){
    CHECK(now==physical);out->kind=GSC_VEHICLE_VALUE_VECTOR;out->vector[0]=42;
    if(fault==13)((char*)k)[0]='_';
    if(fault==14)((GscVehicleNodeRef*)v)->index++;
    if(fault==15)((GscVehicleNodeRef*)v)->generation++;
    change(u,cur,p);return fault==16?-1:1;
}
static int controls(GscSession*s){
    const GscVehicleNodeHost before=s->vehicle_nodes;
    int passed=0;
    CHECK(!s->busy&&s->view.logical_ms==100&&s->view.last_host_ms==1250);
    for(fault=0;fault<=18;++fault)for(int op=0;op<3;op++){
        GscRuntime *runtime=s->runtime;
        uint64_t id=s->view.session_id;
        char e[256]={0};int now=logical-(fault==17),ok,b=-7;
        GscVehicleNodeQuery q={0};size_t count=77;
        GscVehicleNodeRef v={25,104,1},out[2],keep[2];
        GscVehicleNodeField x,y;
        memset(&x,0x33,sizeof(x));memcpy(&y,&x,sizeof(x));
        memset(out,0x55,sizeof(out));memcpy(keep,out,sizeof(keep));
        sent=checks=0;
        s->busy=1;s->vehicle_nodes=(GscVehicleNodeHost){s,qx,vx,rx};
        if(fault==18){
            s->view.origin_host_ms+=4294967296LL;
            s->view.last_host_ms+=4294967296LL;
        }
        q.now_ms=now;
        if(!op)ok=session_vehicle_node_query(s,&q,out,2,&count,&b,e,sizeof(e),decline,s);
        else if(op==1)ok=session_vehicle_node_validate(s,&v,now,&b,e,sizeof(e),decline,s);
        else ok=session_vehicle_node_read(s,&v,"origin",now,&x,e,sizeof(e),decline,s);
        CHECK(sent==(fault<17)&&ok==!fault&&v.epoch==25&&v.index==104&&v.generation==1&&q.now_ms==now);
        if(fault){
            CHECK(b==-7&&count==77&&!memcmp(out,keep,sizeof(out))&&!memcmp(&x,&y,sizeof(x)));++passed;
        }else if(!op)CHECK(b==1&&count==1&&out->index==104);
        else if(op==1)CHECK(b==1);
        else CHECK(x.kind==GSC_VEHICLE_VALUE_VECTOR&&x.vector[0]==42);
        s->runtime=runtime;s->view.session_id=id;s->abort_requested=s->busy=0;
        s->view.logical_ms=logical;s->view.last_host_ms=physical;s->view.origin_host_ms=origin;
        s->vehicle_node_host_time=1;s->vehicle_nodes=before;
    }
    printf("vm=%d isolated positive=3 refused=%d publication=0\n",backend,passed);
    return passed==54;
}
#else
static int controls(GscSession *s){return 0;}
#endif
