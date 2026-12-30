"""Read the Actor fixture's existing console records without changing GAME clocks."""
import re

# Keep one incomplete record between reads. No diagnostics from another map,
# an inactive server, the middle of a line or an interrupted final write.
_LIMIT = 1024
_ROW = re.compile(
    r"^(?:\[GSC_(?P<tick>TICK)\] map=actor_benchmark active=1 |"
    r"\[GSC_(?P<frame>FRAME)\] map=actor_benchmark |"
    r"\[ActorBench\] (?P<actor>init|begin|sample|end) )"
    r"(?P<body>[^\r\n]{1,1024})\r?\n", re.M)
_FIELDS = re.compile(r"([a-z_]+)=([^ \t\r\n]+)")
_KEYS = {"tick": ("time", "step"), "frame": ("time", "frame"),
         "init": ("seed", "duration"), "begin": ("time", "seed"),
         "end": ("time",), "sample": ("ms", "steps", "actors", "live", "wire")}
_UINT = re.compile("[0-9]{1,12}")
_US = re.compile(r"[0-9]{1,12}(?:\.[0-9]{1,6})?")


def _events(text):
    for match in _ROW.finditer(text):
        kind = (match["actor"] or match["tick"] or match["frame"]).lower()
        pairs = _FIELDS.findall(match["body"])
        raw = dict(pairs)
        if len(pairs) != len(raw):
            continue
        row = {k: int(v) for k, v in pairs if _UINT.fullmatch(v)}
        if not all(name in row for name in _KEYS[kind]):
            continue
        if kind in ("frame", "tick"):
            field = "wall_us" if kind == "frame" else "total_us"
            if not _US.fullmatch(raw.get(field, "")):
                continue
            row[field] = float(raw[field])
        if kind == "sample":
            if not re.fullmatch("[0-9a-fA-F]{8}", raw.get("state", "")):
                continue
            row["state"] = raw["state"]
        yield kind, row


class Progress:
    """Last completed signals as seen at each poll. Wall stamps are approximate."""
    def __init__(self):
        self.offset = 0
        self.pending = ""
        self.last = {}
        self.first_begin = None
        self.begin_count = 0

    def read(self, console, elapsed):
        """Keep the original 512-byte overlap for the independent error scan."""
        if not console.is_file():
            return b""
        with console.open("rb") as stream:
            if stream.seek(0, 2) < self.offset:
                self.__init__()  # A fresh log cannot inherit an old run's progress.
            start = max(0, self.offset - 512)
            stream.seek(start)
            tail = stream.read()
            new = tail[self.offset-start:]
            self.offset = stream.tell()
        if new:
            text = self.pending + new.decode("latin1")
            for kind, row in _events(text):
                if kind == "begin":
                    self.begin_count += 1
                    if self.first_begin is None:
                        self.first_begin = row
                if kind == "init" or (kind == "begin" and "begin" in self.last):
                    self.last.clear()
                clock = {"tick": "time", "frame": "frame", "sample": "steps"}.get(kind)
                old = self.last.get(kind)
                if old and (not clock or row[clock] <= old[clock]):
                    continue
                self.last[kind] = dict(row, seen_s=round(elapsed, 3))
            rest = text[text.rfind("\n")+1:]
            self.pending = rest if len(rest) <= _LIMIT else "!"
        return tail

    def snapshot(self, elapsed):
        # A paused menu may keep drawing with the server clock stopped.
        # An empty dict means no completed events were observed yet.
        return {key: dict(row, age_s=max(0, round(elapsed - row["seen_s"], 3)))
                for key, row in self.last.items()}


def batches(text, start, stop):
    """Describe the measured [start, stop) window independently of gate timings."""
    out = dict(ticks=0, classified_ticks=0, over_step_ticks=0, due4_ticks=0, due4_starts=0,
               complete_batches=0, due4_batches=0, complete_ticks=0, over_budget_batches=0)
    active = None
    first = previous = worst = None
    frames = clocks = 0
    elapsed = 0.0
    continuous = True
    for kind, row in _events(text):
        if kind not in ("tick", "frame") or not start <= row["time"] < stop:
            continue
        now = row["time"]
        if kind == "frame":
            frames += 1
            clocks += int(previous is None or now != previous["time"])
            if row["wall_us"] <= 0:
                continuous = False
            if previous is not None:
                if row["frame"] != previous["frame"]+1 or now < previous["time"]:
                    continuous = False
                elapsed += row["wall_us"]
            if worst is None or row["wall_us"] > worst["wall_us"]:
                worst = row
            if first is None:
                first = row
            previous = row
            continue
        out["ticks"] += 1
        step, cost = row["step"], row["total_us"]
        out["over_step_ticks"] += int(cost > 1000*step)
        n, due = row.get("n", 0), row.get("due", 0)
        if not step or not 1 <= n <= due:
            active = None
            continue
        out["classified_ticks"] += 1
        out["due4_ticks"] += int(due == 4)
        out["due4_starts"] += int(due == 4 and n == 1)
        if n == 1:
            active = dict(first=now, due=due, n=0, step=step, total_us=0.0)
        if (active is None or due != active["due"] or n != active["n"]+1 or
                step != active["step"] or now != active["first"] + (n-1)*step):
            active = None
            continue
        active["n"] = n
        active["total_us"] += cost
        if n == due:
            out["complete_batches"] += 1
            out["complete_ticks"] += due
            out["due4_batches"] += int(due == 4)
            out["over_budget_batches"] += int(active["total_us"] > 1000*step*due)
            # Sum logical tick costs only. Frame wall includes these services
            # plus the rest of the loop and must never be added here.
            if "peak" not in out or active["total_us"] > out["peak"]["total_us"]:
                out["peak"] = dict(first=active["first"], last=now, due=due,
                                   total_us=round(active["total_us"], 3))
            active = None
    if frames:
        display = dict(frames=frames, contiguous=continuous, peak_frame=worst["frame"],
                       peak_time=worst["time"], peak_wall_us=worst["wall_us"])
        if continuous:
            display["distinct_times"] = clocks
            if frames >= 2 and elapsed > 0:
                # The first frame can straddle the lower measurement bound.
                # Compare the endpoint clocks with exactly the intervening wall.
                game = previous["time"] - first["time"]
                display.update(game_ms=game, wall_us=round(elapsed, 3), game_per_wall=game*1000/elapsed)
        out["display"] = display
    return out
