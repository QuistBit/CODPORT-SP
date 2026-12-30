"""Run original GAME's owner-sourced terminal brush query and activation."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX,
                               UC_X86_REG_EDI, UC_X86_REG_EDX, UC_X86_REG_EIP,
                               UC_X86_REG_ESP, UC_X86_REG_ESI, UC_X86_REG_FPCW)

TERMINAL, ACTIVATE, QUEUE = 0x20044170, 0x20043eb0, 0x20043810
CLASS, DAMAGE, SOURCE = 79, 84, 43
START, END = (12.0, 25.0, 30.75), (12.0, 25.0, 30.0)


def verify(game, evidence):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail", evidence)
    ref = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    raw = game.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ref.GAME_SHA256
    source = ref.ENTITIES + SOURCE * 0x2c8
    begin, end = ref.OTHER+0x100, ref.OTHER+0x120
    integer = ref.SHIM+0x40

    class Fixture(ref.Fixture):
        def __init__(self, rows):
            super().__init__(raw, draw=8192)
            self.rows = rows
            self.cpu.reg_write(UC_X86_REG_FPCW, 0x027f)
            self.put(0x200e997c, integer)
            self.cpu.mem_write(0x202e064a, struct.pack("<H", CLASS))
            self.cpu.mem_write(0x202e0594, struct.pack("<H", DAMAGE))
            self.vector(begin, START)
            self.vector(end, END)
            self.cpu.mem_write(source+6, struct.pack("<H", SOURCE))
            for slot, data in rows.items():
                ent = ref.ENTITIES + slot * 0x2c8
                self.cpu.mem_write(ent+6, struct.pack("<H", slot))
                self.cpu.mem_write(ent+0x12e, struct.pack("<H", data.get("classname", CLASS)))
                self.put(ent+0x130, data.get("flags", 0))
                self.put(ent+0x134, 0x40000 if data.get("marked", False) else 0)
                self.put(ent+0x1d8, data.get("health", 100))
                self.put(ent+0x1a4, data.get("deadline", 0))
                self.put(ent+0x1a8, data.get("think", 0))
                self.put(ent+0x1f8, data.get("accumulate", 0))
                self.put(ent+0x250, data.get("threshold", 0))
                self.cpu.mem_write(ent+0x210, struct.pack("<ff", data.get("wait", 0), data.get("random", 0)))

        def observe(self, cpu, ip, size, context):
            sp = cpu.reg_read(UC_X86_REG_ESP)
            if ip == ref.TRAP:
                cmd = self.get(sp+4)
                if cmd == 0x44:
                    lo, hi, slots, capacity, mask = [self.get(sp+n) for n in (8,12,16,20,24)]
                    assert capacity == 2048 and mask == 0x400000
                    self.calls.append(["area", *self.vector(lo), *self.vector(hi)])
                    for i, slot in enumerate(self.rows):
                        self.put(slots+i*4, slot)
                    self.stop_after_call(result=len(self.rows))
                else:
                    assert cmd == 0x36
                    a, lo, hi, b, slot, mask = [self.get(sp+n) for n in (8,12,16,20,24,28)]
                    assert a == begin and b == end and lo == hi and self.vector(lo) == (0,0,0)
                    assert mask == 0xffffffff
                    self.calls.append(["contact", slot])
                    self.stop_after_call(result=self.rows[slot].get("touch", 1))
            elif ip == ref.ARG_ENTITY:
                assert self.get(sp+4) == SOURCE and self.get(sp+8) == 0
                self.stop_after_call()
            elif ip == integer:
                assert self.get(sp+4) == 250
                self.stop_after_call()
            elif ip == ref.NOTIFY:
                assert [self.get(sp+n) for n in (8,12,16)] == [0,DAMAGE,2]
                self.calls.append(["damage", self.get(sp+4), SOURCE])
                self.stop_after_call()
            elif ip == ACTIVATE:
                assert cpu.reg_read(UC_X86_REG_EAX) == source and cpu.reg_read(UC_X86_REG_EBX) == 3
                assert cpu.reg_read(UC_X86_REG_ECX) == 250
            elif ip == QUEUE:
                assert cpu.reg_read(UC_X86_REG_ESI) == source
                self.calls.append(["queue", (cpu.reg_read(UC_X86_REG_EDI)-ref.ENTITIES)//0x2c8, SOURCE])
                self.stop_after_call()
            elif ip == ref.DRAW:
                self.calls.append(["rng", self.draw])
                self.stop_after_call(result=self.draw)
            else:
                return super().observe(cpu,ip,size,context)

        def run(self):
            stack = ref.STACK+0xf000
            for i, value in enumerate((ref.STOP,source,end,250,3)):
                self.put(stack+i*4, value)
            self.cpu.reg_write(UC_X86_REG_ESP, stack)
            self.cpu.reg_write(UC_X86_REG_EDI, begin)
            self.cpu.emu_start(TERMINAL, ref.STOP, count=15000)
            assert self.cpu.reg_read(UC_X86_REG_EIP) == ref.STOP
            result = {}
            for slot in self.rows:
                ent = ref.ENTITIES+slot*0x2c8
                result[slot] = {key:self.get(ent+offset) for key, offset in
                                (("deadline",0x1a4),("think",0x1a8),("health",0x1d8))}
            return {"calls": self.calls, "receivers": result}

    cases = {
        "empty": {},
        "mixed": {125:{}, 122:{"classname":CLASS+1}, 123:{"marked":True,"wait":.25}, 124:{"touch":0}},
        "filtered": {125:{"flags":4},124:{"threshold":251},123:{"deadline":999,"think":9},
                     122:{"deadline":701,"think":15},121:{"threshold":250}},
        "accumulated": {125:{"accumulate":30000,"health":100},124:{"accumulate":30000,"health":3000}},
    }
    out = {name:Fixture(rows).run() for name,rows in cases.items()}
    for value in out.values():
        assert value["calls"][0] == ["area",12,25,30,12,25,30.75]
    assert [row for row in out["mixed"]["calls"] if row[0] == "contact"] == [
        ["contact",125], ["contact",123], ["contact",124]]
    assert [row for row in out["mixed"]["calls"] if row[0] == "queue"] == [
        ["queue",125,SOURCE], ["queue",123,SOURCE]]
    return {"original_game_sha256": ref.GAME_SHA256, "terminal": out}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("evidence", type=Path)
    print(json.dumps(verify(**vars(parser.parse_args())), indent=2))
