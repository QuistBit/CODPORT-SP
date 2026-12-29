"""Correlate an optional renderer trace with a live render_test clock run."""
import os
import re
import subprocess

from evidence import events


def material(name):
    value = name.replace("\\", "/").lower()
    for ext in (".tga", ".dds", ".jpg"):
        if value.endswith(ext):
            return value[:-len(ext)]
    return value


def enable(argv, mode, shader, height):
    if mode != "clock":
        raise ValueError("--fx-trace only applies to the clock scenario")
    if not material(shader) or not shader.strip() or any(ch.isspace() for ch in shader):
        raise ValueError("specify one material or image name")
    cmd = list(argv)
    options = ["+set", "r_cod1FxTrace", "2", "+set", "r_cod1ImageTrace", "1"]
    if height is not None:
        options += ["+set", "rt_fxheight", str(height)]
    cmd[-2:-2] = options
    width = len(subprocess.list2cmdline(cmd[1:]).encode("mbcs" if os.name == "nt" else "utf-8"))
    if width >= 1024 or cmd.count("+set") >= 30:
        raise ValueError("use shorter paths for the engine")
    return cmd


def collect(log, row, shots, shader, height):
    """Report temporal candidates. A material match does not identify an emitter."""
    stream = list(events(log))
    begin, = (e["line"] for e in stream if e["stage"] == "probe-start")
    end, = (e["line"] for e in stream if e["stage"] == "probe-end")
    first, _, resumed, *seeks = shots
    target = material(shader)
    errors, warnings = [], []

    def selected(e):
        return (e.get("name") == row.name and e.get("page") == str(row.page)
                and e.get("slot") == str(row.slot))

    candidates = [e for e in stream if begin < e["line"] < resumed["line"]
                  and e["stage"] == "client" and selected(e) and e.get("zone") == row.zone
                  and e.get("kind") == "fx" and e.get("route") == "efx"]
    live = None
    if (len(candidates) == 1 and candidates[0]["line"] < first["line"]
            and candidates[0].get("accepted") == "1" and int(candidates[0].get("handle", 0)) > 0):
        live = candidates[0]["line"]
    else:
        errors.append("missing-or-ambiguous-live-script-play")
    clocks = [e for e in stream if resumed["line"] < e["line"] < seeks[-1]["line"]
              and e["stage"] == "efx-clock" and selected(e)
              and e.get("serial") == str(first["serial"])]
    if [e.get("age") for e in clocks] != [str(s["time"]) for s in seeks]:
        errors.append("unexpected-seek-stream")
    if height is not None and any(float(e.get("z", "nan")) != height for e in clocks):
        errors.append("unexpected-emitter-height")
    # Some effects are inactive at specific ages. Record rather than infer a visual defect.
    if any(e.get("live") != "1" for e in clocks):
        warnings.append("inactive-at-seek")
    uploads, draws = [], []
    for line, text in enumerate(log.splitlines(), 1):
        if "CoD1 image pixels:" in text:
            args = dict(re.findall(r"([\w/]+)=([^ ]+)", text))
            if material(args.get("name", "")) == target and args.get("level") == "0":
                uploads.append({k: v for k, v in args.items() if k not in ("rgbMin", "rgbMax")})
                uploads[-1]["line"] = line
        if "CoD1 FX draw:" not in text:
            continue
        args = dict(re.findall(r"([\w/]+)=([^ ]+)", text))
        if target not in (material(args.get("shader", "")), material(args.get("image", ""))):
            continue
        if live is not None and live < line < resumed["line"]:
            interval = "live-candidate"
            names = args.get("name/cache/gl", "").split("/")
            if len(names) != 3 or len(set(names)) != 1 or not names[0].isdigit() or int(names[0]) <= 0:
                warnings.append("inconsistent-live-texture-binding")
            if args.get("default") != "0" or args.get("tex2D") != "1":
                warnings.append("default-or-disabled-live-texture")
        elif line < begin:
            interval = "pregame"
        elif line >= end:
            interval = "after-probe"
        elif line >= resumed["line"]:
            interval = "resume-or-seek"
        else:
            interval = "unattributed"
        args.update(line=line, interval=interval)
        draws.append(args)
    if not any(d["interval"] == "live-candidate" for d in draws):
        warnings.append("no-distinct-live-draw-receipt")
    return dict(material=shader, requested_height=height, script_play=candidates, seeks=clocks,
                uploads=uploads, draws=draws, warnings=sorted(set(warnings)), errors=errors)
