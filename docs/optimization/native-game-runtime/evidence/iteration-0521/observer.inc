static int delivered,copied,repeated;
static int (*lastCurrent)(void*);
static void *lastContext;
static GscVehicleMethodRequest last;
static C1V14Record initial;
static int fake(void*p){return 1;}
static int observe(void*u,const GscVehicleMethodRequest*q,char*error,size_t cap,int(*cur)(void*),void*p){
    assert(++delivered==1&&cur(p)&&q->kind==sample->kind&&q->program&&q->now_ms==0);
    GscVehicleRow *r=gscVehicles;
    gentity_t *e=g_entities+144;
    assert(r->present&&r->committed&&r->program==q->program&&r->owner.slot==144&&r->owner.generation==3);
    assert(GscVehiclePrepared(r)&&r->record.soundEntities[0]==146&&r->record.soundEntities[1]==147);
    assert(r->record.targetEntity==2047&&!r->target.epoch&&r->record.enabled);
    assert(GscVehicleRef(&q->owner,&r->owner));
    if(q->kind==10&&q->bad!=1)assert(q->target.slot==sample->target&&G_Cod1EntitySameAllocation(&q->target));
    e->health=sample->health;
    for(int k=0;k<6;k++)r->record.values190[k]=(float)(11+k);
    if(q->kind==7)r->record.enabled=0;
    initial=r->record;
    lastCurrent=cur;lastContext=p;last=*q;
    GscVehicleMethodHost h=gscVehicleMethods;
    assert(!h.invoke(h.user,&last,error,cap,cur,p));++copied;
    assert(!h.invoke(h.user,q,error,cap,fake,p));++copied;
    assert(!memcmp(&initial,&r->record,sizeof(initial)));
    switch(sample->fault){
        case 1:e->classname="script_model";break;
        case 2:r->committed=0;break;
        case 3:gscVehicleBankEpoch++;break;
        case 4:r->deleteAttempted=1;break;
        case 5:change_gen(145,1);break;
        case 6:change_gen(144,1);break;
        case 7:r->topology.topologySerial=0;break;
        case 8:((GscVehicleMethodRequest*)q)->point[2]=16;break;
        case 9:return 1;
        case 10:return h.invoke(h.user,q,error,cap,fake,p);
        case 11:gscVehicleBusy=1;break;
        case 12:change_gen(146,1);break;
    }
    int ok=h.invoke(h.user,q,error,cap,cur,p);
    if(sample->fault==8){assert(!ok&&!cur(p));*((GscVehicleMethodRequest*)q)=last;}
    if(sample->fault==11){assert(!ok&&gscVehicleCancelled);gscVehicleBusy=gscVehicleCancelled=0;}
    assert(ok==sample->ok);
    if(!sample->fault){
        assert(!h.invoke(h.user,q,error,cap,cur,p));++repeated;
    }
    return ok;
}
int choose(GscSession*s,char*e,size_t cap){
    GscVehicleMethodHost methods={NULL,observe};
    return gsc_session_select_vehicle_nodes(s,G_Cod1VehicleNodeHost(),e,cap)&&
        gsc_session_select_vehicle_spawn(s,&gscVehicleHost,e,cap)&&
        gsc_session_select_vehicle_methods(s,&methods,e,cap);
}
void verify(int result){
    assert(delivered==1&&!lastCurrent(lastContext)&&!gsc_session_vehicle_claim(&last,lastCurrent,lastContext));
    assert(result==sample->ok&&built==1&&linked==1&&models==1);
    GscVehicleRow *r=gscVehicles;C1V14Record control=initial;
    if(sample->id<100){
        memcpy(&control.targetActive,sample->after,32);
        memcpy(&control.enabled,sample->after+8,4);
    }
    assert(!memcmp(&control,&r->record,sizeof(control)));
    if(control.targetEntity!=2047){
        assert(r->target.epoch==77&&G_Cod1EntitySameAllocation(&r->target));
        assert((int)r->target.slot==control.targetEntity);
    }else assert(!r->target.epoch);
    if(sample->health&&sample->fault==0)assert(!GscVehiclePrepared(r));
}
