/* The transport orders packets by message number. The GAME owns the time in
 * their trajectories and playerstate. Only a verified, completed GAME frame
 * may become the common basis for snapshot headers and presentation time. */
static struct {
    uint64_t epoch;
    int active, settled, presentation, firstCommandPacket;
    cod1ClockSnap_t sent[PACKET_BACKUP];
} svLocalClock;
static cvar_t *sv_localClock;

void SV_LocalClockInit(void) {
    sv_localClock = Cvar_Get("sv_cod1LocalClock", "0", CVAR_TEMP);
}

void SV_LocalClockReset(void) {
    uint64_t epoch = svLocalClock.epoch;
    memset(&svLocalClock, 0, sizeof(svLocalClock));
    svLocalClock.epoch = epoch;
}

static int SV_LocalClockNewEpoch(void) {
    if (svLocalClock.epoch == UINT64_MAX) {
        SV_LocalClockReset();
        return 0;
    }
    ++svLocalClock.epoch;
    svLocalClock.firstCommandPacket = 0;
    return 1;
}

void SV_LocalClockConnect(int localPlayer, int bot) {
    if (!svLocalClock.active || bot) return;
    if (localPlayer) {
        /* A reconnected loopback channel can start its sequence at one. */
        SV_LocalClockNewEpoch();
    } else {
        SV_LocalClockReset();
    }
}

static int SV_LocalClockEligible(void) {
    return sv_localClock && sv_localClock->integer && !com_dedicated->integer &&
        sv_gametype->integer == GT_SINGLE_PLAYER && sv_fps->integer == 20;
}

static int SV_LocalClockLocalGame(void) {
    int i;
    if (!SV_LocalClockEligible() || !CL_LocalClockHost() || !CM_HasV59() || !svs.clients) return 0;
    for (i = 0; i < sv_maxclients->integer; ++i) {
        client_t *cl = &svs.clients[i];
        if (cl->state >= CS_CONNECTED && cl->netchan.remoteAddress.type != NA_BOT &&
            (i != 0 || cl->netchan.remoteAddress.type != NA_LOOPBACK)) return 0;
    }
    return VM_Call(gvm, GAME_COD1_LOCAL_CLOCK, 0) == COD1_LOCAL_CLOCK_API;
}

/* ClientBegin reads lastUsercmd back from ENGINE. On fast load it can still
 * contain the previous map's time. Use the already settled GAME time for
 * this synthetic spawn input; preserve all other fields of the real command. */
int SV_LocalClockEnterTime(void) {
    if (svLocalClock.active) return svLocalClock.settled;
    if (!SV_LocalClockLocalGame()) return -1;
    return VM_Call(gvm, GAME_COD1_LOCAL_CLOCK, COD1_LOCAL_CLOCK_API);
}

/* Both map and fast restart call this immediately after their last settle.
 * A negative reply, an older GAME or a changed time retains stock scheduling. */
void SV_LocalClockSettle(void) {
    if (SV_LocalClockLocalGame() && svs.time >= 0 &&
        VM_Call(gvm, GAME_COD1_LOCAL_CLOCK, COD1_LOCAL_CLOCK_API) == svs.time &&
        SV_LocalClockNewEpoch()) {
        svLocalClock.active = 1;
        svLocalClock.presentation = svLocalClock.settled = svs.time;
        sv.timeResidual = 49;
        return;
    }
    svs.time += 100;
}

static int SV_LocalClockLive(void) {
    if (svLocalClock.active && !SV_LocalClockEligible()) SV_LocalClockReset();
    return svLocalClock.active;
}

/* Original ordinary write precedes due/full, even during catch-up. A partial
 * visit within draw can open GAME, but has no write to this timestamp. */
static void SV_LocalClockFrame(int step) {
    int64_t time;
    if (!SV_LocalClockLive()) return;
    time = (int64_t)svLocalClock.settled + sv.timeResidual - 50;
    if (step != 50 || svLocalClock.settled != svs.time || sv.timeResidual < 0 ||
        time < INT32_MIN || time > INT32_MAX) {
        SV_LocalClockReset();
        return;
    }
    svLocalClock.presentation = (int)time;
}

static void SV_LocalClockCompleted(void) {
    if (!svLocalClock.active) return;
    if (VM_Call(gvm, GAME_COD1_LOCAL_CLOCK, COD1_LOCAL_CLOCK_API) != svs.time ||
        svs.time - svLocalClock.settled != 50) {
        SV_LocalClockReset();
        return;
    }
    svLocalClock.settled = svs.time;
}

void SV_LocalClockSigned(int message, int commandTime) {
    cod1ClockSnap_t *entry;
    if (!svLocalClock.active || message <= 0 || svLocalClock.settled != svs.time) return;
    entry = &svLocalClock.sent[message & PACKET_MASK];
    entry->epoch = svLocalClock.epoch;
    entry->message = message;
    entry->time = svs.time;
    entry->serverCount = svs.snapFlagServerBit;
    entry->commandTime = commandTime;
}

/* Only called from CL's successful parse path. Rates, fragments, suppressed
 * snapshots and unaccepted deltas cannot acquire a new receipt in draw. */
uint64_t SV_LocalClockStamp(const cod1ClockSnap_t *parsed) {
    const cod1ClockSnap_t *sent;
    if (!svLocalClock.active || parsed->message <= 0) return 0;
    sent = &svLocalClock.sent[parsed->message & PACKET_MASK];
    return sent->epoch == svLocalClock.epoch && sent->message == parsed->message &&
        sent->time == parsed->time && sent->serverCount == parsed->serverCount &&
        sent->commandTime == parsed->commandTime ? sent->epoch : 0;
}

void SV_LocalClockBindInput(const cod1ClockSnap_t *parsed, int nextPacket) {
    if (svLocalClock.active && parsed->epoch == svLocalClock.epoch && nextPacket > 0)
        svLocalClock.firstCommandPacket = nextPacket;
}

int SV_LocalClockAcceptInput(int incomingSequence) {
    return !svLocalClock.active || (svLocalClock.firstCommandPacket > 0 &&
        incomingSequence >= svLocalClock.firstCommandPacket);
}

int SV_LocalClockRead(const cod1ClockSnap_t *parsed, int *time) {
    if (!svLocalClock.active || parsed->epoch != svLocalClock.epoch ||
        sv.state != SS_GAME || sv.restarting || !svs.clients ||
        svs.clients[0].state != CS_ACTIVE ||
        svs.clients[0].netchan.remoteAddress.type != NA_LOOPBACK) return 0;
    *time = svLocalClock.presentation;
    return 1;
}
