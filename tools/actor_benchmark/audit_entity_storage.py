#!/usr/bin/env python3
"""Read-only proof of the campaign x86 fixed-page exclusion contract.

Only the deliberately small interval grammar below is accepted. A source
change outside that grammar is a request for review. No C evaluation,
compiler, GAME initialization or resources are required. The two optional
diagnostic variants deliberately have a different dispatcher.
"""
import argparse
import hashlib
from functools import lru_cache
import json
from pathlib import Path
import posixpath
import re
import runpy
import zlib

HOST = "game/gsc_host/g_cod1_entity_host.c"
GAME = "game/g_main.c"
OVERLAY = Path("tools/source-revisions/campaign/src")
FUNCTION = "G_Cod1EntityStorageProtected"
ANCHOR = "    if (!size) return 0;"
# Files containing declarations or definitions. Owners are discovered,
# never maintained as a second C range catalog.
FILES = """
bg_cod1_ammo_registry.h
g_cod1_actor_attachment_queries.inc
g_cod1_actor_drop_factory.inc
g_cod1_actor_model_registry.inc
g_cod1_actor_registry.inc
g_cod1_actor_spawn_factory.inc
g_cod1_actor_thread_authority.inc
g_cod1_ammo_inventory.inc
g_cod1_dropped_item.inc
g_cod1_entity_delete.inc
g_cod1_entity_delete_runtime_actor.inc
g_cod1_entity_delete_transaction.inc
g_cod1_entity_hints.inc
g_cod1_entity_host.c
g_cod1_entity_links.inc
g_cod1_grenade_player_natives.inc
g_cod1_item_lifecycle.inc
g_cod1_placed_actor_intake.inc
g_cod1_script_launch.inc
g_cod1_script_model_thread.inc
g_cod1_script_thread_authority.inc
g_cod1_weapon_classname.inc
g_cod1_yaw_motion.inc
g_main.c
""".split()
# These three leaves implement the monotonicity on a non-null, nonwrapping
# page. A changed arithmetic or invalid-input rule must be reviewed.
LEAVES = {
    "ActorOverlap": "staticinlineintActorOverlap(constvoid*a,size_tan,constvoid*b,size_tbn){uintptr_tap=(uintptr_t)a,bp=(uintptr_t)b;if(!a||!b||!an||!bn)return0;returnap<=bp?bp-ap<an:ap-bp<bn;}",
    "CAR_Overlap": "staticintCAR_Overlap(constvoid*a,size_tna,constvoid*b,size_tnb){uintptr_tx=(uintptr_t)a,y=(uintptr_t)b;if(!a||!b||!na||!nb)return0;if(na>UINTPTR_MAX-x||nb>UINTPTR_MAX-y)return1;returnx<y+nb&&y<x+na;}",
    "AmmoInventoryRange": "staticintAmmoInventoryRange(constvoid*p,size_tn){return!n||(p&&n<=UINTPTR_MAX-(uintptr_t)p);}"
}
# Review sentinels for order and multiplicity, independent of source layout.
# These detect ordinary drift. The grammar, not a checksum, enforces purity.
ROOT_ORDER, TRANSITIVE_ORDER, PAGE_CONTROL = "e1d2cd9c", "e30d1b07", "e8c7acb1"
COMMENT = re.compile(r"""//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'""", re.S)
ID = r"[A-Za-z_]\w*"
HEADER = re.compile(r"(?m)^[ \t]*(?:static\s+)?(?:inline\s+)?(?:const\s+)?"
                    r"\w+\s*\*?\s*(" + ID + r")\s*\([^;{}]*\)\s*\{")
DECL = re.compile(
    r"(?m)^[ \t]*(?:static\s+(?:(?:const|unsigned)\s+)?"
    r"(?:struct\s*\{(?:[^{}]|\{[^{}]*\})*\}|\w+)|vmCvar_t|gentity_t|level_locals_t)\s+"
    r"(?P<names>\w+(?:\s*\[[\w\s+()*/-]+\])*(?:\s*,\s*\w+(?:\s*\[[\w\s+()*/-]+\])*)*)"
    r"\s*(?:=\s*(?:\{\s*-?\d+\s*\}|\d+))?\s*;")
