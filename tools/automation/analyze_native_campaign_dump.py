"""Read private campaign minidumps without executing target code.

Classic MSVC x86 EH3 decoding is an implementation-detail diagnostic, not an
ABI promise. Frame-pointer witnesses are bounded and are not a full unwind.
Only type/module/address metadata is emitted; arbitrary object strings and
commercial memory bytes are never included in the report.
"""
import argparse
import bisect
import hashlib
import json
import mmap
from pathlib import Path
import re
import struct

ROOT = Path(__file__).resolve().parents[2]


def require(value, message):
    if not value:
        raise ValueError(message)


def number(value):
    return int(value, 0) if isinstance(value, str) else int(value)


def pin(path):
    path = Path(path).resolve()
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    return {'path': str(path), 'bytes': path.stat().st_size, 'sha256': digest}


class Dump:
    def __init__(self, path):
        self.file = Path(path).open('rb')
        self.data = mmap.mmap(self.file.fileno(), 0, access=mmap.ACCESS_READ)
        require(len(self.data) >= 32 and self.data[:4] == b'MDMP', 'Minidump header')
        count, directory = self.unpack('<II', 8)
        require(count <= 65536, 'Bounded stream directory')
        self.streams = {}
        for i in range(count):
            kind, size, offset = self.unpack('<III', directory+i*12)
            self.slice(offset, size)
            if kind == 0:
                # DbgHelp reserves unused directory entries with zero stream type.
                continue
            require(kind not in self.streams, 'Unique stream types')
            self.streams[kind] = (offset, size)
        self.flags = self.unpack('<Q', 24)[0]
        self.ranges = []
        if 9 in self.streams:
            offset, size = self.streams[9]
            count, data = self.unpack('<QQ', offset)
            require(count <= 1000000 and 16+count*16 <= size, 'Memory64 descriptor bounds')
            for i in range(count):
                start, length = self.unpack('<QQ', offset+16+i*16)
                self.slice(data, length)
                self.ranges.append((start, start+length, data))
                data += length
        if 5 in self.streams:
            offset, size = self.streams[5]
            count = self.unpack('<I', offset)[0]
            require(count <= 1000000 and 4+count*16 <= size, 'Memory descriptor bounds')
            for i in range(count):
                start, length, data = self.unpack('<QII', offset+4+i*16)
                self.slice(data, length)
                self.ranges.append((start, start+length, data))
        self.ranges.sort()
        self.starts = [row[0] for row in self.ranges]
        self.modules = []
        if 4 in self.streams:
            offset, size = self.streams[4]
            count = self.unpack('<I', offset)[0]
            require(count <= 4096 and 4+count*108 <= size, 'Module descriptor bounds')
            for i in range(count):
                at = offset+4+i*108
                base, length, checksum, timestamp, name = self.unpack('<QIIII', at)
                n = self.unpack('<I', name)[0]
                require(n <= 65536 and n % 2 == 0, 'Module string bounds')
                full_name = self.slice(name+4, n).decode('utf-16le', 'strict')
                self.modules.append({'base': base, 'size': length,
                                     'name': full_name.replace('\\', '/').rsplit('/', 1)[-1],
                                     'timestamp': timestamp, 'checksum': checksum})

    def close(self):
        self.data.close()
        self.file.close()

    def slice(self, offset, length):
        require(0 <= offset <= len(self.data) and 0 <= length <= len(self.data)-offset,
                'File range outside minidump')
        return self.data[offset:offset+length]

    def unpack(self, fmt, offset):
        return struct.unpack(fmt, self.slice(offset, struct.calcsize(fmt)))

    def read(self, address, length):
        require(0 <= address < 1 << 64 and 0 <= length <= 1048576, 'Bounded memory request')
        i = bisect.bisect_right(self.starts, address)-1
        require(i >= 0, 'Memory address absent')
        start, end, offset = self.ranges[i]
        require(address+length <= end, 'Memory request crosses absent range')
        return self.slice(offset+address-start, length)

    def u32(self, address):
        return struct.unpack('<I', self.read(address, 4))[0]

    def locate(self, address):
        for module in self.modules:
            if module['base'] <= address < module['base']+module['size']:
                return {'module': module['name'], 'rva': hex(address-module['base'])}
        return None

    def string(self, address, limit=512):
        out = bytearray()
        for i in range(limit):
            b = self.read(address+i, 1)[0]
            if b == 0:
                return out.decode('ascii', 'strict')
            out.append(b)
        raise ValueError('Unterminated bounded ASCII metadata')


def decode_x86_cpp(dump, code, params):
    result = {'contract': 'Classic MSVC x86 EH3 absolute-pointer implementation detail',
              'supported': False, 'types': [], 'root_cause': 'UNKNOWN'}
    if code != 0xe06d7363 or len(params) != 3:
        result['refusal'] = 'Requires x86 C++ exception code and exactly three parameters'
        return result
    if params[0] not in (0x19930520, 0x19930521, 0x19930522):
        result['refusal'] = 'Unsupported classic EH magic'
        return result
    require(all(0 <= x <= 0xffffffff for x in params), 'x86 exception pointers')
    result.update(object_address=hex(params[1]), throw_info_address=hex(params[2]),
                  throw_info_module=dump.locate(params[2]))
    try:
        array = dump.u32(params[2]+12)
        count = dump.u32(array)
        require(1 <= count <= 128, 'Bounded catchable-type count')
        result['catchable_type_count'] = count
        for i in range(count):
            catchable = dump.u32(array+4+i*4)
            descriptor = dump.u32(catchable+4)
            name = dump.string(descriptor+8)
            require(1 <= len(name) <= 511 and re.fullmatch(r'\.[?A-Za-z0-9_@$]+', name),
                    'Bounded decorated type metadata')
            result['types'].append({'decorated_name': name,
                                    'descriptor_address': hex(descriptor),
                                    'descriptor_module': dump.locate(descriptor),
                                    'catchable_type_address': hex(catchable)})
        result['supported'] = True
        result['limit'] = 'Type-defining module does not alone identify the throwing caller or reason.'
    except (ValueError, UnicodeError, struct.error) as error:
        result['refusal'] = str(error)
    return result


