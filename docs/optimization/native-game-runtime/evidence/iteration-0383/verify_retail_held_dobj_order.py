"""Run retail held transitions with actual attachment slot and rebuild dispatch bodies."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_EDI, UC_X86_REG_ESP)

LOOKUP_TAG, INTERN_TAG, SET_TAG = 0x200E9AAC, 0x200E9AA8, 0x200E9A90
MODEL_INDEX, REBUILD_DOBJ, COMPARE_MODEL = 0x20044600, 0x200448F0, 0x20081EBF
MODEL_OFFSET, TAG_OFFSET, CAPACITY = 0x2A0, 0x2A8, 7
HAND, NON_HAND, GRENADE, OTHER = 0x143, 0x144, 31, 32


def verify(game, evidence):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail", evidence)
    ref = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    raw = game.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ref.GAME_SHA256
    hand_name = ref.TAG_WEAPON_RIGHT
    grenade_name, other_name = ref.MODEL + 0x800, ref.MODEL + 0x880
    names = {GRENADE: grenade_name}
    names.update({i: other_name for i in range(OTHER, OTHER + CAPACITY)})
    tag_lookup, tag_intern, tag_set = [ref.SHIM + i for i in (0x50, 0x60, 0x70)]

    class Fixture(ref.Fixture):
        def __init__(self, models):
            super().__init__(raw)
            self.calls = []
            self.rebuilds = []
            self.resolved_model = False
            self.put(ref.ACTORS + 0x1164, ref.SHOT)
            self.put(ref.SHOT + 0x14, 5)
            self.put(ref.SHOT + 0xA0, 8)
            self.put(ref.SHOT + 0x144, ref.OTHER)
            self.put(ref.SHOT + 0x204, ref.OTHER)
            self.put(ref.SHOT + 0x1A4, 780)
            self.put(ref.SHOT + 0xF8, 41)
            self.put(ref.SHOT + 0x15C, 916)
            self.vector(ref.SHOT + 0x150, (10., 20., 30.))
            self.put(LOOKUP_TAG, tag_lookup)
            self.put(INTERN_TAG, tag_intern)
            self.put(SET_TAG, tag_set)
            self.cpu.mem_write(grenade_name, b"models/owned_grenade\0")
            self.cpu.mem_write(other_name, b"models/other_world_item\0")
            for i, (model, tag) in enumerate(models):
                self.cpu.mem_write(self.entity + MODEL_OFFSET + i, bytes([model]))
                self.cpu.mem_write(self.entity + TAG_OFFSET + 2*i, struct.pack("<H", tag))

        def slots(self):
            models = self.cpu.mem_read(self.entity + MODEL_OFFSET, CAPACITY)
            tags = struct.unpack("<7H", self.cpu.mem_read(self.entity + TAG_OFFSET, 14))
            return [(model, tag) for model, tag in zip(models, tags) if model]

        def observe(self, cpu, ip, size, context):
            sp = cpu.reg_read(UC_X86_REG_ESP)
            if ip == ref.DETACH_MODEL:
                assert cpu.reg_read(UC_X86_REG_EDI) == self.entity
                assert cpu.reg_read(UC_X86_REG_EAX) == hand_name
                assert self.get(sp + 4) == grenade_name
                self.calls.append("detach")
            elif ip == ref.ATTACH_MODEL:
                assert cpu.reg_read(UC_X86_REG_EBX) == self.entity
                assert [self.get(sp + i) for i in (4,8)] == [grenade_name,hand_name]
                self.calls.append("attach")
            elif ip == tag_lookup:
                assert self.get(sp + 4) == hand_name
                result = HAND if any(t == HAND for _, t in self.slots()) else 0
                self.stop_after_call(result=result)
            elif ip == tag_intern:
                assert [self.get(sp + i) for i in (4,8)] == [hand_name,0]
                self.calls.append("intern")
                self.stop_after_call(result=HAND)
            elif ip == MODEL_INDEX:
                assert cpu.reg_read(UC_X86_REG_EDI) == grenade_name
                self.resolved_model = True
                self.calls.append("model")
                self.stop_after_call(result=GRENADE)
            elif ip == tag_set:
                dst, value = [self.get(sp + i) for i in (4,8)]
                assert self.entity + TAG_OFFSET <= dst < self.entity + TAG_OFFSET + 14
                assert value == 0
                self.cpu.mem_write(dst, b"\0\0")
                self.calls.append("release_tag_ref")
                self.stop_after_call()
            elif ip == REBUILD_DOBJ:
                assert cpu.reg_read(UC_X86_REG_EAX) == self.entity
                self.rebuilds.append(self.slots())
                self.calls.append("rebuild")
                self.stop_after_call()
            elif ip == COMPARE_MODEL:
                a, b = [self.get(sp+i) for i in (4,8)]
                assert a in (grenade_name, other_name) and b == grenade_name
                self.stop_after_call(result=int(a != b))
            elif ip == ref.TRAP and self.get(sp+4) == 0x2F:
                model = self.get(sp+8)-0x1F
                self.calls.append("config_model")
                self.stop_after_call(result=names[model])
            else:
                super().observe(cpu,ip,size,context)

        def pickup(self):
            self.call(ref.PICKUP)
            assert self.owns_shot()
            assert self.get(ref.ACTORS + 0x120) == 3
            assert self.get(ref.SHOT + 0x14) == 0
            assert self.get(ref.SHOT + 0xA0) == 9
            assert self.get(ref.SHOT + 0x144) == self.entity
            assert self.get(ref.SHOT + 0x204) == ref.OTHER
            assert self.get(ref.SHOT + 0x1A4) == 780
            assert self.get(ref.SHOT + 0xF8) == 41
            assert self.vector(ref.SHOT + 0x150) == (10., 20., 30.)
            return dict(calls=self.calls[:], rebuilds=self.rebuilds[:], slots=self.slots(),
                        rocket_stops=True, held_bit_set=True, attribution_changes=True,
                        owner_slot_retained=True, forecast_origin_retained=True)

    out = {}
    body = Fixture([])
    out["fresh_attachment"] = body.pickup()
    assert body.calls == ["detach","attach","model","intern","rebuild"]
    assert body.rebuilds == [[(GRENADE,HAND)]]

    body = Fixture([(OTHER,NON_HAND),(GRENADE,HAND),(OTHER+1,NON_HAND)])
    out["already_attached_then_reordered"] = body.pickup()
    assert body.calls == ["detach","config_model","release_tag_ref","rebuild",
                          "attach","model","intern","rebuild"],body.calls
    assert body.rebuilds == [[(OTHER,NON_HAND),(OTHER+1,NON_HAND)],
                            [(OTHER,NON_HAND),(OTHER+1,NON_HAND),(GRENADE,HAND)]]
    body.calls.clear()
    body.rebuilds.clear()
    body.call(ref.RELEASE)
    assert body.calls == ["detach","config_model","release_tag_ref","rebuild","tag_index","tag_matrix"]
    assert body.slots()==[(OTHER,NON_HAND),(OTHER+1,NON_HAND)] and body.owns_shot()
    assert body.get(ref.SHOT+0x14)==5 and body.get(ref.SHOT+0xA0)==8
    assert body.get(ref.SHOT+0x144)==body.entity and body.get(ref.SHOT+0x204)==0
    assert body.get(ref.SHOT+0x1A4)==780 and body.get(ref.SHOT+0x15C)==916
    assert body.get(ref.SHOT+0xF8)==41
    assert body.vector(ref.SHOT+0x150)==(0.,0.,0.)
    assert body.vector(ref.SHOT+0xE0)==body.vector(ref.SHOT+0x20)==ref.POSITION
    assert body.vector(ref.SHOT+0x2C)==(0.,0.,0.)
    out["release_clears_world_cache_only_after_detach"] = dict(
        calls=body.calls[:],rebuilds=body.rebuilds[:],final_slots=body.slots(),fuse=body.get(ref.SHOT+0x1A4),
        forecast_time=body.get(ref.SHOT+0x15C),forecast_origin=body.vector(ref.SHOT+0x150),
        tag_origin=body.vector(ref.SHOT+0xE0))

    body = Fixture([(OTHER,HAND)])
    out["different_model_on_same_tag_is_kept"] = body.pickup()
    assert body.calls == ["detach","config_model","attach","model","intern","rebuild"]
    assert body.slots() == [(OTHER,HAND),(GRENADE,HAND)]

    full = [(OTHER + i, HAND if i == 0 else NON_HAND) for i in range(CAPACITY)]
    body = Fixture(full)
    out["full_list_still_holds_physical_grenade"] = body.pickup()
    assert body.calls == ["detach","config_model","attach"] and not body.rebuilds
    assert body.slots() == full and not body.resolved_model
    return {"original_game_sha256": ref.GAME_SHA256, "cases": out}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("evidence", type=Path)
    print(json.dumps(verify(**vars(parser.parse_args())), indent=2))
