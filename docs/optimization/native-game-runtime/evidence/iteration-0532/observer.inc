static int delivered,accepted,verified,observing,windows,changed,foreign,repeated,stale;
static uint64_t previous,nonce;
static GscVehicleRead latest;
static int total,success,sinks,paths,contacts,copies,replays,expired,seen,edits,reference;
static float fl(unsigned n){float f;memcpy(&f,&n,4);return f;}
static unsigned bits(float f){unsigned n;memcpy(&n,&f,4);return n;}
static void settings(void){
 delivered=accepted=verified=observing=windows=changed=foreign=repeated=stale=0;
}
static void path_input(GscVehicleRow*r){
 /* Exercise the production controller on a straight two-node interval.
  * Feed only its resulting speed to the isolated script owner. */
 C1V14PathNode nodes[2]={0};
 C1V14Record input=r->record,staged;C1VC14Result v;
 C1V14Definition d=gscVehicleBank.definitions[0];
 C1VP14State init={0},state;
 d.engineSoundSpeed=200;
 for(int k=0;k<2;k++){
  C1V14PathNode*n=nodes+k;
  C1V14_NodeInit(n);n->id=(int16_t)k;n->speed=fl(sample->step[2]);n->lookahead=2;
  n->direction[0]=1;n->distance=10000;n->origin[0]=(float)(k*10000);n->next=k?-1:1;
 }
 assert(C1VP14_Init(nodes,2,0,&init,&state));
 memcpy(&input,&state,sizeof(state));input.nodeIndex=(int16_t)sample->step[1];
 input.speedMode=sample->step[0];input.targetSpeed=fl(sample->step[3]);input.speedAccel=fl(sample->step[4]);
 assert(C1VF14_Frame(nodes,2,&d,&input,1,0,fl(sample->raw),&staged,&v));
 if(bits(v.speed)!=sample->current||staged.speedMode!=sample->after){
  fprintf(stderr,"path mismatch id=%d speed=%x want=%x mode=%d want=%d\n",sample->id,bits(v.speed),sample->current,staged.speedMode,sample->after);abort();
 }
 r->currentSpeed=v.speed;++paths;
}
static int capture(void*u,const GscVehicleMethodRequest*q,char*err,size_t cap,int(*cur)(void*),void*p){
 /* Numeric sink only. Observe the VM's original float passing into
  * the next request, without applying a path operation. */
 assert(q->kind==GSC_VEHICLE_WAIT_SPEED&&q->owner.slot==144&&cur(p)&&sample->sinks==1);
 if(bits(q->values[0])!=sample->bits){
  fprintf(stderr,"transport id=%d got=%x expected=%x\n",sample->id,bits(q->values[0]),sample->bits);abort();
 }
 ++sinks;++verified;return 1;
}
int map_observe(void){
 if(!observing||!gscVehicleBusy)return 1;
 ++windows;++seen;
 int f=sample->fault;
 if(changed||!f||f>=25)return 1;
 if((f==17||f==18||f==19||f==20||f==22||f==23)&&windows!=reference)return 1;
 GscVehicleRow*r=gscVehicles;
 switch(f){
  case 1:case 18:level.time+=50;break;
  case 2:change_gen(144,1);break;
  case 3:++r->serial;break;
  case 4:case 20:++r->record.wheelSurface[sample->index];break;
  case 5:++g_entities[144].health;break;
  case 6:case 19:r->currentSpeed+=1;break;
  case 7:++r->program;break;
  case 8:gscVehicleBank.definitions[0].type=0;break;
  case 9:r->deleteAttempted=1;break;
  case 10:break;
  case 11:++gscVehicleBankEpoch;break;
  case 12:++r->topology.topologySerial;break;
  case 13:gscVehicleCancelled=1;break;
  case 14:change_gen(146,1);break;
  case 15:r->broken=1;break;
  case 16:r->record.definition=-1;break;
  case 17:r->committed=0;break;
  case 22:r->record.targetActive^=1;break;
  case 23:++r->record.wheelSurface[5];break;
  case 24:r->record.targetSpeed=7;break;
  default:abort();
 }
 ++changed;++edits;return f!=10;
}
static int observe(void*u,const GscVehicleRead*q,uint64_t call){
 GscVehicleRow*r=gscVehicles;
 GscVehicleMethodHost h=gscVehicleMethods;
 assert(q->program&&q->kind==sample->kind&&q->now_ms==0&&call>previous&&r->committed);
 assert(r->present&&r->program==q->program&&r->owner.slot==144&&r->owner.generation==3);
 assert(GscVehicleRef(&q->owner,&r->owner)&&!strcmp(q->wheel,sample->label));
 if(!delivered){
    assert(GscVehiclePrepared(r)&&r->record.soundEntities[0]==146&&r->record.soundEntities[1]==147);
    /* C47 is the only selected spawn. All other definition types here
     * are controlled read inputs, not evidence of another factory. */
    g_entities[144].health=sample->health;
    gscVehicleBank.definitions[0].type=(int16_t)sample->type;
    if(sample->kind==GSC_VEHICLE_SPEED_MPH){
        if(sample->path)path_input(r);else r->currentSpeed=fl(sample->raw);
        r->record.speed=88.5f;r->record.targetSpeed=77;
        r->record.localVelocity[0]=33;r->record.targetActive=1;
    }else{
        for(int i=0;i<6;i++)r->record.wheelSurface[i]=1+i;
        if(sample->index>=0){
            int32_t*dest=r->record.wheelSurface+sample->index;
            if(sample->contact){
                assert(C1V14_WheelContact(sample->type,sample->index,fl(sample->trace[2]),sample->trace[1],dest));
                assert(*dest==(int)sample->material);++contacts;
            }else *dest=(int32_t)sample->raw;
        }
    }
 }
 ++delivered;++total;
 latest=*q;nonce=call;
 assert(!h.read(h.user,&latest,call));++foreign;
 assert(!h.read(h.user,q,call+1));++foreign;
 assert(!gsc_session_vehicle_read_check(q,call,level.time));++foreign;
 GscVehicleReading invalid={0};
 assert(!gsc_session_vehicle_read_publish(q,call,level.time,&invalid));++foreign;
 if(previous){assert(!h.read(h.user,q,previous));++stale;++expired;}
 previous=call;copies+=4;
 if(sample->control==1)g_entities[144].classname="script_model";
 if(sample->control==2)r->committed=0;
 int f=sample->fault;
 if(f==21)return 1;
 if(f==25)((GscVehicleRead*)q)->wheel[0]='X';
 if(f==26)return h.read(h.user,q,call-1);
 if(f==27)gscVehicleBusy=1;
 if(f==28)r->record.speed=55;
 if(f==30)gscVehicleBank.definitions[0].type=2;
 GscVehicleRow saved=*r;
 int start=windows;
 observing=1;int ok=h.read(h.user,q,call);observing=0;
 if(f==25)*((GscVehicleRead*)q)=latest;
 if(f==27)gscVehicleBusy=0;
 if(ok!=sample->ok){
    fprintf(stderr,"host id=%d accepted=%d expected=%d windows=%d ref=%d changed=%d\n",sample->id,ok,sample->ok,windows,reference,changed);abort();
 }
 if(ok){
    ++accepted;++success;
    if(!reference)reference=windows-start;
    if(!f)assert(reference&&windows-start==reference);
 }
 if(!changed)assert(!memcmp(r,&saved,sizeof(saved)));
 if(f!=25&&f!=27){
    assert(!h.read(h.user,q,call));++repeated;++replays;
 }
 return ok;
}
int choose(GscSession*s,char*e,size_t cap){
 GscVehicleMethodHost methods={NULL,capture,observe};
 return gsc_session_select_vehicle_nodes(s,G_Cod1VehicleNodeHost(),e,cap)&&
        gsc_session_select_vehicle_spawn(s,&gscVehicleHost,e,cap)&&
        gsc_session_select_vehicle_methods(s,&methods,e,cap);
}
void verify(int rc){
 assert(rc==sample->ok&&built==1&&linked==1&&models==1);
 assert(delivered==sample->reads&&verified==sample->sinks&&foreign==4*delivered);
 assert(!gscVehicleBusy&&!gscVehicleMethods.read(NULL,&latest,nonce));
 assert(changed==((sample->fault>=1&&sample->fault<=20)||(sample->fault>=22&&sample->fault<=24)));
 printf("read kind=%d count=%d accepted=%d transported=%d foreign=%d stale=%d repeated=%d callbacks=%d injected=%d\n",
  sample->kind,delivered,accepted,verified,foreign,stale,repeated,windows,changed);
}
