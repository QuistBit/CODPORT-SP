"""Read the actual render_test case directory, including non-renderable cases."""
from collections import Counter
import dataclasses
import gzip
import json
from pathlib import Path


STATES = ("NOT_TESTED", "MISSING", "BROKEN", "PARTIAL", "PASS", "VERIFIED")
ZONES = "ABCDEFGHI"
CATALOG = ("render_test.tsv", "render_test.idx", "render_test.links")


def safe(value, limit=63):
    return (0 < len(value) <= limit and value.isascii() and value.isprintable()
            and not value.startswith("/") and ".." not in value
            and not set(value).intersection('"\\:;'))


@dataclasses.dataclass
class Entry:
    zone: str
    page: int
    slot: int
    kind: str
    mode: str
    name: str
    link: str = ""
    model: str = ""
    clip: str = ""

    @property
    def key(self):
        return f"{self.zone}/{self.page}/{self.slot}"

    @property
    def identity(self):
        return self.zone, self.kind, self.mode, self.name

    def initial(self):
        return dict(case=self.key, **dataclasses.asdict(self), status="NOT_TESTED")


def read_catalog(directory):
    data, index, links = [(Path(directory) / n).read_bytes() for n in CATALOG]
    if not (len(data) <= 4194304 and data.startswith(b"#render_test_v1\n") and
            len(links) <= 4194304 and links.startswith(b"#render_test_links_v2\n")):
        raise ValueError("unrecognized or oversized catalog")
    offset = len(b"#render_test_v1\n")
    cases, pages = {}, Counter()
    for line in index.decode("ascii").splitlines():
        z, number, start, length = line.split()
        page, start, length = map(int, (number, start, length))
        if (len(z) != 1 or z not in ZONES or pages[z] != page or page >= 4096 or
                offset != start or not 1 <= length <= 2048):
            raise ValueError(f"invalid index at {line!r}")
        rows = data[start:start+length]
        if len(rows) != length or not rows.endswith(b"\n"):
            raise ValueError("incomplete page")
        for slot, raw in enumerate(rows.decode("ascii").splitlines()):
            zone, p, s, kind, mode, name = raw.split("\t")
            if (zone != z or int(p) != page or int(s) != slot or slot >= 8 or
                    not safe(kind, 19) or not safe(mode, 23) or not safe(name)
                    or len(raw) >= 255 or " " in kind+mode):
                raise ValueError(f"invalid case {raw!r}")
            row = Entry(z, page, slot, kind, mode, name)
            cases[row.key] = row
        pages[z] += 1
        offset += length
    if not cases or len(data) != offset or not links.endswith(b"\n"):
        raise ValueError("index and catalog size disagree")
    for line in links.decode("ascii").splitlines()[1:]:
        z, p, s, subject, route, model, clip = line.split("\t")
        row = cases.get(f"{z}/{p}/{s}")
        if (not row or row.link or subject != row.name or not safe(model, 159)
                or not safe(clip) or route not in ("actor", "weapon", "vehicle",
                                                   "rig", "suggested_rig", "unsupported")
                or (route in ("rig", "suggested_rig") and
                    (row.kind != "xanim" or clip != subject))
                or (route == "actor" and (row.mode != "character" or
                                          not model.startswith(subject+"|")))
                or (route in ("weapon", "vehicle") and row.kind != route)
                or (route != "unsupported" and model == "-")):
            raise ValueError(f"invalid link {line!r}")
        row.link, row.model, row.clip = route, model, clip
    return cases


def lines(records):
    for record in records:
        yield (json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                          allow_nan=False) + "\n").encode("utf-8")


def initial(cases):
    """Never infer visual quality from a name, a model association, or a load."""
    return gzip.compress(b"".join(lines(x.initial() for x in cases.values())), mtime=0)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--out", type=Path, help="create a private empty results.jsonl.gz")
    args = parser.parse_args()
    entries = read_catalog(args.directory)
    if args.out:
        with args.out.open("xb") as fp:
            fp.write(initial(entries))
    print(json.dumps(dict(cases=len(entries), zones=Counter(r.zone for r in entries.values()),
                          pages=len({(r.zone, r.page) for r in entries.values()}),
                          links=Counter(r.link for r in entries.values() if r.link)), sort_keys=True))
