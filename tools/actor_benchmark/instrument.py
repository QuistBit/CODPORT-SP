#!/usr/bin/env python3
"""Stage measured C sources from a matching runtime checkout. Never edit the original tree."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import posixpath
import re
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SKIP = re.compile(r'''//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*' ''', re.S | re.X)
ALLOC = "malloc calloc realloc Z_Malloc S_Malloc Hunk_Alloc Hunk_AllocateTempMemory G_Alloc trap_Alloc GSC_RUNTIME_CALLOC COD1_GSC_VFS_CALLOC".split()
RAM = re.compile(r"\b(memset|memcpy|memmove|memcmp|Com_Memset|Com_Memcpy|" + "|".join(ALLOC) + r")\s*(?=\()")
PHASES = {"Com_Frame": "ENGINE", "SV_Tick": "SERVER", "SV_EarlyWork": "SERVER"}


def active(root, name):
    rel = Path("src", name)
    if rel.is_absolute() or not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9._/-]*", name) or ".." in rel.parts:
        raise ValueError(f"unsafe source name {name}")
    overlay = root / "tools/source-revisions/campaign" / rel
    return overlay if overlay.is_file() else root / rel


def blank(text):
    return SKIP.sub(lambda m: re.sub("[^\n]", " ", m[0]), text)


def after(text, start):
    pairs = {"(": ")", "{": "}", "[": "]"}
    char = text[start]
    depth = 1
    for i in range(start + 1, len(text)):
        if text[i] == char:
            depth += 1
        elif text[i] == pairs[char]:
            depth -= 1
            if not depth:
                return i + 1
    raise ValueError("unbalanced definition")


def definition(source, name):
    scan = blank(source)
    found = []
    for m in re.finditer(r"\b" + name + r"\s*\(", scan):
        close = after(scan, m.end() - 1)
        body = close + len(scan[close:]) - len(scan[close:].lstrip())
        if scan[body:body+1] != "{":
            continue
        start = scan.rfind("\n", 0, m.start()) + 1
        if not scan[start:m.start()].strip():
            start = scan.rfind("\n", 0, start - 1) + 1
        prefix = scan[start:m.start()]
        if not re.fullmatch(r"[\s*\w]+", prefix):
            raise ValueError(f"{name} unsupported type {prefix!r}")
        found.append((start, m.start(), m.end(), close, body, after(scan, body)))
    if len(found) != 1:
        raise ValueError(f"{name}: {len(found)} definitions, expected one")
    return found[0]


def names(parameters):
    if parameters.strip() in ("", "void"):
        return []
    args, i, start = [], 0, 0
    parameters += ","
    while i < len(parameters):
        if parameters[i] in "([":
            i = after(parameters, i)
            continue
        if parameters[i] == ",":
            item = parameters[start:i].strip()
            fn = re.search(r"\(\s*\*\s*(\w+)\s*\)", item)
            ident = fn or re.search(r"\b(\w+)\s*(?:\[[^\]]*\]\s*)*$", item)
            if not ident or "..." in item:
                raise ValueError(f"unsupported C argument {item!r}")
            args.append(ident[1])
            start = i + 1
        i += 1
    return args


def zero_fill(scan, start):
    """Recognize a literal zero as the second macro argument."""
    # The C preprocessor protects commas in parentheses, including those
    # inside offsetof(), casts of callers' expressions and nested calls.
    # An unprotected comma inside braces or brackets would split the macro.
    commas = []
    pos = start + 1
    while pos < len(scan):
        if scan[pos] == "(":
            pos = after(scan, pos)
            continue
        if scan[pos] == ")":
            return len(commas) == 2 and scan[commas[0] + 1:commas[1]].strip() == "0"
        if scan[pos] == ",":
            commas.append(pos)
        pos += 1
    raise ValueError("unbalanced zero fill")


def memory(body):
    # Count explicit byte operations in the observed definitions only. The
    # compiler may inline/elide them. This is not a DRAM bandwidth counter.
    scan = blank(body)
    edits = []
    for match in RAM.finditer(scan):
        key = match[1]
        if key in ("memset", "Com_Memset"):
            # Only literal zero fills count as zeroing. Keep nonzero fills
            # untouched and never re-evaluate an expression just to classify it.
            if not zero_fill(scan, match.end()):
                continue
        if key in ALLOC:
            end = after(scan, match.end())
            start = match.start()
            member = re.search(r"\b\w+(?:\.|->)$", scan[:start])
            if member:
                start = member.start()
            edits.extend(((start, start, "C1Perf_Alloc("), (end, end, ")")))
        else:
            edits.append((match.start(), match.end(), "C1Perf_" + key))
    for a, b, replace in sorted(edits, reverse=True):
        body = body[:a] + replace + body[b:]
    return body


def once(source, old, new):
    if not old or source.count(old) != 1:
        raise ValueError(f"expected a unique anchor, got {source.count(old)} for {old!r}")
    return source.replace(old, new)


def insert_probe(body, metric):
    """Refuse an anchor that would steal an unbraced C branch."""
    anchor = metric["anchor"]
    before, tail = metric.get("before", ""), metric.get("after", "")
    staged = once(body, anchor, before + anchor + tail)
    at = body.index(anchor)
    # Inspect the original statement around each boundary. Comments, quoted
    # strings and conditional compilation lines must not hide an 'else'.
    scan = blank(body)
    scan = re.sub(r"(?m)^[ \t]*#[^\n]*", lambda m: " " * len(m[0]), scan)
    wraps = before.lstrip().startswith("{") and tail.rstrip().endswith("}")
    for offset, code in ((at, before), (at + len(anchor), tail)):
        if not code:
            continue
        left = scan[:offset].rstrip()
        right = scan[offset:].lstrip()
        if wraps:
            # Legal instrumentation of the whole statement under an if.
            joined = blank(before + anchor + tail).strip()
            if after(joined, 0) != len(joined):
                raise ValueError(f"probe has a trailing statement at {anchor!r}")
            continue
        if re.match(r"else\b", right):
            raise ValueError(f"probe splits if/else at {anchor!r}")
        loop = re.match(r"while\s*\(", right)
        if loop and re.search(r"\bdo\b", left):
            close = after(right, loop.end() - 1)
            if right[close:].lstrip().startswith(";"):
                raise ValueError(f"probe splits do/while at {anchor!r}")
        if code.lstrip().startswith("{"):
            continue
        if re.search(r"\b(?:else|do)$", left):
            raise ValueError(f"probe precedes unbraced body at {anchor!r}")
        if left.endswith(")"):
            depth = 1
            for i in range(len(left) - 2, -1, -1):
                depth += (left[i] == ")") - (left[i] == "(")
                if depth == 0:
                    if re.search(r"\b(?:if|for|while|switch)\s*$", left[:i]):
                        raise ValueError(f"probe precedes unbraced body at {anchor!r}")
                    break
    return staged


class Sites:
    def __init__(self):
        self.rows = []
        self.labels = {}

    def add(self, group, name, kind="scope"):
        if not all(re.fullmatch(r"\w+", s) for s in (group, name)):
            raise ValueError((group, name))
        if name in self.labels:
            index = self.labels[name]
            if self.rows[index] != (group, name, kind):
                raise ValueError(f"site collides with {name}")
            return index
        index = len(self.rows)
        self.rows.append((group, name, kind))
        self.labels[name] = index
        return index

    def metrics(self, body, group):
        def sub(m):
            if m[1]:
                return "C1Perf_Begin(" + str(self.add(m[1], m[2])) + ","
            return "C1Perf_" + m[3].title() + "(" + str(self.add(group, m[4], m[3].lower())) + ","
        body = re.sub(r'C1PERF_BEGIN\(\s*"(\w+)"\s*,\s*"(\w+)"\s*,|C1PERF_(WORK|QUERY)\(\s*"(\w+)"\s*,', sub, body)
        body = body.replace("C1PERF_END()", "C1Perf_End()")
        if "C1PERF_" in body:
            raise ValueError("unknown probe in " + body[:50])
        return body


def instrument(sites, text, spec, trace_memory=True, *, hot=False):
    # A thin compatibility wrapper may delegate to a common implementation.
    # Measure that body once under the original report label.
    label, group = spec["name"], spec["group"]
    name = spec.get("implementation", label)
    if not re.fullmatch(r"[A-Za-z_]\w*", name):
        raise ValueError(f"invalid implementation name {name!r}")
    start, at, params, close, brace, end = definition(text, name)
    body = text[brace:end]
    try:
        for metric in spec.get("metrics", ()):
            if metric.get("hot") and not hot:
                continue
            body = insert_probe(body, metric)
        body = sites.metrics(body, group)
        if trace_memory:
            body = memory(body)
    except ValueError as exc:
        raise ValueError(f"{name}: {exc}") from exc
    if not spec.get("wrap", True):
        return text[:brace] + body + text[end:]
    prefix = text[start:at]
    result = re.sub(r"\b(?:static|inline|__inline|__forceinline|__cdecl|QDECL|extern)\b", "", blank(prefix)).strip()
    if not result:
        raise ValueError("missing type for " + name)
    proto = text[start:close]
    inner = "C1Measured_" + name
    decl = "static " + result + " " + inner + text[at + len(name):close]
    args = ", ".join(names(blank(text[params:close-1])))
    call = inner + "(" + args + ");"
    returns = result != "void"
    index = sites.add(group, label)
    actor = spec.get("actor", "-1")
    wrapper = (decl + ";\n" + proto + " {\n" +
               ("    " + result + " c1MeasuredResult;\n" if returns else "") +
               f"    C1Perf_Begin({index}, (int)({actor}));\n    " +
               ("c1MeasuredResult = " if returns else "") + call + "\n    C1Perf_End();\n" +
               ("    return c1MeasuredResult;\n" if returns else "") +
               "}\n" + decl + " " + body)
    return text[:start] + wrapper + text[end:]


REPLAY_SOURCE = r"""
static unsigned g_profileMapSeed;
#define C1_ACTOR_BENCHMARK_SEED (g_actorBenchmarkActive ? g_actorBenchmarkSeed : g_profileMapSeed)
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
/* Opt in at fresh SP map admission only. Do not select the synthetic world
 * or mutate the active stream after initialization. */
