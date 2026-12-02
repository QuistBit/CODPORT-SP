"""Observe an already-running, unmodified Steam CoDSP Training through read-only Windows APIs.

Start in the diary so that seven named actors can be identified at their authored
spawn coordinates. A normal player or independent input driver owns the route.
JSONL is a diagnostic recording, not a timing benchmark.
"""
import argparse
import collections
import ctypes as C
from ctypes import wintypes as W
import hashlib
import json
import math
from pathlib import Path
import struct
import time


HASH = {
    "codsp.exe": "af73842df4612ac8ea0163d0d65def6f1052733d1765ec1a4c093c4cf771d79b",
    "gamex86.dll": "27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577",
    "cgamex86.dll": "6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b",
}
# Named actors from the archived Training BSP placements and matched original slots.
SPAWN = {9: ("Davis", 4929, -3435), 88: ("Lawrence", 4792, -3436),
         89: ("Mantarro", 4740, -3380), 90: ("Murphy", 4688, -3408),
         91: ("Elder", 4640, -3376), 92: ("Ambrose", 4906, -3384),
         93: ("Cline", 4824, -3384)}
JOINTS = ("bip01 l foot", "bip01 r foot", "bip01 head")


def u32(data, offset=0):
    return struct.unpack_from("<I", data, offset)[0]


def u16(data, offset=0):
    return struct.unpack_from("<H", data, offset)[0]


def vec(data, offset):
    v = struct.unpack_from("<3f", data, offset)
    if not all(math.isfinite(x) for x in v):
        raise Unavailable("nonfinite")
    return v


class Unavailable(Exception):
    """An absent render consumer, changed owner, or a concurrent update."""


class ModuleEntry(C.Structure):
    _fields_ = [(f, W.DWORD) for f in
                ("size", "id", "pid", "global_uses", "process_uses")] + [
        ("base", C.c_void_p), ("bytes", W.DWORD), ("module", W.HANDLE),
        ("name", W.WCHAR * 256), ("path", W.WCHAR * 260)]


def kernel(name, result, *args):
    func = getattr(C.WinDLL("kernel32", use_last_error=True), name)
    func.restype, func.argtypes = result, args
    return func


class Retail:
    def __init__(self, pid):
        self.close = kernel("CloseHandle", W.BOOL, W.HANDLE)
        self.handle = kernel("OpenProcess", W.HANDLE, W.DWORD, W.BOOL, W.DWORD)(0x1010, False, pid)
        if not self.handle:
            raise C.WinError(C.get_last_error())
        self.pid = pid
        self.rpm = kernel("ReadProcessMemory", W.BOOL, W.HANDLE, C.c_void_p, C.c_void_p,
                          C.c_size_t, C.POINTER(C.c_size_t))
        self.exit_code = kernel("GetExitCodeProcess", W.BOOL, W.HANDLE, C.POINTER(W.DWORD))
        try:
            length = W.DWORD(32768)
            path = C.create_unicode_buffer(length.value)
            query = kernel("QueryFullProcessImageNameW", W.BOOL, W.HANDLE, W.DWORD, W.LPWSTR, C.POINTER(W.DWORD))
            if not query(self.handle, 0, path, C.byref(length)):
                raise C.WinError(C.get_last_error())
            self.verify(Path(path.value), "codsp.exe")
        except BaseException:
            self.close(self.handle)
            raise

    @staticmethod
    def verify(path, name):
        if path.name.lower() != name or hashlib.sha256(path.read_bytes()).hexdigest() != HASH[name]:
            raise ValueError(f"Unrecognized original binary: {path}")

    def modules(self):
        snapshot = kernel("CreateToolhelp32Snapshot", W.HANDLE, W.DWORD, W.DWORD)(0x18, self.pid)
        if snapshot == C.c_void_p(-1).value:
            raise Unavailable("module_snapshot")
        try:
            entry = ModuleEntry()
            entry.size = C.sizeof(entry)
            signature = (W.BOOL, W.HANDLE, C.POINTER(ModuleEntry))
            more = kernel("Module32FirstW", *signature)(snapshot, C.byref(entry))
            advance = kernel("Module32NextW", *signature)
            result = {}
            while more:
                name = entry.name.lower()
                if name in HASH:
                    self.verify(Path(entry.path), name)
                    result[name] = entry.base
                more = advance(snapshot, C.byref(entry))
            if set(result) != set(HASH):
                raise Unavailable("game_modules_pending")
            return result
        finally:
            self.close(snapshot)

    def alive(self):
        code = W.DWORD()
        return self.exit_code(self.handle, C.byref(code)) and code.value == 259

    def read(self, address, size):
        if address < 0x10000 or address + size > 0x100000000 or not 0 < size <= 0x100000:
            raise Unavailable("unmapped")
        out, used = C.create_string_buffer(size), C.c_size_t()
        if not self.rpm(self.handle, address, out, size, C.byref(used)) or used.value != size:
            raise Unavailable("unmapped")
        return out.raw


