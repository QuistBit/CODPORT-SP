/* GAME vehicle methods and current wheel contacts. */
typedef struct {
 GscVehicleMethodRequest q;const GscVehicleMethodRequest*input;
 GscVehicleRow*row,expected;cod1VehiclePathLease_t graph;
 int time,health;uint64_t epoch;int(*current)(void*);void*context;
} GscVehicleMethodLease;
static int GscVehicleMethodBase(const GscVehicleMethodLease*l){
 return gscVehicleBusy&&!gscVehicleCancelled&&level.time==l->time&&G_Cod1EntityMapEpoch()==l->epoch&&
 !level.spawning&&!level.restarted&&!memcmp(l->input,&l->q,sizeof(l->q))&&!memcmp(l->row,&l->expected,sizeof(l->expected))&&
 GscVehiclePreparedAtHealth(l->row,l->health)&&
 (l->q.kind<GSC_VEHICLE_ENGINE_ON||(l->epoch==gscVehicleBankEpoch&&l->epoch&&
  g_gametype.integer==GT_SINGLE_PLAYER&&G_Cod1MapEntities()&&
  l->row->record.entity==(int)l->q.owner.slot&&!l->row->deleteAttempted))&&
 (!l->graph.epoch||(l->q.kind==GSC_VEHICLE_SWITCH_NODE?
    G_Cod1VehiclePathCurrent(&l->graph,l->q.switch_nodes)&&
    G_Cod1VehiclePathCurrent(&l->graph,l->q.switch_nodes+1):
    G_Cod1VehiclePathCurrent(&l->graph,(l->q.kind==1||l->q.kind==3)?&l->q.node:NULL)));
}
static int GscVehicleMethodCurrent(GscVehicleMethodLease*l){return GscVehicleMethodBase(l)&&l->current(l->context)==1&&GscVehicleMethodBase(l);}
#include "../bg_cod1_vehicle_ground14.h"
static int GscVehicleWheelTags(GscVehicleMethodLease*l){
 const GscVehicleRow*r=&l->expected;
 unsigned index=(unsigned)r->record.definition;
 return GscVehicleMethodCurrent(l)&&index<gscVehicleBank.count&&index<C1V14_DEFINITIONS&&
        C1V14_TagsValid(gscVehicleBank.definitions[index].type,r->topology.boneCount,r->record.tags);
}
/* Every read comes from the current allocation, including after an
 * ordinary vehicle deletion followed by reuse of the previous slot. */
int G_Cod1VehicleScriptSnapshot(const GscEntityRef *ref,GscTreeModel *out,float *speed){
    GscTreeModel value={0};
    GscVehicleRow *r;
    if (!ref || !out || !gscVehicleBankEpoch || gscVehicleBusy ||
        ref->epoch!=gscVehicleBankEpoch || GscVehiclePrivate(out,sizeof(*out)) ||
        C1V14_Overlap(ref,sizeof(*ref),out,sizeof(*out))) return 0;
    if (speed && (GscVehiclePrivate(speed,sizeof(*speed)) ||
                  C1V14_Overlap(ref,sizeof(*ref),speed,sizeof(*speed)) ||
                  C1V14_Overlap(out,sizeof(*out),speed,sizeof(*speed)))) return 0;
    r=GscVehicleFind(ref);
    if (!r || r->deleteAttempted || !GscVehicleCommitted(r,ref,r->serial) ||
        !GscVehiclePrepared(r)) return 0;
    if (speed && !isfinite(r->currentSpeed)) return 0;
    value.key=GscVehicleKey(r);
    value.topology=r->topology.topologySerial;
    value.revision=r->treeRevision;
    /* The field uses game units per second. Only getSpeedMPH converts it. */
    if (speed) *speed=r->currentSpeed;
    *out=value;
    return 1;
}
/* Native entity fields 15/36, GAME 38aa0 and 41750 (E0545).
 * Only the health setter changes the live hull. Impact damage itself
 * must not replace the script maximum or bypass the damage dispatcher. */
