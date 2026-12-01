"""Verify the stock frame timer's imports and callsites on a local CoDSP memory image."""
from hashlib import sha256
from pathlib import Path
import re
import struct


BASE=0x400000
IMAGE_SHA='4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9'
FRAME_LINE=re.compile(rb'(?:^|\n)frame:\s*\d+\s+all:\s*-?\d+\s+sv:\s*-?\d+\s+ev:\s*-?\d+\s+cl:\s*-?\d+\s+gm:\s*-?\d+\s+rf:\s*-?\d+\s+bk:\s*-?\d+',re.I)
CVAR=re.compile(rb'\bcom_speeds\b[^\r\n]{0,25}',re.I)


def verify_image(path):
    image=Path(path).read_bytes()
    assert sha256(image).hexdigest()==IMAGE_SHA
    def at(addr,count):
        return image[addr-BASE:addr-BASE+count]
    def same(addr,hex_bytes):
        value=bytes.fromhex(hex_bytes)
        assert at(addr,len(value))==value,hex(addr)
    def call(addr,target):
        assert at(addr,1)==b'\xe8'
        assert addr+5+struct.unpack('<i',at(addr+1,4))[0]==target
    # The packed PE header retains only its loader imports. The original descriptor
    # in the decoded image provides the lookup/name table and the matching IAT base.
    names,_,_,dll,iat=struct.unpack_from('<5I',image,0x1608d4)
    assert image[dll:dll+10].lower()==b'winmm.dll\0'
    name_entry=struct.unpack_from('<I',image,names+(0x53331c-BASE-iat))[0]
    assert image[name_entry+2:name_entry+14]==b'timeGetTime\0'
    same(0x4307e0,'8b 3d 1c 33 53 00')
    same(0x43080d,'ff d7 2b 05 a0 42 53 01 89 45 f0')
    call(0x43081c,0x44cf10)
    same(0x43084a,'ff d7 8b d8 2b 1d a0 42 53 01')
    call(0x430893,0x40df80)
    same(0x430933,'8b 15 a8 55 4e 01')
    same(0x430950,'52')
    same(0x43095b,'2b da')
    same(0x430966,'2b d9 53')
    same(0x43096d,'68 94 62 55 00')
    call(0x430972,0x42e300)
    fmt=b'frame:%i all:%3i sv:%3i ev:%3i cl:%3i gm:%3i rf:%3i bk:%3i\n\0'
    assert at(0x556294,len(fmt))==fmt
    return 'Original frame timer: WINMM!timeGetTime, external SV bracket, gm subtracted before sv print'


def survey(folder):
    dirs=sorted(p for p in Path(folder).iterdir() if p.is_dir() and p.name.startswith(('original-','retail-')))
    logs=[p/'main/console.log' for p in dirs if (p/'main/console.log').is_file()]
    mentions={};matches={};manifest=[]
    for p in logs:
        data=p.read_bytes()
        name=p.parent.parent.name
        manifest.append(name+' '+sha256(data).hexdigest())
        hits=FRAME_LINE.findall(data)
        if hits:matches[name]=len(hits)
        values=[m.decode('latin1') for m in CVAR.findall(data)]
        if values:mentions[name]=values
    return {'directory_prefixes':['original-','retail-'],'directories':len(dirs),'main_console_logs':len(logs),
            'sorted_names_and_console_digests_sha256':sha256(('\n'.join(manifest)+'\n').encode()).hexdigest(),
            'frame_profile_records_by_log':matches,'com_speeds_mentions_by_log':mentions}