MODULE_REDEF = re.compile(r"(?m)^\s*#\s*(?:define|undef)\s+(" + ID + r")\b")
INCLUDE = re.compile(r'(?m)^\s*#\s*include\s+"([^"]+)"')


def require(ok, why):
    if not ok:
        raise ValueError(why)


def compact(s):
    return "".join(s.split())


@lru_cache(maxsize=64)
def clean(s):
    # Translation phase 2 precedes comment removal. Keep literals so that a
    # quoted argument or a directive inside a checked expression is rejected.
    return COMMENT.sub(lambda m: re.sub(r"[^\n]", " ", m[0])
                       if m[0].startswith("/") else m[0], s.replace("\\\n", ""))


def checksum(s):
    return f"{zlib.crc32(s.encode('ascii')):08x}"


def sources(root):
    data = {}
    for basename in FILES:
        rel = ("game/" if basename in ("g_main.c", "bg_cod1_ammo_registry.h")
               else "game/gsc_host/") + basename
        path = root / OVERLAY / rel
        if not path.is_file():
            path = root / "src" / rel
        data[rel] = path.read_text(encoding="utf-8-sig")
    return data


def apply_candidate(source, patch):
    lines = patch.read_text(encoding="utf-8-sig").splitlines()
    target = (OVERLAY / HOST).as_posix()
    require(lines[1:3] == ["--- a/" + target, "+++ b/" + target], "unexpected patch target")
    require(len(lines) > 4 and lines[3].startswith("@@ "), "one source hunk expected")
    require(all(x and x[0] in " +-" for x in lines[4:]), "unexpected patch structure")
    def part(prefix):
        return "".join(x[1:] + "\n" for x in lines[4:] if x[0] in (" ", prefix))
    before = part("-")
    require(source.count(before) == 1, "candidate hunk does not have one exact preimage")
    return source.replace(before, part("+"), 1)


def closure(data):
    reachable = {HOST, GAME}
    queue = list(reachable)
    while queue:
        path = queue.pop()
        for inc in INCLUDE.findall(data[path]):
            rel = posixpath.normpath(posixpath.join(posixpath.dirname(path), inc))
            if rel in data and rel not in reachable:
                reachable.add(rel)
                queue.append(rel)
    require(set(data) == reachable, "detached owner/reader files: " + str(sorted(set(data) - reachable)))


def function(text, match):
    start = match.end() - 1
    depth = 1
    for i in range(start + 1, len(text)):
        depth += (text[i] == "{") - (text[i] == "}")
        if not depth:
            return text[match.start(): i + 1]
    raise ValueError("unclosed function " + match[1])


@lru_cache(maxsize=64)
def classify(text):
    """Reuse unchanged source analyses only inside one audit invocation."""
    layout = COMMENT.sub(lambda m: " " * len(m[0]), text)
    layout = re.sub(r"(?m)^[ \t]*#[^\n]*", lambda m: " " * len(m[0]), layout)
    depth = cursor = 0
    objects = []
    for m in DECL.finditer(text):
        region = layout[cursor:m.start()]
        depth += region.count("{") - region.count("}")
        cursor = m.start()
        if depth:
            continue
        for declarator in m["names"].split(","):
            name = declarator.split("[", 1)[0].strip()
            objects.append((name, "[" in declarator, compact(m[0])))
    return MODULE_REDEF.findall(text), list(HEADER.finditer(text)), objects


