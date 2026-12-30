"""Opt-in closed GAME-tick observations in a generated local profile overlay only."""
import hashlib
from pathlib import Path

ENTRY = "void G_Cod1ActorBenchmarkSample(int elapsed,int last) {"
BOUNDARY = "    g_frameSliceStage = G_FRAME_CLOSED;\n    if (g_actorBenchmarkActive && g_actorBenchmarkStart != -2) {"
CALL = """
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    if (g_profileMapSeed && !g_actorBenchmarkActive) {
        extern void C1Perf_MapPopulation(void);
        C1Perf_MapPopulation();
    }
#endif
"""
SOURCE = r"""
/* Observe stable identities and published GAME state. Never request a pose,
 * advance gameplay, log entity data, or invoke the synthetic benchmark. */
void C1Perf_MapPopulation(void) {
    unsigned i,k,population=0,live=0,visible=0,enemies=0;
    uint32_t actor_mask=0,live_mask=0;
    uint32_t owners=2166136261u,logic=2166136261u,pose=2166136261u,player=2166136261u;
    _Static_assert(COD1_ACTOR_CAPACITY<=32,"profile masks too small");
    C1PERF_BEGIN("GAME","CampaignLiveSample",-1);
    /* Gate and 15 logical fields are taken verbatim from the sample below. */
@OWNER@
        actor_mask|=1u<<i;
        if(a->alive&&a->nativeDataInitialized&&a->spatial.linked)live_mask|=1u<<i;
        if(e->r.linked&&e->s.cod1TurretActorVersion&&e->s.cod1TurretActorTick==level.time)visible++;
        if(s->enemyKnown&&s->enemy.epoch){enemy=s->enemy.slot+1;enemies++;}
        {
            uint32_t words[]={i,slot,a->owner.generation,(uint32_t)a->owner.epoch,
                (uint32_t)((uint64_t)a->owner.epoch>>32),(uint32_t)a->serial,
                (uint32_t)((uint64_t)a->serial>>32),a->sentientIndex};
            for(k=0;k<sizeof(words)/sizeof(words[0]);k++)owners=(owners^words[k])*16777619u;
        }
@FIELDS@
        for(k=0;k<15;k++)logic=(logic^fields[k])*16777619u;
        if(e->s.cod1TurretActorTick==level.time&&e->s.cod1TurretActorVersion){
            const unsigned char *p=(const unsigned char *)e->s.cod1TurretActorGenericCurrent;
            _Static_assert(sizeof(e->s.cod1TurretActorGenericCurrent)==98*sizeof(uint32_t),"profile pose layout changed");
            pose=(pose^slot)*16777619u;
            pose=(pose^(uint32_t)e->s.cod1TurretActorVersion)*16777619u;
            for(k=0;k<sizeof(e->s.cod1TurretActorGenericCurrent);k++)pose=(pose^p[k])*16777619u;
        }
    }
    {
@PLAYER@
        for(k=0;k<32;k++)player=(player^p[k])*16777619u;
        }else player=0;
    }
    C1PERF_WORK("campaign_population",population);
    C1PERF_WORK("campaign_live",live);
    C1PERF_WORK("campaign_wire",visible);
    C1PERF_WORK("campaign_enemies",enemies);
    C1PERF_WORK("campaign_actor_mask",actor_mask);
    C1PERF_WORK("campaign_live_mask",live_mask);
    C1PERF_WORK("campaign_owners",owners);
    C1PERF_WORK("campaign_logic",logic);
    C1PERF_WORK("campaign_pose",pose);
    C1PERF_WORK("campaign_player",player);
    C1PERF_END();
}

"""


def span(body, begin, end):
    if body.count(begin) != 1 or body.count(end) != 1 or body.index(end) <= body.index(begin):
        raise ValueError("population sample changed: " + begin)
    return body[body.index(begin):body.index(end)].rstrip()


def stage(changes, sites, once, definition):
    game = "game/g_main.c"
    host = "game/gsc_host/g_cod1_entity_host.c"
    main = changes[game].decode("utf8")
    text = changes[host].decode("utf8")
    if "static unsigned g_profileMapSeed;" not in main or "c1perf.h" not in text:
        raise ValueError("requires campaign profiling overlay")
    _, _, _, _, start, stop = definition(text, "G_Cod1ActorBenchmarkSample")
    sample = text[start:stop]
    owner = span(sample, "    for(i=0;i<COD1_ACTOR_CAPACITY;i++){", "        /* The spatial owner stays NOCLIENT.")
    if not owner.endswith("if(a->alive&&a->nativeDataInitialized&&a->spatial.linked)live++;"):
        raise ValueError("reconcile live mask with actor benchmark")
    fields = span(sample, "        fields[0]=slot;", "        for(k=0;k<15;k++)run.hash=")
    _, _, _, _, start, stop = definition(text, "C1AB_TraceTick")
    player = span(text[start:stop], "    const gclient_t *cl=", "        for(int i=0;i<32;i++)at=")
    code = once(once(once(SOURCE, "@OWNER@", owner), "@FIELDS@", fields), "@PLAYER@", player)
    code = sites.metrics(code, "Actor")
    first, second = BOUNDARY.split("\n")
    changes[game] = once(main, BOUNDARY, first + CALL + second).encode("utf8")
    changes[host] = once(text, ENTRY, code + ENTRY).encode("utf8")
    return {"version": 1, "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
