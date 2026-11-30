"""Exercise the retail client XAnim update on a fixed clock tree and sorted note lists."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("image", type=Path)
parser.add_argument("--unicorn-path", type=Path)
parser.add_argument("--verify", type=Path, help="compare new observations against this JSON")
parser.add_argument("--output", type=Path)
parser.add_argument("--groups", action="store_true", help="run synchronized groups and lifecycle cases")
args = parser.parse_args()
if args.unicorn_path:
    sys.path.insert(0, str(args.unicorn_path))
import unicorn
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_EDI, UC_X86_REG_ESP


def sha(data):
    return hashlib.sha256(data).hexdigest()


image = args.image.read_bytes()
digest = sha(image)
assert digest == "4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9"
BASE = 0x400000
RANGES = [(0x47A580, 0x47A5E0), (0x47A5E0, 0x47A6BF), (0x47A750, 0x47A7CD),
          (0x47A7D0, 0x47AA7D), (0x47AC70, 0x47B004), (0x47CC90, 0x47CCCA)]
if args.groups:
    RANGES += [(0x47A310, 0x47A580), (0x47AA80, 0x47AC70)]
TREE, DEFS, OBJ, PARTS, NOTES, STRINGS = (0x100000, 0x100100, 0x100800, 0x101000, 0x102000, 0x104000)
ROWS = 0xA6D010
QUEUE, COUNT = 0xA8F040, 0xA8F028
STACK, STOP = 0x20F000, 0x13579000
DEFAULT_NOTES = [(11, 0), (12, 1/16), (13, 1/8), (14, 1/8), (15, 3/16),
                 (16, 1/4), (17, 3/8), (18, 1/2), (19, 3/4), (20, 7/8),
                 (21, 15/16), (22, 1)]


def leaf(old, loop=True, registration=7, notes=None, rate=1, frequency=1, goal=1, weight=1,
         remaining=0, cycle=3):
    return dict(old=old, cycle=cycle, loop=loop, registration=registration, rate=rate,
                frequency=frequency, goal=goal, weight=weight, remaining=remaining,
                notes=DEFAULT_NOTES if notes is None else notes)


def run(dt, leaves, nodes=None, later_frames=()):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0x47A000, 0x3000)
    for start, end in RANGES:
        cpu.mem_write(start, image[start - BASE:end - BASE])
    cpu.mem_protect(0x47A000, 0x3000, 5)
    cpu.mem_map(0x55B000, 4096)
    cpu.mem_write(0x55B000, image[0x15B000:0x15C000])
    cpu.mem_protect(0x55B000, 4096, 1)
    for start, size in [(0x100000, 0x10000), (0x200000, 0x10000), (0xA6D000, 4096),
                        (0xA8F000, 4096), (0x8D8000, 4096), (0x13F9000, 4096)]:
        cpu.mem_map(start, size, 3)

    def write(address, fmt, *values):
        cpu.mem_write(address, struct.pack("<" + fmt, *values))

    def read(address, fmt):
        shape = struct.Struct("<" + fmt)
        return shape.unpack(cpu.mem_read(address, shape.size))

    # Distinct string table handles make the returned pointer and ordering observable.
    write(0x8D8BF8, "I", STRINGS)
    write(0x13F9D30, "H", 77)  # Global end string, distinguishable from the clip's time-1 tag.
    write(OBJ, "I", TREE)
    write(OBJ + 0x12, "H", 0)
    write(TREE, "I", DEFS)
    write(DEFS, "I", len(nodes) if nodes else len(leaves) + 1)
    write(COUNT, "I", 1)  # Must be reset by the public DObj update.
    cpu.mem_write(QUEUE, bytes([0xAA]) * 12)
    write(TREE + 8, "H", 1)
    write(DEFS + 8, "HHHH", len(leaves), 0, 0, 1)  # Non-synchronized group with contiguous children.
    parent = ROWS + 0x44
    write(parent + 0x1C, "fff", 1, 1, 1)
    servers = {}
    for i, x in (enumerate(nodes) if nodes else enumerate(leaves, 1)):
        row = ROWS + (i+1)*0x44
        entry = DEFS + 8 + 8*i
        first = PARTS + 256*i
        events = NOTES + 256*i
        write(TREE+8+2*i, "H", i+1)
        children = x.get("children", [])
        if children:
            assert children == list(range(children[0],children[0]+len(children)))
            write(entry, "HHHH", len(children), 0, x["flags"], children[0])
        else:
            write(entry, "HHI", 0, 0, first)
        write(first+4, "I", first+32)
        write(first+32+2, "B", int(x["loop"]))
        write(first+32+8, "f", x["frequency"])
        write(first+32+0x14, "I", events)
        for j, (token, phase) in enumerate(x["notes"]):
            write(events+8*j, "HHf", token, 0, phase)
        write(events+8*len(x["notes"]), "HHf", 0, 0, 1)
        write(row+6, "H", x["registration"])
        write(row+0x0C, "ffHHffff", x["old"], 0.03125, x["cycle"], 1,
              x["remaining"], x["goal"], x["weight"], x["rate"])
        if x.get("server_alive", True):
            cpu.mem_write(row+0x28, bytes(range(1, 29)))
        servers[row] = bytes(cpu.mem_read(row+0x28, 28))

    trace = {"phase_subtractions": 0, "wrap_head_indexes": [], "end_path": 0}

    def trace_code(uc, pc, size, _data):
        if not any(lo <= pc < hi for lo, hi in RANGES):
            raise ValueError(f"execution outside XAnim span at {pc:#x}")
        if pc == 0x47ADD0:
            trace["phase_subtractions"] += 1
        elif pc == 0x47A990:
            offset = uc.reg_read(UC_X86_REG_EDI) - NOTES
            trace["wrap_head_indexes"].append([offset // 256, (offset % 256) // 8])
        elif pc == 0x47A877:
            trace["end_path"] += 1

    cpu.hook_add(UC_HOOK_CODE, trace_code)
    def advance(dt):
        trace.update(phase_subtractions=0,wrap_head_indexes=[],end_path=0)
        write(STACK, "If", STOP, dt)
        cpu.reg_write(UC_X86_REG_ECX, OBJ)
        cpu.reg_write(UC_X86_REG_ESP, STACK)
        cpu.emu_start(0x47CC90, STOP, count=50000)
        assert cpu.reg_read(UC_X86_REG_ESP) == STACK + 4
        result = []
        for i, x in (enumerate(nodes) if nodes else enumerate(leaves, 1)):
            row = ROWS + (i+1)*0x44
            current, old, c, oc, remain, goal, weight, rate = read(row+12, "ffHHffff")
            assert bytes(cpu.mem_read(row+0x28, 28)) == servers[row]
            result.append(dict(previous=old, phase=current, previous_cycle=oc, cycle=c,
                               blend_remaining=remain, goal=goal, current_weight=weight, rate=rate))
            if nodes:
                result[-1]["present"] = bool(read(TREE+8+2*i, "H")[0])
        count, = read(COUNT, "I")
        assert 0 <= count <= 60
        events = []
        for j in range(count):
            address, typ, t = read(QUEUE+12*j, "IH2xf")
            token = (address - STRINGS - 4) // 8 if address else 0
            assert address == 0 or address == STRINGS + 8*token + 4
            events.append([token, typ, t])
        return dict(dt=dt,after=result,event_id_type_fraction=events,trace=dict(trace))
    first=advance(dt)
    result=dict(dt=dt, **({"nodes":nodes} if nodes else {"leaves":leaves}),
                after=first["after"],event_id_type_fraction=first["event_id_type_fraction"],trace=first["trace"])
    if later_frames:
        result["later_frames"] = [advance(duration) for duration in later_frames]
    return result


swapped = list(DEFAULT_NOTES)
swapped[2], swapped[3] = swapped[3], swapped[2]
close = [(id, phase + (1/1024 if id == 14 else 0)) for id, phase in DEFAULT_NOTES]
cases = {
    "start_half_open": (1/8, [leaf(0)]),
    "start_equal_notes": (1/16, [leaf(1/8)]),
    "linear_control_head": (1/4, [leaf(0)]),
    "linear_control_close": (1/4, [leaf(0, notes=close)]),
    "wrap_with_head": (3/8, [leaf(7/8)]),
    "wrap_equal_order_swapped": (3/8, [leaf(7/8, notes=swapped)]),
    "wrap_close_head": (3/8, [leaf(7/8, notes=close)]),
    "wrap_exact_zero": (1/8, [leaf(7/8)]),
    "nonloop_exact_end": (1/8, [leaf(7/8, loop=False)]),
    "nonloop_past_end": (1/2, [leaf(7/8, loop=False)]),
    "nonloop_already_at_one": (1/4, [leaf(1, loop=False)]),
    "nonloop_continuation_zero_delta": (0, [leaf(1, loop=False)]),
    "two_cycles_same_phase": (2, [leaf(1/4)]),
    "two_cycles_larger_final_phase": (2+1/4, [leaf(1/4)]),
    "three_crossings_smaller_final_phase": (2+3/8, [leaf(7/8)]),
    "type_zero": (3/8, [leaf(7/8, registration=0)]),
    "fade_out_zero_goal": (1/8, [leaf(7/8, goal=0, weight=0.75, remaining=0.5)]),
    "rate_frequency_scaled": (1/2, [leaf(1/8, rate=1/2, frequency=3/2)]),
    "sibling_queue": (1/4, [leaf(0, registration=7, notes=[(41, 1/8),(42, 3/16),(43,1)]),
                             leaf(0, registration=12, notes=[(51, 1/16),(52, 1/8),(53,1)])]),
}
def group(children, flags, old=0.875, server_alive=True, **kwargs):
    return dict(leaf(old, notes=[], **kwargs), children=children, flags=flags, server_alive=server_alive)


def group_cases():
    # Physical definition ordinals 1,2 are siblings; 3,4 are children of 1.
    def nested(flags, old, **kwargs):
        return [group([1,2], flags, old, **kwargs),group([3,4], 0, registration=9, rate=0.5),
                leaf(0.75, frequency=2, weight=0.5, goal=0.25, remaining=0.5),
                leaf(0.125, frequency=0.5, weight=0.25, registration=11),
                leaf(0.375, frequency=1.5, rate=0.75, registration=12)]
    return {
        "nested_weighted_loop_wrap": (0.25,nested(1,0.875)),
        "weighted_sync_nonloop_end": (0.75,nested(2,0.75)),
        "clamped_sync_repeat_end": (0.125,nested(2,1)),
        "looping_group_fading_suppress_notes": (0.25,nested(1,0.875,goal=0,weight=0.75,remaining=1)),
        "ordinary_clock_scaled_blend_unscaled": (0.125,nested(0,0.125,rate=2)),
        "sync_child_before_dormant_prune": (0.125,
            [group([1,2],1,0.5),dict(leaf(0,goal=0,weight=0),server_alive=False),leaf(0.375)]),
        "dormant_parent_snaps_descendants": (0.125,
            [group([1,2],0,goal=0,weight=0),group([3],1,goal=0,weight=0,server_alive=False),
             leaf(0.375,goal=0.5,weight=0,remaining=0.75),dict(leaf(0,goal=0,weight=0),server_alive=False)]),
    }


if args.groups:
    cases = group_cases()
    observed = {k:run(dt, [], nodes) for k,(dt,nodes) in cases.items()}
    # The first 13 ms are a server-frame residual. Each subsequent 0x93
    # operates on the SAME local DObj without transferring the server bank.
    observed["residual_and_later_frames"]=run(0.013,[],[
        group([1,2],1,0.875,registration=9),
        leaf(0.375,frequency=3.125,rate=1.25,goal=1,weight=0.5,remaining=0.15),
        leaf(0.125,loop=True,registration=8,rate=0.75,frequency=1.375)
    ],later_frames=[0.016,0.021,0,0.049])

else:
    observed = {k: run(*v) for k, v in cases.items()}

# The receipt is the complete result. These branch-specific expectations also catch
# swapping two note IDs or muddling old phase, type, global end and the clip's tag.
ids = lambda name: [row[0] for row in observed[name]["event_id_type_fraction"]]
if not args.groups:
    assert ids("start_half_open") == [11, 12] and ids("start_equal_notes") == [13, 14]
    assert ids("linear_control_head") == ids("linear_control_close") == [11, 12, 13, 14, 15]
    assert ids("wrap_with_head") == ids("wrap_close_head") == [20, 21, 22, 11, 13, 15]
    assert ids("wrap_equal_order_swapped") == [20, 21, 22, 11, 14, 15]
    assert observed["wrap_with_head"]["trace"]["wrap_head_indexes"] == [[1,0], [1,2], [1,4]]
    assert ids("wrap_exact_zero") == ids("nonloop_exact_end") == [20,21,22]
    assert observed["nonloop_past_end"]["event_id_type_fraction"][-1] == [22,7,0.25]
    assert observed["nonloop_already_at_one"]["event_id_type_fraction"] == [[77,7,1.0]]
    assert ids("nonloop_continuation_zero_delta") == ids("type_zero") == ids("fade_out_zero_goal") == []
    assert ids("two_cycles_same_phase") == [] and ids("two_cycles_larger_final_phase") == [16,17]
    assert ids("three_crossings_smaller_final_phase") == ids("wrap_with_head")
    assert observed["three_crossings_smaller_final_phase"]["trace"]["phase_subtractions"] == 3
    assert observed["sibling_queue"]["event_id_type_fraction"] == [
        [51,12,0.25], [41,7,0.5], [52,12,0.5], [42,7,0.75]]
    for v in observed.values():
        for before, after in zip(v["leaves"], v["after"]):
            assert before["old"] == after["previous"] and before["cycle"] == after["previous_cycle"]
report = dict(engine_sha256=digest, executed_entry="0x47CC90", records="string_id, type, fraction",
              code_sha256={f"0x{lo:X}..0x{hi:X}":sha(image[lo-BASE:hi-BASE]) for lo,hi in RANGES},
              cases=observed)
contents = (json.dumps(report, indent=2) + "\n").encode("ascii")
if args.verify:
    assert args.verify.read_bytes().replace(b"\r\n",b"\n") == contents, "retail output differs"
if args.output:
    args.output.write_bytes(contents)
if not (args.verify or args.output):
    sys.stdout.buffer.write(contents)
else:
    steps=sum(1+len(case.get("later_frames",[])) for case in observed.values())
    print(f"{steps} complete client DObj advances; JSON SHA-256 {sha(contents)}")