int G_Cod1VehicleScriptHealth(const GscEntityRef *input,int maximum,
        GscStringCastValue *out,const GscStringCastValue *write,
        int (*current)(void *),void *context){
    GscEntityRef ref;
    GscVehicleRow *r;
    GscTreeModel model;
    GscStringCastValue copied={0};
    gentity_t *entity;
    int now,health,limit,desired=0,warn,ok=0;
    uint64_t serial;
    const void *value=write?write:out;
    if(gscVehicleBusy){gscVehicleCancelled=1;return 0;}
    if(!input||!current||(maximum!=0&&maximum!=1)||(!out==!write)||
       GscVehiclePrivate(input,sizeof(*input))||GscVehiclePrivate(value,sizeof(copied))||
       C1V14_Overlap(input,sizeof(*input),value,sizeof(copied)))return 0;
    ref=*input;
    if(write){
        copied=*write;
        if(copied.type==5)desired=copied.integer;
        else if(copied.type==4&&isfinite(copied.number)&&
                copied.number>=-2147483648.0&&copied.number<2147483648.0)
            desired=(int32_t)copied.number;
        else return 0;
        if(!maximum&&desired<=0)return 0;
    }
    if(!G_Cod1VehicleScriptSnapshot(&ref,&model,NULL)||!(r=GscVehicleFind(&ref)))return 0;
    entity=g_entities+ref.slot;now=level.time;serial=r->serial;
    health=entity->health;limit=r->maxHealth;
    warn=write&&!maximum&&health<=0&&limit!=0;
    gscVehicleBusy=1;gscVehicleCancelled=0;
    for(;;){
        if(current(context)!=1||!gscVehicleBusy||gscVehicleCancelled||level.time!=now||
           gscVehicleBankEpoch!=ref.epoch||memcmp(&ref,input,sizeof(ref))||
           (write&&memcmp(&copied,write,sizeof(copied)))||
           !GscVehicleCommitted(r,&ref,serial)||r->deleteAttempted||
           r->treeRevision!=model.revision||r->topology.topologySerial!=model.topology||
           !GscVehiclePrepared(r)||entity->health!=health||r->maxHealth!=limit)break;
        if(warn==1){
            G_Printf("^2Cannot set health on dead entities (health %i, max %i, ent %u)\n",
                     health,limit,(unsigned)ref.slot);
            warn=2;
            continue;
        }
        if(out){
            copied.type=5;copied.integer=maximum?limit:health;*out=copied;
        }else if(write&&!warn){
            r->maxHealth=desired;
            if(!maximum)entity->health=desired;
        }
        ok=1;break;
    }
    gscVehicleBusy=0;return ok;
}
int G_Cod1VehicleScriptTree(const GscEntityRef *ref,GscTreeModel *out){
    return G_Cod1VehicleScriptSnapshot(ref,out,NULL);
}
static int GscVehicleDObjTag(const GscVehicleRow *r,const char *name,int index,
                            cod1ScriptTagResult_t *out){
    cod1ScriptTagRequest_t q={0},expected;
    cod1ScriptTagResult_t result={0};
    int status;
    if (index< -1 || index>=(int)r->topology.boneCount || !name || !*name ||
        strlen(name)>=sizeof(q.name) || strlen(r->model)>=sizeof(q.model.path)) return 0;
    q.version=COD1_SCRIPT_TAG_API;q.bytes=sizeof(q);
    q.model.version=COD1_TREE_API;q.model.bytes=sizeof(q.model);
    q.model.gameTime=level.time;q.model.key=GscVehicleKey(r);
    q.model.topology=r->topology.topologySerial;q.model.expected=r->treeRevision;
    q.model.modelIndex=r->modelIndex;
    strcpy(q.model.path,r->model);
    q.space=r->treeSpace;q.cursor=r->treeCursor;q.expectedIndex=index;
    strcpy(q.name,name);expected=q;
    status=trap_Cod1DObjScriptTag(&q,&result);
    if (level.time!=q.model.gameTime || memcmp(&q,&expected,sizeof(q)) ||
        result.version!=q.version || result.bytes!=sizeof(result) || !result.frame ||
        result.topology!=q.model.topology || result.revision!=q.model.expected) return 0;
    if (index==-1 && status==COD1_DOBJ_TAG_ABSENT && result.index==-1 && !result.hasMatrix)
        return -1;
    if (status!=COD1_DOBJ_OK || result.index<0 || result.index>=(int)r->topology.boneCount ||
        (index>=0 && result.index!=index) || result.hasMatrix!=(unsigned)(index>=0)) return 0;
    *out=result;
    return 1;
}
int G_Cod1VehicleScriptTag(const GscEntityRef *ref,const GscTreeModel *model,
                          const char *name,int index,cod1ScriptTagResult_t *out){
    GscTreeModel live;
    GscVehicleRow copy,*r;
    cod1ScriptTagResult_t result={0};
    int status;
    if (!model || !out || GscVehiclePrivate(out,sizeof(*out)) ||
        !G_Cod1VehicleScriptTree(ref,&live) || memcmp(model,&live,sizeof(live))) return 0;
    r=GscVehicleFind(ref);
    if (!r) return 0;
    copy=*r;
    status=GscVehicleDObjTag(&copy,name,index,&result);
    if (!status || !G_Cod1VehicleScriptTree(ref,&live) || memcmp(model,&live,sizeof(live)) ||
        memcmp(r,&copy,sizeof(copy))) return 0;
    if (status==1) *out=result;
    return status;
}
static int GscVehicleWheelOffset(GscVehicleMethodLease*l,unsigned wheel,float out[3]){
    cod1ScriptTagResult_t result={0};
    const GscVehicleRow *r=&l->expected;
    unsigned tag=C1VT14_WHEEL+wheel;
    if (wheel>=6 || !GscVehicleMethodCurrent(l) || r->record.tags[tag]<0 ||
        GscVehicleDObjTag(r,gscVehicleTagName[tag],r->record.tags[tag],&result)!=1 ||
        !GscVehicleMethodCurrent(l)) return 0;
    VectorCopy(result.matrix[3],out);
    return isfinite(out[0]) && isfinite(out[1]) && isfinite(out[2]);
}
static int GscVehicleGround(GscVehicleMethodLease*l,C1V14Record *v,int initial){
    const C1V14Definition *d;
    vec3_t axis[3],points[6],angles;
    unsigned count;
    float height;
    int driven;
    if(!l||!v||(unsigned)v->definition>=gscVehicleBank.count||
       (unsigned)v->definition>=C1V14_DEFINITIONS||v->definition!=l->expected.record.definition||
       v->entity!=l->expected.record.entity)return 0;
    d=gscVehicleBank.definitions+v->definition;
    if (d->type==2 || d->type==3 || d->type==4) return 1;
    count=(unsigned)C1V14_Wheels(d->type);
    if (!count) return 0;
    driven=l->expected.mode==2;
    AnglesToAxis(v->angles,axis);
    for (unsigned i=0;i<count;i++) {
        cod1SpatialTraceQuery_t q={0},expected;
        trace_t trace={0};
        vec3_t local;
        int status;
        if (!GscVehicleWheelOffset(l,i,local)) return 0;
        q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
        q.passEntity[0]=v->entity;q.passEntity[1]=ENTITYNUM_NONE;q.contentsMask=driven?0x10211:0x211;
        for (unsigned j=0;j<3;j++) {
            float base=j==2?v->oldOrigin[j]:v->origin[j];
            q.start[j]=q.end[j]=(float)((double)axis[0][j]*local[0]+(double)axis[2][j]*local[2]+
                                       (double)axis[1][j]*local[1]+base);
        }
        q.start[2]+=64;q.end[2]-=256;expected=q;
        status=trap_Cod1SpatialPointTrace(&q,&trace);
        if (!GscVehicleMethodCurrent(l) || memcmp(&q,&expected,sizeof(q)) || status!=COD1_SPATIAL_OK ||
            !C1VW14_Contact(v,d->type,i,!initial,trace.fraction<1?trace.endpos:q.end,
                            trace.fraction,(uint32_t)trace.surfaceFlags,points[i])) return 0;
    }
    if (!C1VW14_Plane(points,d->type,d->suspensionTravel,v->origin,axis,&height)) return 0;
    AxisToAngles(axis,angles);
    /* GAME 3C830 leaves the Z already supplied by driver movement. */
    return C1VW14_Settle(v,angles,driven?v->origin[2]:height,initial);
}
static int GscVehicleMethodPublish(GscVehicleMethodLease*l,const C1V14Record*record){
 gentity_t*e;unsigned i;int changed=0;GscVehicleRow*r=l->row;
 if(!GscVehicleMethodCurrent(l))return 0;e=g_entities+r->owner.slot;
 for(i=0;i<3;i++)if(e->r.currentOrigin[i]!=record->origin[i]||e->s.pos.trBase[i]!=record->origin[i]||e->r.currentAngles[i]!=record->angles[i]||e->s.apos.trBase[i]!=record->angles[i])changed=1;
 if(r->fieldOriginActive){
  /* Restore interpolation even when the new path starts at exactly the
   * position just written by the script. Publish sound children here. */
  changed=1;
  r->fieldOriginActive=0;
  memset(r->fieldOrigin,0,sizeof(r->fieldOrigin));
 }
 r->record=*record;
 if(changed){G_SetOrigin(e,r->record.origin);G_SetAngle(e,r->record.angles);e->s.pos.trType=e->s.apos.trType=TR_INTERPOLATE;}
 l->expected=*r;
 if(!changed)return GscVehicleMethodCurrent(l);
 trap_LinkEntity(e);if(!GscVehicleMethodCurrent(l))return 0;
 for(i=0;i<2;i++)if(r->children[i].epoch){
  GscEntityRef owner=r->children[i];e=g_entities+owner.slot;
  if(!GscVehicleMethodCurrent(l)||!G_Cod1EntitySameAllocation(&owner))return 0;
  G_SetOrigin(e,r->record.origin);G_SetAngle(e,r->record.angles);e->s.pos.trType=e->s.apos.trType=TR_INTERPOLATE;
  memcpy(r->childOrigin[i],r->record.origin,12);memcpy(r->childAngles[i],r->record.angles,12);r->childLinked[i]=1;l->expected=*r;
  trap_LinkEntity(e);
  if(!GscVehicleMethodCurrent(l)||!G_Cod1EntitySameAllocation(&owner)||!e->r.linked||memcmp(e->r.currentOrigin,r->record.origin,12)||memcmp(e->r.currentAngles,r->record.angles,12))return 0;
 }
 return 1;
}
/* 40540/40560 and 40580/40620/40700 write only vehicle-owned state.
 * Helper links, trajectory, pose and event publication belong to other phases.
 * No host callbacks between the last authorization and these writes. */
