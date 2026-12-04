#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stddef.h>
#include <stdio.h>
int main() {
    printf("{\"pointer_bytes\":%zu,\"basic_size\":%zu,\"io_size\":%zu,"
           "\"extended_size\":%zu,\"basic_limit_flags_offset\":%zu,"
           "\"io_offset\":%zu,\"process_memory_offset\":%zu}\n",
           sizeof(void*), sizeof(JOBOBJECT_BASIC_LIMIT_INFORMATION), sizeof(IO_COUNTERS),
           sizeof(JOBOBJECT_EXTENDED_LIMIT_INFORMATION),
           offsetof(JOBOBJECT_BASIC_LIMIT_INFORMATION, LimitFlags),
           offsetof(JOBOBJECT_EXTENDED_LIMIT_INFORMATION, IoInfo),
           offsetof(JOBOBJECT_EXTENDED_LIMIT_INFORMATION, ProcessMemoryLimit));
}
