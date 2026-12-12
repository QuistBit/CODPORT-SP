"""Run original Actor prediction through the original GAME and ENGINE dispatcher."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import struct
import zipfile

from unicorn import UC_HOOK_MEM_WRITE
from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EIP, UC_X86_REG_ESP, UC_X86_REG_FPCW,
)

BEGIN, END, LERP = 0x200690F0, 0x20069340, 0x20069590
POSE, ANIM, HIT, YAW, GROUND, DEFLECTED = (
    0x200696E0, 0x200697A0, 0x20069870, 0x200698B0, 0x20069940, 0x20069980
)
ANIM_MODE, PREPARE_MOTION, MOVE = 0x20068C60, 0x20052DC0, 0x20051180
MAKE_LEVEL_TREES = 0x2001DFF0
FINAL_FRAME_CHECK, FINAL_FRAME_READY, GAME_ERROR = 0x2001F7F5, 0x2001F81D, 0x2001E580
ALLOCATOR = 0x42ADE0
LEVEL_DEPTH, SCRATCH_SLOT, SCRATCH_RECORD = 0x202DC13C, 0x202E0570, 0x202E0574
ENGINE_DISPATCH, DISPATCH_TABLE = 0x44A2F0, 0x44B310
ENGINE_ROUTES = {
    0x58: (0x44ABDC, 0x4313A0), 0x69: (0x44AD7B, 0x47DC00), 0x7A: (0x44AFA7, 0x449D20),
    0x7B: (0x44AFBE, 0x449D50), 0x81: (0x44B037, 0x47EBB0),
}
NODE_POOL, NODE_BYTES, FREE_HEAD, POOL_COUNT = 0xA6D010, 68, 0xA6D01A, 0xA6D000
STRING_TABLE_PTR, ENTITY_DOBJ, DOBJ_POOL = 0x8D8BF8, 0x886F10, 0x888020
LIVE, SAVED, ANIMS, RECORD, STRINGS = (0x70063000, 0x70064000, 0x70065000, 0x70066000, 0x70067000)
RETURN, SCRIPT_ERROR, OBJECT_ERROR, GET_INT, GET_VEC, PUSH_INT, PUSH_STRING, PUSH_FLOAT = (
    0x70010040, 0x70010050, 0x70010060, 0x70010070, 0x70010080, 0x70010090, 0x700100A0, 0x700100B0
)
FIELDS = (
    ("actor", 0x25C, 0, 14), ("actor", 0x26C, 0x10, 264),
    ("actor", 0x134, 0x118, 20), ("actor", 0x120, 0x12C, 20),
    ("actor", 0x148, 0x140, 4), ("entity", 0xE0, 0x144, 24),
    ("actor", 0xFC, 0x15C, 36),
)
TIME_BITS = 0x3D4CCCCD
GET_STRING = 0x700100C0
MODE_TOKENS = {
    "nophysics": (13, 0x202E0668, 0x20093F6C, 8),
    "gravity": (11, 0x202E05CE, 0x20094284, 4),
    "nogravity": (12, 0x202E05F6, 0x200941BC, 6),
    "angle deltas": (19, 0x202E0582, 0x200943E4, 3),
    "none": (17, 0x202E066A, 0x2009671C, 0),
}


def check_scripts(archive):
    names = {
        "animscripts/death.gsc": (
            "585d2f28e7f0d47e416e3866f49948a6e380cebc3dbf705b195d941c6f69a1e5",
            {78: "testPrediction", 81: "playback", 86: "getGroundEntType",
             352: "BeginPrediction", 364: "EndPrediction",
             369: "EndPrediction", 370: "BeginPrediction", 382: "EndPrediction", 387: "EndPrediction"}),
        "animscripts/predict.gsc": (
            "dbce8b5bb02702b0d005e032715310d3f6bd2a11f8c6815aa1b01c07faacd4df",
            {76: "PredictAnim", 78: "PredictOriginAndAngles", 85: "getHitEntType", 88: "getHitYaw",
             106: "PredictAnim", 116: "PredictOriginAndAngles", 117: "isDeflected",
             137: "PredictAnim", 138: "lerpposition"}),
    }
    rec = {}
    with zipfile.ZipFile(archive) as assets:
        members = {n.lower(): n for n in assets.namelist()}
        for name, (digest, calls) in names.items():
            raw = assets.read(members[name])
            assert hashlib.sha256(raw).hexdigest() == digest
            lines = raw.decode("latin1").splitlines()
            for at, method in calls.items():
                assert method in lines[at - 1]
            rec[name] = dict(sha256=digest, callsites=calls)
    return rec


def verify(args):
    game, engine = args.game.read_bytes(), args.engine.read_bytes()
    game_ref = runpy.run_path(str(args.evidence / "iteration-0339/verify_retail_actor_grenade_reference.py"))
    engine_ref = runpy.run_path(str(args.evidence / "iteration-0341/verify_retail_grenade_engine_paths.py"))
    sha = lambda data: hashlib.sha256(data).hexdigest()
    assert sha(game) == game_ref["GAME_SHA256"]
    assert sha(engine) == engine_ref["ENGINE_SHA256"]
    actor, ent_base = game_ref["ACTORS"], game_ref["ENTITIES"]
    slot, stack_top = game_ref["SLOT"], game_ref["STACK"] + 0xF000
    trap, stop = game_ref["TRAP"], game_ref["STOP"]

    class Trial(game_ref["Fixture"]):
        def __init__(self):
            super().__init__(game)
            engine_ref["map_engine"](self.cpu, engine)
            for op, (route, _) in ENGINE_ROUTES.items():
                assert self.get(DISPATCH_TABLE + 4 * op) == route
            self.bridge = None
            self.error = None
            self.trace = []
            self.copies = 0
            self.visits = 0
            self.engine_hits = []
            self.clear_visits = 0
            self.allocations = []
            self.vm_int = 0
            self.vm_string = 0
            self.vecs = ((6.5, 6, 8), (3, 95, -7))
            self.control_game_motion = False
            self.anim_step = []
            self.animate = False
            self.advance_tree = False
            self.notifications = []
            self.put(0xA6CF90, ANIMS + 0x800)
            for addr, value in (
                (0x200E99EC, SCRIPT_ERROR), (0x200E99F8, OBJECT_ERROR), (0x200E993C, GET_INT),
                (0x200E9950, GET_STRING), (0x200E9960, GET_VEC), (0x200E997C, PUSH_INT), (0x200E999C, PUSH_STRING),
                (0x200E9980, PUSH_FLOAT), (0x202DFCF0, LIVE), (SCRATCH_SLOT, SAVED), (SCRATCH_RECORD, RECORD),
                (LEVEL_DEPTH, 0), (STRING_TABLE_PTR, STRINGS), (0x202DB224, ent_base),
                (0x202E066C, 29),
            ):
                self.put(addr, value)
            for spelling, (ident, storage, text, _) in MODE_TOKENS.items():
                assert self.dwords(text, len(spelling) + 1) == spelling.encode() + b"\0"
                self.word(storage, ident)
            assert self.dwords(0x20093F60, 9) == b"obstacle\0"
            assert self.dwords(0x20093F58, 6) == b"world\0"
            self.word(0x202E066E, 31)
            self.word(self.entity + 6, slot)
            self.word(ENTITY_DOBJ + 2 * slot, 0)
            self.put(ANIMS + 4, 3)
            self.word(ANIMS + 8, 2)
            self.word(ANIMS + 14, 1)
            for address in (LIVE, SAVED):
                self.put(address, ANIMS)
            self.cpu.hook_add(UC_HOOK_MEM_WRITE, self.written)

        def word(self, address, value=None):
            if value is not None:
                self.cpu.mem_write(address, struct.pack("<H", value))
            return struct.unpack("<H", self.cpu.mem_read(address, 2))[0]

        def node(self, index, marker=None, notify=0):
            addr = NODE_POOL + NODE_BYTES * index
            if marker is not None:
                self.cpu.mem_write(addr, bytes([marker]) * NODE_BYTES)
                self.word(addr + 4, notify)
            return bytes(self.cpu.mem_read(addr, NODE_BYTES))

        def reference(self, ident, value=None):
            return self.word(STRINGS + 8 * ident, value)

        def rows(self, tree, slots=None):
            if slots is not None:
                for i, index in enumerate(slots):
                    self.word(tree + 8 + 2 * i, index)
            return [self.word(tree + 8 + 2 * i) for i in range(3)]

        def written(self, cpu, access, addr, size, value, context):
            if cpu.reg_read(UC_X86_REG_EIP) == 0x47EC4E:
                assert size == 4 and addr >= NODE_POOL
                self.copies += size

        def observe(self, cpu, ip, size, context):
            stack = cpu.reg_read(UC_X86_REG_ESP)
            if ip == trap:
                call = self.get(stack + 4)
                size_by_call = {0x58: 1, 0x69: 1, 0x7A: 3, 0x7B: 2, 0x81: 2}
                values = [self.get(stack + 8 + i * 4) for i in range(size_by_call[call])]
                self.trace.append([hex(call), *values])
                assert self.bridge is None
                self.bridge = stack
                self.put(stack - 8, RETURN)
                self.put(stack - 4, stack + 4)
                cpu.reg_write(UC_X86_REG_ESP, stack - 8)
                cpu.reg_write(UC_X86_REG_EIP, ENGINE_DISPATCH)
            elif ip == RETURN:
                from_stack = self.bridge
                assert stack == from_stack - 4
                self.bridge = None
                cpu.reg_write(UC_X86_REG_ESP, from_stack + 4)
                cpu.reg_write(UC_X86_REG_EIP, self.get(from_stack))
            elif ip in (SCRIPT_ERROR, OBJECT_ERROR, GAME_ERROR):
                self.error = (ip, self.get(stack + (8 if ip == GAME_ERROR else 4)), self.get(LEVEL_DEPTH))
                cpu.emu_stop()
            elif ip == ALLOCATOR:
                size = cpu.reg_read(UC_X86_REG_EAX)
                alignment = cpu.reg_read(UC_X86_REG_ECX)
                assert alignment == 32
                address = 0x70068000 + 64 * len(self.allocations)
                assert size <= 64
                self.cpu.mem_write(address, b"\xFA" * 64)
                self.allocations.append((address, size))
                self.stop_after_call(result=address)
            elif ip == GET_STRING:
                assert self.get(stack + 4) == 0
                self.stop_after_call(result=self.vm_string)
            elif ip == GET_INT:
                assert self.get(stack + 4) == 0
                self.stop_after_call(result=self.vm_int)
            elif ip == GET_VEC:
                index, destination = self.get(stack + 4), self.get(stack + 8)
                self.vector(destination, self.vecs[index])
                self.trace.append(["arg_vector", index])
                self.stop_after_call()
            elif ip in (PUSH_INT, PUSH_STRING, PUSH_FLOAT):
                kind = {PUSH_INT: "integer", PUSH_STRING: "string", PUSH_FLOAT: "float_bits"}[ip]
                value = self.word(stack + 4) if ip == PUSH_STRING else self.get(stack + 4)
                self.trace.append([kind, value])
                self.stop_after_call()
            elif ip in (PREPARE_MOTION, MOVE) and self.control_game_motion:
                self.trace.append(["prepare_movement" if ip == PREPARE_MOTION else "movement",
                                   self.get(actor + 0x25C), self.cpu.mem_read(actor + 0x268, 1)[0]])
                self.stop_after_call()
            elif ip in (0x47BA90, 0x47B190) and self.animate:
                values = [self.get(stack + i * 4) for i in range(1, 4 if ip == 0x47BA90 else 2)]
                self.anim_step.append([hex(ip), *values])
                if ip != 0x47BA90 or not self.advance_tree:
                    self.stop_after_call()
            elif ip == 0x468F50 and self.advance_tree:
                self.stop_after_call()
            elif ip == 0x4683B0 and self.advance_tree:
                args = [self.get(stack + i * 4) for i in range(1, 4)]
                self.notifications.append([*args, self.word(ANIMS + 0x800), self.get(ANIMS + 0x804)])
                self.stop_after_call()
            elif ip == 0x47EBE5:
                self.visits += 1
            elif ip == 0x47DC40:
                self.clear_visits += 1
            elif ip in (0x47A310, 0x47D2D0, 0x47DB20, 0x45D530):
                self.engine_hits.append(hex(ip))

        def invoke(self, entry, index=slot):
            self.trace.clear()
            self.error = None
            self.put(stack_top, stop)
            self.put(stack_top + 4, index)
            self.cpu.reg_write(UC_X86_REG_ESP, stack_top)
            self.cpu.reg_write(UC_X86_REG_FPCW, 0x027F)
            self.cpu.emu_start(entry, stop, count=200000)
            if self.error is None:
                assert self.cpu.reg_read(UC_X86_REG_EIP) == stop
                assert self.cpu.reg_read(UC_X86_REG_ESP) == stack_top + 4
            assert self.bridge is None
            return list(self.trace)

        def finish_frame(self, depth):
            self.error = None
            self.put(LEVEL_DEPTH, depth)
            self.put(stack_top + 0x1C, 1)
            self.cpu.reg_write(UC_X86_REG_ESP, stack_top)
            self.cpu.emu_start(FINAL_FRAME_CHECK, FINAL_FRAME_READY, count=100)
            if self.error is None:
                assert self.cpu.reg_read(UC_X86_REG_EIP) == FINAL_FRAME_READY
            return self.error

        def dwords(self, at, size):
            return bytes(self.cpu.mem_read(at, size))

    results = {}
    t = Trial()
    t.rows(LIVE, (10, 0, 11))
    t.rows(SAVED, (20, 21, 0))
    originals = [t.node(10, 10, 2), t.node(11, 11, 3)]
    t.node(20, 20, 4)
    t.node(21, 21, 5)
    for ident in (2, 3, 4, 5, 6, 7):
        t.reference(ident, 4)
    t.word(FREE_HEAD, 30)
    t.word(NODE_POOL + 30 * NODE_BYTES + 0x0A, 31)
    t.word(NODE_POOL + 31 * NODE_BYTES + 0x0A, 32)
    t.word(NODE_POOL + 32 * NODE_BYTES + 0x08, 31)
    t.put(POOL_COUNT, 4)
    bases = {"actor": actor, "entity": t.entity}
    state = [(bases[base] + offset, snapshot, bytes([(i + 1) * 13]) * size)
             for i, (base, offset, snapshot, size) in enumerate(FIELDS)]
    for address, _, value in state:
        t.cpu.mem_write(address, value)
    t.cpu.mem_write(RECORD, b"\xFA" * 384)
    t.put(actor + 0x390, 4321)
    assert t.invoke(BEGIN) == [["0x81", LIVE, SAVED]] and t.get(LEVEL_DEPTH) == 1
    assert t.rows(LIVE) == [10, 0, 11] and t.rows(SAVED) == [20, 0, 21]
    assert [t.node(20), t.node(21)] == originals
    assert [t.reference(i) for i in (2, 3, 4, 5)] == [5, 5, 3, 3]
    assert (t.visits, t.copies, t.get(POOL_COUNT)) == (3, 136, 4)
    for address, snapshot, value in state:
        assert t.dwords(address, len(value)) == t.dwords(RECORD + snapshot, len(value)) == value
        t.cpu.mem_write(address, b"\xCB" * len(value))
    assert t.dwords(RECORD + 14, 2) == b"\xFA\xFA"
    t.put(actor + 0x390, 9876)
    t.node(10, 40, 6)
    t.reference(2, 4)
    t.reference(6, 5)
    t.rows(LIVE, (10, 29, 11))
    t.node(29, 29, 7)
    t.reference(7, 5)
    t.put(POOL_COUNT, 5)
    assert t.invoke(END) == [["0x81", SAVED, LIVE], ["0x69", SAVED]]
    assert t.rows(SAVED) == [0, 0, 0] and t.rows(LIVE) == [10, 0, 11]
    assert [t.node(10), t.node(11)] == originals
    assert [t.reference(i) for i in (2, 3, 6, 7)] == [4, 4, 4, 4]
    assert (t.visits, t.copies, t.get(POOL_COUNT), t.get(LEVEL_DEPTH)) == (6, 272, 2, 0)
    assert t.get(actor + 0x390) == 9876
    for address, _, value in state:
        assert t.dwords(address, len(value)) == value
    results["round_trip_sparse_tree_and_motion_record"] = dict(
        tree_index_visits=t.visits, node_bytes=t.copies, state_bytes=sum(len(v) for _, _, v in state),
        tree_allocations=t.engine_hits.count("0x47d2d0"),
        direct_recycles=t.engine_hits.count("0x47a310"), auxiliary_clear_visits=t.clear_visits,
        clear_pool_releases=t.engine_hits.count("0x47db20") - 1, final_pool_count=t.get(POOL_COUNT))
    assert t.clear_visits == 6

    t.copies = t.visits = 0
    assert t.invoke(BEGIN) == [["0x81", LIVE, SAVED]]
    assert t.invoke(END) == [["0x81", SAVED, LIVE], ["0x69", SAVED]]
    assert (t.visits, t.copies, t.get(POOL_COUNT), t.get(LEVEL_DEPTH)) == (6, 272, 2, 0)
    results["sequential_second_pair"] = dict(tree_index_visits=6, node_bytes=272, level_depth=0)

    t = Trial()
    assert t.invoke(BEGIN, 2048) == [] and t.error[0] == OBJECT_ERROR
    assert t.get(LEVEL_DEPTH) == 0
    assert t.invoke(BEGIN) == [["0x81", LIVE, SAVED]]
    assert t.invoke(BEGIN) == [] and t.error == (SCRIPT_ERROR, 0x2008CB30, 1)
    assert t.invoke(END) == [["0x81", SAVED, LIVE], ["0x69", SAVED]]
    assert t.invoke(END) == [] and t.error == (SCRIPT_ERROR, 0x2008CB10, 0xFFFFFFFF)
    assert t.finish_frame(0) is None
    assert t.finish_frame(1) == (GAME_ERROR, 0x200952E0, 1)
    results["script_boundaries"] = dict(unbound_object_refusal=True, nested_begin_depth=1,
                                        unmatched_end_depth=-1, nonzero_depth_rejected_at_frame_finish=True)

    t = Trial()
    t.put(0x202DFA28, ANIMS)
    tree_requests = t.invoke(MAKE_LEVEL_TREES)
    assert tree_requests == [["0x58", ANIMS]] * 97
    assert len({address for address, _ in t.allocations}) == 97
    assert all(size == 8 * 3 + 10 for _, size in t.allocations)
    assert t.get(SCRATCH_SLOT) == t.allocations[32][0]
    assert [t.get(0x202DFCF0 + 4 * i) for i in range(32)] == [p for p, _ in t.allocations[:32]]
    assert all(t.get(p) == ANIMS and t.dwords(p + 4, size - 4) == bytes(size - 4)
               for p, size in t.allocations)
    results["level_tree_creation"] = dict(actor_slots=32, backup_slots=1, other_tree_slots=64,
                                           backup_uses_same_animations=True, tree_bytes_for_three_indices=34)

    t = Trial()
    assert t.invoke(ANIM) == [["0x7a", slot, TIME_BITS, 0], ["integer", 0]]
    assert t.get(LEVEL_DEPTH) == 0
    t.animate = True
    t.word(ENTITY_DOBJ + 2 * slot, 2)
    dobj = DOBJ_POOL + 2 * 88
    t.put(dobj, LIVE)
    assert t.invoke(ANIM) == [["0x7a", slot, TIME_BITS, 0], ["integer", 0]]
    assert t.anim_step == [["0x47ba90", 0, TIME_BITS, 0]]
    results["playback_step_without_global_prediction"] = dict(
        timestep_ms=50, had_dobj_calls=1, missing_dobj_calls=0, notify_filter=0, vm_result=0)

    t.vm_int = 1
    t.anim_step.clear()
    assert t.invoke(ANIM) == [["0x7a", slot, TIME_BITS, 1], ["integer", 0]]
    assert t.anim_step == [["0x47ba90", 0, TIME_BITS, 1]]
    parts, clip, notes = ANIMS + 0x100, ANIMS + 0x200, ANIMS + 0x300
    t.word(dobj + 0x12, slot + 1)
    t.word(ANIMS + 8, 1)
    t.word(ANIMS + 14, 1)
    t.word(ANIMS + 16, 0)
    t.put(ANIMS + 20, parts)
    t.put(parts + 4, clip)
    t.put(clip + 0x14, notes)
    t.word(notes, 14)
    t.word(notes + 8, 15)
    def f32(address, value):
        t.cpu.mem_write(address, struct.pack("<f", value))
    f32(clip + 8, 5.0)
    f32(notes + 4, 0.1875)
    f32(notes + 12, 1.0)
    t.rows(LIVE, (9, 10, 0))
    t.node(9, 0)
    for offset in (0x38, 0x3C, 0x40):
        f32(NODE_POOL + 9 * NODE_BYTES + offset, 1.0)
    t.node(10, 0, 2)
    node = NODE_POOL + 10 * NODE_BYTES
    def reset_clip():
        for offset, value in ((0x28, 0.125), (0x2C, 0.125), (0x38, 1.0), (0x3C, 1.0), (0x40, 1.0)):
            f32(node + offset, value)
        t.word(node + 2, 0)
    reset_clip()
    t.anim_step.clear()
    t.advance_tree = True
    assert t.invoke(ANIM) == [["0x7a", slot, TIME_BITS, 1], ["integer", 1]]
    assert len(t.anim_step) == 2 and t.anim_step[0][:2] == ["0x47ba90", 0] and t.anim_step[0][3] == 1, t.anim_step
    assert t.anim_step[1] == ["0x47ba90", 1, t.anim_step[0][2], 1]
    advance = struct.unpack("<f", struct.pack("<I", t.anim_step[0][2]))[0]
    assert abs(advance - 0.0135) < 1e-8
    assert t.notifications == [[slot + 1, 2, 1, 14, 1]]
    assert t.reference(14) == 1
    first_time = struct.unpack("<f", t.dwords(node + 0x28, 4))[0]
    assert abs(first_time - 0.1925) < 1e-8
    t.anim_step.clear()
    assert t.invoke(ANIM) == [["0x7a", slot, TIME_BITS, 1], ["integer", 0]]
    assert t.anim_step == [["0x47ba90", 0, TIME_BITS, 1], ["0x47ba90", 1, TIME_BITS, 1]]
    assert t.notifications == [[slot + 1, 2, 1, 14, 1]]
    assert struct.unpack("<f", t.dwords(node + 0x28, 4))[0] == 0.375
    assert t.word(node + 2) == 1
    reset_clip()
    t.vm_int = 0
    assert t.invoke(ANIM) == [["0x7a", slot, TIME_BITS, 0], ["integer", 0]]
    assert struct.unpack("<f", t.dwords(node + 0x28, 4))[0] == 0.375
    assert t.word(node + 2) == 0 and len(t.notifications) == 1
    results["notify_advance_branch"] = dict(notify_mode=1, empty_tree_result=0,
                                          leaf_initial_time=0.125, leaf_notetrack_time=0.1875,
                                          first_advance_seconds=advance, after_first=first_time,
                                          partial_results=[1, 0], final_time=0.375,
                                          notifications_at_vm_boundary=len(t.notifications),
                                          without_notify_phase=0.375, without_notify_cursor=0)
    t.advance_tree = False

    t.control_game_motion = True
    for mode, flags in ((0, 4), (7, 7)):
        t.put(actor + 0x264, mode)
        t.put(t.entity + 0x294, 0)
        t.anim_step.clear()
        assert t.invoke(POSE) == [["prepare_movement", flags, 1], ["movement", flags, 1], ["0x7b", slot, TIME_BITS]]
        assert t.anim_step == [["0x47b190", 0]]
    t.put(actor + 0x264, 8)
    assert t.invoke(POSE) == [] and t.error == (SCRIPT_ERROR, 0x2008CA8C, 0)
    t.put(actor + 0x264, 7)
    assert t.invoke(LERP) == [] and t.error == (SCRIPT_ERROR, 0x2008CADC, 0)
    t.put(t.entity + 0x294, 1)
    assert t.invoke(POSE) == [] and t.error == (SCRIPT_ERROR, 0x2008CAB4, 0)
    t.put(t.entity + 0x294, 0)
    t.vm_string = MODE_TOKENS["nophysics"][0]
    assert t.invoke(ANIM_MODE) == []
    assert t.get(actor + 0x264) == 8 and t.get(t.entity + 0x134) & 0x10000
    t.vector(t.entity + 0xE0, (5, 6, 7))
    assert t.invoke(LERP) == [["arg_vector", 0], ["arg_vector", 1]]
    assert t.vector(t.entity + 0xE0) == t.vecs[0] and t.vector(t.entity + 0xEC) == t.vecs[1]
    assert t.vector(actor + 0x278) == (30, 0, 20) and t.vector(actor + 0x298) == (0, 0, 0)
    assert t.word(actor + 0x284) == 2047
    results["motion_then_dobj_and_lerp_playback"] = dict(
        timestep_ms=50, fallback_mode=4, explicit_mode=7, link_refusal=True,
        pose_forbids_mode_8=True, lerp_requires_mode_8=True, velocity=[30, 0, 20], cleared_ground=2047)

    known_modes = {}
    t = Trial()
    for spelling, (ident, _, _, mode) in MODE_TOKENS.items():
        t.put(t.entity + 0x134, 0x4000200 | 0x10000)
        t.vm_string = ident
        assert t.invoke(ANIM_MODE) == [] and t.error is None
        keep_bit = 0x10000 if mode == 8 else 0
        assert (t.get(actor + 0x264),t.get(t.entity + 0x134)) == (mode, 0x4000200 | keep_bit)
        known_modes[spelling] = [mode, bool(keep_bit)]
    t.vm_string = 900
    t.put(t.entity + 0x134, 0x10000)
    t.put(actor + 0x264, 8)
    assert t.invoke(ANIM_MODE) == [] and t.error == (SCRIPT_ERROR, 0x2008CCC8, 0)
    assert t.get(actor + 0x264) == 8 and t.get(t.entity + 0x134) == 0
    results["anim_mode_producer"] = dict(modes_and_entity_bit=known_modes,
                                        invalid_clears_bit_before_error=True)

    t = Trial()
    assert t.invoke(DEFLECTED) == [["integer", 0]]
    t.cpu.mem_write(actor + 0x371, b"\x01")
    assert t.invoke(DEFLECTED) == [["integer", 1]]
    contacts = {}
    for hit, masked, expected in ((2047, False, 17), (41, False, 31), (41, True, 29)):
        t.put(actor + 0x35C, hit)
        t.word(actor + 0x284, hit)
        if hit != 2047:
            t.put(ent_base + hit * 0x2C8 + 0x134, 0x4000 if masked else 0)
        assert t.invoke(HIT) == [["string", expected]]
        assert t.invoke(GROUND) == [["string", expected]]
        contacts[f"{hit}_{int(masked)}"] = {17: "none", 29: "obstacle", 31: "world"}[expected]
    t.put(actor + 0x35C, 2047)
    assert t.invoke(YAW) == [] and t.error == (SCRIPT_ERROR, 0x2008CA7C, 0)
    t.put(actor + 0x35C, 41)
    t.vector(actor + 0x368, (0.0, -1.0, 0.0))
    assert t.invoke(YAW) == [["float_bits", 0x42B40000]]
    results["collision_reads"] = dict(contacts=contacts, no_hit_yaw_refusal=True,
                                      yaw_from_negative_normal_degrees=90, deflected_result=[0, 1])
    return dict(original_game_sha256=sha(game), original_engine_sha256=sha(engine),
                engine_dispatch={hex(op): [hex(p) for p in route] for op, route in ENGINE_ROUTES.items()},
                authored_script_calls=check_scripts(args.archive), cases=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("engine", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("evidence", type=Path)
    print(json.dumps(verify(parser.parse_args()), indent=2))
