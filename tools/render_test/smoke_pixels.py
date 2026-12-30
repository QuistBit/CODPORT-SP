"""Estimate smoke opacity from paired raw render_test TGA captures.

Supply each pair in DARK LIGHT order. Use the same camera, geometry, projection,
resolution, exposure and simulation state. Only the backdrop may differ within
a pair. Capture empty frames before or after the effect. Capture smoke at the
same visible age, position, orientation and random seed on both backgrounds.
Hide overlays. Optional independently captured repeats check reproducibility.

The estimate assumes a single source-over layer with the same source colour on
both plates. Lighting changes, tone mapping, gamma and other particles can
invalidate it. This measures displayed BGR values, ignoring any TGA alpha byte.
A diagnostic signal is a review cue. The visual status always stays NOT_TESTED.

Opacity statistics cover changed pixels with stable contrast and estimated
opacity above 0.04. A zero exit code means that a report was generated.

Example
  python smoke_pixels.py --empty d0.tga l0.tga --smoke d1.tga l1.tga --out observation.json
"""
import argparse
import json
import math
from pathlib import Path
import sys

from evidence import digest, frame_size


# Pixel noise tolerances in 8-bit display codes. The minimum contrast is
# an RMS over the three channels, not a threshold on the brightest one.
DRIFT = 2
CONTRAST = 24
CHANGE = 5
RESIDUAL = 6
MIN_ALPHA = .04
OPAQUE = .95
MAX_PIXELS = 33554432


def read_tga(path, roi=None):
    """Reuse the capture validator. Return top-first, left-to-right BGR."""
    path = Path(path)
    if path.suffix.lower() != ".tga" or path.stat().st_size > 4*MAX_PIXELS + 65536:
        raise ValueError("expected a raw TGA capture")
    raw = path.read_bytes()
    w, h = frame_size(raw, ".tga")
    if w*h > MAX_PIXELS or raw[17] & 0xd0:
        raise ValueError("unsupported TGA dimensions, horizontal origin or interleaving")
    x, y, width, height = roi or (0, 0, w, h)
    if min(x, y) < 0 or min(width, height) < 1 or x+width > w or y+height > h:
        raise ValueError("region outside TGA")
    channels, offset = raw[16]//8, 18 + raw[0]
    if len(raw) != offset + w*h*channels or (raw[17] & 15) not in (0, raw[16]-24):
        raise ValueError("unexpected TGA payload length or attribute bits")
    bgr = bytearray(width*height*3)
    for row in range(height):
        src = y+row if raw[17] & 32 else h-1-(y+row)
        begin = offset + (src*w+x)*channels
        data = raw[begin:begin+width*channels]
        first, end = row*width*3, (row+1)*width*3
        if channels == 3:
            bgr[first:end] = data
        else:
            for k in range(3):
                bgr[first+k:end:3] = data[k::4]
    return bgr, dict(file=path.name, sha256=digest(raw), width=w, height=h, bits=8*channels)