static unsigned C1Perf_MapSeed(const char *map, int restart) {
    char name[MAX_QPATH+1], selected[MAX_QPATH+1], seed[12], mode[3];
    unsigned v = 0, digit;
    int i;
    if (restart || !map || !map[0] || !strcmp(map,"actor_benchmark") ||
        !strcmp(map,"render_test") || strlen(map) >= MAX_QPATH) return 0;
    trap_Cvar_VariableStringBuffer("ab_replay", selected, sizeof(selected));
    if (strcmp(selected,map)) return 0;
    trap_Cvar_VariableStringBuffer("mapname", name, sizeof(name));
    trap_Cvar_VariableStringBuffer("ab_profile", mode, sizeof(mode));
    if (strcmp(name,map) || mode[0] < '1' || mode[0] > '3' || mode[1] ||
        trap_Cvar_VariableIntegerValue("g_gametype") != GT_SINGLE_PLAYER ||
        trap_Cvar_VariableIntegerValue("savegame_loading")) return 0;
    trap_Cvar_VariableStringBuffer("ab_seed", seed, sizeof(seed));
    if (seed[0] == '0') return 0;
    for (i=0; seed[i]; ++i) {
        digit = (unsigned)(seed[i]-'0');
        if (digit > 9 || v > (2147483647u-digit)/10u) return 0;
        v = v*10u + digit;
    }
    return v;
}
#endif
"""
REPLAY_INIT = r"""
    g_profileMapSeed = C1Perf_MapSeed(map, restart);
    if (g_profileMapSeed) {
        randomSeed = (int)g_profileMapSeed;
        G_Printf("[ActorReplay] seed=%u\n", g_profileMapSeed);
    }
