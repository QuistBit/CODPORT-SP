#!/usr/bin/env python3
"""Exercise real GAME expiry, USE and both BG snapshot conversions on Windows x86."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"


def source():
    def read(name):
        return (GAME / name).read_text(encoding="utf-8")

    def function(text, start):
        pos = text.index(start)
        return text[pos:text.index("\n}", pos) + 2]

    game = read("g_main.c")
    begin = game.index("// clear events that are too old", game.index("static void G_RunFrameEntity("))
    end = game.index("// MrE: let the server know", begin)
    bg = read("bg_misc.c")
    return BODY.replace("/* EXPIRE */", game[begin:end]).replace("/* IMPLEMENTATIONS */", "\n".join((
        function(bg, "void BG_AddPredictableEventToPlayerstate("),
        function(read("g_utils.c"), "void G_AddPredictableEvent("),
        function(bg, "static void BG_CopyPlayerEventRing("),
        function(bg, "void BG_PlayerStateToEntityState("),
        function(bg, "void BG_PlayerStateToEntityStateExtraPolate("),
    )))


BODY = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include <limits.h>
#include "g_local.h"

level_locals_t level;
vmCvar_t g_gametype;
static int cod, freed, unlinked;
static gentity_t player;
static gclient_t client;
static int checks;
qboolean G_Cod1MapEntities(void) { return cod ? qtrue : qfalse; }
void G_FreeEntity(gentity_t *ent) { assert(ent==&player); ++freed; }
void trap_UnlinkEntity(gentity_t *ent) { assert(ent==&player); ++unlinked; }

/* IMPLEMENTATIONS */

static void expire(gentity_t *ent) {
    /* EXPIRE */
}

static void setup(int seq, int age, int native) {
    int k;
    memset(&client,0,sizeof(client));
    memset(&player,0,sizeof(player));
    player.client=&client;
    level.time=14900;
    player.r.eventTime=player.eventTime=level.time-age;
    cod=native;
    g_gametype.integer=GT_SINGLE_PLAYER;
    client.ps.eventSequence=seq;
    client.ps.oldEventSequence=seq;
    client.ps.entityEventSequence=seq;
    player.s.eventSequence=17;
    player.s.event=EV_GENERAL_SOUND;
    for(k=0;k<MAX_EVENTS;k++){
        player.s.events[k]=client.ps.events[k]=EV_GENERAL_SOUND;
        player.s.eventParms[k]=client.ps.eventParms[k]=133;
    }
}

static void use_after_idle(int seq, int age, int item, int extra) {
    playerState_t *ps=&client.ps;
    int slot,k,oldEntityIndex;
    setup(seq,age,1);
    expire(&player);
    assert(ps->eventSequence==seq && ps->oldEventSequence==seq && ps->entityEventSequence==seq);
    oldEntityIndex=age>EVENT_VALID_MSEC ? 0 : 17;
    assert(player.s.eventSequence==oldEntityIndex);
    for(k=0;k<MAX_EVENTS;k++){
        assert(ps->events[k]==(age>EVENT_VALID_MSEC ? EV_NONE : EV_GENERAL_SOUND));
        assert(ps->eventParms[k]==(age>EVENT_VALID_MSEC ? 0 : 133));
        assert(player.s.events[k]==ps->events[k] && player.s.eventParms[k]==ps->eventParms[k]);
    }
    G_AddPredictableEvent(&player, EV_ITEM_PICKUP, item);
    assert(ps->eventSequence==seq+1);
    slot=seq&(MAX_EVENTS-1);
    assert(ps->events[slot]==EV_ITEM_PICKUP && ps->eventParms[slot]==item);
    assert(player.eventTime==level.time && player.r.eventTime==level.time);
    if(extra)BG_PlayerStateToEntityStateExtraPolate(ps,&player.s,level.time,qfalse);
    else BG_PlayerStateToEntityState(ps,&player.s,qfalse);
    assert(player.s.eventSequence==oldEntityIndex+1);
    assert((player.s.event & 255)==EV_ITEM_PICKUP && player.s.eventParm==item);
    assert(player.s.events[oldEntityIndex&(MAX_EVENTS-1)]==EV_ITEM_PICKUP);
    assert(player.s.eventParms[oldEntityIndex&(MAX_EVENTS-1)]==item);
    assert(ps->entityEventSequence==seq+1 && ps->oldEventSequence==seq+1);
    BG_PlayerStateToEntityState(ps,&player.s,qfalse);
    assert(player.s.eventSequence==oldEntityIndex+1);
    level.time+=EVENT_VALID_MSEC;
    expire(&player);
    assert(ps->events[slot]==EV_ITEM_PICKUP && player.s.eventSequence==oldEntityIndex+1);
    level.time+=50;
    expire(&player);
    assert(ps->events[slot]==EV_NONE && ps->eventParms[slot]==0 && ps->eventSequence==seq+1);
    assert(!player.s.event && !player.s.eventSequence);
    assert(ps->oldEventSequence==seq+1 && ps->entityEventSequence==seq+1);
    G_AddPredictableEvent(&player, EV_ITEM_PICKUP, item);
    assert(ps->eventSequence==seq+2 && ps->events[(seq+1)&(MAX_EVENTS-1)]==EV_ITEM_PICKUP);
    ++checks;
}

/* Model every append of the previous implementation, including the target
 * offset which need not match the player producer. Then compare every byte. */
static void compare(int start, int count, int target) {
    playerState_t p,expected;
    entityState_t s,reference;
    int i,at;
    memset(&p,0,sizeof(p));memset(&s,0,sizeof(s));
    p.oldEventSequence=start;p.eventSequence=start+count;s.eventSequence=target;
    for(i=0;i<MAX_EVENTS;i++){
        p.events[i]=30+i;p.eventParms[i]=70+i;
        s.events[i]=100+i;s.eventParms[i]=140+i;
    }
    memcpy(&reference,&s,sizeof(s));memcpy(&expected,&p,sizeof(p));
    for(i=start;i<start+count;i++){
        at=reference.eventSequence++&(MAX_EVENTS-1);
        reference.events[at]=p.events[i&(MAX_EVENTS-1)];
        reference.eventParms[at]=p.eventParms[i&(MAX_EVENTS-1)];
    }
    expected.oldEventSequence=expected.eventSequence;
    BG_CopyPlayerEventRing(&p,&s);
    assert(!memcmp(&s,&reference,sizeof(s)));
    assert(!memcmp(&p,&expected,sizeof(p)));
    ++checks;
}

int main(void) {
    int seq,age,mode,i;
    int probes[]={0,1,2,3,4,16,18,255,256,257,4097,65536,INT_MAX-4};
    assert(sizeof(void*)==4 && MAX_EVENTS==4 && EVENT_VALID_MSEC==1000);
    for(i=0;i<(int)(sizeof(probes)/sizeof(probes[0]));++i)
        for(mode=0;mode<2;mode++)
            for(age=950;age<=1100;age+=50)
                use_after_idle(probes[i],age,i&1 ? 23 : 74,mode);
    use_after_idle(18,1050,74,0);
    use_after_idle(16,1000,23,1);

    for(seq=0;seq<16;++seq)
        for(i=0;i<24;i++)
            for(mode=0;mode<8;mode++)compare(seq,i,253+mode);
    compare(0,65536,3);
    compare(251,1000000,21);
    compare(INT_MAX-16,16,111);

    setup(1,1050,1);
    client.ps.oldEventSequence=19;
    BG_PlayerStateToEntityState(&client.ps,&player.s,qfalse);
    assert(player.s.eventSequence==17 && client.ps.oldEventSequence==1);
    setup(1,1050,1);
    client.ps.oldEventSequence=19;
    BG_PlayerStateToEntityStateExtraPolate(&client.ps,&player.s,level.time,qfalse);
    assert(player.s.eventSequence==17 && client.ps.oldEventSequence==1);

    for(mode=0;mode<3;mode++){
        setup(16,1050,mode!=0);
        if(mode==1)client.ps.aiChar=1;
        if(mode==2)g_gametype.integer=GT_SINGLE_PLAYER+1;
        expire(&player);
        assert(!client.ps.eventSequence && !client.ps.entityEventSequence && !client.ps.oldEventSequence);
        G_AddPredictableEvent(&player,EV_ITEM_PICKUP,23);
        assert(!player.eventTime && client.ps.eventSequence==1);
    }
    setup(17,1050,1);player.client=NULL;player.freeAfterEvent=qtrue;expire(&player);
    assert(freed==1 && !unlinked);
    setup(17,1050,1);player.client=NULL;player.unlinkAfterEvent=qtrue;expire(&player);
    assert(freed==1 && unlinked==1 && !player.unlinkAfterEvent);
    printf("PASS %d USE/queue cases plus rollback, map, AI, free and unlink controls\n",checks);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(source(), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path, timeout=30)


if __name__ == "__main__":
    main()
