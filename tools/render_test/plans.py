"""Capture plans shared by the console and offline range tools."""
from dataclasses import astuple, dataclass
from pathlib import Path
import re

from catalog import ZONES, safe

HEADER = "#render_test_capture_v1\n"


@dataclass(frozen=True)
class Shot:
    label: str
    zone: str
    page: int = -1
    slot: int = -1
    camera: int = 1
    ms: int = 850
    solo: int = 1
    distance: int = 0
    angle: int = -361
    overlay: int = 0
    background: int = 0
    height: int = -801
    anim: str = "-"

    @property
    def key(self):
        return f"{self.zone}/{self.page}/{self.slot}"

    def validate(self, pages=None):
        numbers = astuple(self)[2:12]
        bounds = [(-1, 4095), (-1, 7), (0, 5), (0, 86400000), (0, 1),
                  (0, 2800), (-361, 360), (0, 1), (0, 2), (-801, 1400)]
        if (not re.fullmatch(r"[a-zA-Z0-9_-]{1,47}", self.label)
                or len(self.zone) != 1 or self.zone not in ZONES
                or any(type(n) is not int or not a <= n <= b
                       for n, (a, b) in zip(numbers, bounds))
                or 0 < self.distance < 64 or not safe(self.anim, 127) or " " in self.anim):
            raise ValueError(f"invalid capture parameters {self}")
        if self.anim.lower().startswith("view/") and (
                self.zone != "F" or self.page != -1 or self.slot < 0
                or not re.fullmatch(r"[a-zA-Z0-9_-]{1,47}", self.anim[5:])):
            raise ValueError("use view/<weapon> on F demo slots 0..7")
        if self.anim.lower().startswith("link/") and (
                self.zone != "E" or self.page != -1 or self.slot != -1
                or self.anim[5:] not in ("1", "2")):
            raise ValueError("use link/1 or link/2 for the E demo with slot -1")
        if self.anim.lower().startswith("vehicle/") and (
                self.zone != "E" or self.page != -1 or self.slot != -1
                or self.anim[8:].lower() != "germanfordtruck"):
            raise ValueError("use vehicle/germanfordtruck for the E demo with slot -1")
        if pages is not None and self.page != -1:
            entries = pages.get((self.zone, self.page))
            if not entries or self.slot >= len(entries):
                raise ValueError(f"unknown case {self.key}")
        return self


def encode(plan, pages=None):
    if not 1 <= len(plan) <= 256 or len({s.label.lower() for s in plan}) != len(plan):
        raise ValueError("use 1 to 256 unique shot labels per process")
    body = ["\t".join(map(str, astuple(s.validate(pages)))) + "\n" for s in plan]
    data = (HEADER + "".join(body)).encode("ascii")
    if len(data) > 65536 or max(map(len, body)) > 320:
        raise ValueError("plan exceeds the client byte budget")
    return data


def decode(data, pages=None):
    text = data.decode("ascii")
    if not text.startswith(HEADER) or not text.endswith("\n"):
        raise ValueError("plan must have a version header and LF line endings")
    rows = []
    for line in text[len(HEADER):-1].split("\n"):
        label, zone, *values, anim = line.split("\t")
        if len(values) != 10:
            raise ValueError("expected 13 fields")
        rows.append(Shot(label, zone, *map(int, values), anim))
    if encode(rows, pages) != data:
        raise ValueError("noncanonical plan")
    return rows


def by_page(cases):
    result = {}
    for entry in cases.values():
        result.setdefault((entry.zone, entry.page), []).append(entry)
    return result


def selection(pages, args):
    if args.plan:
        return decode(Path(args.plan).read_bytes(), pages)
    zones = args.zone or ZONES
    if (not zones or any(c not in ZONES for c in zones)
            or len(set(zones)) != len(zones)):
        raise ValueError("specify each selected zone once, e.g. --zone DEF")
    if args.page is not None and len(zones) != 1:
        raise ValueError("a specific page requires exactly one zone")
    if args.page is not None:
        selected = [(zones, args.page)]
    elif args.all or args.kind or args.name:
        selected = [k for k in pages if k[0] in zones]
    else:
        selected = [(z, -1) for z in zones]
    shots = []
    for zone, page in selected:
        group = pages.get((zone, page), [])
        if page >= 0 and not group:
            raise ValueError(f"unknown page {zone}/{page}")
        if args.name or args.kind or args.each:
            if page < 0:
                raise ValueError("choose a catalog page or --all for individual entries")
            slots = [e.slot for e in group if (not args.kind or args.kind == e.kind)
                     and (not args.name or args.name.casefold() == e.name.casefold())
                     and (args.slot == -1 or args.slot == e.slot)]
        else:
            slots = [args.slot]
        for slot in slots:
            for ms in args.time:
                for cam in args.camera:
                    for bg in args.background:
                        label = f"{zone.lower()}{page}_{slot}_c{cam}_t{ms}_b{bg}"
                        shots.append(Shot(label, zone, page, slot, cam, ms, 1, args.distance,
                                     args.angle, int(args.overlay), bg,
                                     args.height, args.anim).validate(pages))
    if not shots or len(shots) != len({s.label for s in shots}):
        raise ValueError("no matching entries or repeated camera, time or background")
    return shots


def segments(shots, limit, page_limit):
    # Every process starts with an empty level registry. Cap distinct pages as
    # well as shots. Otherwise a run could hit MAX_MODELS well before 256.
    if not 1 <= limit <= 256 or not 1 <= page_limit <= 12:
        raise ValueError("use --batch 1..256 and --pages-per-batch 1..12")
    batch, pages, size = [], set(), len(HEADER)
    for s in shots:
        key = s.zone, s.page
        length = len(encode([s])) - len(HEADER)
        if batch and (len(batch) == limit or size + length > 65536
                      or (key not in pages and len(pages) >= page_limit)):
            yield batch
            batch, pages, size = [], set(), len(HEADER)
        batch.append(s)
        pages.add(key)
        size += length
    if batch:
        yield batch
