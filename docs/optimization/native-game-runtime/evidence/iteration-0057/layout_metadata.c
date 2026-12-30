/* E0059 metadata-only witness: actual client headers, no game objects or reads. */
#include <stddef.h>
#include <stdio.h>
#include "../../../src/client/client.h"
#if !defined(_M_IX86)
#error This layout witness requires MSVC x86.
#endif
_Static_assert(sizeof(void *) == 4, "production ABI requires 32-bit pointers");
_Static_assert(sizeof(int) == 4, "production ABI requires 32-bit ints");
void LayoutUi(void);
#define SIZE_ROW(type) printf("    \"" #type "\": %lu", (unsigned long)sizeof(type))
#define OFFSET_ROW(type, member) printf("    \"" #type "." #member "\": %lu", (unsigned long)offsetof(type, member))
#define FIELD_ROW(type, member) printf("    \"" #type "." #member "\": %lu", (unsigned long)sizeof(((type *)0)->member))
#define CONSTANT_ROW(name) printf("    \"" #name "\": %lu", (unsigned long)(name))
#define NEXT() printf(",\n")
int main(void) {
    printf("{\n  \"schema\": 1,\n  \"pointer_bytes\": %lu,\n  \"int_bytes\": %lu,\n  \"compiler_msc_ver\": %d,\n  \"compiler_msc_full_ver\": %d,\n", (unsigned long)sizeof(void *), (unsigned long)sizeof(int), _MSC_VER, _MSC_FULL_VER);
    printf("  \"client\": {\n  \"sizeof\": {\n");
    SIZE_ROW(clientStatic_t);
    printf("\n  },\n  \"offsetof\": {\n");
    OFFSET_ROW(clientStatic_t, state); NEXT();
    OFFSET_ROW(clientStatic_t, keyCatchers); NEXT();
    OFFSET_ROW(clientStatic_t, realtime);
    printf("\n  },\n  \"field_bytes\": {\n");
    FIELD_ROW(clientStatic_t, state); NEXT();
    FIELD_ROW(clientStatic_t, keyCatchers);
    printf("\n  },\n  \"constants\": {\n");
    CONSTANT_ROW(KEYCATCH_CONSOLE); NEXT();
    CONSTANT_ROW(KEYCATCH_UI); NEXT();
    CONSTANT_ROW(KEYCATCH_MESSAGE); NEXT();
    CONSTANT_ROW(KEYCATCH_CGAME);
    printf("\n  }\n  },\n  \"event\": {\n  \"sizeof\": {\n");
    SIZE_ROW(sysEvent_t);
    printf("\n  },\n  \"offsetof\": {\n");
    OFFSET_ROW(sysEvent_t, evTime); NEXT();
    OFFSET_ROW(sysEvent_t, evType); NEXT();
    OFFSET_ROW(sysEvent_t, evValue); NEXT();
    OFFSET_ROW(sysEvent_t, evValue2); NEXT();
    OFFSET_ROW(sysEvent_t, evPtrLength); NEXT();
    OFFSET_ROW(sysEvent_t, evPtr);
    printf("\n  },\n  \"constants\": {\n");
    CONSTANT_ROW(SE_NONE); NEXT();
    CONSTANT_ROW(SE_KEY); NEXT();
    CONSTANT_ROW(SE_MOUSE); NEXT();
    CONSTANT_ROW(SE_CHAR); NEXT();
    CONSTANT_ROW(SE_CONSOLE); NEXT();
    CONSTANT_ROW(SE_PACKET); NEXT();
    CONSTANT_ROW(K_MOUSE1); NEXT();
    CONSTANT_ROW(K_F8); NEXT();
    CONSTANT_ROW(K_F11);
    printf("\n  }\n  },\n  \"ui\": ");
    LayoutUi();
    printf("\n}\n");
    return ferror(stdout) ? 1 : 0;
}
