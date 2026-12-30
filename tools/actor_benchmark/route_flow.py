"""Observe fresh source statements and committed Actor drops per closed GAME tick.

Only generated campaign profiles include this code. These are behavioural
checksums, not a reconstruction of VM state or a measure of execution time.
"""
import hashlib
from pathlib import Path
import re
import struct

C_BODY = r"""
/* No heap addresses, physical Task slots or build-dependent pointers. */
static struct {
    unsigned count,order,actors,drops,items,motion;
} c1Flow;

static unsigned C1FlowStep(unsigned h,unsigned v) {
    h ^= v;
    h *= 16777619u;
    return h ^ (h >> 13);
}
static void C1FlowClear(void) {
    c1Flow.count=c1Flow.drops=0;
    c1Flow.order=c1Flow.items=2166136261u;
    c1Flow.actors=c1Flow.motion=0x9e3779b9u;
}
void C1Perf_MapStatement(unsigned now,unsigned fn,unsigned pc,unsigned op,unsigned depth,
    unsigned line,unsigned low,unsigned high,unsigned kind,unsigned slot,unsigned generation) {
    unsigned h=c1Flow.order,a=c1Flow.actors;
    h=C1FlowStep(C1FlowStep(C1FlowStep(h,now),fn),pc);
    h=C1FlowStep(C1FlowStep(C1FlowStep(h,op),depth),line);
    a=C1FlowStep(C1FlowStep(C1FlowStep(a,low),high),kind);
    a=C1FlowStep(C1FlowStep(a,slot),generation);
    c1Flow.count++;
    c1Flow.order=h;
    c1Flow.actors=C1FlowStep(a,h);
}
void C1Perf_MapDrop(const unsigned *words,unsigned count,const unsigned *motion) {
    unsigned k;
    c1Flow.drops++;
    c1Flow.items=C1FlowStep(c1Flow.items,c1Flow.order);
    for(k=0;k<count;k++)c1Flow.items=C1FlowStep(c1Flow.items,words[k]);
    c1Flow.motion=C1FlowStep(c1Flow.motion,c1Flow.items);
    for(k=0;k<12;k++)c1Flow.motion=C1FlowStep(c1Flow.motion,motion[k]);
}
static void C1FlowClose(void) {
    /* Encode zero as one. A missing row is never an empty event list. */
    C1PERF_WORK("campaign_flow_mark",1);
    C1PERF_WORK("campaign_flow_count",1ULL+c1Flow.count);
    C1PERF_WORK("campaign_flow_order",1ULL+c1Flow.order);
    C1PERF_WORK("campaign_flow_actors",1ULL+c1Flow.actors);
    C1PERF_WORK("campaign_flow_drops",1ULL+c1Flow.drops);
    C1PERF_WORK("campaign_flow_items",1ULL+c1Flow.items);
    C1PERF_WORK("campaign_flow_motion",1ULL+c1Flow.motion);
    C1FlowClear();
}
"""
C_STATEMENT = r"""
static void C1FlowStatement(const GscRuntime *r,const Task *t,const Frame *f,int pc){
    const Instr *i=r->program->code+pc;
    const int entity=f->self.kind==V_ENTITY;
    extern void C1Perf_MapStatement(unsigned,unsigned,unsigned,unsigned,unsigned,unsigned,
                                    unsigned,unsigned,unsigned,unsigned,unsigned);
    C1Perf_MapStatement((unsigned)r->now_ms,(unsigned)f->fn,(unsigned)pc,
        (unsigned)i->kind,(unsigned)t->depth,(unsigned)i->line,(unsigned)t->serial,
        (unsigned)(t->serial>>32),(unsigned)f->self.kind,
        entity?f->self.entity.slot:0u,entity?f->self.entity.generation:0u);
}
"""
C_DROP = r"""
 if(ok&&ref.epoch&&ref.slot<MAX_GENTITIES){
  const gentity_t *published=g_entities+ref.slot;
  const C1DroppedRow *row=cod1Drops.rows+ref.slot;
  const unsigned fields[]={
    (unsigned)level.time,actor.slot,actor.generation,ref.slot,ref.generation,
    (unsigned)row->wp,(unsigned)published->s.modelindex,(unsigned)published->s.modelindex2,
    (unsigned)published->s.otherEntityNum2,(unsigned)published->r.linked,
    (unsigned)published->s.pos.trTime,(unsigned)published->s.pos.trType,
    (unsigned)published->s.apos.trTime,(unsigned)published->s.apos.trType,
    (unsigned)published->cod1DropClip,(unsigned)published->cod1DropReserve
  };
  unsigned motion[12];
  extern void C1Perf_MapDrop(const unsigned *,unsigned,const unsigned *);
  _Static_assert(sizeof(unsigned)==4&&sizeof(published->s.pos.trBase)==12,"trajectory format changed");
  memcpy(motion,published->s.pos.trBase,12);
  memcpy(motion+3,published->s.pos.trDelta,12);
  memcpy(motion+6,published->s.apos.trBase,12);
  memcpy(motion+9,published->s.apos.trDelta,12);
  C1Perf_MapDrop(fields,sizeof(fields)/sizeof(fields[0]),motion);
 }
"""
C_CLOSE = r"""
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    if (g_profileMapSeed && !g_actorBenchmarkActive) C1FlowClose();
#endif
"""


