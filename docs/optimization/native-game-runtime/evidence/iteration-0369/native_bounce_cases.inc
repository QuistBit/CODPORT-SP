typedef struct {
    vec3_t velocity,normal;
    float fraction;
    qboolean undamped,wet,hitBody,targetBody,gravity;
} BounceInput;

static GscEntityRef BounceReset(const BounceInput *input,cod1LocationTraceResult_t *hit) {
    GscEntityRef grenade=reset(input->velocity[2],input->gravity);
    gentity_t *rocket=&g_entities[SLOT];
    C1GrenadeForecastOwner *record;

    targetRef=(GscEntityRef){grenade.epoch,SLOT+1,19};
    g_entities[SLOT+1].r.contents=input->targetBody ? CONTENTS_BODY : 0;
    level.previousTime=500;
    rocket->s.eFlags=input->undamped ? EF_BOUNCE : EF_BOUNCE|EF_BOUNCE_HALF;
    rocket->s.pos.trTime=500;
    VectorCopy(input->velocity,rocket->s.pos.trDelta);
    rocket->s.apos.trType=TR_LINEAR;
    rocket->s.apos.trTime=500;
    VectorSet(rocket->s.apos.trBase,90,0,15);
    VectorSet(rocket->s.apos.trDelta,720,0,360);
    VectorSet(rocket->r.currentOrigin,12,25,30.75f);
    water=input->wet;
    bounceDraws=0;
    bounceControl=0;
    NativeGrenadeRegister(&grenade);
    record=NativeGrenadeForecastOwner(&grenade);
    record->forecast=(cod1NativeGrenadeForecast_t){{71,72,73},981,982};
    memset(hit,0,sizeof(*hit));
    hit->bytes=sizeof(*hit);
    hit->version=COD1_LOCATION_TRACE_VERSION;
    hit->trace.entityNum=SLOT+1;
    hit->trace.fraction=input->fraction;
    hit->trace.contents=input->hitBody ? CONTENTS_BODY : 0;
    VectorCopy(input->normal,hit->trace.plane.normal);
    VectorSet(hit->trace.endpos,12,25,30);
    if (input->fraction<0) {
        hit->part.kind=COD1_LOCATION_SURFACE;
        hit->part.actor=(cod1SpatialActorKey_t){7,13,SLOT+1,19};
        hit->part.topology=23;
        hit->part.model=2;
        hit->part.bone=1;
    }
    nestedTarget=&targetRef;
    nestedHit=hit;
    return grenade;
}

qboolean G_Cod1RngDraw15(uint32_t *value) {
    ++bounceDraws;
    assert(worldCalls==1);
    if (bounceControl==1)
        return qfalse;
    if (bounceControl==2)
        ++targetRef.generation;
    *value=8192;
    return qtrue;
}

static void BouncePrintTrajectory(const trajectory_t *trajectory) {
    int type=trajectory->trType==TR_GRAVITY ? 5 : trajectory->trType==TR_LINEAR ? 2 : 0;
    printf(" %d %d",type,trajectory->trTime);
    MovePrintVector(trajectory->trBase);
    MovePrintVector(trajectory->trDelta);
}

static void BounceReplay(const char *name,const BounceInput *input) {
    cod1LocationTraceResult_t hit;
    const GscEntityRef grenade=BounceReset(input,&hit);
    const gentity_t *rocket=&g_entities[SLOT];
    cod1NativeGrenadeBounce_t result={0};
    const C1GrenadeForecastOwner *record;

    assert(G_Cod1NativeGrenadeBounce(&grenade,&hit,&targetRef,&result));
    assert(!traceCalls);
    record=NativeGrenadeForecastOwner(&grenade);
    assert(record && !record->bouncing && !record->calculating);
    printf("%s %d %d %u %u %d",name,result.audible,result.observersPending,worldCalls,bounceDraws,
        rocket->s.groundEntityNum==SLOT+1 ? 23 : rocket->s.groundEntityNum);
    BouncePrintTrajectory(&rocket->s.pos);
    BouncePrintTrajectory(&rocket->s.apos);
    MovePrintVector(rocket->r.currentOrigin);
    MovePrintVector(record->forecast.origin);
    printf(" %d %d\n",record->forecast.returnTime,record->forecast.sampleTime);
}

static void BounceTest(void) {
    const BounceInput dry={{200,0,0},{-1,0,0},.5f};
    const BounceInput wet={{200,0,0},{-1,0,0},.5f,.wet=qtrue};
    const BounceInput body={{200,0,0},{-1,0,0},.5f,.hitBody=qtrue,.targetBody=qtrue};
    const BounceInput damp={{200,0,0},{-1,0,0},.5f,.hitBody=qtrue};
    const BounceInput refresh={{200,0,0},{-1,0,0},.5f,.targetBody=qtrue};
    const BounceInput stopped={{10,0,-10},{0,0,1},.5f,.hitBody=qtrue,.targetBody=qtrue};
    const BounceInput exact={{50,0,0},{-1,0,0},.5f,.undamped=qtrue};
    const BounceInput flooring={{70,0,-80},{0,0,1},.5f};
    const BounceInput signedHit={{110,0,-180},{0,0,1},-.25f,.gravity=qtrue};
    cod1LocationTraceResult_t hit;
    cod1NativeGrenadeBounce_t result;
    GscEntityRef grenade;
    unsigned control;

    BounceReplay("wall_dry",&dry);
    BounceReplay("wet",&wet);
    BounceReplay("body_both",&body);
    BounceReplay("trace_damping_only",&damp);
    BounceReplay("target_refresh_only",&refresh);
    BounceReplay("slow_floor_body",&stopped);
    BounceReplay("speed_change_equal_100",&exact);
    BounceReplay("floor_continuing",&flooring);
    BounceReplay("signed_hit_time",&signedHit);

    for (control=1;control<=3;++control) {
        gentity_t before;
        grenade=BounceReset(&dry,&hit);
        bounceControl=control;
        result=(cod1NativeGrenadeBounce_t){qtrue,qtrue};
        before=g_entities[SLOT];
        assert(!G_Cod1NativeGrenadeBounce(&grenade,&hit,&targetRef,&result));
        assert(result.audible && result.observersPending && !memcmp(&before,&g_entities[SLOT],sizeof(before)));
        assert(worldCalls==1 && bounceDraws==(unsigned)(control!=3));
    }

    grenade=BounceReset(&dry,&hit);
    bounceControl=4;
    assert(G_Cod1NativeGrenadeBounce(&grenade,&hit,&targetRef,&result));
    assert(worldCalls==1 && bounceDraws==1 && !result.observersPending);
    puts("PASS native bounce RNG, stale target, physical clock and same-missile reentry");
}

gentity_t *G_Spawn(void) { assert(0); return NULL; }
void G_FreeEntity(gentity_t *entity) { (void)entity; assert(0); }
qboolean G_EntitiesFree(void) { assert(0); return qfalse; }
