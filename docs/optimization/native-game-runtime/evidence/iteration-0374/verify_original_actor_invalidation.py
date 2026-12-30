"""Execute the inlined Actor cleanup inside original GAME entity retirement."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from unicorn.x86_const import UC_X86_REG_EBP

def main(game, fixture):
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location("retail",fixture)
    ref=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    raw=game.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==ref.GAME_SHA256

    class FreeCase(ref.Fixture):
        def observe(self,cpu,ip,size,context):
            if ip==0x20046090:
                assert cpu.reg_read(ref.UC_X86_REG_ECX)==ref.SHOT
                self.calls.append("pre_cleanup")
                self.stop_after_call()
            else:
                return super().observe(cpu,ip,size,context)

    f=FreeCase(raw)
    owners=[ref.ACTORS+i*ref.ACTOR_SIZE for i in range(32)]
    for i,actor in enumerate(owners):
        f.put(actor+0x11ac,0 if i in (0,1,3) else 0xffffffff)
    for i,pointer in enumerate((ref.SHOT,ref.OTHER,ref.SHOT,ref.SHOT)):
        f.put(owners[i]+0x1164,pointer)
    f.put(owners[1]+0x11b0,ref.SHOT)
    f.put(owners[0]+0x11b0,ref.OTHER)

    stack=ref.STACK+0xf000
    f.cpu.reg_write(ref.UC_X86_REG_ESP,stack)
    f.cpu.reg_write(UC_X86_REG_EBP,ref.SHOT)
    f.cpu.emu_start(0x20046338,0x2004639e,count=10000)
    assert f.cpu.reg_read(ref.UC_X86_REG_EIP)==0x2004639e
    assert f.cpu.reg_read(ref.UC_X86_REG_ESP)==stack
    assert f.calls==["pre_cleanup"]
    values=[f.get(actor+0x1164) for actor in owners[:4]]
    assert values==[0,ref.OTHER,ref.SHOT,0],values
    assert f.get(owners[0]+0x11b0)==ref.OTHER and f.get(owners[1]+0x11b0)==0
    return {"original_game_sha256":ref.GAME_SHA256,"phase":"0x20046338..0x2004639e",
            "result":{"active_matching_observers_cleared":[0,3],"unrelated_observers_retained":[1],
                      "inactive_matching_observers_retained":[2],"matching_auxiliary_slot_cleared":[1],
                      "unrelated_auxiliary_slot_retained":[0]},
            "scope":"Actual inlined Actor pass and original 4DAC0/4DB10 iterators. Prefix cleanup leaf 46090 controlled. Full free and later Sentient pass outside this segment."}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("fixture",type=Path)
    print(json.dumps(main(**vars(parser.parse_args())),indent=2))
