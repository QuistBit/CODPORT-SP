/* Motion fixture. The GAME producer, trajectory sampler, receipt checks,
 * contents lease and movement publication all come from candidate source. */
enum { MOVE_NORMAL, MOVE_WATER_REFUSE, MOVE_SUPPORT_REFUSE, MOVE_SUPPORT_RETIME,
       MOVE_WATER_REENTER, MOVE_LINK_REPLACE };
typedef struct {
    int vz,still,noBounce,wet,support,noImpact,bypass,due,startSolid;
    float normalZ;
    int waterEntry;
} MoveInput;

static MoveInput moveInput;
static unsigned moveLinks,moveEvents;
static int moveCase;
static int movePrint;

static void MovePrintVector(const float *v) {
    printf(" %.9g %.9g %.9g",v[0],v[1],v[2]);
}

static void MoveObserveMedium(void) {
    if (movePrint)
        printf("medium %d\n",water);
}

static int MoveReply(const cod1LocationTraceRequest_t *request,cod1LocationTraceResult_t *out) {
    const unsigned ray=traceCalls;
    const int isWater=moveInput.waterEntry && ray==1;
    const int solid=moveInput.waterEntry && ray==2;
    const int firstTarget=moveInput.bypass && ray==1;
    const int support=moveInput.support && ray==2;
    unsigned axis;

    assert(request->owner==OWNER);
    if (ray>1) assert(request->mask==0x0280e091);
    if (moveInput.bypass && ray==2) {
        assert(request->suppressedEntity==SLOT+1 && g_entities[SLOT+1].r.contents==0);
    } else {
        assert(request->suppressedEntity==ENTITYNUM_NONE && g_entities[SLOT+1].r.contents==0x4000);
    }
    if (movePrint) {
        printf("trace %u %d",request->mask,g_entities[SLOT+1].r.contents);
        MovePrintVector(request->start);
        MovePrintVector(request->end);
        puts("");
    }
    if (ray>1 && request->end[2]<request->start[2] &&
        request->end[0]==request->start[0] && request->end[1]==request->start[1]) {
        assert(moveInput.bypass || ray==2);
        assert(VectorCompare(request->start,g_entities[SLOT].r.currentOrigin));
        if (moveCase==MOVE_SUPPORT_RETIME)
            ++g_entities[SLOT].nextthink;
        if (moveCase==MOVE_SUPPORT_REFUSE)
            return COD1_SPATIAL_UNAVAILABLE;
    }
    out->trace.fraction= (isWater || solid || firstTarget || support ||
        moveInput.noImpact || (moveInput.normalZ && ray==1)) ? .5f : 1;
    out->trace.entityNum=firstTarget ? SLOT+1 : out->trace.fraction<1 ? ENTITYNUM_WORLD : ENTITYNUM_NONE;
    out->trace.startsolid=moveInput.startSolid && ray==1;
    for (axis=0;axis<3;++axis) out->trace.endpos[axis]=(float)((double)request->start[axis]+
        ((double)request->end[axis]-request->start[axis])*out->trace.fraction);
    VectorSet(out->trace.plane.normal,0,0,moveInput.normalZ ? moveInput.normalZ : 1);
    if (solid)
        VectorSet(out->trace.plane.normal,1,0,0);
    if (isWater)
        CI_TraceSurface(&out->trace,0x01400000);
    if (moveInput.noImpact)
        out->trace.surfaceFlags=SURF_NOIMPACT;
    return COD1_SPATIAL_OK;
}

void trap_LinkEntity(gentity_t *entity) {
    assert(entity==g_entities+SLOT);
    ++moveLinks;
    if (movePrint) {
        printf("link");
        MovePrintVector(entity->r.currentOrigin);
        puts("");
    }
    if (moveCase==MOVE_LINK_REPLACE) {
        ++live.generation;
        NativeGrenadeRegister(&live);
        entity->r.currentOrigin[0]=77;
    }
}

static int MovePublish(void *context,const cod1NativeGrenadeWater_t *event) {
    const GscEntityRef *ref=context;
    assert(event->missile.slot==ref->slot && event->missile.epoch==ref->epoch &&
        event->missile.generation==ref->generation && event->material==20);
    assert(VectorCompare(event->origin,g_entities[SLOT].r.currentOrigin));
    ++moveEvents;
    if (movePrint) {
        printf("water_event %d %d %d",event->material,event->normal,event->direction);
        MovePrintVector(event->origin);
        puts("");
    }
    if (moveCase==MOVE_WATER_REENTER) {
        cod1NativeGrenadeMove_t control;
        assert(G_Cod1NativeGrenadeMove(ref,MovePublish,context,&control)==COD1_NATIVE_GRENADE_RAY_UNAVAILABLE);
    }
    return moveCase!=MOVE_WATER_REFUSE;
}

static GscEntityRef MoveReset(MoveInput input) {
    GscEntityRef ref=reset((float)input.vz,input.waterEntry!=0);
    gentity_t *missile=g_entities+SLOT;
    moveInput=input;
    moveCase=MOVE_NORMAL;
    moveLinks=moveEvents=0;
    moveWitness=1;
    forecastFixture=0;
    water=input.wet;
    targetRef=(GscEntityRef){ref.epoch,SLOT+1,19};
    g_entities[SLOT+1].r.contents=0x4000;
    memset(noGrenadeBounce+SLOT+1,0,sizeof(*noGrenadeBounce));
    if (input.bypass)
        assert(G_Cod1DisableGrenadeBounce(&targetRef));
    NativeGrenadeRegister(&ref);
    if (input.still) VectorClear(missile->s.pos.trDelta);
    missile->s.eFlags=input.noBounce ? 0 : EF_BOUNCE | EF_BOUNCE_HALF;
    missile->nextthink=input.due ? level.time : 650;
    return ref;
}

