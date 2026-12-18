"""Isolated A46. Explicitly supply the actual A40 entity host and chosen weight header."""
import hashlib
from pathlib import Path
import sys

HOST = "12b4d27520497f8c492a46b0d2971a7aa2d3b5fe36244321faf951b907c3ebf1"
AIM = "60fdcfbc6d7fe727be47464954560f961ce920ff0512ed1e1843c8b505bb2e96"
PRONE = "f9a288d48d256da219beebe4069db203d422becad3b709e3069e2e9aa1073605"
WEIGHT = ["094a2435a5a533f3489d769303173e0108b613cca2063d18329ce628e057b900",
          "01997e5df39b0fb0667d1ae7f4bea8da7ea17edc37765e0389e69d32bf593af0"]


def sub(s, a, b):
    if s.count(a) != 1:
        raise ValueError(a)
    return s.replace(a, b)


def instrument(s, variant):
    intro = "#ifndef COD1_ACTOR_AIM_WEIGHT14_H"
    s = sub(s, intro, """#if defined(COD1_ACTOR_AIM_WEIGHT14_H) || !defined(A46_VARIANT)
#error A46 requires first weight inclusion inside the instrumented host
#endif
""" + intro)
    s = sub(s, " if(target>=count", " A46Scope*meter46=A46Inner(count,target,&weight,&time,&rate);\n if(target>=count")
    p = "scratch" if variant else "stage"
    s = sub(s, f" {p}=(c1atl14Node_t*)malloc", f" meter46->x[2]+=count*sizeof(*n);\n {p}=(c1atl14Node_t*)malloc")
    s = sub(s, f"if(!{p})return 0;", f"if(!{p})return 0;meter46->x[3]++;")
    a, b = (("memcpy(scratch,n+target,sizeof(*scratch));", "memcpy(n+target,scratch,sizeof(*scratch));")
            if variant else ("memcpy(stage,n,count*sizeof(*stage));", "memcpy(n,stage,count*sizeof(*n));"))
    for idx, part in [(4, a), (8, b)]:
        size = part.split(",")[-1][:-2]
        s = sub(s, part, part + f"meter46->x[{idx}]+={size};")
    s = sub(s, " if(!sync){", " meter46->x[5]++;meter46->x[6]+=(sync!=0);\n if(!sync){")
    return sub(s, "ok=1;", "meter46->x[7]++;ok=1;")


def wrap(s, expr, lane, owner):
    return sub(s, expr, f"A46_CALL({lane},{owner}.slot,{owner}.generation,{expr})")


def build(host, aim, prone, weight, dest):
    variant = WEIGHT.index(hashlib.sha256(weight.read_bytes()).hexdigest())
    inputs = []
    for path, digest in zip([host, aim, prone, weight], [HOST, AIM, PRONE, WEIGHT[variant]]):
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(path.name)
        inputs.append(raw.decode().replace("\r\n", "\n"))
    h, a, p, w = inputs
    header = Path(__file__).with_name("ledger46.inc").read_text(encoding="ascii")
    h = sub(h, "static int A27Index(", f"#define A46_VARIANT {variant}u\n"+header+"\nstatic int A27Index(")
    h = sub(h, "A27Begin(cod1EntityEpoch);", "A27Begin(cod1EntityEpoch);A46Begin(cod1EntityEpoch);")
    h = sub(h, "\nA27End();", "\nA27End();A46Flush();")
    a = sub(a, "cod1_actor_aim_weight14.h", "cod1_actor_weight46.h")
    a = wrap(a, "ActorAimTransaction(m,error,cap)", "0", "m->request.entity")
    p = wrap(p, "ActorMapInitialProne(mapCommand,m,&v)", "4", "ref")
    op = "ActorGenericTransactionCore(&ref,v.q.runtime_identity,v.q.catalog_identity,now,borrowed,bytes,error,cap,ActorProneFence,m,ActorProneApply,&v,!frame)"
    p = wrap(p, op, "frame?1:v.weightsChanged?2:3", "ref")
    dest.mkdir(parents=True)
    for name, body in [("game/gsc_host/g_cod1_entity_host.c", h),
                       ("game/gsc_host/g_cod1_actor_aim_at_pos.inc", a),
                       ("game/gsc_host/g_cod1_actor_active_prone.inc", p),
                       ("qcommon/cod1_actor_weight46.h", instrument(w, variant))]:
        target = dest/"src"/name
        target.parent.mkdir(parents=True, exist_ok=True)
        data = body.encode()
        target.write_bytes(data)
        print(name, hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