"""


def boundaries(path, text):
    if path == "game/g_main.c":
        mark = "#define C1_ACTOR_BENCHMARK_SEED (g_actorBenchmarkActive ? g_actorBenchmarkSeed : 0u)"
        text = once(text, mark, REPLAY_SOURCE)
        mark = 'trap_Cvar_VariableStringBuffer("mapname", map, sizeof(map));\n\tif (!restart && !strcmp(map, "actor_benchmark") &&'
        before, after = mark.split("\n")
        text = once(text, mark, before + REPLAY_INIT + after)
    if path == "qcommon/common.c":
        for mark, replacement in (
            ("CL_R241TraceFrameBegin(com_frameNumber);",
             'C1Perf_Frame(com_frameNumber,Cvar_VariableIntegerValue("ab_profile"),Cvar_VariableString("fs_homepath"),Cvar_VariableIntegerValue("ab_from"),Cvar_VariableIntegerValue("ab_until"));\n    if(C1Perf_Complete() && Cvar_VariableIntegerValue("ab_exit")==1) Cbuf_AddText("quit\\n");\n    CL_R241TraceFrameBegin(com_frameNumber);'),
            ("CL_R241TraceFrameEnd();", "CL_R241TraceFrameEnd();\n    C1Perf_Finish();"),
            ("lastClientRate = periodRemainder = 0;\n        Com_FlushLog();",
             "C1Perf_Abort();\n        lastClientRate = periodRemainder = 0;\n        Com_FlushLog();"),
            ("void Com_Quit_f( void ) {", "void Com_Quit_f( void ) {\n    C1Perf_Close();")):
            text = once(text, mark, replacement)
    if path == "server/sv_main.c":
        text = once(text, "SV_RunDueFrame();", "C1Perf_Step(svs.time,1);\n            SV_RunDueFrame();\n            C1Perf_StepEnd();")
    if path == "server/sv_cod1_frame_work.inc":
        for call in ("result = SV_CallDObjFrameWork(GAME_RUN_FRAME_SLICE, svFrameSlice.target, budget);",
                     "SV_CallDObjFrameWork(GAME_RUN_FRAME, svFrameSlice.target, 0);"):
            text = once(text, call, "C1Perf_Step(svFrameSlice.target,0);\n    " + call + "\n    C1Perf_StepEnd();")
    return text


def draw_overlay(changes):
    """Attach the exact measured draw to its stage and its tessellated inputs."""
    shade, surface, submit = ("renderer/" + name for name in
                              ("tr_shade.c", "tr_surface.c", "tr_cod1_turret_actor_submission.inc"))
    if not {shade, surface, submit}.issubset(changes):
        raise ValueError("the hot draw probe requires the matching renderer capture and backend")
    text = changes[shade].decode("utf8")
    mark = '#include "tr_local.h"'
    text = once(text, mark, mark + '\n#include "c1draw_renderer.inc"')
    mark = 'void RB_BeginSurface( shader_t *shader, int fogNum ) {'
    text = once(text, mark, mark + "\n    C1Draw_Clear();")
    # Keep the inner function and timing entirely intact. Only the generated
    # wrapper receives the caller's stage and pass. Refuse unlabeled sites.
    mark = 'static void R_DrawElements( int numIndexes, const glIndex_t *indexes ) {'
    text = once(text, mark, mark.replace(" ) {", ", int c1Stage, const char *c1Pass ) {"))
    mark = 'C1Measured_R_DrawElements(numIndexes, indexes);\n    C1Perf_End();'
    text = once(text, mark, mark.replace('C1Perf_End();',
                                         'C1Draw_Record(numIndexes, indexes, c1Stage, c1Pass);'))
    calls = re.compile(r'\bR_DrawElements\( ([\w>.-]+, [\w>.-]+) \);')
    labeled = 0
    for func, stage, kind, expected in (
        ("DrawTris", -1, "wire", 1),
        ("C1Measured_DrawMultitextured", "stage", "multi", 1),
        ("ProjectDlightTexture", -1, "dlight", 3),
        ("RB_FogPass", -1, "fog", 1),
        ("C1Measured_RB_IterateStagesGeneric", "stage", "generic", 1),
        ("C1Measured_RB_StageIteratorVertexLitTexture", 0, "vertex", 1),
        ("C1Measured_RB_StageIteratorLightmappedMultitexture", 0, "lightmap", 1),
    ):
        *_, start, end = definition(text, func)
        body = text[start:end]
        matches = list(calls.finditer(blank(body)))
        count = len(matches)
        for hit in reversed(matches):
            i = hit.end(1)
            body = body[:i] + f', {stage}, "{kind}"' + body[i:]
        if count != expected:
            raise ValueError(f"{func} has {count} draw sites, expected {expected}")
        text = text[:start] + body + text[end:]
        labeled += count
    if len(re.findall(r'\bR_DrawElements\s*\(', blank(text))) != labeled + 1:
        raise ValueError("unlabeled R_DrawElements call")
    # Keep driver synchronization outside the exact measured draw.
    *_, start, end = definition(text, "R_DrawElements")
    wrapper = text[start:end]
    token = "    C1Perf_Begin("
    wrapper = once(wrapper, token,
                   "    C1Draw_SplitPre(numIndexes, indexes, c1Stage, c1Pass);\n" + token)
    text = text[:start] + wrapper + text[end:]
    changes[shade] = text.encode("utf8")

    text = changes[surface].decode("utf8")
    for mark, var in (("RB_CHECKOVERFLOW(surface->numVerts, surface->numIndexes);", "surface"),
                      ("RB_CHECKOVERFLOW( srf->numVerts, srf->numIndexes );", "srf")):
        text = once(text, mark, mark + f"\n    C1Draw_Append({var}, {var}->numIndexes);")
    changes[surface] = text.encode("utf8")

    text = changes[submit].decode("utf8")
    mark = "entity.cod1TurretActorSubmission=snapshot;*out=entity;return 1;"
    text = once(text, mark, """for(i=0;i<capture->surfaceCount;i++){
  const c1aa14Surface_t *s = &capture->surface[i];
  const void *surface = compact ? (const void *)(snapshot->compact+i) : (const void *)(snapshot->geometry+i);
  C1Draw_Source(surface, state.ownerNum, state.epochLo, state.epochHi, state.generation,
                state.sampleTick, state.hModel, s->part, s->lod, s->localSurface,
                snapshot->shader[i]->index, model->cod1TurretActor->definition.model[s->part]);
 }
 """ + mark)
    changes[submit] = text.encode("utf8")
    changes["renderer/c1draw_renderer.inc"] = (HERE / "c1draw_renderer.inc").read_bytes()
    for name in ("c1draw_hot.h", "c1draw_hot.inc"):
        changes["qcommon/" + name] = (HERE / name).read_bytes()


def staging(root, points, *, hot=False, trace_memory=True):
    paths = defaultdict(list)
    for spec in points:
        if hot or not spec.get("hot"):
            paths[spec["path"]].append(spec)
    sites = Sites()
    for name, group in PHASES.items():
        sites.add(group, name)
    changes, original = {}, {}
    for path in sorted(paths):
        source = active(root, path)
        data = source.read_bytes()
        original[path] = hashlib.sha256(data).hexdigest()
        text = data.decode("utf-8").replace("\r\n", "\n")
        for spec in paths[path]:
            text = instrument(sites, text, spec, trace_memory, hot=hot)
        text = boundaries(path, text)
        include = posixpath.relpath("qcommon/c1perf.h", posixpath.dirname(path))
        changes[path] = (f'#include "{include}"\n' + text).encode("utf-8")
    if hot and "R_DrawElements" in sites.labels:
        draw_overlay(changes)
    return changes, sites, original


def load(directory, hot=False):
    points = []
    for path in sorted(directory.glob("*.json")):
        points.extend(json.loads(path.read_text(encoding="utf-8")))
    if (len(set((x["path"], x["name"]) for x in points)) != len(points) or
            len(set((x["path"], x.get("implementation", x["name"])) for x in points)) != len(points)):
        raise ValueError("duplicate definition")
    return points


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--points", type=Path, default=HERE / "points")
    parser.add_argument("--out", type=Path, help="new directory for the profile overlay")
    parser.add_argument("--hot", action="store_true", help="include high frequency probes")
    parser.add_argument("--no-memory", action="store_true", help="omit explicit memory probes")
    parser.add_argument("--campaign-route", action="store_true",
                        help="include fixed-step local command capture and comparison hooks")
    parser.add_argument("--campaign-live", action="store_true",
                        help="sample live actor ownership, pose and player state on closed campaign GAME ticks")
    parser.add_argument("--campaign-flow", action="store_true",
                        help="sample source instruction order and Actor drops per closed GAME tick")
    parser.add_argument("--storage-calls", action="store_true",
                        help="attribute GAME storage checks to callers (standalone metric set)")
    args = parser.parse_args()
    if args.storage_calls and args.hot:
        parser.error("--storage-calls selects its own counters and excludes --hot")
    if args.campaign_live and not args.campaign_route:
        parser.error("--campaign-live requires --campaign-route")
    if args.campaign_flow and not args.campaign_route:
        parser.error("--campaign-flow requires --campaign-route")
    points = load(args.points)
    if args.storage_calls:
        import storage_calls
        args.no_memory = True
        points = storage_calls.lean(points)
    changes, sites, original = staging(args.root, points, hot=args.hot, trace_memory=not args.no_memory)
    if args.storage_calls:
        origins = storage_calls.augment(args.root, changes, sites, original)
        print(f"Attributed {len(origins)} GAME storage call sites")
    route = None
    if args.campaign_route:
        import campaign_input
        route = campaign_input.stage(args.root, changes, original, active, once)
    live = None
    if args.campaign_live:
        import route_population
        live = route_population.stage(changes, sites, once, definition)
    flow = None
    if args.campaign_flow:
        import route_flow
        flow = route_flow.stage(args.root, changes, sites, original, active, once)
    print(f"{len(points)} definitions, {len(sites.rows)} counters, {len(changes)} sources")
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        for path, data in changes.items():
            dest = args.out / "src" / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        header = args.out / "src/qcommon/c1perf.h"
        shutil.copyfile(HERE / header.name, header)
        if "qcommon/c1draw_hot.h" in changes:
            with header.open("ab") as out:
                out.write(b'\n#include "c1draw_hot.h"\n')
        metadata = dict(version=1, sealed_edges=True, sites=sites.rows, hot=args.hot, memory=not args.no_memory,
                        inputs=original)
        if route:
            metadata["campaign_input"] = route
        if live:
            metadata["campaign_live"] = live
        if flow:
            metadata["campaign_flow"] = flow
        blob = json.dumps(metadata, separators=(",", ":"), sort_keys=True)
        (args.out / "profile.json").write_text(blob + "\n", encoding="ascii")
        parts = [f"#define C1_SITE_COUNT {len(sites.rows)}",
                 "static const char c1Metadata[] = {"]
        for offset in range(0, len(blob), 32):
            parts.append(",".join(str(ord(x)) for x in blob[offset:offset+32]) + ",")
        parts.append("0};")
        (args.out / "table.h").write_text("\n".join(parts) + "\n", encoding="ascii")


if __name__ == "__main__":
    main()
