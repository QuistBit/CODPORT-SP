"""Tie range events to one shot without assigning a visual pass from telemetry."""
from dataclasses import asdict
import hashlib
from pathlib import Path
import re
import struct

from plans import decode
import static_pages
import bsp_pages
import link_check
import vehicle_check


def digest(data):
    return hashlib.sha256(data).hexdigest()


def frame_size(data, suffix):
    """Reject missing/truncated captures before comparing or reviewing them."""
    if suffix.lower() == ".tga":
        if len(data) >= 18 and data[1:3] == b"\0\2" and data[16] in (24, 32):
            w, h = struct.unpack_from("<HH", data, 12)
            if w and h and len(data) >= 18 + data[0] + w*h*(data[16]//8):
                return w, h
    elif suffix.lower() in (".jpeg", ".jpg") and data[:2] == b"\xff\xd8" and data[-2:] == b"\xff\xd9":
        i = 2
        dims = None
        while i + 4 <= len(data) and data[i] == 255:
            if data[i+1] == 255:
                i += 1
                continue
            marker = data[i+1]
            n = int.from_bytes(data[i+2:i+4], "big")
            if n < 2 or i + 2 + n > len(data):
                break
            if marker in (192, 193, 194) and n >= 8:
                h, w = struct.unpack_from(">HH", data, i+5)
                dims = w, h
            elif marker == 218 and dims and min(dims) > 0 and i + 2 + n < len(data)-2:
                return dims
            i += n + 2
    elif suffix.lower() == ".png" and data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 45:
        if data[12:16] == b"IHDR" and data[-8:-4] == b"IEND" and b"IDAT" in data:
            dims = struct.unpack_from(">II", data, 16)
            if min(dims) > 0:
                return dims
    raise ValueError(f"unrecognized or incomplete {suffix} frame")


def measure(path):
    path = Path(path)
    data = path.read_bytes()
    w, h = frame_size(data, path.suffix)
    result = dict(sha256=digest(data), bytes=len(data), width=w, height=h)
    if w*h > 33554432:
        raise ValueError("unreasonable image size")
    # Optional pixel analysis. Reading the image never modifies the capture.
    try:
        from PIL import Image, ImageStat
    except ImportError:
        if path.suffix.lower() == ".tga":
            n = data[16] // 8
            start = 18 + data[0]
            colors = data[start:start+w*h*n]
            result["flat"] = all(colors[i::n].count(colors[i]) == w*h for i in range(3))
    else:
        with Image.open(path) as image:
            if image.size != (w, h):
                raise ValueError("decoded dimensions differ from image header")
            stats = ImageStat.Stat(image.convert("RGB"))
            result.update(mean=[round(x, 3) for x in stats.mean],
                          flat=all(a == b for a, b in stats.extrema))
    return result


def compare(current, other):
    """Raw frame differences are review cues only. No scaling, alignment or masks."""
    a, b = measure(current), measure(other)
    result = dict(baseline=b, exact_bytes=a["sha256"] == b["sha256"])
    if (a["width"], a["height"]) != (b["width"], b["height"]):
        result["difference"] = "resolution"
    elif result["exact_bytes"]:
        result.update(difference="identical", max_error=0, mean_absolute_error=0)
    else:
        result["difference"] = "different-bytes"
        try:
            from PIL import Image, ImageChops, ImageStat
        except ImportError:
            if Path(current).suffix == Path(other).suffix == ".tga":
                data = [Path(p).read_bytes() for p in (current, other)]
                if data[0][:18] == data[1][:18]:
                    n = data[0][16] // 8
                    offset = 18 + data[0][0]
                    channels = a["width"] * a["height"] * 3
                    total = peak = 0
                    for i in range(offset, offset + channels//3*n, n):
                        for c in range(i, i+3):
                            e = abs(data[0][c] - data[1][c])
                            total += e
                            peak = max(peak, e)
                    result.update(max_error=peak, mean_absolute_error=round(total/channels, 5))
        else:
            with Image.open(current) as left, Image.open(other) as right:
                stats = ImageStat.Stat(ImageChops.difference(left.convert("RGB"), right.convert("RGB")))
                result.update(max_error=max(v[1] for v in stats.extrema),
                              mean_absolute_error=round(sum(stats.mean)/3, 5))
        if "max_error" in result:
            result["difference"] = "pixels" if result["max_error"] else "identical-pixels"
    return result


FIELDS = re.compile(r"(?:^| )([A-Za-z][A-Za-z0-9_]*)=(.*?)(?= [A-Za-z][A-Za-z0-9_]*=|$)")


def events(log):
    for line_no, line in enumerate(log.splitlines(), 1):
        prefix, sep, body = line.partition("[render_test] ")
        if sep and body.startswith("stage="):
            fields = dict(FIELDS.findall(body))
            if "stage" in fields:
                fields["line"] = line_no
                yield fields


def same(e, s):
    return e.get("zone") == s.zone and e.get("page") == str(s.page)


def same_scene(events, frame):
    """Keep earlier GAME/VM steps, exclude delivery samples from another handoff.

    Late tag release and chassis settlement publish a second serial. The
    original assignment and its matrices still describe the same experiment.
    Old logs have no serial on delivery events. Require it from v2 onwards.
    """
    for e in events:
        if e["stage"] in ("snapshot", "renderer") or (e["stage"] == "client" and "ent" in e):
            if ("serial" in e or frame.get("traceVersion") == "2") and (
                    not frame.get("serial") or e.get("serial") != frame["serial"]):
                continue
        yield e


def case_evidence(shot, slot, entry, section):
    """Associate by current GAME owner plus model, then by CGAME renderer handle."""
    address = f"{shot.zone}/{shot.page}/{slot}"
    lane = [e for e in section if same(e, shot) and e.get("slot") == str(slot)]
    rec = dict(case=address, status="NOT_TESTED", flags=[])
    if entry:
        rec.update(name=entry.name, kind=entry.kind, mode=entry.mode, link=entry.link)
    for e in lane:
        if e["stage"] == "binding":
            rec["binding"] = e
            if entry and e.get("source") != entry.name:
                rec["flags"].append("different-binding")
            if e.get("route") == "suggested_rig":
                rec["flags"].append("unconfirmed-animation-binding")
    game = [e for e in lane if e["stage"] in ("game", "retired")]
    client = [e for e in lane if e["stage"] == "client"]
    if shot.anim.lower().startswith("view/"):
        # A first-person sample is submitted at the camera. The world
        # model occupying that display slot is an independent subject.
        game = []
        client = [e for e in client if e.get("kind") == "viewweapon"
                  and e.get("name", "").casefold() == shot.anim[5:].casefold()]
        poses = [e for e in section if e["stage"] == "view-pose" and
                 e.get("slot") == str(slot) and e.get("age") == str(shot.ms)]
        if poses:
            rec["view_pose"] = poses[-1]
            flashes = [e for e in section if e["stage"] == "view-muzzle" and
                       e.get("slot") == str(slot) and e.get("age") == str(shot.ms)]
            if flashes:
                flash = rec["view_muzzle"] = flashes[-1]
                if not flash.get("active", "").isdigit():
                    rec["flags"].append("view-muzzle-unavailable")
                if flash.get("tag") != poses[-1].get("flash"):
                    rec["flags"].append("view-muzzle-tag-mismatch")
        else:
            rec["flags"].append("view-pose-unobserved")
    if game:
        g = game[-1]
        rec["game"] = g
        if g.get("reason"):
            rec["flags"].append("game/" + g["reason"])
            rec["outcome"] = "unavailable"
            return rec
        if g["stage"] == "retired":
            rec.update(outcome="retired")
            return rec
        rec.setdefault("name", g.get("name", ""))
        owner = g.get("ent")
        # A slot can be reused at the page boundary or by a different model
        # on the same page. Discard all earlier reports about other owners.
        start = next((e for e in reversed(game) if e.get("ent") != owner or
                      e.get("model") != g.get("model")), None)
        first = next(e["line"] for e in game if e.get("ent") == owner and
                     (not start or e["line"] > start["line"]))
        samples = [e for e in section if e["line"] >= first and e.get("ent") == owner]
        snapshots = [e for e in samples if e["stage"] == "snapshot"
                     and e.get("model") == g.get("model") and e.get("type") == g.get("type")
                     and ("item" not in g or e.get("item") == g["item"])]
        if "trajectory" in g:
            rec["flight"] = [dict((k, e[k]) for k in ("trajectory", "xyz", "angles", "time", "ground")
                                  if k in e) for e in game if e["line"] >= first]
        if g.get("visible") == "0":
            rec["flags"].append("hidden")
        if g.get("linked") == "0":
            rec["flags"].append("unlinked")
        rec["snapshot"] = snapshots[-1] if snapshots else None
        if not snapshots:
            rec["flags"].append("snapshot-unobserved")
        client = [e for e in client if e.get("ent") == owner and e["line"] >= first]
        c = client[-1] if client else None
        rec["client"] = c
        if c and c.get("received") == "1":
            if c.get("submitted") != "1":
                rec["flags"].append("client/" + c.get("route", "not-submitted"))
            submissions = [e for e in samples if e["stage"] == "renderer" and
                           e.get("handle") == c.get("handle") and
                           (not snapshots or e["line"] >= snapshots[0]["line"])]
            if submissions:
                last = submissions[-1]
                rec["renderer"] = last
                rec["materials"] = sorted({(x.get("material", "-"), x.get("shader", "-"))
                                           for x in submissions if x.get("material", "-1") != "-1"})
                rec["renderer_samples"] = submissions
                if any(x.get("default") == "1" for x in submissions):
                    rec["flags"].append("renderer/default-shader")
                if last.get("material") == "-1":
                    rec["flags"].append("renderer/" + last.get("route", "no-surface"))
            elif c.get("submitted") == "1":
                rec["flags"].append("renderer-unobserved")
        else:
            rec["flags"].append("client-unobserved")
    elif client:
        rec["client"] = client[-1]
        rec["layers"] = list({(e.get("route"), e.get("name")): e for e in client}.values())
        rec.setdefault("name", client[-1].get("name", ""))
        rec.setdefault("kind", client[-1].get("kind", ""))
        for e in rec["layers"]:
            if e.get("accepted") != "1":
                rec["flags"].append("client/" + e.get("route", "rejected"))
        if any("ent" in c for c in client):
            rec["flags"].append("game-unobserved")
    else:
        rec["flags"].append("unobserved")
    rec["outcome"] = "attention" if rec["flags"] else "captured"
    return rec


def evidence(home, pages, baseline=None, requested_size=None, *, static=False, bsp=None, fog=False, seed=None):
    """Analyze the private profile/main directory of a single run."""
    home = Path(home)
    plan = decode((home/"render_test.plan").read_bytes(), pages)
    log = (home/"console.log").read_bytes()
    text = log.decode("latin1")
    parsed = list(events(text))
    selected = [i for i, e in enumerate(parsed) if e["stage"] == "select"]
    loads = [e for e in parsed[:selected[0]] if e["stage"] == "static_load"] if static and selected else []
    complete = [e for e in parsed if e["stage"] == "complete"]
    errors = [e for e in parsed if e["stage"] in ("batch", "catalog", "page") and "reason" in e]
    warnings = [s[:360] for s in text.splitlines()
                if re.search(r"(?i)(?:^ERROR:|^FATAL:|^WARNING:.*(?:model|shader|texture|anim)|"
                             r"^RE_Register.*failed|^Failed to load|^Shader .*not found)", s)]
    record = dict(schema="render_test_evidence_v1", console_sha256=digest(log),
                  complete=False, errors=errors, warnings=list(dict.fromkeys(warnings)),
                  shots=[], attempted=len(plan))
    if seed is not None:
        seeds = [(i, e.get("value")) for i, e in enumerate(parsed) if e["stage"] == "seed"]
        if len(seeds) != 1 or seeds[0][1] != str(seed) or not selected or seeds[0][0] >= selected[0]:
            errors.append(dict(reason="seed-mismatch", expected=seed))
        else:
            record["rt_seed"] = seed
    if bsp:
        bsp_pages.admission(parsed, bsp, errors)
    for k, s in enumerate(plan):
        if k >= len(selected):
            errors.append(dict(shot=s.label, reason="not-selected"))
            continue
        i = selected[k]
        part = parsed[i:selected[k+1] if k+1 < len(selected) else None]
        start = part[0]
        if (start.get("shot") != s.label or not same(start, s) or start.get("slot") != str(s.slot)
                or start.get("time") != str(s.ms)):
            errors.append(dict(shot=s.label, reason="selection-mismatch"))
            continue
        bindings = [e for e in part if e["stage"] == "plan" and same(e, s)
                    and e.get("slot") == str(s.slot) and e.get("solo") == str(s.solo)]
        saved = [e for e in part if e["stage"] == "saved" and e.get("shot") == s.label]
        captures = [e for e in part if e["stage"] == "capture" and e.get("path") in
                    ("screenshots/"+s.label+".jpg", "screenshots/"+s.label+".tga")]
        if (len(bindings) != 1 or len(saved) != 1 or len(captures) != 1 or
                not bindings[0]["line"] < captures[0]["line"] < saved[0]["line"]):
            errors.append(dict(shot=s.label, reason="missing-or-ambiguous-capture"))
            continue
        save, cap = saved[0], captures[0]
        before = [e for e in part if e["line"] < cap["line"]]
        frames = [e for e in before if e["stage"] == "frame" and
                  e.get("serial") == save.get("serial") and e.get("time") == str(s.ms)
                  and e.get("camera") == str(s.camera)]
        if not frames:
            errors.append(dict(shot=s.label, reason="no-matching-view"))
            continue
        if fog and frames[-1].get("fog") != "1":
            errors.append(dict(shot=s.label, reason="fog-not-active"))
        # The old page can draw again between select and plan. Bindings for
        # the new selection precede plan, GAME rows and client layers follow it.
        section = [e for e in before if e["stage"] == "binding"
                   or e["line"] > bindings[0]["line"]]
        section = list(same_scene(section, frames[-1]))
        path = home / cap["path"]
        try:
            image = measure(path)
            dims = (image["width"], image["height"])
            if dims != (int(cap["w"]), int(cap["h"])) or (requested_size and
                                                         dims != tuple(requested_size)):
                raise ValueError(f"wrong resolution {dims}")
        except (OSError, KeyError, ValueError) as exc:
            errors.append(dict(shot=s.label, reason="invalid-image", detail=str(exc)))
            continue
        if image.get("flat"):
            errors.append(dict(shot=s.label, reason="uniform-image"))
        if s.slot >= 0:
            slots = [s.slot]
        elif s.page >= 0:
            slots = list(range(len(pages[(s.zone, s.page)])))
        else:
            slots = sorted({int(e["slot"]) for e in section
                            if same(e, s) and e["stage"] in ("game", "client", "retired")
                            and e.get("slot", "").isdigit() and 0 <= int(e["slot"]) <= 7})
        if not slots:
            errors.append(dict(shot=s.label, reason="no-subjects"))
        if bsp:
            rows = [bsp_pages.observation(s, pages, bsp, section, save.get("serial"), errors, case_evidence)]
        elif static:
            rows = static_pages.observations(s, pages, loads, section, save.get("serial"), errors)
        else:
            rows = [case_evidence(s, slot, pages[(s.zone, s.page)][slot] if s.page >= 0 else None,
                                  section) for slot in slots]
        if s.anim.lower().startswith("link/"):
            link_check.observe(s, section, rows, errors)
        if s.anim.lower().startswith("vehicle/"):
            vehicle_check.observe(s, section, rows, errors)
        sample = dict(shot=asdict(s), path=cap["path"], image=image, camera=frames[-1],
                      select_line=start["line"], saved_line=save["line"], cases=rows)
        if baseline:
            other = Path(baseline) / cap["path"]
            sample["comparison"] = compare(path, other) if other.is_file() else {"difference": "missing"}
        record["shots"].append(sample)
    valid = (len(complete) == 1 and complete[0].get("ok") == "1"
             and complete[0].get("captured") == complete[0].get("expected") == str(len(plan))
             and len(selected) == len(plan) and len(record["shots"]) == len(plan))
    if not valid:
        errors.append(dict(reason="incomplete-batch"))
    record["complete"] = valid and not errors
    return record
