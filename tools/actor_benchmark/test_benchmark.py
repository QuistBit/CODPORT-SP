#!/usr/bin/env python3
"""Read synthetic telemetry, exercise failure paths and guard matched comparisons."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
import re

import bench
import compare
import instrument
import report as r


def event(kind, frame, time, rows, wall):
    stream = r.HEADER.pack(kind, frame, time, len(rows), 0, 0, 3, 0, wall, 90, 2)
    for index, total, own in rows:
        stream += r.ROW.pack(index, 1, total, own, total, own, *([0]*10))
    return stream


def trace(missing_edge=False, unbalanced=False):
    sites = [["ENGINE", "Com_Frame", "scope"], ["SERVER", "SV_Tick", "scope"],
             ["SERVER", "SV_EarlyWork", "scope"], ["Actor", "move", "scope"]]
    info = json.dumps(dict(sites=sites, version=1, sealed_edges=True, memory=True, hot=False)).encode()
    body = r.PREAMBLE.pack(0x31504241, 1, len(info), 3584, 1_000_000) + info
    body += event(3, 20, 200, [(2, 6, 6)], 6)
    body += event(1, 20, 150, [(0, 15, 9), (2, 6, 6)], 16)
    body += event(2, 21, 200, [(1, 11, 3), (3, 8, 8)], 11)
    body += event(1, 21, 200, [(0, 26, 15 + unbalanced), (1, 11, 3), (3, 8, 8)], 27)
    hist = [(0, 15, 1), (0, 26, 1), (1, 11, 1), (2, 6, 1), (3, 8, 1)]
    edges = [(0, 2, 1, 6), (0, 1, 1, 11), (1, 3, 1, 8)]
    if missing_edge:
        edges.pop()
    body += r.HEADER.pack(4, 0, 0, len(hist), 0, 0, 0, len(edges), 0, 0, 0)
    return (body + b"".join(r.SAMPLE.pack(*x) for x in hist) +
            b"".join(r.EDGE.pack(*x) for x in edges) + b"ABP1END\n")


def parse(data):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d)/"profile.bin"
        path.write_bytes(data)
        return r.Profile(path)


def matrix():
    trial = dict(status="MEASURED", case="move", count=2, repeat=0, samples=[dict(state="aabbccdd")],
                 engine_tick_ms=r.stats([1, 2, 3]), frame_ms=r.stats([15, 18, 19]),
                 runtime=dict(renderer="M"), maps={"actor": "arena"})
    return dict(schema="actor-matrix-v1", source="rev", unchanged=True, settings=dict(profile=0),
                platform="x86", cpu="local", archives={}, trials={"move-02-00": trial})


class ActorTests(unittest.TestCase):
    def test_retired_script_preserves_first_failure(self):
        early = b"[R227] sound completion failed: voice client failed/cancelled; no dialog_done generated"
        clean = (b"[R227] voice cancelled owner=209 sequence=17, no live waiter\r\n"
                 b"[stream auto] cancelled owner=217 generation=1 seq=19 waiting=0\r\n"
                 b"[R227 ENGINE] seq=14 reason=play\r\n")
        self.assertIsNone(bench.engine_failure(clean))
        raw = clean + early + b"\r\n[ActorBench] end time=6550\r\n[GSC_TICK_ABORT] map=actor_benchmark\n"
        self.assertEqual(bench.engine_failure(raw), early.decode("ascii"))
        with self.assertRaisesRegex(ValueError, "sound completion failed"):
            bench.inspect(raw.decode("latin1"), "damage", 16, 2003, 5500, 1000)
        self.assertIsNone(bench.engine_failure(b"prefix: " + early))
        self.assertEqual(len(bench.engine_failure(b"ERROR: " + b"!" * 400)), 256)
        with tempfile.TemporaryDirectory() as output:
            f = Path(output) / "console.log"
            progress = bench.Progress()
            f.write_bytes(clean + early[:12])
            self.assertIsNone(bench.engine_failure(progress.read(f, 1)))
            with f.open("ab") as stream:
                stream.write(early[12:] + b"\n")
            self.assertEqual(bench.engine_failure(progress.read(f, 2)), early.decode("ascii"))

    def test_insertion_does_not_change_control_flow(self):
        inject = 'if (x) C1PERF_WORK("branch",1);'
        for body, anchor, key in (
            ("if(c) f(); /* note */ else g();", "f();", "after"),
            ("if(c) { f(); }\nelse g();", "else g();", "before"),
            ("if(c) { f(); }\n#if OPT\nelse g();\n#endif", "f(); }", "after"),
            ("if(c) f();", "f();", "before"),
            ("if(c) f(); else g();", "g();", "before"),
            ("for(i=0;i<5;i++) f();", "f();", "before"),
            ("while(f(x)) g();", "g();", "before"),
            ("do { f(); } while(flag);", "f(); }", "after"),
        ):
            with self.subTest(body=body, key=key), self.assertRaises(ValueError):
                instrument.insert_probe(body, {"anchor": anchor, key: inject})
        self.assertEqual(instrument.insert_probe("if(x) f(); else g();",
                         {"anchor": "f();", "before": "{h();", "after": "}"}),
                         "if(x) {h();f();} else g();")
        self.assertEqual(instrument.insert_probe("if(x) {f();} else g();",
                         {"anchor": "f();", "after": "h();"}),
                         "if(x) {f();h();} else g();")

    def test_fill_arguments(self):
        for body in (
            "memset(node,0,offsetof(ResultsNode,a));",
            "memset(node,0,offsetof(ResultsNode,args)+bytes(node->argument));",
            "memset((unsigned char*)p+offsetof(Pending,loop),0,end-off(Pending,loop));",
            "Com_Memset(dest(i++,j++),/* , */ 0,size(a,b++));",
            'memset(dest(",",v),0,(n++,size(n,4)));',
            "memset((a[i,j]),0,n);",
        ):
            self.assertEqual(instrument.memory(body), "C1Perf_" + body)
        for body in (
            "memset(dst,42,choose(n,0,1));",
            "Com_Memset(dst,next(),bytes(x,0,n));",
            "memset(dst,(counter++,0),n);",
            "memset(dst,zero,offsetof(State,last));",
            "memset(a[i,j],0,n);",
            "memset((Pair[]){{1,2}},0,n);",
            "/* memset(x,0,n) */",
        ):
            self.assertEqual(instrument.memory(body), body)

    def test_optional_work_metrics(self):
        text = "static int read_lease(int n){return n && check(n);}"
        spec = dict(name="read_lease", group="VM", wrap=False, metrics=[
            dict(anchor="check(n)", before='(C1PERF_WORK("guard_example",1),', after=")", hot=True)])
        sites = instrument.Sites()
        self.assertEqual(instrument.instrument(sites, text, spec), text)
        self.assertEqual(sites.rows, [])
        self.assertIn("return n && (C1Perf_Work(0,1),check(n));",
                      instrument.instrument(sites, text, spec, hot=True))
        self.assertEqual(sites.rows, [("VM", "guard_example", "work")])

    def test_vm_suspend_boundary(self):
        directory = Path(__file__).resolve().parent
        specs = json.loads((directory / "points/vm_actor.json").read_text(encoding="utf-8"))
        spec, = (p for p in specs if p["name"] == "run_task_results")
        src = directory.parents[1] / "tools/source-revisions/campaign/src" / spec["path"]
        text = src.read_text(encoding="utf-8")
        for trace_memory in (False, True):
            sites = instrument.Sites()
            body = instrument.instrument(sites, text, spec, trace_memory)
            self.assertIn("if(!task->depth)task->status=TASK_DEAD;\n    else array_task_suspend(r,task);", body)
            for name in ("results_sleep", "results_wait_event"):
                self.assertIn(("VM", name, "work"), sites.rows)

    def test_slices(self):
        p = parse(trace())
        data = p.report()
        step = data["ticks"]
        self.assertEqual(step["parts"], 2)
        self.assertAlmostEqual(step["wall_ms"]["mean"], .017)
        self.assertAlmostEqual(step["groups"]["Actor"]["mean_ms"], .008)
        self.assertAlmostEqual(step["groups"]["SERVER"]["mean_ms"], .009)
        frame = data["frames"]
        self.assertAlmostEqual(sum(g["fraction"] for g in frame["groups"].values()), 1)
        self.assertAlmostEqual(frame["groups"]["Unscoped"]["mean_ms"], .001)
        self.assertEqual(frame["functions"][0]["call_us_bounds"]["p50"], [15, 15])
        part = p.report(200)
        self.assertEqual(part["frames"]["wall_ms"]["n"], 1)
        self.assertFalse(part["call_edges"])
        self.assertNotIn("call_us_bounds", part["frames"]["functions"][0])

    def test_incomplete(self):
        for data in [trace()[:-1], trace()+b"0", trace(missing_edge=True), trace(unbalanced=True)]:
            with self.assertRaises(ValueError):
                parse(data)

    def test_ranks(self):
        data = r.stats(range(1, 1001))
        self.assertEqual([data[k] for k, _ in r.QUANTILES], [500, 950, 990, 999])
        self.assertEqual(r.stats([1, 2, 99])["p99"], 99)

    def test_witness(self):
        sample = ("[ActorBench] sample ms={0} steps={1} actors=0 live=0 wire=0 moving=0 "
                  "enemies=0 peak=0 born=0 moved=0 hurt=0 died=0 acquired=0 poses=0 state=00000000\n")
        tick = "[GSC_TICK] map=actor_benchmark active=1 time={} step=50 total_us=2500 publish_us=500\n"
        log = ("[ActorBench] begin time=1050 seed=2003\n" + sample.format(0, 1) +
               "".join(tick.format(i) for i in range(1100, 1550, 50)) + sample.format(500, 11) +
               "[ActorBench] actions " + " ".join(k + "=0" for k in bench.ACTIONS) + "\n"
               "[ActorBench] witnesses contact=0 animation=0 playing=0 done=0 hit=0 lastspawn=0 waited=0\n"
               "[ActorBench] end time=1550\n")
        self.assertEqual(bench.inspect(log, "move", 0, 2003, 500, 0)["engine_tick_ms"]["mean"], 2.5)
        receipt = "[ActorBench] clock offset=117300\n"
        replay = re.sub(r"time=(\d+)", lambda m: "time=" + str(int(m[1]) + 117300), log)
        self.assertEqual(bench.inspect(receipt + replay, "move", 0, 2003, 500, 0,
                                       clock_offset=117300)["window"], [118400, 118850])
        for prefix, body, offset in (("", replay, 117300), (receipt * 2, replay, 117300),
                                     (receipt, log, 0), (receipt, log, 117300)):
            with self.assertRaises(ValueError):
                bench.inspect(prefix + body, "move", 0, 2003, 500, 0, clock_offset=offset)
        for text, count in [(log, 1), (log[:-7], 0), (log.replace("time=1400", "time=1350"), 0),
                            (log.replace("actions ", "absent "), 0),
                            (log.replace("shots=0", "shots=0 shots=0"), 0)]:
            with self.assertRaises(ValueError):
                bench.inspect(text, "move", count, 2003, 500, 0)

    def test_cover_interval(self):
        def duration(*flags):
            return bench.options(["--port", ".", "--game", ".", "--out", ".",
                                  "--source", "test", *flags]).duration
        self.assertEqual(duration(), 11000)
        self.assertEqual(duration("--case", "cover", "empty"), 11000)
        self.assertEqual(duration("--case", "move", "standing"), 6000)
        self.assertEqual(duration("--case", "cover", "--duration", "3000"), 3000)

    def test_neutral_player(self):
        opts = ["--port", ".", "--game", ".", "--out", ".", "--source", "test"]
        fixed = bench.options(opts)
        older = bench.options(opts + ["--commands", "legacy"])
        self.assertEqual(fixed.commands, "fixed")
        folder = fixed.out
        a = bench.command(fixed, folder, "combat", 1)
        b = bench.command(older, folder, "combat", 1)
        for name in ("g_syncronousClients", "ab_fixed"):
            self.assertEqual(a[a.index(name)+1], "1")
            self.assertNotIn(name, b)
        self.assertEqual(bench.command(fixed, folder, "follow", 1),
                         bench.command(older, folder, "follow", 1))
        w = dict.fromkeys(bench.WITNESSES, 0)
        actions = dict.fromkeys(bench.ACTIONS, 0)
        ok = dict(steps=240, inputs=0, moved=1, turns=0, state="abc12345")
        def verify(data, enabled=True):
            bench.validate_actions("combat", 1, dict(born=1), w, actions, data, 12000, enabled)
        verify(ok)
        verify(None, False)
        for data in (None, dict(ok, inputs=1), dict(ok, steps=239),
                     dict(ok, turns=2), dict(ok, moved=241)):
            with self.assertRaises(ValueError):
                verify(data)
        with self.assertRaises(ValueError):
            verify(ok, False)

    def test_thread_clock_is_opt_in(self):
        opts = ["--port", ".", "--game", ".", "--out", ".", "--source", "test",
                "--commands", "stationary", "--clock-offset", "117300", "--software"]
        for flags, value in (([], "1"), (["--thread-clock"], "2")):
            args = bench.options(opts + flags)
            cmd = bench.command(args, args.out, "follow", 16)
            self.assertEqual(cmd[cmd.index("sv_gscTickProfile")+1], value)
            self.assertEqual(cmd[cmd.index("com_speeds")+1], "4")
            self.assertLessEqual(cmd.count("+set") + 2, 32)
        with self.assertRaises(SystemExit):
            bench.options(opts + ["--profile", "1", "--thread-clock"])

    def test_vm_selection(self):
        opts = ["--port", ".", "--game", ".", "--out", ".", "--source", "test",
                "--commands", "stationary", "--clock-offset", "117300",
                "--profile", "3", "--software"]
        base = bench.options(opts)
        self.assertNotIn("+exec", bench.command(base, base.out, "follow", 16))
        for mode, value in (("results", 0), ("stack", 1)):
            args = bench.options(opts + ["--vm", mode])
            cmd = bench.command(args, args.out, "follow", 16)
            self.assertLessEqual(cmd.count("+set") + cmd.count("+exec") + 2, 32)
            self.assertEqual(cmd[cmd.index("+exec")+1], "ab_vm.cfg")
            self.assertLess(cmd.index("+exec"), cmd.index("+spmap"))
            self.assertEqual(cmd[cmd.index("ab_from")+1], "119350")
            self.assertEqual(bench.vm_config(mode),
                             f"set g_skill 1\nset g_cod1GscStackVm {value}\n".encode())
            with tempfile.TemporaryDirectory() as name:
                folder = Path(name)
                (folder/"main").mkdir()
                cfg = folder/"main/ab_vm.cfg"
                cfg.write_bytes(bench.vm_config(mode))
                launch = dict(vm_config=bench.digest(cfg))
                bench.verify_vm_config(folder, mode, launch)
                cfg.write_bytes(cfg.read_bytes() + b"\n")
                with self.assertRaises(ValueError):
                    bench.verify_vm_config(folder, mode, launch)
            line = f"[ActorBench] executor={mode} skill=1\n"
            self.assertEqual(bench.verify_executor(line, mode), mode)
            for s in ("", line + line, line.replace("skill=1", "skill=2"), line.replace(mode, "direct")):
                with self.assertRaises(ValueError):
                    bench.verify_executor(s, mode)

    def test_compare_vm(self):
        x, y = matrix(), matrix()
        k = "move-02-00"
        for m, mode in ((x, "results"), (y, "stack")):
            m["settings"]["vm"] = m["trials"][k]["executor"] = mode
            m["files"] = dict.fromkeys(("WolfSP.exe", "cgamex86.dll", "qagamex86.dll", "uix86.dll"), "a"*64)
        with self.assertRaises(ValueError):
            compare.compare(x, y)
        with self.assertRaises(ValueError):
            compare.compare(x, x, compare_vm=True)
        result = compare.compare(x, y, minimum=1, compare_vm=True)
        self.assertEqual(result["settings"]["vm"], ["results", "stack"])
        self.assertEqual(result["verdict"], "WITHIN_GATE")
        self.assertEqual(x["settings"]["vm"], "results")
        for path, value in ((("settings", "seed"), 2), (("files", "WolfSP.exe"), "b"*64),
                            (("source",), "other"), (("trials", k, "executor"), None),
                            (("trials", k, "samples"), []), (("trials", k, "leader"), {"moved": 1})):
            bad = copy.deepcopy(y)
            p = bad
            for part in path[:-1]:
                p = p[part]
            p[path[-1]] = value
            with self.assertRaises(ValueError):
                compare.compare(x, bad, compare_vm=True)
        for m in (x, y):
            m["files"].pop("WolfSP.exe")
        with self.assertRaises(ValueError):
            compare.compare(x, y, compare_vm=True)

    def test_stationary_follow(self):
        opts = ["--port", ".", "--game", ".", "--out", ".", "--source", "test",
                "--commands", "stationary", "--clock-offset", "117300",
                "--profile", "3", "--software", "--warmup", "1000", "--duration", "31000"]
        args = bench.options(opts)
        cmd = bench.command(args, args.out, "follow", 16)
        for key, value in {"ab_fixed": 2, "ab_clockOffset": 117300, "ab_from": 119350,
                           "ab_duration": 32000, "g_syncronousClients": 1}.items():
            self.assertEqual(cmd[cmd.index(key)+1], str(value))
        self.assertLessEqual(cmd.count("+set") + 2, 32)
        self.assertEqual(cmd[-2:], ["+spmap", "actor_benchmark"])
        w = dict.fromkeys(bench.WITNESSES, 0)
        a = dict(dict.fromkeys(bench.ACTIONS, 0), follow_bound=16, follow_goal=16,
                 follow_route=16, follow_moved=16)
        lead = dict(steps=640, inputs=0, moved=0, turns=0, state="abc12345")
        def verify(actions, leader):
            bench.validate_actions("follow", 16, dict(born=16), w, actions, leader, 32000,
                                   stationary=True)
        verify(a, lead)
        for actions, leader in ((a, None), (a, dict(lead, inputs=90)), (a, dict(lead, steps=639)),
                                (dict(a, follow_moved=0), lead)):
            with self.assertRaises(ValueError):
                verify(actions, leader)

    def test_real_actions(self):
        def check(case, count=2, **updates):
            w = dict.fromkeys(bench.WITNESSES, 0)
            a = dict.fromkeys(bench.ACTIONS, 0)
            leader = None
            if case == "follow":
                leader = dict(steps=140, inputs=90, moved=92, turns=2, state="abc12345")
            for key, value in updates.items():
                target = w if key in w else a if key in a else leader
                self.assertIn(key, target)
                target[key] = value
            bench.validate_actions(case, count, dict(born=count), w, a, leader, 7000)

        follow = dict(follow_bound=2, follow_goal=2, follow_route=2, follow_moved=1)
        cover = dict(cover_claim=3, cover_arrive=3, cover_hold=2, cover_switch=1)
        check("follow", **follow)
        check("follow", count=0)
        check("cover", **cover)
        check("combat", shots=2, fireevents=1)
        check("waiting", waited=1)
        for case, values in [
            ("follow", dict(follow, follow_route=0)), ("follow", dict(follow, follow_moved=0)),
            ("follow", dict(follow, turns=1)), ("follow", dict(follow, inputs=89)),
            ("cover", dict(cover, cover_switch=0)), ("cover", dict(cover, cover_hold=0)),
            ("combat", dict(shots=5)), ("combat", dict(fireevents=5)),
            ("waiting", {}), ("waiting", dict(waited=2))
        ]:
            with self.assertRaises(ValueError):
                check(case, **values)
        with self.assertRaises(ValueError):
            check("empty", count=0, shots=1)

    def test_frames(self):
        record = "[GSC_FRAME] map=actor_benchmark time={} frame={} wall_us=17889.500\n"
        rows = record.format(950, 1) + record.format(1050, 2) + record.format(1050, 3)
        frame = bench.frame_times(rows, 1050, 1100)
        self.assertEqual(frame["n"], 2)
        self.assertAlmostEqual(frame["mean"], 17.8895)
        with self.assertRaises(ValueError):
            bench.frame_times(rows+record.format(1100, 5), 1050, 1150)

    def test_compare_thread_counters(self):
        from campaign_log import thread_distribution
        a = matrix()
        self.assertNotIn("thread_ticks", compare.compare(a, a)["evidence"][0])
        a["settings"]["thread_clock"] = True
        x = next(iter(a["trials"].values()))
        with self.assertRaises(ValueError):
            compare.compare(a, a)
        x["thread_ticks"] = thread_distribution([(0, 100), (10000, 200), (20000, 300)])
        x["thread_frames"] = thread_distribution([(0, -1), (30000, -1), (60000, -1)])
        b = copy.deepcopy(a)
        y = next(iter(b["trials"].values()))
        y["thread_ticks"] = thread_distribution([(0, 50), (10000, 100), (20000, 150)])
        y["thread_frames"] = thread_distribution([(10000, 1), (-1, 2), (70000, 3)])
        d = compare.compare(a, b, minimum=1)
        self.assertEqual(d["verdict"], "WITHIN_GATE")
        rec = d["evidence"][0]
        ticks = rec["thread_ticks"]
        self.assertTrue(ticks["cycles"]["comparable"])
        self.assertEqual(ticks["cycles"]["statistics"]["mean"],
                         dict(before=200, after=100, saved=100, reduction_pct=50))
        self.assertEqual(ticks["cpu_ms"]["samples"][0][0]["zero"], 1)
        self.assertEqual(ticks["cpu_ms"]["statistics"]["mean"]["before"], 1.0)
        self.assertEqual(ticks["cpu_ms"]["statistics"]["p95"]["after"], 2.0)
        for unit in ("cpu_ms", "cycles"):
            self.assertFalse(rec["thread_frames"][unit]["comparable"])
            self.assertFalse(rec["thread_frames"][unit]["statistics"])
        self.assertEqual(rec["thread_frames"]["cycles"]["samples"][0][0]["unavailable"], 3)
        self.assertEqual(rec["thread_frames"]["cpu_ms"]["samples"][1][0]["unavailable"], 1)
        for path, key, value in [((), "samples", 4), (("cycles",), "zero", 4),
                                 (("cpu_ms",), "unavailable", 1),
                                 (("cycles", "observed"), "mean", float("nan"))]:
            bad = copy.deepcopy(b)
            domain = next(iter(bad["trials"].values()))["thread_ticks"]
            for part in path:
                domain = domain[part]
            domain[key] = value
            with self.assertRaises(ValueError):
                compare.compare(a, bad)

    def test_gate(self):
        a = matrix()
        self.assertEqual(compare.compare(a, a)["verdict"], "INSUFFICIENT")
        b = copy.deepcopy(a)
        self.assertEqual(compare.compare(a, b, minimum=1)["verdict"], "WITHIN_GATE")
        rec = next(iter(b["trials"].values()))
        rec["frame_ms"]["p99"] += 4
        self.assertEqual(compare.compare(a, b, minimum=1)["verdict"], "REGRESSION")
        rec["samples"][0]["state"] = "00000000"
        with self.assertRaises(ValueError):
            compare.compare(a, b)

    def test_record(self):
        import record
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            raw = folder / "test.bin"
            raw.write_bytes(trace())
            profile = r.Profile(raw)
            blob = profile.report()
            args = ("a"*40, "arena/move/5", "test", record.fingerprint(raw))
            summary, tables = record.collect(blob, *args)
            self.assertEqual(len(tables["edges"]), 3)
            self.assertEqual(summary["ticks"]["wall_ms"]["n"], 1)
            self.assertEqual(summary["frames"]["top_self"][0]["name"], "Com_Frame")
            self.assertEqual(summary["ticks"]["top_self"][0]["name"], "move")
            self.assertIsNone(tables["functions"][0]["cpu_ms"])
            record.save(folder / "records", summary, tables)
            data = (folder / "records/functions.tsv").read_text("utf8")
            self.assertIn("\tNA\t", data)
            self.assertFalse(any(row.endswith("\t") for row in data.splitlines()))
            result = json.loads((folder / "records/summary.json").read_text("utf8"))
            for path, digest in result["tables"].items():
                self.assertEqual(record.fingerprint(folder / "records" / path), digest)
            with self.assertRaises(FileExistsError):
                record.save(folder / "records", summary, tables)
            _, partial = record.collect(profile.report(200, 201), *args)
            self.assertFalse(partial["edges"])
            self.assertTrue(all(f["call_us_p95_lower"] is None for f in partial["functions"]))
            blob["frames"]["groups"]["Unscoped"]["sum_ms"] += 1
            with self.assertRaises(ValueError):
                record.collect(blob, *args)

    def test_phase(self):
        import phase
        with tempfile.TemporaryDirectory() as work:
            raw = Path(work) / "p.bin"
            raw.write_bytes(trace())
            profile = r.Profile(raw)
            first = profile.steps[0]
            profile.steps = []
            for i in range(12):
                item = copy.deepcopy(first)
                item.time = 200 + i * 50
                if i % 4 == 2:
                    item.ticks += 100
                profile.steps.append(item)
            result = phase.breakdown(profile, 200, 100)
            self.assertEqual(result["n"], 12)
            self.assertEqual(result["selected_ms"]["n"], 3)
            self.assertEqual(result["other_ms"]["n"], 9)
            self.assertAlmostEqual(result["selected_ms"]["mean"]-result["other_ms"]["mean"], .1)
            self.assertAlmostEqual(sum(x["fraction"] for x in result["phases"]), 1)
            for period, offset in ((150, 25), (50, 0), (127, 100)):
                with self.assertRaises(ValueError):
                    phase.breakdown(profile, period, offset)
            off_grid = phase.breakdown(profile, 200, 100, 250, 650)
            self.assertEqual((off_grid["n"], off_grid["trimmed"], off_grid["first"]), (8, 0, 250))
            short = phase.breakdown(profile, 200, 100, 250, 700)
            self.assertEqual((short["n"], short["trimmed"], short["last"]), (8, 1, 600))
            del profile.steps[2]
            with self.assertRaises(ValueError):
                phase.breakdown(profile, 200, 100)

    def test_sources(self):
        for value in ("../src/file.c", "game/../file.c", "/tmp/file.c", "C:/file.c", "x\\y"):
            with self.assertRaises(ValueError):
                instrument.active(Path("."), value)


if __name__ == "__main__":
    unittest.main()