def stage(root, changes, sites, original, active, once):
    """Update a staged profile in memory. All anchors must be unique."""
    staged, pins = {}, {}

    def edit(path, replacements):
        if path not in changes:
            data = active(root, path).read_bytes()
            pins[path] = hashlib.sha256(data).hexdigest()
        else:
            data = changes[path]
        body = data.decode("utf-8").replace("\r\n", "\n")
        if "C1Flow" in body or "C1Perf_MapDrop" in body:
            raise ValueError(f"{path} already contains flow probes")
        for old, new in replacements:
            body = once(body, old, new)
        staged[path] = body.encode("utf-8")

    declarations = "static unsigned g_profileMapSeed;"
    reset = "    g_profileMapSeed = C1Perf_MapSeed(map, restart);"
    closed = "\n    g_frameSliceStage = G_FRAME_CLOSED;\n"
    results = "/* R94 private continuation machine."
    entered = "                freshKind=g->code[p->instruction].kind;"
    stack = "            f->pc = arg + 1;"
    drop = " /* Observe the completed throw, never the temporary centre used by"
    edit("game/g_main.c", [
        (declarations, declarations + sites.metrics(C_BODY, "GAME")),
        (reset, reset + "\n    C1FlowClear();"),
        (closed, closed + C_CLOSE),
    ])
    edit("game/cod1_gsc/gsc_vm_results.inc", [
        (results, C_STATEMENT + results),
        (entered, entered + "\n                C1FlowStatement(r,task,f,p->instruction);"),
    ])
    edit("game/cod1_gsc/gsc_stack_exec.inc", [
        (stack, stack + "\n            C1FlowStatement(r,task,f,arg);"),
    ])
    edit("game/gsc_host/g_cod1_actor_drop_factory.inc", [(drop, C_DROP + drop)])
    changes.update(staged)
    original.update(pins)
    return {"version": 1, "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}


KEYS = ("count", "order", "actors", "drops", "items", "motion")


def observations(profile, start, stop):
    from report import KEYS as fields, require

    require(0 <= start < stop and start % 50 == stop % 50 == 0,
            "flow window must be a nonempty interval of whole 50 ms server ticks")
    flow = profile.info.get("campaign_flow")
    require(isinstance(flow, dict) and flow.get("version") == 1 and
            re.fullmatch("[0-9a-f]{64}", str(flow.get("sha256"))) and profile.info.get("campaign_input"),
            "requires a campaign route and flow overlay")
    require(not any(start <= t < stop for t in profile.tail), "unsealed tick in flow window")
    indices = []
    for name in ("mark", *KEYS):
        target = ["GAME", "campaign_flow_" + name, "work"]
        rows = [i for i, site in enumerate(profile.sites) if site[1] == target[1]]
        require(len(rows) == 1 and list(profile.sites[rows[0]]) == target,
                "missing or duplicate flow counter " + name)
        indices.append(rows[0])
    offset = fields.index("units")
    tick, rows = start, []
    for sample in profile.steps:
        if not start <= sample.time < stop:
            continue
        require(sample.time == tick, f"flow clock discontinuity at {tick}")
        require(all(i in sample.rows for i in indices), f"missing flow data at {tick}")
        values = [sample.rows[i][offset] for i in indices]
        require(values[0] == 1 and all(0 < v <= 1 << 32 for v in values[1:]),
                f"invalid or repeated flow publication at {tick}")
        rows.append((tick, *(v - 1 for v in values[1:])))
        tick += 50
    require(tick == stop, f"incomplete flow profile at {tick}")
    return rows


def signature(rows):
    out = hashlib.sha256()
    for row in rows:
        out.update(struct.pack("<7I", *row))
    return dict(ticks=len(rows), statements=sum(row[1] for row in rows),
                drops=sum(row[4] for row in rows), sha256=out.hexdigest())


def file_digest(stream):
    digest = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(block)
    return digest.hexdigest()


def compare(before_path, after_path, start, stop):
    from report import Profile, require

    before_path, after_path = Path(before_path), Path(after_path)
    require(not before_path.samefile(after_path), "one profile used twice")
    images, methods, data = [], [], []
    for path in (before_path, after_path):
        with path.open("rb") as stream:
            digest = file_digest(stream)
        profile = Profile(path)
        data.append(observations(profile, start, stop))
        methods.append((profile.info["campaign_flow"], profile.info["campaign_input"]))
        with path.open("rb") as stream:
            require(file_digest(stream) == digest,
                    "flow profile changed during comparison")
        images.append(digest)
        del profile
    require(methods[0] == methods[1], "different flow probe versions")
    a, b = data
    mismatch = sum(x != y for x, y in zip(a, b, strict=True))
    first = next((dict(time=x[0], fields=[key for k, key in enumerate(KEYS, 1) if x[k] != y[k]])
                  for x, y in zip(a, b, strict=True) if x != y), None)
    left, right = signature(a), signature(b)
    require(left["statements"] or right["statements"], "no script activity in either run")
    return dict(schema="actor-campaign-flow-v1", window=[start, stop],
                before=left, after=right, profiles=images, different_ticks=mismatch,
                first_difference=first, status="DIVERGED" if mismatch else "MATCHED_SAMPLES")