def frame_pointer_witnesses(dump, registers):
    esp = number(registers.get('Esp', registers.get('esp', 0)))
    ebp = number(registers.get('Ebp', registers.get('ebp', 0)))
    eip = number(registers.get('Eip', registers.get('eip', 0)))
    result = {'method': 'Bounded increasing x86 EBP chain, not a complete unwind',
              'register_pc': {'address': hex(eip), 'mapping': dump.locate(eip)}, 'frames': []}
    seen = set()
    while len(result['frames']) < 64:
        if ebp in seen or ebp % 4 or not esp <= ebp <= esp+128*1024-8:
            result['stop'] = 'EBP outside bounded captured stack, unaligned, or cyclic'
            break
        seen.add(ebp)
        try:
            following, pc = struct.unpack('<II', dump.read(ebp, 8))
        except ValueError as error:
            result['stop'] = str(error)
            break
        mapping = dump.locate(pc)
        if not mapping:
            result['stop'] = 'Return address not in captured loaded module'
            break
        result['frames'].append({'ebp': hex(ebp), 'return_address': hex(pc), 'mapping': mapping})
        if following <= ebp:
            result['stop'] = 'Next EBP not increasing'
            break
        ebp = following
    return result


def capture_fields(value):
    # Current own-debugger receipts use explicit exception and wow64 fields.
    record = value.get('exception', value.get('record', value))
    code = number(record.get('code', record.get('exception_code', 0)))
    params = [number(x) for x in record.get('parameters', record.get('information', []))]
    registers = value.get('wow64', value.get('registers', value.get('context', {})))
    if isinstance(registers, dict) and 'registers' in registers:
        registers = registers['registers']
    return code, params, registers


def analyze(dump_path, capture):
    dump_pin = pin(dump_path)
    expected = capture.get('private_dump', {})
    require(expected.get('writer_succeeded') is True
            and Path(expected.get('path', '')).resolve() == Path(dump_path).resolve()
            and all(expected.get(key) == dump_pin[key] for key in ('bytes', 'sha256')),
            'Dump must match the pinned successful writer receipt')
    dump = Dump(dump_path)
    try:
        code, params, registers = capture_fields(capture)
        exception_stream = {'present': False}
        if 6 in dump.streams:
            offset, length = dump.streams[6]
            require(length >= 168, 'Exception stream size')
            thread_id = dump.unpack('<I', offset)[0]
            stream_code = dump.unpack('<I', offset+8)[0]
            address = dump.unpack('<Q', offset+24)[0]
            count = dump.unpack('<I', offset+32)[0]
            require(count <= 15, 'Exception parameter bounds')
            stream_params = list(dump.unpack('<'+'Q'*count, offset+40)) if count else []
            require(stream_code == code and stream_params == params
                    and thread_id == number(capture.get('thread_id', -1))
                    and address == number(capture.get('address', -1)),
                    'Exception stream must match separate debug-event receipt')
            context_size, context_rva = dump.unpack('<II', offset+160)
            require(context_size >= 204, 'Captured x86 context prefix size')
            raw_context = dump.slice(context_rva, context_size)
            flags = struct.unpack_from('<I', raw_context, 0)[0]
            require(flags & 0x10000 and flags & 1, 'Captured i386 control context')
            stored = {name: struct.unpack_from('<I', raw_context, at)[0]
                      for name, at in (('Ebp', 180), ('Eip', 184), ('Esp', 196))}
            require(all(stored[key] == number(registers.get(key, -1)) for key in stored),
                    'Dump control registers must match separate WOW64 context')
            exception_stream = {'present': True, 'matches_debug_event': True,
                                'matches_wow64_control': True, 'context_bytes': context_size,
                                'context_flags': hex(flags)}
        return {'schema': 1, 'kind': 'private_minidump_x86_cpp_metadata',
                'dump': dump_pin, 'dump_flags': hex(dump.flags),
                'stream_types': sorted(dump.streams), 'memory_range_count': len(dump.ranges),
                'module_count': len(dump.modules), 'exception_code': hex(code),
                'exception_stream': exception_stream,
                'cpp': decode_x86_cpp(dump, code, params),
                'frame_pointer_witnesses': frame_pointer_witnesses(dump, registers),
                'commercial_memory_bytes_emitted': False,
                'limits': ['Implementation-detail x86 EH3 decoder, not a future ABI guarantee.',
                           'No arbitrary exception-object/message strings are emitted.',
                           'EBP records are conservative witnesses, not symbolized or complete stackwalk.',
                           'No type or module metadata alone establishes the root cause.']}
    finally:
        dump.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dump', type=Path, required=True)
    parser.add_argument('--capture', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    private = (ROOT/'build/native-campaign-runtime').resolve()
    for path in (args.dump, args.capture, args.out):
        require(path.resolve().is_relative_to(private), 'Private build-tree input/output only')
    require(not args.out.exists(), 'Fresh metadata output only')
    result = analyze(args.dump.resolve(), json.loads(args.capture.read_bytes()))
    result['capture'] = pin(args.capture)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes((json.dumps(result, indent=2, allow_nan=False)+'\n').encode())
    print(json.dumps({'status': 'analyzed', 'cpp_supported': result['cpp']['supported'],
                      'output': pin(args.out)}))


if __name__ == '__main__':
    main()
