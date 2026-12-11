"""Execute the original Actor native field path with controlled VM leaf imports."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys


def main(game, fixture):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail", fixture)
    retail = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(retail)
    raw = game.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == retail.GAME_SHA256
    getter = 0x20041A50
    table = 0x20089760
    row_addr = 0x200899A4
    formatter, script_error = 0x2004AD70, retail.SHIM+0x40
    field_index, remainder = divmod(row_addr-table, 20)
    assert not remainder

    class FieldCase(retail.Fixture):
        def observe(self, _cpu, ip, _size, _context):
            if ip == retail.ARG_ENTITY:
                stack = self.cpu.reg_read(retail.UC_X86_REG_ESP)
                self.calls.append([self.get(stack+4),self.get(stack+8)])
                self.stop_after_call()
            elif ip == formatter:
                stack = self.cpu.reg_read(retail.UC_X86_REG_ESP)
                assert self.get(stack+8) == self.get(row_addr)
                message = bytes(self.cpu.mem_read(self.get(stack+4),96)).split(b"\0",1)[0].decode("ascii")
                self.calls.append(message)
                self.stop_after_call(result=retail.SHIM+0x60)
            elif ip == script_error:
                stack = self.cpu.reg_read(retail.UC_X86_REG_ESP)
                assert self.get(stack+4)==retail.SHIM+0x60
                self.calls.append("script_error")
                self.stop_after_call()
            elif ip == retail.TRAP:
                raise RuntimeError("unexpected game trap")

    outcomes = {}
    for case, pointer, slot in (
        ("null", 0, None),
        ("missile", retail.SHOT, 99),
        ("other_entity", retail.OTHER, 112),
        ("entity_slot_zero", retail.OTHER, 0),
    ):
        f = FieldCase(raw)
        name, offset, kind, setter, custom_getter = struct.unpack("<5I", f.cpu.mem_read(row_addr,20))
        assert bytes(f.cpu.mem_read(name, 8)) == b"grenade\0"
        assert (offset, kind, custom_getter) == (0x1164, 6, 0)
        f.put(retail.ACTORS+offset, pointer)
        if pointer:
            f.cpu.mem_write(pointer+6,struct.pack("<H",slot))
        stack = retail.STACK+0xF000
        f.put(stack,retail.STOP)
        f.cpu.reg_write(retail.UC_X86_REG_ESP,stack)
        f.cpu.reg_write(retail.UC_X86_REG_EAX,0x8000|field_index)
        f.cpu.reg_write(retail.UC_X86_REG_ECX,retail.SLOT)
        f.cpu.emu_start(getter,retail.STOP,count=150)
        assert f.cpu.reg_read(retail.UC_X86_REG_EIP)==retail.STOP
        assert f.cpu.reg_read(retail.UC_X86_REG_ESP)==stack+4
        expected=[] if slot is None else [[slot,0]]
        assert f.calls==expected and f.get(retail.ACTORS+offset)==pointer
        outcomes[case]={"script_entity_pushes":f.calls,"field_unchanged":True}
    f = FieldCase(raw)
    assert setter==0x2005B830
    f.put(0x200E99EC,script_error)
    f.put(retail.ACTORS+offset,retail.SHOT)
    for displacement,value in enumerate((retail.STOP,retail.ACTORS,retail.ACTORS,row_addr)):
        f.put(stack+displacement*4,value)
    f.cpu.reg_write(retail.UC_X86_REG_ESP,stack)
    f.cpu.emu_start(setter,retail.STOP,count=150)
    assert f.cpu.reg_read(retail.UC_X86_REG_EIP)==retail.STOP
    assert f.cpu.reg_read(retail.UC_X86_REG_ESP)==stack+4
    assert len(f.calls)==2 and "read-only" in f.calls[0].lower() and f.calls[1]=="script_error", f.calls
    assert f.get(retail.ACTORS+offset)==retail.SHOT
    outcomes["write_refused"]={"script_error":True,"field_unchanged":True}
    return {"original_game_sha256":retail.GAME_SHA256,"delegate":hex(getter),
            "field_row":hex(row_addr),"offset":hex(offset),"type":kind,
            "custom_setter":hex(setter),"custom_getter":hex(custom_getter),"cases":outcomes}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("fixture",type=Path)
    print(json.dumps(main(**vars(parser.parse_args())),indent=2))