/* Only the outgoing switch command can change the two private nodes.
 * A subsequent attach overwrites both, as on the original path. */
static int GscVehicleSwitch(GscVehicleMethodLease *l,char *error,size_t cap){
 const GscVehicleNodeRef *nodes=l->q.switch_nodes;
 GscVehicleRow *r=l->row;
 C1V14Record next;
 if(!G_Cod1VehiclePathCopy(nodes,gscVehicleGraph,GSC_VEHICLE_NODE_CAPACITY,&l->graph)||
    !GscVehicleMethodCurrent(l)||
    (r->pathLease.epoch&&!G_Cod1VehiclePathCurrent(&r->pathLease,nodes+1))){
    GscTestError(error,cap,"setSwitchNode requires two nodes from the current graph");return 0;
 }
 if(r->mode>1){
    GscTestError(error,cap,"vehicle cannot change paths while in use");return 0;
 }
 if(!C1VP14_SetSwitch(gscVehicleGraph,l->graph.count,(int)nodes[0].index,(int)nodes[1].index,
                      &r->record,&next)||!GscVehicleMethodCurrent(l)){
    GscTestError(error,cap,"vehicle path switch lost the source row or owner");return 0;
 }
 r->record=next;
 return 1;
}
static int GscVehicleControl(GscVehicleMethodLease *l,char *error,size_t cap){
    const GscVehicleMethodRequest *q=&l->q;
    GscVehicleRow *r=l->row;
    C1V14Record *v=&r->record;
    int target=q->kind==GSC_VEHICLE_TARGET_ENTITY;
    int clear=q->kind==GSC_VEHICLE_TARGET_CLEAR;
    if(q->kind==GSC_VEHICLE_COMPASS_ADD||q->kind==GSC_VEHICLE_COMPASS_REMOVE){
        /* 40500/40520. Selection of visible tanks happens in the compass collector. */
        v->onCompass=q->kind==GSC_VEHICLE_COMPASS_ADD;
        return 1;
    }
    if(q->kind==GSC_VEHICLE_USABLE||q->kind==GSC_VEHICLE_UNUSABLE){
        gentity_t *e=g_entities+r->owner.slot;
        int enable=q->kind==GSC_VEHICLE_USABLE;
        if(!enable&&r->driver.epoch){
            GscTestError(error,cap,"cannot disable an occupied vehicle");return 0;
        }
        /* The native switch has no relink, notification or use callback. */
        r->spawnFlags=(r->spawnFlags&~1)|enable;
        e->spawnflags=r->spawnFlags;e->r.contents=GscVehicleContents(r->spawnFlags);
        return 1;
    }
    if(q->kind==GSC_VEHICLE_SWITCH_NODE)return GscVehicleSwitch(l,error,cap);
    if(q->kind==GSC_VEHICLE_JOLT_BODY){
        C1V14Jolt impulse;unsigned index=(unsigned)v->definition;
        if(index>=gscVehicleBank.count||gscVehicleBank.count>C1V14_DEFINITIONS||
           !C1VF14_Jolt(gscVehicleBank.definitions+index,v,r->currentSpeed,q->impact,q->intensity,
                         q->speedFraction,q->deceleration,&impulse)||!GscVehicleMethodCurrent(l)){
            GscTestError(error,cap,"joltBody lost the vehicle definition, impact or owner");return 0;
        }
        v->jolt=impulse;
        return 1;
    }
    if(q->kind==GSC_VEHICLE_ENGINE_ON||q->kind==GSC_VEHICLE_ENGINE_OFF){
        v->enabled=(q->kind==GSC_VEHICLE_ENGINE_ON);
        return 1;
    }
    if(!clear&&l->health<=0){GscTestError(error,cap,"vehicle target requires positive health");return 0;}
    if(target&&(q->bad==1||!G_Cod1EntitySameAllocation(&q->target)||q->target.slot>=2047)){
        GscTestError(error,cap,"invalid vehicle target entity");return 0;
    }
    v->targetActive=!clear;
    v->targetEntity=target?(int)q->target.slot:2047;
    if(target)r->target=q->target;
    else memset(&r->target,0,sizeof(r->target));
    if(q->bad){GscTestError(error,cap,"invalid vehicle target vector");return 0;}
    if(target||clear){
        memset(v->values190,0,3*sizeof(float));
        if(target)memcpy(v->values190+3,q->point,3*sizeof(float));
        else memset(v->values190+3,0,3*sizeof(float));
    }else{
        v->values190[0]=q->point[0];v->values190[1]=q->point[1];
        memset(v->values190+3,0,3*sizeof(float));v->values190[2]=q->point[2];
    }
    return 1;
}
static int GscVehicleMethod(void*u,const GscVehicleMethodRequest*input,char*error,size_t cap,int(*current)(void*),void*context){
 GscVehicleMethodLease l;GscVehicleRow*r;C1V14Record staged;unsigned mode,count=0;int ok=0;(void)u;
 if(gscVehicleBusy){gscVehicleCancelled=1;return 0;}
 if(!input||!current||(cap&&!error)||GscVehiclePrivate(input,sizeof(*input))||GscVehiclePrivate(error,cap)||C1V14_Overlap(input,sizeof(*input),error,cap))return 0;
 memset(&l,0,sizeof(l));l.q=*input;l.input=input;l.current=current;l.context=context;l.time=level.time;l.epoch=G_Cod1EntityMapEpoch();
 r=GscVehicleFind(&l.q.owner);if(!r||!r->committed||r->freeing||r->broken||r->program!=l.q.program||l.q.kind<1||
    (l.q.kind>GSC_VEHICLE_TARGET_CLEAR&&
     (l.q.kind<GSC_VEHICLE_SWITCH_NODE||l.q.kind>GSC_VEHICLE_UNUSABLE)&&
     l.q.kind!=GSC_VEHICLE_COMPASS_ADD&&l.q.kind!=GSC_VEHICLE_COMPASS_REMOVE))return 0;
 if(l.q.kind>=GSC_VEHICLE_ENGINE_ON){
  if(!G_Cod1EntitySameAllocation(&l.q.owner)||!gsc_session_vehicle_claim(input,current,context))return 0;
 }
 l.health=GscVehicleHealth(r);
 if(!GscVehiclePreparedAtHealth(r,l.health))return 0;
 l.row=r;l.expected=*r;gscVehicleBusy=1;gscVehicleCancelled=0;
 if(!GscVehicleMethodCurrent(&l))goto done;
 if(l.q.kind>=GSC_VEHICLE_ENGINE_ON){
  ok=GscVehicleControl(&l,error,cap);
  gscVehicleBusy=0;return ok;
 }
 if(l.q.kind==1||l.q.kind==3){
  if(!G_Cod1VehiclePathCopy(&l.q.node,gscVehicleGraph,GSC_VEHICLE_NODE_CAPACITY,&l.graph)||!GscVehicleMethodCurrent(&l))goto done;count=l.graph.count;
 }else if(l.q.kind==2){l.graph=r->pathLease;if(!G_Cod1VehiclePathCurrent(&l.graph,NULL)||!GscVehicleMethodCurrent(&l))goto done;count=l.graph.count;}
 if(!C1VM14_Apply(&r->record,r->mode,l.q.kind,gscVehicleGraph,count,(int)l.q.node.index,l.q.values[0],l.q.values[1],&staged,&mode))goto done;
 if(l.q.kind==1){
  if(!GscVehicleWheelTags(&l)||!GscVehicleGround(&l,&staged,1)||!GscVehicleMethodPublish(&l,&staged))goto done;
  r->pathLease=l.graph;l.expected=*r;
 }else{r->record=staged;r->mode=mode;l.expected=*r;}
 ok=GscVehicleMethodCurrent(&l);
done:
 /* A failed world callback is terminal for this exact owner. Never adopt
  * the state supplied by that callback as a new expected allocation/pose. */
 if(!ok&&GscVehicleSameRow(r,&l.expected))r->broken=1;
 gscVehicleBusy=0;if(!ok)GscTestError(error,cap,"vehicle method owner/path/topology boundary refused");return ok;
}
/* An observation is not a controller operation. Snapshot only the queried
 * value and placement, revalidate the physical body across the last external
 * checks. Never adopt a controller or substitute a wheel for a different type. */