class Audit:
    def __init__(self, data):
        self.data = {p: clean(s) for p, s in data.items()}
        closure(self.data)
        self.definitions, self.objects = {}, {}
        self.readers, self.owners, self.getters = set(), set(), set()
        self.plan, self.routes = [], []
        self.shapes = {}
        self.aliases = set()
        for path, text in self.data.items():
            aliases, definitions, objects = classify(text)
            self.aliases.update(aliases)
            for m in definitions:
                self.definitions.setdefault(m[1], []).append((path, m))
            for name, array, declaration in objects:
                self.objects.setdefault(name, []).append((path, array, declaration))

    def definition(self, name):
        defs = self.definitions.get(name, [])
        require(len(defs) == 1, f"{name}: require exactly one body, got {len(defs)}")
        path, m = defs[0]
        self.readers.add(name)
        return function(self.data[path], m)

    def descriptor(self, name, size_type):
        body = compact(self.definition(name))
        pat = (r"const" + re.escape(size_type) + r"\*" + re.escape(name) + r"\(void\)\{"
               r"staticconst" + re.escape(size_type) + r"(" + ID + r")=\{NULL(?:," + ID + r")+\};"
               r"return&\1;\}")
        require(re.fullmatch(pat, body), name + ": expected only return of own static const descriptor")
        self.getters.add(name)
        self.shapes[name] = body

    def leaf(self, name):
        if name not in self.readers:
            require(compact(self.definition(name)) == LEAVES[name], name + ": interval primitive changed")

    def interval(self, rank, chain, name, target, extent):
        self.leaf(name)
        if target.endswith("()"):
            getter = target[:-2]
            require(re.fullmatch(ID, getter), "provider expression is not a direct getter")
            self.descriptor(getter, extent)
        else:
            obj = target.removeprefix("&")
            require(obj == extent, f"{target}: sizeof must name exactly the addressed owner")
            candidates = self.objects.get(obj, [])
            require(len(candidates) == 1, f"{obj}: missing or ambiguous static owner {candidates}")
            path, array, declaration = candidates[0]
            self.shapes[obj] = declaration
            require(target.startswith("&") or array, obj + ": pointer variable is not an array")
            self.owners.add(obj)
        self.plan.append("|".join((str(rank), *chain, name, target, extent)))

    def visit(self, expr, rank, chain=()):
        if expr == "!AmmoInventoryRange(p,n)":
            self.leaf("AmmoInventoryRange")
            self.plan.append("|".join((str(rank), *chain, "!AmmoInventoryRange")))
            return
        hit = re.fullmatch(r"(ActorOverlap|CAR_Overlap)\(p,n,(&?\w+|\w+\(\)),sizeof\((\w+)\)\)", expr)
        if hit:
            self.interval(rank, chain, *hit.groups())
            return
        callee = re.fullmatch(r"(" + ID + r")\(p,n\)", expr)
        require(callee, "unsupported fixed operation: " + expr[:180])
        name = callee[1]
        require(name not in chain and len(chain) < 16, "recursive fixed reader: " + name)
        body = compact(self.definition(name))
        match = re.fullmatch(r"(?:static)?int" + re.escape(name) +
                             r"\(constvoid\*p,size_tn\)\{(?:if\(([^;]+)\)return1;)?return([^;]+);\}", body)
        require(match, f"{name}: only pure overlap unions and early positive returns allowed")
        for group in match.groups():
            if group:
                for term in group.split("||"):
                    self.visit(term, rank, chain + (name,))

    def check(self):
        raw = self.definition(FUNCTION)
        require(raw.splitlines().count(ANCHOR) == 1, "restore exact zero-length instrumentation anchor")
        body = compact(raw)
        require(body.startswith("int" + FUNCTION + "(constvoid*pointer,size_tsize){"), "root signature changed")
        body = body[body.index("{") + 1:-1]
        first = body.index("for(;;){") + len("for(;;){")
        last = body.index("#if", first)
        control = body[:first] + body[last:]
        require(checksum(control) == PAGE_CONTROL, "page guard, table privacy or publication changed")
        dispatch = body[first:last]
        pos = 0
        for branch in re.finditer(r"if\((checkFixed|!pageProbe)&&(.+?)\)(break|return1);", dispatch):
            require(branch.start() == pos, "unexpected unguarded root statement")
            pos = branch.end()
            route, terms, result = branch.groups()
            fixed = route == "checkFixed"
            require(result == ("break" if fixed else "return1"), "wrong refusal route")
            if terms.startswith("("):
                require(terms.endswith(")"), "incomplete alternatives")
                terms = terms[1:-1]
            elif "||" in terms:
                raise ValueError("alternatives must share the same guard")
            for expr in terms.split("||"):
                self.routes.append(route + ":" + expr)
                if fixed:
                    self.visit(expr, len(self.routes))
                else:
                    require(re.fullmatch(ID + r"\(pointer,size\)", expr), "live reader did not receive original range")
        require(pos == len(dispatch), "unparsed root suffix")
        require(checksum("\n".join(self.routes)) == ROOT_ORDER, "root order or fixed/live classification changed")
        require(checksum("\n".join(self.plan)) == TRANSITIVE_ORDER, "transitive owner order changed")
        aliases = self.aliases & (self.readers | self.owners | {"sizeof", "pointer", "size", "checkFixed",
            "pageProbe", "cod1EntityPageFacts", "p", "n", "pageState", "spanPage",
            "C1_PAGE_NEW", "C1_PAGE_EXACT", "C1_PAGE_CLEAR", "bitShift"})
        require(not aliases, f"source macro shadows checked input: {sorted(aliases)}")
        nfixed = sum(x.startswith("checkFixed:") for x in self.routes)
        result = dict(ordinary=len(self.routes), fixed=nfixed, live=len(self.routes)-nfixed,
                      transitive_readers=len(self.readers)-1, owners=len(self.owners),
                      descriptors=len(self.getters),
                      intervals=sum(not t.endswith("!AmmoInventoryRange") for t in self.plan),
                      invalid_guards=sum(t.endswith("!AmmoInventoryRange") for t in self.plan))
        require(tuple(result.values()) == (36,23,13,27,63,10,75,2), "unexpected closure " + str(result))
        return result

    def manifest(self):
        def digest(shape):
            return hashlib.sha256(shape.encode("utf-8")).hexdigest()
        # Neither line numbers nor code addresses survive compilation changes.
        # Keep the expressions in refusal order, including repeated owners.
        return dict(version=1, routes=self.routes, plan=self.plan,
                    owner_shapes={k: digest(v) for k,v in sorted(self.shapes.items())})

    def intervals(self):
        lines = ["/* Audit output only. Expand inside the complete campaign GAME translation unit.",
                 " * C1_FIXED_INTERVAL(root ordinal, leaf ordinal, overlap, address, bytes)",
                 " * C1_FIXED_INVALID(root ordinal, leaf ordinal) records invalid-range guards.",
                 " * Keep both ordinals in the index. Numeric addresses never persist. */"]
        for ordinal, row in enumerate(self.plan, 1):
            values = row.split("|")
            rank = values[0]
            if values[-1] == "!AmmoInventoryRange":
                lines.append(f"C1_FIXED_INVALID({rank}, {ordinal})")
            else:
                op, address, owner_type = values[-3:]
                lines.append(f"C1_FIXED_INTERVAL({rank}, {ordinal}, {op}, {address}, sizeof({owner_type}))")
        return "\n".join(lines) + "\n"


