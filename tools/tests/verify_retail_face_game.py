"""Check the original GAME flagged-knob argument and return contract."""
import hashlib
import struct
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn import x86_const as reg


BASE = 0x20000000
STACK = 0x3108000
IMPORT = 0x3200000
EXIT = IMPORT + 0x800
FLOAT = IMPORT + 0x900
IMAGE_SHA256 = "36a492e2c176bfb27e200f5a81f6e66803148fa4109eff6521bb9606165263f9"


def call(image, entry, weight):
    uc = Uc(UC_ARCH_X86, UC_MODE_32)
    uc.mem_map(BASE, (len(image) + 4095) & ~4095)
    uc.mem_write(BASE, image)
    uc.mem_map(STACK - 0x8000, 0x10000)
    uc.mem_map(IMPORT, 4096)
    def write(address, *values):
        uc.mem_write(address, struct.pack("<" + "I" * len(values), *values))
    def read(address, count=1):
        return struct.unpack("<" + "I" * count, uc.mem_read(address, 4 * count))
    calls = []
    def stub(slot, offset, code):
        addr = IMPORT + offset
        write(slot, addr);uc.mem_write(addr, code)
    # VM accessor fixtures return three arguments, a positive leaf identifier
    # and an owned notify handle. GAME still executes its own validation.
    stub(0x200E9974, 0x10, bytes.fromhex("b803000000c3"))
    stub(0x200E9948, 0x20, b"\xd9\x05" + struct.pack("<I", FLOAT) + b"\xc3")
    stub(0x200E9940, 0x30, bytes.fromhex("b806000100c3"))
    stub(0x200E9950, 0x40, bytes.fromhex("b816000000c3"))
    stub(0x200E99F4, 0x50, b"\xc3")
    stub(0x200A4834, 0x60, b"\xc3")
    uc.mem_write(FLOAT, struct.pack("<f", weight))
    def on_code(vm, addr, size, user):
        esp = vm.reg_read(reg.UC_X86_REG_ESP)
        if addr == 0x20036C00:
            # The actor's valid tree is a separate GAME service.
            vm.reg_write(reg.UC_X86_REG_EAX, 0x1234)
            vm.reg_write(reg.UC_X86_REG_ESP, esp + 4)
            vm.reg_write(reg.UC_X86_REG_EIP, read(esp)[0])
        elif addr == IMPORT + 0x50:
            index, string = read(esp + 4, 2)
            message = image[string - BASE:].split(b"\0", 1)[0].decode()
            calls.append(("error", index, message))
            vm.emu_stop()
        elif addr == IMPORT + 0x60:
            number = read(esp + 4)[0]
            if number == 106:
                vm.reg_write(reg.UC_X86_REG_EAX, 1)
            else:
                assert number == 100
                args = read(esp + 4, 8)
                calls.append(("knob", args))
                # GAME ignores this returned zero and reaches its ordinary RET.
                vm.reg_write(reg.UC_X86_REG_EAX, 0)
    uc.hook_add(UC_HOOK_CODE, on_code)
    uc.reg_write(reg.UC_X86_REG_FPCW, 0x027f)
    uc.reg_write(reg.UC_X86_REG_FPTAG, 0xffff)
    uc.reg_write(reg.UC_X86_REG_ESP, STACK)
    write(STACK, EXIT, 0)
    uc.emu_start(entry, EXIT, count=10000)
    if weight == 0:
        assert calls == [("error", 2, "must set positive weight")], calls
    else:
        assert uc.reg_read(reg.UC_X86_REG_EIP) == EXIT and len(calls) == 1, calls
        _, args = calls[0]
        assert args[0] == 100 and args[1:3] == (0x1234, 6)
        assert args[3] == struct.unpack("<I", struct.pack("<f", weight))[0]
        assert args[6:] == (22, int(entry == 0x200377C0))


def verify(path):
    image = path.read_bytes()
    if hashlib.sha256(image).hexdigest() != IMAGE_SHA256:
        raise ValueError("The original GAME image has a different digest")
    for entry in (0x200377B0, 0x200377C0):
        for weight in (0, .0005, 1):
            call(image, entry, weight)
    print("original GAME: both public methods accept tiny positive and 1, reject zero before ENGINE")
