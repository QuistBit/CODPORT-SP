"""One-shot read-only witness for an already running, locally built Win32 SP engine."""
import argparse
import ctypes as C
from ctypes import wintypes as W
import hashlib
import json
from pathlib import Path
import re
import struct
import time

SYMBOLS = {"svLocalClock": "sv_main.obj", "clLocalClockProof": "cl_cgame.obj",
           "clLocalClockEpoch": "cl_cgame.obj"}
HEADER = struct.Struct("<Qiiii")
EPOCH = struct.Struct("<Q")
PACKET_MASK = 31  # PACKET_BACKUP == 32 in this Win32 profile


def layout(exe, mapfile):
    image = exe.read_bytes()
    symbols = mapfile.read_text(encoding="latin1")
    pe = struct.unpack_from("<I", image, 0x3c)[0]
    if image[:2] != b"MZ" or image[pe:pe+4] != b"PE\0\0":
        raise ValueError("Invalid engine PE")
    arch, sections, timestamp = struct.unpack_from("<HHI", image, pe+4)
    opt = pe + 24
    if arch != 0x14c or struct.unpack_from("<H", image, opt)[0] != 0x10b:
        raise ValueError("Expected Win32 x86 engine")
    base = struct.unpack_from("<I", image, opt+28)[0]
    map_stamp = re.search(r"(?m)^\s*Timestamp is ([a-fA-F0-9]+)\b",symbols)
    preferred = re.search(r"(?m)^\s*Preferred load address is ([a-fA-F0-9]+)\b",symbols)
    if not map_stamp or not preferred or (timestamp, base) != (int(map_stamp[1],16), int(preferred[1],16)):
        raise ValueError("MAP and executable have different COFF timestamp or preferred load address")
    image_sections = opt + struct.unpack_from("<H",image,pe+20)[0]
    data = []
    for i in range(sections):
        section = image_sections + 40*i
        size, rva = struct.unpack_from("<II",image,section+8)
        flags = struct.unpack_from("<I",image,section+36)[0]
        if flags & 0x80000000 and not flags & 0x20000000:
            data.append((rva,rva+size))
    addresses = {}
    for name,obj in SYMBOLS.items():
        pattern = r"(?mi)^\s*[0-9a-f]+:[0-9a-f]+\s+_" + re.escape(name)
        pattern += r"\s+([0-9a-f]{8})\s+" + re.escape(obj) + r"\s*$"
        match = re.findall(pattern,symbols)
        if len(match) != 1:
            raise ValueError("Expected a unique static MAP symbol for " + name)
        rva = int(match[0],16)-base
        size = {"svLocalClock": 24+32*24, "clLocalClockProof":24,"clLocalClockEpoch":8}[name]
        if not any(lo<=rva and rva+size<=hi for lo,hi in data):
            raise ValueError("Invalid writable section for " + name)
        addresses[name]=rva
    return addresses,hashlib.sha256(image).hexdigest()


def observe(read, addresses):
    sv,proof,applied=(addresses[name] for name in SYMBOLS)
    def sample():
        head=HEADER.unpack(read(sv,24))
        receipt=HEADER.unpack(read(proof,24))
        bound=EPOCH.unpack(read(applied,8))[0]
        slot=receipt[1] & PACKET_MASK
        signed=HEADER.unpack(read(sv+24+slot*24,24))
        return head,receipt,bound,signed
    first=sample()
    if first != sample():
        return {"status":"changing"}
    (epoch,active,settled,clock,packet),receipt,bound,signed=first
    status="bound"
    if active==0: status="inactive"
    elif active!=1: status="invalid_provider"
    elif not receipt[0] or receipt[1]<=0: status="awaiting_parsed_receipt"
    elif not epoch or receipt[0]!=epoch or receipt!=signed: status="receipt_not_current"
    elif bound!=epoch or packet<=0: status="awaiting_client_bind"
    return {"status":status,"sv_epoch":epoch,"sv_active":active,"settled":settled,
            "presentation":clock,"first_command_packet":packet,"client_bound_epoch":bound,
            "parsed":dict(zip(("epoch","message","time","server_count","ps_command_time"),receipt)),
            "sent_slot_matches":receipt[1]>0 and receipt==signed}


def watch(pid, expected, rvas, wait):
    # Reuse the existing read-only Toolhelp and RPM signatures. No game-specific
    # memory layout or asset from the retail pose probe is used.
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from observe_retail_training_pose import ModuleEntry, kernel
    close=kernel("CloseHandle",W.BOOL,W.HANDLE)
    handle=kernel("OpenProcess",W.HANDLE,W.DWORD,W.BOOL,W.DWORD)(0x1010,False,pid)
    if not handle: raise C.WinError(C.get_last_error())
    try:
        path=C.create_unicode_buffer(32768)
        chars=W.DWORD(len(path))
        if not kernel("QueryFullProcessImageNameW",W.BOOL,W.HANDLE,W.DWORD,W.LPWSTR,
                      C.POINTER(W.DWORD))(handle,0,path,C.byref(chars)):
            raise C.WinError(C.get_last_error())
        actual=Path(path.value)
        if hashlib.sha256(actual.read_bytes()).hexdigest()!=expected:
            raise ValueError("PID does not run the expected executable SHA-256")
        snapshot=kernel("CreateToolhelp32Snapshot",W.HANDLE,W.DWORD,W.DWORD)(0x18,pid)
        if snapshot==C.c_void_p(-1).value: raise C.WinError(C.get_last_error())
        try:
            entry=ModuleEntry();entry.size=C.sizeof(entry)
            if not kernel("Module32FirstW",W.BOOL,W.HANDLE,C.POINTER(ModuleEntry))(snapshot,C.byref(entry)):
                raise C.WinError(C.get_last_error())
            if not actual.samefile(entry.path): raise ValueError("Unexpected main module")
            addresses={key:entry.base+rva for key,rva in rvas.items()}
        finally:
            close(snapshot)
        rpm=kernel("ReadProcessMemory",W.BOOL,W.HANDLE,C.c_void_p,C.c_void_p,C.c_size_t,C.POINTER(C.c_size_t))
        def read(at,size):
            out=C.create_string_buffer(size);count=C.c_size_t()
            if not rpm(handle,at,out,size,C.byref(count)) or count.value!=size:
                raise C.WinError(C.get_last_error())
            return out.raw
        end=time.monotonic()+wait
        polls=0
        while True:
            result=observe(read,addresses)
            polls+=1
            if result["status"]=="bound" or time.monotonic()>=end:
                return dict(result,pid=pid,sha256=expected,polls=polls)
            time.sleep(.25)
    finally:
        close(handle)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe",required=True,type=Path)
    parser.add_argument("--map",required=True,type=Path)
    parser.add_argument("--pid",type=int,help="Omit to check the private build's MAP offline")
    parser.add_argument("--wait",type=float,default=0)
    args=parser.parse_args()
    rvas,digest=layout(args.exe,args.map)
    if args.pid is None:
        print(json.dumps({"sha256":digest,"rvas":rvas}))
        return 0
    sampled=watch(args.pid,digest,rvas,max(0,args.wait))
    print(json.dumps(sampled))
    return 0 if sampled["status"]=="bound" else 2


if __name__=="__main__":
    raise SystemExit(main())