static void MoveOriginal(const char *name,MoveInput input) {
    GscEntityRef ref=MoveReset(input);
    cod1NativeGrenadeMove_t out={0};
    gentity_t *missile=g_entities+SLOT;
    int status;

    puts(name);
    movePrint=1;
    status=G_Cod1NativeGrenadeMove(&ref,MovePublish,&ref,&out);
    movePrint=0;
    printf("end %d %.9g %.9g",status,missile->s.pos.trBase[2],out.contact.trace.fraction);
    MovePrintVector(missile->r.currentOrigin);
    MovePrintVector(out.start);
    MovePrintVector(out.direction);
    puts("");
    assert(moveLinks==(input.still ? 0u : 1u));
    assert(g_entities[SLOT+1].r.contents==0x4000);
}

static void MoveControls(void) {
    const MoveInput waterInput={.vz=-80,.noBounce=1,.waterEntry=1};
    const MoveInput bounce={0};
    GscEntityRef ref=MoveReset(waterInput);
    cod1NativeGrenadeMove_t out,untouched;
    gentity_t *missile=g_entities+SLOT;

    memset(&untouched,0xa5,sizeof(untouched));
    out=untouched;
    moveCase=MOVE_WATER_REFUSE;
    assert(G_Cod1NativeGrenadeMove(&ref,MovePublish,&ref,&out)==COD1_NATIVE_GRENADE_RAY_UNAVAILABLE);
    assert(traceCalls==1 && moveEvents==1 && !moveLinks && !memcmp(&out,&untouched,sizeof(out)));

    ref=MoveReset(waterInput);
    moveCase=MOVE_WATER_REENTER;
    assert(G_Cod1NativeGrenadeMove(&ref,MovePublish,&ref,&out)==COD1_NATIVE_GRENADE_RAY_READY);
    assert(traceCalls==2 && moveEvents==1 && moveLinks==1);

    ref=MoveReset(bounce);
    out=untouched;
    moveCase=MOVE_SUPPORT_REFUSE;
    assert(G_Cod1NativeGrenadeMove(&ref,MovePublish,&ref,&out)==COD1_NATIVE_GRENADE_RAY_UNAVAILABLE);
    assert(traceCalls==2 && !moveLinks && !memcmp(&out,&untouched,sizeof(out)));
    assert(missile->r.currentOrigin[0]==10);

    ref=MoveReset(bounce);
    moveCase=MOVE_SUPPORT_RETIME;
    assert(G_Cod1NativeGrenadeMove(&ref,MovePublish,&ref,&out)==COD1_NATIVE_GRENADE_RAY_UNAVAILABLE);
    assert(traceCalls==2 && !moveLinks && !memcmp(&out,&untouched,sizeof(out)));
    assert(missile->r.currentOrigin[0]==10 && missile->nextthink==651);

    ref=MoveReset(bounce);
    moveCase=MOVE_LINK_REPLACE;
    assert(G_Cod1NativeGrenadeMove(&ref,MovePublish,&ref,&out)==COD1_NATIVE_GRENADE_RAY_UNAVAILABLE);
    assert(traceCalls==2 && moveLinks==1 && !memcmp(&out,&untouched,sizeof(out)));
    assert(missile->r.currentOrigin[0]==77 && !NativeGrenadeForecastOwner(&live)->moving);

    ref=MoveReset(bounce);
    G_Cod1NativeGrenadeRetire(&ref);
    assert(G_Cod1NativeGrenadeMove(&ref,MovePublish,&ref,&out)==COD1_NATIVE_GRENADE_RAY_UNAVAILABLE);
    assert(!traceCalls && !moveLinks && !memcmp(&out,&untouched,sizeof(out)));

    puts("PASS native movement refusal, same-rocket reentry, support restoration and link replacement");
}

static void MoveTest(void) {
    MoveOriginal("clear_bounce",(MoveInput){0});
    MoveOriginal("clear_no_bounce",(MoveInput){.noBounce=1});
    MoveOriginal("support_raise",(MoveInput){.support=1});
    MoveOriginal("flat_due",(MoveInput){.still=1,.due=1});
    MoveOriginal("flat_pending",(MoveInput){.still=1});
    MoveOriginal("moving_due",(MoveInput){.due=1});
    MoveOriginal("steep_air",(MoveInput){.vz=900});
    MoveOriginal("steep_underwater",(MoveInput){.vz=900,.wet=1});
    MoveOriginal("noimpact",(MoveInput){.noImpact=1,.noBounce=1});
    MoveOriginal("target_contents_retry",(MoveInput){.bypass=1});
    MoveOriginal("startsolid",(MoveInput){.startSolid=1,.noBounce=1});
    MoveOriginal("water_threshold_equal",(MoveInput){.vz=30});
    MoveOriginal("water_threshold_above",(MoveInput){.vz=31});
    MoveOriginal("water_threshold_negative",(MoveInput){.vz=-31});
    MoveOriginal("impact_wall",(MoveInput){.normalZ=.6f});
    MoveOriginal("impact_floor",(MoveInput){.normalZ=.8f});
    MoveOriginal("water_pos_80",(MoveInput){.vz=80,.waterEntry=1,.noBounce=1});
    MoveOriginal("water_neg_80",(MoveInput){.vz=-80,.waterEntry=1,.noBounce=1});
    MoveOriginal("water_pos_900",(MoveInput){.vz=900,.waterEntry=1,.noBounce=1});
    MoveOriginal("water_neg_900",(MoveInput){.vz=-900,.waterEntry=1,.noBounce=1});
    MoveControls();
}