typedef struct {
 uint64_t serial,topology,bank,driverLife,driverBinding;
 int definition,type,health,model,wheel;
 uint32_t raw;
 GscEntityRef driver;
} GscVehicleSample;
static int GscVehicleSeatProof(const GscVehicleRow *,uint64_t *,uint64_t *);
static int GscVehicleReloadDriver(const GscVehicleRow*,int,GscEntityRef*,uint64_t*);
static int GscVehicleSampleRead(const GscVehicleRead*q,GscVehicleRow*r,GscVehicleSample*out){
 int index;
 if(!r||!gscVehicleBusy||gscVehicleCancelled||!q->program||r->program!=q->program||
    !r->serial||!GscVehicleCommitted(r,&q->owner,r->serial)||r->deleteAttempted||
    r->record.entity!=(int)q->owner.slot||q->owner.epoch!=gscVehicleBankEpoch||
    gscVehicleBankEpoch!=G_Cod1EntityMapEpoch()||level.spawning||level.restarted||
    g_gametype.integer!=GT_SINGLE_PLAYER||!G_Cod1MapEntities()||!G_Cod1EntitySameAllocation(&q->owner))return 0;
 out->health=g_entities[q->owner.slot].health;
 if(!GscVehiclePreparedAtHealth(r,out->health))return 0;
 index=r->record.definition;
 if(index<0||index>=C1V14_DEFINITIONS||(unsigned)index>=gscVehicleBank.count||
    gscVehicleBank.count>C1V14_DEFINITIONS)return 0;
 out->serial=r->serial;out->topology=r->topology.topologySerial;
 out->bank=gscVehicleBankEpoch;out->model=r->modelIndex;
 out->definition=index;out->type=gscVehicleBank.definitions[index].type;
 if((q->kind==GSC_VEHICLE_TURRET_READY||q->kind==GSC_VEHICLE_GET_OWNER)&&
    !GscVehicleSeatProof(r,&out->driverLife,&out->driverBinding))return 0;
 if(q->kind==GSC_VEHICLE_TURRET_READY){
  /* 40D10 requires player control. Compare the signed countdown only
   * after the second sample, even if both values imply "ready". */
  if(r->mode!=2)return 0;
  if(r->driver.epoch)out->driver=r->driver;
  else if(!GscVehicleReloadDriver(r,out->health,&out->driver,&out->driverLife))return 0;
  memcpy(&out->raw,&r->record.fireTime,4);
  return 1;
 }
 if(q->kind==GSC_VEHICLE_GET_OWNER){
  /* 40440 returns undefined for the empty seat. */
  out->driver=r->driver;
  return 1;
 }
 if(q->kind==GSC_VEHICLE_SPEED_MPH){
  memcpy(&out->raw,&r->currentSpeed,4);
  return (out->raw&0x7fffffffu)<0x7f800000u;
 }
 if(q->kind!=GSC_VEHICLE_WHEEL_SURFACE||!memchr(q->wheel,0,sizeof(q->wheel)))return 0;
 out->wheel=C1V14_WheelIndex(out->type,q->wheel);
 if(out->wheel<0)return 0;
 memcpy(&out->raw,r->record.wheelSurface+out->wheel,4);
 return 1;
}
static int GscVehicleReadState(void*u,const GscVehicleRead*q,uint64_t nonce){
 GscVehicleSample a={0},b={0};
 GscVehicleReading value={0};
 GscVehicleRow*r;
 int ok=0;
 (void)u;
 if(!q||gscVehicleBusy||!gsc_session_vehicle_read_begin(q,nonce,level.time))return 0;
 r=GscVehicleFind(&q->owner);
 gscVehicleBusy=1;gscVehicleCancelled=0;
 if(!GscVehicleSampleRead(q,r,&a)||!gsc_session_vehicle_read_check(q,nonce,level.time,&a.driver)||
    !GscVehicleSampleRead(q,r,&b)||memcmp(&a,&b,sizeof(a)))goto done;
 if(q->kind==GSC_VEHICLE_TURRET_READY){
  int32_t remaining;memcpy(&remaining,&b.raw,4);
  value.driver=b.driver;value.ready=remaining<=0;
 }else if(q->kind==GSC_VEHICLE_GET_OWNER)value.driver=b.driver;
 else if(q->kind==GSC_VEHICLE_SPEED_MPH){
  float current;memcpy(&current,&b.raw,4);
  if(!C1V14_Mph(current,&value.speed))goto done;
 }else{
  int32_t material;memcpy(&material,&b.raw,4);
  strcpy(value.material,C1V14_WheelName(material));
 }
 ok=gsc_session_vehicle_read_publish(q,nonce,level.time,&value);
done:
 gscVehicleBusy=0;
 return ok;
}
static const GscVehicleMethodHost gscVehicleMethods={NULL,GscVehicleMethod,GscVehicleReadState};