def _repeat(original, other, unstable):
    if original == other:
        return dict(changed=0, maximum=0)
    count = peak = 0
    for i in range(0, len(original), 3):
        delta = max(abs(original[j]-other[j]) for j in (i, i+1, i+2))
        peak = max(peak, delta)
        if delta > DRIFT:
            unstable[i//3] = 1
            count += 1
    return dict(changed=count, maximum=peak)


def _quantiles(hist, count, total):
    """Nearest rank on a 0.001 opacity grid. The mean uses unrounded values."""
    result = dict(n=count)
    if count:
        result["mean"] = round(total/count, 5)
        for q in (5, 50, 95, 99, 100):
            target = math.ceil(count*q/100)
            for i, n in enumerate(hist):
                target -= n
                if target <= 0:
                    result[f"p{q:02}"] = i/1000
                    break
    return result


def _edge(mask, w, edges):
    """Count a sharp axis-aligned onset only next to measured clear background."""
    x0, x1 = min(x for x, _ in edges), max(x for x, _ in edges)
    y0, y1 = edges[0][1], edges[-1][1]
    result = []
    for side, pos, step, indices in (
            ("top", y0, -w, range(y0*w+x0, y0*w+x1+1)),
            ("bottom", y1, w, range(y1*w+x0, y1*w+x1+1)),
            ("left", x0, -1, range(y0*w+x0, y1*w+x0+1, w)),
            ("right", x1, 1, range(y0*w+x1, y1*w+x1+1, w))):
        hits = sum(mask[p] >= 2 and mask[p+step] == 1 for p in indices)
        result.append(dict(side=side, position=pos, span=len(indices), hits=hits,
                           fraction=round(hits/len(indices), 4)))
    best = max(range(4), key=lambda i: result[i]["fraction"])
    return dict(result[best], opposite=result[best ^ 1]["fraction"])


def _footprint(mask, w, h, count):
    """Find a rotated rectangle using only the extremes of each occupied row."""
    edges = []
    dense = 0
    for y in range(h):
        first, last = w, -1
        for x in range(w):
            p = y*w+x
            if mask[p] < 2:
                continue
            # Ignore isolated specks when fitting the rectangle.
            adjacent = ((x > 0 and mask[p-1] >= 2) + (x+1 < w and mask[p+1] >= 2)
                        + (y > 0 and mask[p-w] >= 2) + (y+1 < h and mask[p+w] >= 2))
            if adjacent >= 2:
                first, last = min(first, x), x
                dense += 1
        if last >= first:
            edges.extend(((first, y), (last, y)))
    if dense < 36 or dense < count*.95:
        return None

    def extent(angle):
        c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        u = [x*c+y*s for x, y in edges]
        v = [-x*s+y*c for x, y in edges]
        left, top = min(u)-.5, min(v)-.5
        a, b = max(u)+.5-left, max(v)+.5-top
        return a*b, angle, c, s, left, top, a, b

    area, angle, c, s, left, top, a, b = min(extent(i) for i in range(90))
    outer = [(u*c-v*s, u*s+v*c) for u in (left-2, left+a+2) for v in (top-2, top+b+2)]
    xs, ys = zip(*outer)
    clipped = min(xs) < -.5 or min(ys) < -.5 or max(xs) > w-.5 or max(ys) > h-.5
    used = known = ring = border = 0
    corners, filled, opaque = [0]*4, [0]*4, [0]*4
    for y in range(max(0, math.floor(min(ys))), min(h, math.ceil(max(ys))+1)):
        for x in range(max(0, math.floor(min(xs))), min(w, math.ceil(max(xs))+1)):
            u, v = x*c+y*s-left, -x*s+y*c-top
            if u < -2 or v < -2 or u >= a+2 or v >= b+2:
                continue
            code = mask[y*w+x]
            if u < 0 or v < 0 or u >= a or v >= b:
                ring += 1
                border += code == 1
            elif code:
                known += 1
                used += code >= 2
                if min(u/a, 1-u/a) < .20 and min(v/b, 1-v/b) < .20:
                    k = int(u > a/2) + 2*int(v > b/2)
                    corners[k] += 1
                    filled[k] += code >= 2
                    opaque[k] += code == 3

    def fraction(values):
        return [round(f/max(n, 1), 4) for f, n in zip(values, corners)]

    return dict(angle_deg=angle, sides=[round(a, 2), round(b, 2)], clipped=clipped,
                aspect=round(max(a, b)/min(a, b), 4), corner_pixels=corners,
                edge=None if clipped else _edge(mask, w, edges),
                coverage=round(min(1, known/area), 4), clear_ring=round(border/max(ring, 1), 4),
                occupancy=round(used/max(known, 1), 4),
                corner_occupancy=fraction(filled), corner_opaque=fraction(opaque))


def _measure(size, empty, smoke, unstable):
    """Infer effective opacity from the difference between light and dark plates."""
    w, h = size
    dark, light = empty
    fd, fl = smoke
    # Zero is unavailable. One is valid background. Two and three are the
    # detected layer, with three reserved for nearly opaque samples.
    mask = bytearray(w*h)
    hist = [0]*1001
    valid = brighter = changed = outside = rejected = count = opaque = semi = 0
    total = 0.
    for p in range(w*h):
        if unstable[p]:
            continue
        i = 3*p
        channels = (i, i+1, i+2)
        db, dg, dr = light[i]-dark[i], light[i+1]-dark[i+1], light[i+2]-dark[i+2]
        norm = db*db + dg*dg + dr*dr
        if norm >= 3*CONTRAST*CONTRAST:
            valid += 1
            brighter += 114*db + 587*dg + 299*dr > 0
            mask[p] = 1
        if fd[i:i+3] == dark[i:i+3] and fl[i:i+3] == light[i:i+3]:
            continue
        if all(abs(fd[j]-dark[j]) < CHANGE and abs(fl[j]-light[j]) < CHANGE for j in channels):
            continue
        if not mask[p]:
            outside += 1
            continue
        changed += 1
        # F = source * alpha + B * (1-alpha). Subtracting the two
        # captures eliminates the source. Project onto the background delta.
        base = (db, dg, dr)
        delta = tuple(fl[j]-fd[j] for j in channels)
        estimate = sum(a*b for a, b in zip(base, delta)) / norm
        t = max(0., min(1., estimate))
        # Both the channel residual and the recovered premultiplied source
        # must be plausible, even when both plates are shades of grey.
        if (abs(t-estimate) > .06 or
                max(abs(a*t-b) for a, b in zip(base, delta)) > RESIDUAL or
                any(not -RESIDUAL <= ((fd[j]+fl[j])-t*(dark[j]+light[j]))*.5
                    <= 255*(1-t)+RESIDUAL for j in channels)):
            rejected += 1
            mask[p] = 0
            continue
        alpha = 1-t
        if alpha <= MIN_ALPHA:
            continue
        mask[p] = 3 if alpha >= OPAQUE else 2
        hist[round(alpha*1000)] += 1
        total += alpha
        count += 1
        semi += .08 <= alpha < .90
        opaque += alpha >= OPAQUE

    flags = []
    if any(unstable):
        flags.append("repeat-drift")
    if not valid:
        flags.append("no-stable-contrast")
    elif brighter < .8*valid:
        flags.append("background-order")
    if rejected > .05*changed:
        flags.append("inconsistent-compositing")
    if outside > .15*changed:
        flags.append("change-outside-controls")
    box = None
    if count < 36:
        flags.append("insufficient-alpha-signal")
    else:
        box = _footprint(mask, w, h, count)
        if not box:
            flags.append("fragmented-footprint")
        elif (box["clipped"] or min(box["sides"]) < 12 or box["coverage"] < .90
              or box["clear_ring"] < .85 or min(box["corner_pixels"]) < 6):
            flags.append("incomplete-coverage")
    alpha = _quantiles(hist, count, total)
    signal = "inconclusive"
    if not flags:
        if box["occupancy"] >= .88 and min(box["corner_occupancy"]) >= .75:
            if box["aspect"] <= 1.2 and min(box["corner_opaque"]) >= .75 and opaque >= .88*count:
                signal = "possible-opaque-square"
            else:
                signal = "possible-filled-quad"
        elif (semi >= .20*count and max(box["corner_occupancy"]) < .65
              and alpha["p95"] - alpha["p05"] > .12):
            signal = "graded-alpha"
        else:
            flags.append("ambiguous-shape")
            if box["edge"]["fraction"] >= .85 and box["edge"]["opposite"] < .35:
                flags.append("possible-straight-cut")
    return dict(signal=signal, flags=flags, stable_contrast=valid, brighter=brighter,
                changed=changed, outside_controls=outside, rejected=rejected,
                opaque=opaque, semi=semi, alpha=alpha, footprint=box)


def analyze(empty, smoke, *, repeat_empty=None, repeat_smoke=None, roi=None):
    """Use independent raw image pairs. Never update the render_test review ledger."""
    inputs, frames, repeats = {}, {}, {}
    dimensions = unstable = None
    seen = set()
    for role, pair in (("empty", empty), ("smoke", smoke),
                       ("repeat_empty", repeat_empty), ("repeat_smoke", repeat_smoke)):
        if pair is None and role.startswith("repeat_"):
            continue
        if not pair or len(pair) != 2:
            raise ValueError(f"{role} requires a dark and a light capture")
        inputs[role] = {}
        original = role.removeprefix("repeat_")
        if role == original:
            frames[role] = []
        else:
            repeats[original] = {}
        for index, (plate, path) in enumerate(zip(("dark", "light"), pair)):
            source = Path(path).resolve()
            if source in seen:
                raise ValueError("use independent files for every plate and repeat")
            seen.add(source)
            data, meta = read_tga(source, roi)
            shape = meta["width"], meta["height"]
            if dimensions is None:
                dimensions = shape
                unstable = bytearray(len(data)//3)
            if shape != dimensions:
                raise ValueError("capture resolutions differ")
            inputs[role][plate] = meta
            if role == original:
                frames[role].append(data)
            else:
                repeats[original][plate] = _repeat(frames[original][index], data, unstable)
    region = list(roi or (0, 0, *dimensions))
    result = _measure(region[2:], frames["empty"], frames["smoke"], unstable)
    if result["footprint"] and result["footprint"]["edge"]:
        edge = result["footprint"]["edge"]
        edge["position"] += region[1 if edge["side"] in ("top", "bottom") else 0]
    return dict(schema="render_test_smoke_pixels_v1", status="NOT_TESTED",
                model="source-over in display codes", inputs=inputs, roi=region,
                thresholds=dict(max_repeat_delta=DRIFT, min_rms_contrast=CONTRAST,
                                min_change=CHANGE, max_residual=RESIDUAL,
                                min_opacity=MIN_ALPHA, near_opaque=OPAQUE),
                repeats=repeats, unchecked_repeats=sorted(set(frames)-set(repeats)),
                **result)


def parser():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    for name, help_text in (("empty", "clean background"),
                            ("smoke", "same active phase"),
                            ("repeat-empty", "independent clean background"),
                            ("repeat-smoke", "independent repeat of the same active phase")):
        p.add_argument("--"+name, type=Path, nargs=2, metavar=("DARK", "LIGHT"),
                       required=not name.startswith("repeat-"), help=help_text)
    p.add_argument("--roi", type=int, nargs=4, metavar=("X", "Y", "WIDTH", "HEIGHT"),
                   help="top-left coordinates, include a clear margin around the whole effect")
    p.add_argument("--out", type=Path, help="new JSON report, defaults to stdout")
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        report = analyze(args.empty, args.smoke, repeat_empty=args.repeat_empty,
                         repeat_smoke=args.repeat_smoke, roi=args.roi)
        text = json.dumps(report, indent=2, sort_keys=True, allow_nan=False)
        if args.out:
            with args.out.open("x", encoding="utf-8", newline="\n") as f:
                f.write(text + "\n")
        else:
            print(text)
    except (OSError, ValueError) as exc:
        print(f"smoke_pixels: {exc}", file=sys.stderr)
        return 1
    # Successful observation and visual acceptance are separate operations.
    return 0


if __name__ == "__main__":
    sys.exit(main())
