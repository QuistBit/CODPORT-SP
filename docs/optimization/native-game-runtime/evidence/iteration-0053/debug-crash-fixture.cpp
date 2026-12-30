/* Author-created finite x86 debugger fixture, no GAME implementation. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
struct AuthoredProbeException { unsigned marker; };
__declspec(noinline) static void HandledProbe(void) {
    __try { RaiseException(0xe0420055u, 0, 0, 0); }
    __except(EXCEPTION_EXECUTE_HANDLER) { }
}
__declspec(noinline) static void ThrowProbe(void) {
    throw AuthoredProbeException{0x7355a10fu};
}
int main(int argc, char **argv) {
    if(argc == 2 && argv[1][0] == 'h') { HandledProbe(); return 0; }
    if(argc == 2 && argv[1][0] == 's') { Sleep(60000); return 0; }
    ThrowProbe();
    return 3;
}