def selftests(data):
    """Ensure the audit rejects realistic edits, without touching any file."""
    original = Audit(data)
    original.check()
    shifted = Audit({name: "\n\n/* Lines moved. */\n" + text for name, text in data.items()})
    shifted.check()
    require(original.manifest() == shifted.manifest() and original.intervals() == shifted.intervals(),
            "a line-number shift changed the interval manifest")
    cases = [
        ("g_cod1_actor_model_registry.inc", "static cod1ActorRegisteredModel_t cod1ActorRegisteredModels[MAX_MODELS];",
         "static void Displaced(void){\nstatic cod1ActorRegisteredModel_t cod1ActorRegisteredModels[MAX_MODELS];\n}"),
        ("g_cod1_entity_host.c", ANCHOR, "    if(!size)return 0;"),
        ("g_cod1_entity_host.c", "pageState!=C1_PAGE_CLEAR", "pageState==C1_PAGE_EXACT"),
        ("g_cod1_entity_host.c", "ActorSightPrivate(pointer,size)", "ActorSightPrivate(p,n)"),
        ("g_cod1_entity_host.c", "if(!pageProbe && StartOriginPrivate(pointer,size))return 1;",
         "if(checkFixed && StartOriginPrivate(p,n))break;"),
        ("g_cod1_actor_drop_factory.inc", "&cod1ActorDrop,sizeof(cod1ActorDrop)",
         "cod1ActorDrop.callerUser,sizeof(cod1ActorDrop)"),
        ("g_cod1_entity_delete_runtime_actor.inc", "return ActorOverlap(p,n,&cod1RuntimeDeleteOwner",
         "SomeCallback();return ActorOverlap(p,n,&cod1RuntimeDeleteOwner"),
        ("g_cod1_entity_delete_transaction.inc", "return RuntimeActorDeletePrivate(p,n)||",
         "return ActorSightPrivate(p,n)||"),
        ("g_cod1_actor_attachment_queries.inc", "static const GscAttachmentQueryHost host=",
         "const GscAttachmentQueryHost host="),
        ("g_cod1_entity_links.inc", "return &h;", "return CurrentLinkHost();"),
        ("g_cod1_weapon_classname.inc", "&weaponClassView,sizeof(weaponClassView)",
         "&weaponClassView,sizeof(g_developer)"),
        ("g_cod1_actor_model_registry.inc", "static cod1ActorRegisteredModel_t cod1ActorRegisteredModels[MAX_MODELS];",
         "static cod1ActorRegisteredModel_t *cod1ActorRegisteredModels;"),
        ("g_cod1_yaw_motion.inc", "G_Cod1YawMotionHost(),sizeof(GscYawMotionHost)",
         "G_Cod1YawMotionHost(),sizeof(GscEntityHost)"),
        ("g_cod1_actor_registry.inc", "bp - ap < an", "bp - ap <= an"),
        ("bg_cod1_ammo_registry.h", "na>UINTPTR_MAX-x", "na>=UINTPTR_MAX-x"),
        ("g_cod1_ammo_inventory.inc", "n<=UINTPTR_MAX-(uintptr_t)p", "n<UINTPTR_MAX-(uintptr_t)p"),
    ]
    for name, old, new in cases:
        key, = [k for k in data if k.endswith("/" + name)]
        src = data[key]
        require(old in src, "refresh mutation fixture: " + name + " " + old)
        changed = dict(data)
        changed[key] = src.replace(old, new)
        try:
            Audit(changed).check()
        except ValueError:
            continue
        raise ValueError("audit accepted invalid mutation in " + name + ": " + new)
    shadow = dict(data)
    shadow[HOST] = "#define cod1ActorDrop alias\n" + data[HOST]
    try:
        Audit(shadow).check()
    except ValueError:
        return len(cases) + 1
    raise ValueError("macro shadow accepted")