class Training:
    def __init__(self, read, modules):
        self.read = read
        self.exe_delta = modules["codsp.exe"] - 0x400000
        self.game, self.cg = modules["gamex86.dll"], modules["cgamex86.dll"]
        self.owners, self.bones, self.definitions, self.clip_names = {}, {}, {}, {}
        self.foley_scan_tick = -1000

    def absolute(self, original_va):
        return self.exe_delta + original_va

    def ptr(self, address):
        return u32(self.read(address, 4))

    def clock(self):
        # CGAME 30014993..300149D3. The snapshot server time is the second i32.
        snaps = struct.unpack("<II", self.read(self.cg + 0x10b8a8, 8))
        alpha, render_ms = struct.unpack("<f8xi", self.read(self.cg + 0x11e098, 16))
        tick = self.ptr(self.game + 0x2db258)
        if not math.isfinite(alpha) or not all(snaps):
            raise Unavailable("snapshot_pending")
        return (tick, render_ms, alpha, *snaps, *(self.ptr(s + 4) for s in snaps),
                self.ptr(self.absolute(0x14e43f4)))

    def identify(self, tick):
        if len(self.owners) == 8 or tick - self.foley_scan_tick < 500:
            return
        self.foley_scan_tick = tick
        entities = self.read(self.game + 0x12fa80, 0x2c8 * 1024)
        pool = self.ptr(self.absolute(0x8d8bf8))
        for slot in range(1024):
            e = entities[slot * 0x2c8:(slot + 1) * 0x2c8]
            actor = u32(e, 0x108)
            if not actor or slot in self.owners:
                continue
            if slot in SPAWN and tuple(SPAWN[slot][1:]) == vec(e, 0xe0)[:2]:
                name = SPAWN[slot][0]
            elif slot == 67 and e[0x12d] == 74:
                # Stock Training registered xmodel/character_foley as 74.
                name = "Foley"
            else:
                continue
            sid = u16(e, 0x182)
            expected = b"foley\0" if name == "Foley" else b"runner\0"
            if not sid or self.read(pool + 8 * sid + 4, len(expected)) != expected:
                continue
            ent = self.game + 0x12fa80 + 0x2c8 * slot
            a = self.read(actor, 8)
            sentient = u32(a, 4)
            if u32(a) == ent and self.ptr(sentient) == ent:
                self.owners[slot] = (name, ent, actor, sentient)

    def bone_map(self, header):
        # ENGINE 476190..4761E8 concatenates models' native SL bone-name arrays.
        model_count, bone_count = header[0x16:0x18]
        if not 1 <= model_count <= 8 or not 3 <= bone_count <= 128:
            raise Unavailable("dobj_layout")
        models = struct.unpack_from(f"<{model_count}I", header, 0x18)
        pool = self.ptr(self.absolute(0x8d8bf8))
        key = (models, bone_count, pool)
        if key in self.bones:
            return self.bones[key]
        mapped, base = {}, 0
        for model in models:
            p = self.ptr(model + 4)
            p = self.ptr(p)
            p = self.ptr(p + 4)
            p = self.ptr(self.ptr(p))
            count = u16(self.read(p, 2))
            if not count or base + count > bone_count:
                raise Unavailable("bone_name_table")
            ids = struct.unpack(f"<{count}H", self.read(p + 2, count * 2))
            for i, sid in enumerate(ids):
                if not sid:
                    continue
                name = self.read(pool + 8 * sid + 4, 20).split(b"\0", 1)[0].lower()
                for joint in JOINTS:
                    if name == joint.encode("ascii") and joint not in mapped:
                        mapped[joint] = base + i
            base += count
        if base != bone_count or len(mapped) != len(JOINTS):
            raise Unavailable("missing_named_bones")
        self.bones[key] = mapped
        return mapped

    def client_leaves(self, tree):
        # ENGINE 47B010 transfers selected GAME clock fields into the CGAME
        # bank. Read bank 0 explicitly, independent of the current engine call.
        defs = self.ptr(tree)
        count = self.ptr(defs + 4)
        if not 0 < count <= 4096:
            raise Unavailable("missing_tree_definition")
        if (defs, count) not in self.definitions:
            self.definitions[defs, count] = self.read(defs + 8, 8 * count)
        entries = self.definitions[defs, count]
        slots = struct.unpack(f"<{count}H", self.read(tree + 8, count * 2))
        clips = []
        for i, slot in enumerate(slots):
            if not slot or u16(entries, i * 8):
                continue
            if slot >= 2048:
                raise Unavailable("tree_slot")
            meta = u32(entries, i * 8 + 4)
            if meta not in self.clip_names:
                data = self.read(self.ptr(meta), 80)
                self.clip_names[meta] = data.split(b"\0", 1)[0].decode("ascii", errors="replace")
            phase, old, cycle, _, _, goal, weight, _ = struct.unpack(
                "<ffHHffff", self.read(self.absolute(0xa6d01c) + 0x44 * slot, 28))
            if weight or goal:
                if not all(math.isfinite(x) for x in (phase, old, goal, weight)):
                    raise Unavailable("invalid_leaf_clocks")
                clips.append([i, self.clip_names[meta], phase, old, cycle, goal, weight])
        return clips

    def client_object(self, slot):
        handle = u16(self.read(self.absolute(0x89fc88) + 2 * slot, 2))
        if not 0 < handle < 1024:
            raise Unavailable("missing_client_dobj")
        flags = self.read(self.absolute(0x887f10) + handle // 4, 1)[0]
        if not flags & (1 << (2 * (handle % 4))):
            raise Unavailable("retired_client_dobj")
        address = self.absolute(0x888020) + 0x58 * handle
        header = self.read(address, 0x58)
        return handle, header

    def pose(self, slot, generation):
        handle, header = self.client_object(slot)
        skel = u32(header, 4)
        if not skel or u32(header, 8) != generation:
            raise Unavailable("uncached_skeleton")
        bone_map = self.bone_map(header)
        # The native 16-byte mask at skel+20h covers 128 model-space matrices.
        body = self.read(skel + 0x20, 16 + header[0x17] * 64)
        if not all(body[b // 8] & (1 << (b % 8)) for b in bone_map.values()):
            raise Unavailable("bones_not_requested")
        xyz = {name: vec(body, 16 + 64 * i + 0x30) for name, i in bone_map.items()}
        p = {"handle": handle, "tree": u32(header), "skeleton": skel,
             "bone_ids": bone_map, "model_local": xyz, "bone_count": header[0x17]}
        try:
            p["client_leaves"] = self.client_leaves(u32(header))
        except Unavailable as exc:
            p["clip_status"] = str(exc)
        return p

    def actor(self, slot, generation, read_clocks_without_pose=False):
        name, ent, actor, sentient = self.owners[slot]
        e = self.read(ent, 0x130)
        a = self.read(actor, 0x288)
        if u32(e, 0x108) != actor or u32(a) != ent or u32(a, 4) != sentient or self.ptr(sentient) != ent:
            raise Unavailable("retired_actor")
        if name == "Foley" and e[0x12d] != 74:
            raise Unavailable("changed_foley_model")
        c = self.read(self.cg + 0x12adc0 + slot * 0x178, 0x15c)
        if u16(c, 6) != slot:
            raise Unavailable("absent_centity")
        top = u32(a, 0xbc)
        if top >= 6:
            raise Unavailable("actor_stack")
        row = {"name": name, "slot": slot, "actor": actor, "sentient": sentient,
               "model_index": e[0x12d], "stack": struct.unpack_from("<6I", a, 0xa4)[:top + 1],
               "stance_mask": u32(a, 0x234), "ground": u16(a, 0x284),
               "game_origin": vec(e, 0xe0), "display_origin": vec(c, 0x150),
               "snapshot_types": (u32(c, 0x14), u32(c, 0xb0)),
               "snapshot_bases": (vec(c, 0x20), vec(c, 0xbc))}
        try:
            row["pose"] = self.pose(slot, generation)
        except Unavailable as exc:
            row["pose_status"] = str(exc)
            if read_clocks_without_pose:
                try:
                    handle, header = self.client_object(slot)
                    tree = u32(header)
                    row["clock_only"] = {"handle": handle, "tree": tree, "client_leaves": self.client_leaves(tree)}
                except Unavailable as why:
                    row["clock_status"] = str(why)
        return row


def compare_origin(row, alpha, snap0, snap1, render):
    if (snap0 < render < snap1 and abs(alpha - (render - snap0) / (snap1 - snap0)) < 1e-5
            and row["snapshot_types"][0] == 1 and row["snapshot_types"][1] in (0, 1)
            and row["snapshot_bases"][0] != row["snapshot_bases"][1]):
        a, b = row["snapshot_bases"]
        pred = [x + alpha * (y - x) for x, y in zip(a, b)]
        return max(abs(actual - ref) for actual, ref in zip(row["display_origin"], pred))
    return None


def capture(process, out, seconds, hz, actor_name=None, window=None):
    deadline = time.monotonic() + seconds
    while True:
        try:
            modules = process.modules()
            break
        except Unavailable:
            if not process.alive() or time.monotonic() >= deadline:
                raise RuntimeError("No loaded original GAME and CGAME modules")
            time.sleep(.25)
    training = Training(process.read, modules)
    write = lambda obj: out.write(json.dumps(obj, separators=(",", ":"), allow_nan=False) + "\n")
    write({"schema": 1, "binaries_sha256": HASH, "modules": modules, "target_hz": hz,
           "selected_actor": actor_name, "game_ms_window": window,
           "space": "model-local skeleton visible via CGAME DObj; current shared generation",
           "identity": "stock runner targetname and spawn XY; Foley targetname, slot and registered body model"})
    out.flush()
    counts, observations = collections.Counter(), collections.Counter()
    last_render, last_tick, frames = {}, None, 0
    while time.monotonic() < deadline:
        start = time.monotonic()
        if not process.alive():
            break
        try:
            tick = training.clock()[0]
            if last_tick is not None and tick < last_tick:
                counts["map_restart"] += 1
                break
            last_tick = tick
            training.identify(tick)
            if window and tick < window[0]:
                time.sleep(.1)
                continue
            if window and tick > window[1]:
                break
            groups = collections.defaultdict(list)
            for slot in training.owners:
                if actor_name and training.owners[slot][0] != actor_name:
                    continue
                try:
                    before = training.clock()
                    tick, render, alpha, _, _, snap0, snap1, generation = before
                    previous = last_render.get(slot)
                    if previous == (render, True) or (not actor_name and previous == (render, False)):
                        continue
                    row = training.actor(slot, generation, bool(actor_name))
                    if previous == (render, False) and "pose" not in row:
                        continue
                    # Each actor has its own bracket. CG can render several hundred frames
                    # per second; a full-roster bracket would systematically lose frames.
                    if training.actor(slot, generation, bool(actor_name)) != row:
                        raise Unavailable("changed_actor")
                    if training.clock() != before:
                        raise Unavailable("changed_clock")
                    row["interpolated_origin_max_error"] = compare_origin(row, alpha, snap0, snap1, render)
                    groups[before].append(row)
                    last_render[slot] = (render, "pose" in row)
                except Unavailable as exc:
                    counts[str(exc)] += 1
            for before, rows in groups.items():
                tick, render, alpha, _, _, snap0, snap1, generation = before
                write({"game_ms": tick, "render_ms": render, "snap_ms": [snap0, snap1],
                       "alpha": alpha, "skeleton_generation": generation, "actors": rows})
                frames += 1
                for row in rows:
                    observations["actor_rows"] += 1
                    observations["complete_joint_sets"] += int("pose" in row)
                    observations["moving_origin_interpolants"] += int(row["interpolated_origin_max_error"] is not None)
                if frames == 1 or frames % 16 == 0:
                    out.flush()
        except Unavailable as exc:
            counts[str(exc)] += 1
        time.sleep(max(0, 1 / hz - (time.monotonic() - start)))
    write({"frames": frames, "roster": {s: v[0] for s, v in training.owners.items()},
           "observations": observations, "counts": counts})
    return frames


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pid", type=int)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seconds", type=float, default=150)
    parser.add_argument("--hz", type=float, default=12)
    parser.add_argument("--actor", choices=["Foley", *(s[0] for s in SPAWN.values())])
    parser.add_argument("--game-ms", type=int, nargs=2, metavar=("FIRST", "LAST"))
    args = parser.parse_args()
    max_hz = 240 if args.actor else 60
    if not (0 < args.seconds <= 600 and 1 <= args.hz <= max_hz):
        parser.error(f"duration must be in (0,600] seconds and rate in [1,{max_hz}] Hz")
    if args.game_ms and not 0 <= args.game_ms[0] < args.game_ms[1]:
        parser.error("the game-time interval must have increasing, nonnegative endpoints")
    process = Retail(args.pid)
    try:
        with args.output.open("x", encoding="utf-8") as out:
            if not capture(process, out, args.seconds, args.hz, args.actor, args.game_ms):
                raise SystemExit("No stable Training samples; see the counter record")
    finally:
        process.close(process.handle)


if __name__ == "__main__":
    main()
