/* Author-created SDK ABI witness; no target/game code. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <dbghelp.h>
#include <stddef.h>
#include <stdio.h>
int main(void) {
    printf("{\"debug_event\":%u,\"exception_record\":%u,\"dump_exception\":%u,\"dump_pointer_offset\":%u,\"exception_pointers\":%u,\"wow64_context\":%u}\n",
        (unsigned)sizeof(DEBUG_EVENT), (unsigned)sizeof(EXCEPTION_RECORD),
        (unsigned)sizeof(MINIDUMP_EXCEPTION_INFORMATION),
        (unsigned)offsetof(MINIDUMP_EXCEPTION_INFORMATION, ExceptionPointers),
        (unsigned)sizeof(EXCEPTION_POINTERS), (unsigned)sizeof(WOW64_CONTEXT));
    return 0;
}