def check_instrument(root, data):
    mod = runpy.run_path(str(root / "tools/actor_benchmark/instrument.py"))
    spec = dict(path=HOST, name=FUNCTION, group="Actor", actor="-1", wrap=True)
    instrumented = mod["instrument"](mod["Sites"](), data[HOST], spec, False, hot=True)
    require(instrumented != data[HOST] and ANCHOR in instrumented,
            "benchmark wrapper did not preserve the checked line")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--patch", action="append", type=Path, default=[],
                        help="virtually apply a single campaign root hunk, repeatable")
    parser.add_argument("--self-test", action="store_true", help="reject in-memory negative mutations")
    parser.add_argument("--instrument", action="store_true", help="try the project's actual Python wrapper")
    parser.add_argument("--plan", action="store_true", help="print ordered symbolic intervals for review")
    parser.add_argument("--check-plan", type=Path, help="compare a prior --plan JSON ignoring source positions")
    parser.add_argument("--emit-intervals", action="store_true", help="print ordered C macro input instead of JSON")
    parser.add_argument("--check-intervals", type=Path, help="compare a prior --emit-intervals output")
    args = parser.parse_args()
    root = args.root.resolve()
    data = sources(root)
    for patch in args.patch:
        data[HOST] = apply_candidate(data[HOST], patch)
    audit = Audit(data)
    result = audit.check()
    if args.self_test:
        result["mutations_rejected"] = selftests(data)
        result["position_independent"] = True
    if args.instrument:
        result["instrumented"] = check_instrument(root, data)
    if args.check_plan:
        previous = json.loads(args.check_plan.read_text(encoding="utf-8-sig"))
        require(previous.get("manifest") == audit.manifest(),
                "ordered paths, descriptor or object declarations changed since the saved audit")
        result["manifest_matches"] = True
    if args.check_intervals:
        require(args.check_intervals.read_text(encoding="utf-8-sig") == audit.intervals(),
                "stale or edited symbolic interval list")
        result["intervals_match"] = True
    if args.emit_intervals:
        print(audit.intervals(), end="")
        return
    if args.plan:
        result["manifest"] = audit.manifest()
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
